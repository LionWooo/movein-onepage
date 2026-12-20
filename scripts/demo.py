"""Record the captioned silent walk-through used as the demo base.

    python3 scripts/demo.py

Writes assets/demo-silent.webm and assets/demo-silent.mp4 (1280x800).
The submission video should still carry the builder's own voice — see
docs/DEMO-SCRIPT.md for the 2:30 narration.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
VIDEO_DIR = ASSETS / "_video_demo"
TODAY = "2026-12-21"
MOVE = "2027-01-10"

CAPTION_JS = """
(text) => {
  let el = document.getElementById('__cap');
  if (!el) {
    el = document.createElement('div');
    el.id = '__cap';
    el.style.cssText = [
      'position:fixed','left:24px','bottom:22px','z-index:9999',
      'max-width:940px','padding:11px 18px','border-radius:12px',
      'background:rgba(24,20,16,0.92)','border:1px solid #5b4f3f',
      'color:#fdf8ee','font:600 17px/1.4 Pretendard,system-ui,sans-serif',
      'box-shadow:0 10px 30px rgba(0,0,0,0.35)'
    ].join(';');
    document.body.appendChild(el);
  }
  el.textContent = text;
  el.style.opacity = '1';
}
"""

HIDE_JS = "() => { const el = document.getElementById('__cap'); if (el) el.style.opacity = '0'; }"


def cap(page, text: str) -> None:
    page.evaluate(CAPTION_JS, text)


def wait_for(url: str, timeout: float = 20.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("server did not start")


def main() -> int:
    for libs in ("/workspace/.libs/usr/lib/x86_64-linux-gnu", "/workspace/.libs/lib/x86_64-linux-gnu"):
        if os.path.isdir(libs):
            os.environ["LD_LIBRARY_PATH"] = libs + ":" + os.environ.get("LD_LIBRARY_PATH", "")
    if VIDEO_DIR.exists():
        shutil.rmtree(VIDEO_DIR)
    ASSETS.mkdir(exist_ok=True)

    port = 5072
    env = dict(os.environ, PORT=str(port))
    server = subprocess.Popen([sys.executable, "-m", "movein.app"], cwd=str(ROOT), env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    errors: list[str] = []
    try:
        wait_for(base + "/api/health")
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            ctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="en-US",
                                      record_video_dir=str(VIDEO_DIR),
                                      record_video_size={"width": 1280, "height": 800})
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(base + "/?today=" + TODAY)
            page.wait_for_selector(".card")
            page.wait_for_timeout(500)

            cap(page, "Moving in Korea means a pile of offices and deadlines. Miss the 14-day report and there is a fine.")
            page.wait_for_timeout(4200)

            page.click('[data-sample="rent-family"]')
            page.fill("#moveDate", MOVE)
            page.dispatch_event("#moveDate", "change")
            page.wait_for_timeout(600)
            cap(page, "Tell it the move date and a few facts: rent or jeonse, kids, car, licence, pet. Nothing leaves the browser.")
            page.wait_for_timeout(3800)

            page.evaluate("window.scrollTo({top: 520, behavior:'smooth'})")
            page.wait_for_timeout(700)
            cap(page, "11 items for this household, sorted by date: what is due before the move, on the day, and later.")
            page.wait_for_timeout(3800)

            page.evaluate("window.scrollTo({top: 0, behavior:'smooth'})")
            page.wait_for_timeout(500)
            page.locator("[data-explain]").first.click()
            page.wait_for_selector(".explain.show")
            page.wait_for_timeout(400)
            cap(page, "“Why does this matter?” — answered from the task's own facts by the rules engine, or by Amazon Bedrock rephrasing only those facts.")
            page.wait_for_timeout(4400)

            page.locator("[data-details]").first.click()
            page.wait_for_timeout(500)
            cap(page, "Each row shows its basis. The car updates with 전입신고 by law; a pet must be updated within 30 days.")
            page.wait_for_timeout(3800)

            page.click("#printBtn") if False else None
            page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior:'smooth'})")
            page.wait_for_timeout(2600)
            cap(page, "Export the dated items to your phone calendar (.ics), or print one page to stick on the fridge.")
            page.wait_for_timeout(3000)

            page.evaluate("window.scrollTo({top: 0, behavior:'smooth'})")
            page.wait_for_timeout(600)
            page.click("#langBtn")
            page.wait_for_timeout(700)
            cap(page, "Korean for the person actually moving; English for anyone helping. 35 tests, zero console errors.")
            page.wait_for_timeout(3400)

            cap(page, "github.com/LionWooo/movein-onepage  ·  deployed on AWS Amplify Hosting")
            page.wait_for_timeout(2800)
            page.evaluate(HIDE_JS)

            ctx.close()
            browser.close()

        vids = sorted(VIDEO_DIR.glob("*.webm"))
        if not vids:
            print("no video produced")
            return 1
        webm = ASSETS / "demo-silent.webm"
        shutil.move(str(vids[-1]), str(webm))
        mp4 = ASSETS / "demo-silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "27",
                        "-preset", "veryfast", "-movflags", "+faststart", str(mp4)], check=True)
        print("webm:", webm.stat().st_size, "mp4:", mp4.stat().st_size)
        if errors:
            print("ERRORS:", errors)
            return 2
        print("ok · zero console/page errors")
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
