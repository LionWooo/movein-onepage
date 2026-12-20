"""Task catalog for Move-In One-Page (전입 한 장).

Every task is plain data: a timing rule relative to the move-in date, who it
applies to, why it matters, and where it comes from. The rules engine in
``engine.py`` turns this catalog into a dated plan; nothing here is generated
by a model, so the same household always gets the same list.

Legal notes were checked against official sources on 2026-12-21 (주민등록법
제16조, 주택임대차보호법 제3조의2②, 자동차등록령 제22조, 동물보호법
제15조②2호, 우편법 제31조의2). Items without a statutory deadline say so
instead of inventing one.
"""

from __future__ import annotations

# timing.kind:
#   "before_days"  → due = move_date - days
#   "on_day"       → due = move_date
#   "within_days"  → due = move_date + days   (legal or practical deadline)
#   "anytime"      → no date; stays in the "anytime" bucket
#
# requires: every key must match the household profile.
#   value True        → profile[key] must be truthy
#   value list        → profile[key] must be in the list
#   e.g. {"tenure": ["rent", "jeonse"]}

TASKS: list[dict] = [
    {
        "id": "internet-tv",
        "phase": "before",
        "timing": {"kind": "before_days", "days": 5},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "인터넷·TV 이전 설치 예약",
            "en": "Book internet / TV transfer & install",
        },
        "why": {
            "ko": "이사 당일에 맞추려면 최소 며칠 전에 예약해야 합니다. 설치 기사 방문 시간은 이사 날 오후로 잡는 것이 안전합니다.",
            "en": "Installers book out days ahead. Schedule the visit for the afternoon of move day so the line is live when you arrive.",
        },
        "basis": {"ko": "약관·권장 사항 (법정 기한 없음)", "en": "Contractor practice (no statutory deadline)"},
        "docs": {"ko": ["계약자 신분증", "새 주소"], "en": ["Account holder ID", "New address"]},
        "where": {"ko": "통신사 고객센터·앱", "en": "Your ISP app or call centre"},
        "link": None,
    },
    {
        "id": "confirm-date",
        "phase": "move_day",
        "timing": {"kind": "on_day", "days": 0},
        "legal": False,
        "requires": {"tenure": ["rent", "jeonse"]},
        "title": {
            "ko": "임대차계약서 확정일자 받기",
            "en": "Get the lease contract stamped (확정일자)",
        },
        "why": {
            "ko": "전입신고와 확정일자를 같은 날 받아야 대항력과 우선변제권이 가장 빨리 갖춰집니다. 보증금을 지키는 첫 단추입니다.",
            "en": "Stamping the lease the same day you file the move-in report starts your tenant protection (priority repayment right) as early as possible.",
        },
        "basis": {
            "ko": "주택임대차보호법 제3조의2② (확정일자는 임차주택 소재지 주민센터에서 부여)",
            "en": "Housing Lease Protection Act art. 3-2(2) — stamped at the local community centre",
        },
        "docs": {
            "ko": ["임대차계약서 원본", "신분증", "계약금 영수증(있으면)"],
            "en": ["Original lease contract", "Photo ID", "Deposit receipt (if any)"],
        },
        "where": {"ko": "동 주민센터 (전입신고와 함께)", "en": "Local community centre (주민센터), with the move-in report"},
        "link": "https://www.easylaw.go.kr",
    },
    {
        "id": "move-in-report",
        "phase": "move_day",
        "timing": {"kind": "within_days", "days": 14},
        "legal": True,
        "requires": {},
        "title": {
            "ko": "전입신고 (14일 이내) + 우편물 전송 신청",
            "en": "File the move-in report (within 14 days) + mail forwarding",
        },
        "why": {
            "ko": "이사한 날부터 14일 안에 신고하는 것이 법정 기한입니다. 신고서의 우편물 전송 칸을 체크하면 전 주소로 오는 우편물을 새 주소로 전달해 줍니다.",
            "en": "Statutory deadline: report within 14 days of moving. Tick the mail-forwarding box on the form and post for the old address is redirected to the new one.",
        },
        "basis": {
            "ko": "주민등록법 제16조① (14일 이내), 우편법 제31조의2 (우편물 전송)",
            "en": "Resident Registration Act art. 16(1) (14 days); Postal Act art. 31-2 (mail forwarding)",
        },
        "docs": {"ko": ["신분증 (온라인은 공동인증서·간편인증)", "임대차계약서(확정일자용)"], "en": ["Photo ID", "Lease contract"]},
        "where": {"ko": "동 주민센터 또는 정부24", "en": "주민센터 or Gov24 (gov.kr)"},
        "link": "https://www.gov.kr",
    },
    {
        "id": "meter-photos",
        "phase": "move_day",
        "timing": {"kind": "on_day", "days": 0},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "입주 당일 계량기 검침·하자 사진 남기기",
            "en": "Photograph meters and pre-existing damage on move day",
        },
        "why": {
            "ko": "전기·가스·수도 계량기 숫자와 방 상태를 사진으로 남기면 관리비 정산과 퇴거 시 보증금 분쟁을 줄일 수 있습니다.",
            "en": "Meter readings and room photos protect you from utility and deposit disputes later.",
        },
        "basis": {"ko": "분쟁 예방 권장 사항", "en": "Dispute-prevention practice"},
        "docs": {"ko": ["휴대폰 사진"], "en": ["Phone camera"]},
        "where": {"ko": "새 집 계량기·각 방", "en": "Meters and rooms in the new home"},
        "link": None,
    },
    {
        "id": "utilities",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 7},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "전기·가스·수도 명의 변경·정산 확인",
            "en": "Transfer or settle electricity, gas and water accounts",
        },
        "why": {
            "ko": "입주일 기준으로 정산 기준일을 잡아야 남의 사용료가 내게 청구되지 않습니다.",
            "en": "Set the settlement date to move-in day so you are not billed for the previous occupant's usage.",
        },
        "basis": {"ko": "각 공급사 약관", "en": "Utility company terms"},
        "docs": {"ko": ["계량기 사진", "신분증"], "en": ["Meter photo", "Photo ID"]},
        "where": {"ko": "한전ON / 도시가스사 / 상수도사업본부", "en": "KEPCO ON / gas supplier / water office"},
        "link": "https://on.kepco.co.kr",
    },
    {
        "id": "child-school",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 14},
        "legal": False,
        "requires": {"children": ["elementary", "middle", "high"]},
        "title": {
            "ko": "자녀 전학 절차 시작",
            "en": "Start your child's school transfer",
        },
        "why": {
            "ko": "전입신고가 되면 주민센터에서 배정통지서를 받아 새 학교로 전학을 신청합니다. 학기 중이면 담임과 상담을 먼저 잡으세요.",
            "en": "Once the move-in report is filed, pick up the assignment notice at 주민센터 and apply for the transfer to the new school.",
        },
        "basis": {"ko": "초·중등교육법 시행령 (전학) — 학교·교육지원청 절차", "en": "Elementary and Secondary Education Act (transfer procedure)"},
        "docs": {"ko": ["전입신고 확인서", "재학증명서", "예방접종 증명(초등)"], "en": ["Move-in confirmation", "Enrolment certificate"]},
        "where": {"ko": "동 주민센터 → 새 학교·교육지원청", "en": "주민센터 → new school / district office"},
        "link": "https://www.gov.kr",
    },
    {
        "id": "car-address",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 30},
        "legal": True,
        "requires": {"vehicle": True},
        "title": {
            "ko": "자동차 주소: 전입신고로 자동 변경, 번호판 지역만 확인",
            "en": "Car address: automatic with 전입신고 — check the plate region only",
        },
        "why": {
            "ko": "주민등록지가 자동차 사용본거지이면 전입신고가 곧 변경등록 신청으로 인정됩니다(자동차등록령 제22조②5호). 다만 서울·경기 등 지역 번호판을 쓰고 다른 특별시·광역시로 옮기면 번호판 변경을 위해 변경등록이 따로 필요합니다(사유 발생 후 30일 이내).",
            "en": "By law your move-in report counts as the car's change registration (Auto Registration Decree art. 22(2)5). If you move to another metro city with a regional plate, a separate plate change is due within 30 days.",
        },
        "basis": {"ko": "자동차등록령 제22조①·②5호 · 자동차관리법 제11조", "en": "Auto Registration Decree art. 22(1)·(2)5; Automobile Act art. 11"},
        "docs": {"ko": ["자동차등록증", "신분증"], "en": ["Car registration certificate", "Photo ID"]},
        "where": {"ko": "구청·차량등록사업소 또는 자동차민원 대국민포털", "en": "District office or ecar.go.kr"},
        "link": "https://www.ecar.go.kr",
    },
    {
        "id": "pet-registration",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 30},
        "legal": True,
        "requires": {"pet": True},
        "title": {
            "ko": "반려동물 등록정보 주소 변경 (30일 이내)",
            "en": "Update your pet's registered address (within 30 days)",
        },
        "why": {
            "ko": "등록된 반려견의 소유자 주소가 바뀌면 30일 안에 시군구에 변경 신고해야 합니다. 국가동물보호정보시스템에서 온라인으로도 됩니다.",
            "en": "When the owner's address changes, the law requires an update within 30 days — online at animal.go.kr or at the district office.",
        },
        "basis": {"ko": "동물보호법 제15조②2호 (30일 이내)", "en": "Animal Protection Act art. 15(2)2 (30 days)"},
        "docs": {"ko": ["동물등록증", "신분증"], "en": ["Pet registration card", "Photo ID"]},
        "where": {"ko": "국가동물보호정보시스템 또는 동물등록 대행 동물병원", "en": "animal.go.kr or registered vet clinic"},
        "link": "https://www.animal.go.kr",
    },
    {
        "id": "business-address",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 30},
        "legal": True,
        "requires": {"business": True},
        "title": {
            "ko": "사업자등록 사업장 이전 변경신고",
            "en": "Report the business address change",
        },
        "why": {
            "ko": "사업장 주소가 바뀌면 사업자등록 변경신고를 해야 합니다. 홈택스에서 온라인으로 처리할 수 있습니다.",
            "en": "If the business location changes, file an amendment to the business registration — online via Hometax.",
        },
        "basis": {"ko": "부가가치세법 (사업자등록 변경신고) — 국세청 안내 확인", "en": "VAT Act (business registration amendment)"},
        "docs": {"ko": ["사업자등록증", "임대차계약서"], "en": ["Business registration", "Lease contract"]},
        "where": {"ko": "홈택스 또는 세무서", "en": "Hometax or tax office"},
        "link": "https://www.hometax.go.kr",
    },
    {
        "id": "driver-license",
        "phase": "after",
        "timing": {"kind": "anytime", "days": 0},
        "legal": False,
        "requires": {"license": True},
        "title": {
            "ko": "운전면허증 주소 변경 (법정 기한 없음 · 지체 없이 권장)",
            "en": "Update the address on your driving licence (no statutory deadline)",
        },
        "why": {
            "ko": "법으로 정한 신고 기한이나 과태료는 확인되지 않았지만, 주소가 다르면 면허 관련 통지서가 새 주소로 오지 않을 수 있어 경찰서·면허시험장에서 바꾸는 것이 안전합니다.",
            "en": "No statutory deadline or fine was found, but licence notices may not reach the new address — update it at a police station or licence office.",
        },
        "basis": {"ko": "도로교통법 시행규칙 별지 제55호서식 안내 (지체 없이 변경 권장)", "en": "Road Traffic Act form notice (update promptly)"},
        "docs": {"ko": ["운전면허증", "신분증", "사진(재발급 시)"], "en": ["Driving licence", "Photo ID", "Photo (reissue)"]},
        "where": {"ko": "경찰서 민원실·운전면허시험장", "en": "Police station or driving licence office"},
        "link": "https://www.efine.go.kr",
    },
    {
        "id": "bank-card-insurance",
        "phase": "after",
        "timing": {"kind": "within_days", "days": 30},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "은행·카드·보험 주소 변경",
            "en": "Update addresses at banks, card issuers and insurers",
        },
        "why": {
            "ko": "전입신고로 자동 변경되지 않습니다. 청구서·카드 우편물을 새 주소로 받으려면 각 사에 직접 신청해야 합니다.",
            "en": "These do not change automatically with 전입신고 — each issuer must be updated separately.",
        },
        "basis": {"ko": "권장 사항 (회사별 절차)", "en": "Best practice (per institution)"},
        "docs": {"ko": ["신분증"], "en": ["Photo ID"]},
        "where": {"ko": "각 금융사 앱·고객센터", "en": "Each provider's app or call centre"},
        "link": None,
    },
    {
        "id": "health-insurance",
        "phase": "after",
        "timing": {"kind": "anytime", "days": 0},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "건강보험·국민연금 주소 반영 확인",
            "en": "Confirm health insurance and pension records show the new address",
        },
        "why": {
            "ko": "직장가입자는 명세서 송달지가 회사·공단 기준으로 남을 수 있고, 지역가입자·피부양자는 주소 변경 반영을 확인하는 것이 좋습니다.",
            "en": "For employees, billing may still follow the employer or NHIS record — check the address on your next notice.",
        },
        "basis": {"ko": "국민건강보험공단·국민연금공단 안내", "en": "NHIS / NPS guidance"},
        "docs": {"ko": ["신분증"], "en": ["Photo ID"]},
        "where": {"ko": "국민건강보험공단·국민연금공단 (온라인/지사)", "en": "NHIS / NPS online or branch"},
        "link": "https://www.nhis.or.kr",
    },
    {
        "id": "local-tax",
        "phase": "after",
        "timing": {"kind": "anytime", "days": 0},
        "legal": False,
        "requires": {},
        "title": {
            "ko": "지방세·미납 세금·자동차세 확인",
            "en": "Check local tax, unpaid bills and car tax",
        },
        "why": {
            "ko": "이사 전후로 미납 세금·자동차세 고지가 새 주소로 오지 않을 수 있습니다. 위택스에서 한 번 확인하세요.",
            "en": "Unpaid or upcoming bills may not reach the new address. One check on Wetax covers local taxes.",
        },
        "basis": {"ko": "권장 사항", "en": "Best practice"},
        "docs": {"ko": ["공동인증서·간편인증"], "en": ["Login certificate"]},
        "where": {"ko": "위택스 (wetax.go.kr)", "en": "Wetax (wetax.go.kr)"},
        "link": "https://www.wetax.go.kr",
    },
]

BY_ID = {t["id"]: t for t in TASKS}


def applies_to(task: dict, profile: dict) -> bool:
    """True when every requirement in ``requires`` matches the household."""
    for key, allowed in (task.get("requires") or {}).items():
        value = profile.get(key)
        if allowed is True:
            if not value:
                return False
        elif isinstance(allowed, list):
            if value not in allowed:
                return False
    return True
