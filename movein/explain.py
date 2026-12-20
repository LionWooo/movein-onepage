"""Plain-language explanation for one checklist item.

Two paths, in this order:
1. ``local_explanation`` — deterministic, built from the task record and the
   household profile. Works with no network, no account, no key.
2. Amazon Bedrock (optional) — used only when ``MOVEIN_BEDROCK_MODEL_ID`` is
   set and ``boto3`` can reach Bedrock. The model is given the task's own
   facts and told to rephrase them only. Any reply that introduces a number
   that is not in the facts is discarded and the local text is returned.

The explainer never computes or changes a due date; dates always come from
``engine.build_plan``.
"""

from __future__ import annotations

import os
import re
from typing import Callable

from .tasks import BY_ID

MODEL_ENV = "MOVEIN_BEDROCK_MODEL_ID"
REGION_ENV = "AWS_REGION"


def _profile_sentence(task_id: str, profile: dict, lang: str) -> str:
    tenure = profile.get("tenure")
    kids = profile.get("children")
    ko = lang == "ko"
    if task_id == "confirm-date":
        if tenure == "jeonse":
            return "전세 보증금을 지키려면 전입신고와 같은 날 확정일자를 받는 것이 가장 좋습니다." if ko else \
                "For a jeonse deposit, stamp the lease the same day as the move-in report."
        return "월세 보증금도 확정일자를 받아야 우선변제권이 생깁니다." if ko else \
            "Even a monthly-rent deposit needs the stamped lease for priority repayment."
    if task_id == "child-school":
        if kids in ("elementary", "middle", "high"):
            return ("자녀가 %s생이라 해당됩니다. 전입신고 후 배정통지서를 받아 새 학교에 전학 신청을 하세요." % {
                "elementary": "초등", "middle": "중", "high": "고"}[kids]) if ko else \
                "Applies to your school-age child: pick up the assignment notice after 전입신고, then apply to the new school."
        return "자녀가 없어 해당되지 않습니다." if ko else "No school-age child in the profile."
    if task_id == "car-address":
        return ("차량이 있고 이사 후에도 같은 주소를 사용본거지로 두면 전입신고로 자동 처리됩니다. 지역 번호판을 쓰고 다른 시·도로 가면 번호판 변경을 확인하세요." if ko else
                "With a car, the move-in report normally covers the address change; check the plate region if moving across metros.")
    if task_id == "driver-license":
        return ("운전면허가 있다면 주소를 바꾸는 것이 좋습니다. 법정 기한은 확인되지 않았습니다." if ko else
                "You hold a licence: update the address; no statutory deadline was found.")
    if task_id == "pet-registration":
        return ("반려동물이 등록돼 있다면 30일 안에 주소를 바꿔야 합니다." if ko else
                "Your pet's registration must be updated within 30 days.")
    if task_id == "business-address":
        return ("사업장이 있으면 30일 안에 사업자등록 변경신고를 하세요." if ko else
                "With a business location, amend the business registration within the window.")
    if task_id == "move-in-report":
        return ("이사한 날부터 14일 안에 전입신고를 마쳐야 합니다. 신고서의 우편물 전송 칸을 함께 체크하세요." if ko else
                "Report the move within 14 days; tick the mail-forwarding box on the same form.")
    return ""


def local_explanation(task_id: str, profile: dict, lang: str = "ko", plan_item: dict | None = None) -> str:
    """Deterministic explanation built only from the task record + profile."""
    task = BY_ID.get(task_id)
    if not task:
        return "알 수 없는 항목입니다." if lang == "ko" else "Unknown item."
    lang = "en" if lang == "en" else "ko"
    why = task["why"][lang]
    where = task["where"][lang]
    basis = task["basis"][lang]
    extra = _profile_sentence(task_id, profile or {}, lang)
    parts = [why]
    if extra:
        parts.append(extra)
    if lang == "ko":
        parts.append(f"방문처: {where}. 근거: {basis}.")
        if plan_item and plan_item.get("due_date"):
            parts.append(f"기한: {plan_item['due_date']}.")
    else:
        parts.append(f"Where: {where}. Basis: {basis}.")
        if plan_item and plan_item.get("due_date"):
            parts.append(f"Due: {plan_item['due_date']}.")
    return " ".join(parts)


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+", text or ""))


def _guard_reply(reply: str, facts: str, max_len: int = 700) -> bool:
    """Keep a model reply only if it stays short and adds no new numbers."""
    if not reply or len(reply) > max_len or len(reply) < 30:
        return False
    if _numbers(reply) - _numbers(facts):
        return False
    return True


def _bedrock_converse(model_id: str, system: str, user: str, region: str) -> str:
    """Call Amazon Bedrock's Converse API. Imported lazily so local runs need no AWS SDK."""
    import boto3  # type: ignore

    client = boto3.client("bedrock-runtime", region_name=region)
    resp = client.converse(
        modelId=model_id,
        system=[{"text": system}],
        messages=[{"role": "user", "content": [{"text": user}]}],
        inferenceConfig={"maxTokens": 400, "temperature": 0.2},
    )
    blocks = resp.get("output", {}).get("message", {}).get("content", [])
    return "".join(b.get("text", "") for b in blocks).strip()


def explain(task_id: str, profile: dict, lang: str = "ko", plan_item: dict | None = None,
            converse_fn: Callable[[str, str, str, str], str] | None = None) -> dict:
    """Return {"source": "bedrock" | "rules", "text": str}.

    Bedrock is tried only when a model id is configured (or a test passes
    ``converse_fn``). Anything else falls back to the local explanation.
    """
    lang = "en" if lang == "en" else "ko"
    fallback = local_explanation(task_id, profile, lang, plan_item)
    task = BY_ID.get(task_id)
    if not task:
        return {"source": "rules", "text": fallback}

    model_id = os.environ.get(MODEL_ENV)
    fn = converse_fn
    if fn is None and model_id:
        region = os.environ.get(REGION_ENV) or os.environ.get("AWS_DEFAULT_REGION") or "us-east-1"

        def fn(system: str, user: str, mid: str, reg: str) -> str:  # type: ignore
            return _bedrock_converse(mid, system, user, reg)
        args = (model_id, region)
    elif fn is None:
        return {"source": "rules", "text": fallback}
    else:
        args = (model_id or "test-model", os.environ.get(REGION_ENV) or "us-east-1")

    facts = (
        f"task_id={task_id}\n"
        f"title_ko={task['title']['ko']}\n"
        f"why_{lang}={task['why'][lang]}\n"
        f"basis_{lang}={task['basis'][lang]}\n"
        f"where_{lang}={task['where'][lang]}\n"
        f"due_date={(plan_item or {}).get('due_date')}\n"
        f"profile={profile}\n"
    )
    system = (
        "You explain one line of a Korean move-in checklist in plain language. "
        "Use ONLY the facts provided. Do not add numbers, dates, laws or fees that are not in the facts. "
        "Two to three short sentences."
        + (" Answer in Korean." if lang == "ko" else " Answer in English.")
    )
    try:
        reply = fn(system, facts, args[0], args[1])
        if _guard_reply(reply, facts):
            return {"source": "bedrock", "text": reply}
    except Exception:
        pass
    return {"source": "rules", "text": fallback}
