"""Drive the Move-In One-Page UI in a real browser.

Usage:  python3 scripts/shots.py [port]
- checks that the in-browser JS engine matches the Python engine for 5 profiles
- checks share link + .ics download
- writes assets/shots/*.png
Exits non-zero on any console/page error or mismatch.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "assets" / "shots"
TODAY = "2026-12-21"
MOVE = "2027-01-10"

PROFILES = {
    "default": {"tenure": "rent", "children": "none", "vehicle": False, "license": False, "pet": False, "business": False},
    "rent_family": {"tenure": "rent", "children": "elementary", "vehicle": True, "license": True, "pet": False, "business": False},
    "jeonse_solo": {"tenure": "jeonse", "children": "none", "vehicle": False, "license": True, "pet": False, "business": False},
    "own_pet": {"tenure": "own", "children": "none", "vehicle": False, "license": False, "pet": True, "business": False},
    "all": {"tenure": "rent", "children": "high", "vehicle": True, "license": True, "pet": True, "business": True},
}


def wait_for(url: str, timeout: float = 20.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError(f"server did not start: {url}")


def api_plan(base: str, profile: dict) -> dict:
    body = json.dumps({"profile": profile, "move_date": MOVE, "today": TODAY}).encode()
    req = urllib.request.Request(base + "/api/plan", data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())["plan"]


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5066
    for libs in ("/workspace/.libs/usr/lib/x86_64-linux-gnu", "/workspace/.libs/lib/x86_64-linux-gnu"):
        if os.path.isdir(libs):
            os.environ["LD_LIBRARY_PATH"] = libs + ":" + os.environ.get("LD_LIBRARY_PATH", "")
    env = dict(os.environ, PORT=str(port))
    server = subprocess.Popen([sys.executable, "-m", "movein.app"], cwd=str(ROOT), env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    errors: list[str] = []
    try:
        wait_for(base + "/api/health")
        SHOTS.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
            page = ctx.new_page()
            page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))

            page.goto(base + "/?today=" + TODAY)
            page.wait_for_selector(".card", timeout=10000)
            page.wait_for_timeout(300)

            # ---- JS vs Python parity ----
            mismatches = 0
            for name, prof in PROFILES.items():
                js = page.evaluate("([p, m, t]) => { const pl = buildPlan(p, m, t); return {counts: pl.counts, items: pl.items.map(i => [i.id, i.due_date, i.bucket, i.days_left])}; }", [prof, MOVE, TODAY])
                py = api_plan(base, prof)
                py_cmp = {"counts": py["counts"], "items": [[i["id"], i["due_date"], i["bucket"], i["days_left"]] for i in py["items"]]}
                if js != py_cmp:
                    mismatches += 1
                    print("MISMATCH", name)
                    print(" js:", js)
                    print(" py:", py_cmp)
                else:
                    print(f"parity ok · {name}: {len(js['items'])} items {js['counts']}")
            if mismatches:
                raise SystemExit("JS/Python engine mismatch")

            # ---- UI flow screenshots (English) ----
            page.click('[data-sample="rent-family"]')
            page.fill("#moveDate", MOVE)
            page.dispatch_event("#moveDate", "change")
            page.wait_for_timeout(300)
            page.screenshot(path=str(SHOTS / "01-board.png"))
            page.screenshot(path=str(SHOTS / "01-board-full.png"), full_page=True)
            print("cards:", page.locator(".card").count(), "dday:", page.locator("#ddayNum").inner_text())

            # explain
            page.locator("[data-explain]").first.click()
            page.wait_for_selector(".explain.show", timeout=5000)
            page.wait_for_timeout(200)
            page.screenshot(path=str(SHOTS / "02-explain.png"))

            # details open
            page.locator("[data-details]").first.click()
            page.wait_for_timeout(200)
            page.screenshot(path=str(SHOTS / "03-details.png"))

            # filter
            page.click('[data-filter="overdue"]')
            page.wait_for_timeout(200)
            page.screenshot(path=str(SHOTS / "04-filter.png"))
            page.click('[data-filter="all"]')

            # share link round trip
            url = page.evaluate("location.href")
            c2 = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
            p2 = c2.new_page()
            p2.goto(url)
            p2.wait_for_selector(".card", timeout=10000)
            n2 = p2.locator(".card").count()
            c2.close()
            if n2 != page.locator(".card").count():
                raise SystemExit(f"share link mismatch: {n2}")
            print("share link ok:", n2, "cards")

            # ICS download
            with page.expect_download() as dl:
                page.click("#icsBtn")
            path = dl.value.path()
            ics_text = Path(path).read_text(encoding="utf-8")
            if "BEGIN:VCALENDAR" not in ics_text or ics_text.count("BEGIN:VEVENT") < 5:
                raise SystemExit("ICS download invalid")
            print("ics events:", ics_text.count("BEGIN:VEVENT"))

            # Korean view
            page.click("#langBtn")
            page.wait_for_timeout(300)
            page.screenshot(path=str(SHOTS / "05-korean.png"))

            # print view
            page.emulate_media(media="print")
            page.wait_for_timeout(200)
            page.screenshot(path=str(SHOTS / "06-print.png"))
            page.emulate_media(media="screen")

            # mobile
            mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="en-US")
            m = mctx.new_page()
            m.on("pageerror", lambda e: errors.append(f"mobile pageerror: {e}"))
            m.goto(base + "/?today=" + TODAY)
            m.wait_for_selector(".card", timeout=10000)
            m.wait_for_timeout(300)
            m.screenshot(path=str(SHOTS / "07-mobile.png"))
            m.screenshot(path=str(SHOTS / "07-mobile-full.png"), full_page=True)
            mctx.close()

            ctx.close()
            browser.close()

        if errors:
            print("BROWSER ERRORS:", errors)
            sys.exit(2)
        print("ok · zero console/page errors")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    main()
