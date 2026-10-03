#!/usr/bin/env python3
import json, re, os

RAW_DIR = "/tmp/jobs/jumpit"

JOBS = [
    ("54917021", "IT/AI부문(전문연구요원 포함)신입", "연합인포맥스"),
    ("54973704", "Backend Engineer (Python)", "지엔에이컴퍼니"),
    ("55010143", "무브먼트랩 | Data Analyst (AI 활용 · 데이터 자동화)", "파인우드리빙"),
    ("54941667", "Web 개발자 채용", "넥서스커뮤니티"),
]


def extract_pos_block(body):
    """Extract structured '포지션 경력/학력/마감일/근무지역' block."""
    m = re.search(r"포지션\s*경력[^\n]*\n(.+?)(?:\n기업/서비스 소개|\n기업소개|\Z)", body, re.S)
    return m.group(1) if m else ""


def parse_pos_fields(block):
    """Parse sequential label-then-value lines."""
    out = {}
    lines = [l.strip() for l in block.split("\n") if l.strip()]
    i = 0
    while i < len(lines):
        if lines[i] in ("경력", "학력", "마감일", "근무지역"):
            if i + 1 < len(lines):
                out[lines[i]] = lines[i + 1]
            i += 2
        else:
            i += 1
    return out


def extract_section(body, start_label, end_labels):
    """Extract text between a label and the next known label, handling dashed labels."""
    # match start_label possibly preceded by a section header like '----'
    idx = body.find(start_label)
    if idx < 0:
        return ""
    after = body[idx + len(start_label):]
    end_idx = len(after)
    for end in end_labels:
        e = after.find(end)
        if 0 < e < end_idx:
            end_idx = e
    # trim to last non-empty line
    return after[:end_idx].strip()


END_LABELS_RESP = ["자격요건", "우대사항", "복지 및 혜택", "근무조건"]
END_LABELS_QUAL = ["우대사항", "복지 및 혜택", "근무조건"]
END_LABELS_PREF = ["복지 및 혜택", "채용절차", "근무조건"]


def parse(raw_path, position_id, fallback_title, fallback_company):
    with open(raw_path) as f:
        raw = f.read().strip()
    j_start = raw.find("{")
    if j_start > 0:
        raw = raw[j_start:]
    data = json.loads(raw)
    body = data.get("full_body", "")
    title = data.get("title") or fallback_title
    url = data.get("url", f"https://jumpit.saramin.co.kr/position/{position_id}")

    pos_block = parse_pos_fields(extract_pos_block(body))
    career = pos_block.get("경력", "")
    education = pos_block.get("학력", "")
    location = pos_block.get("근무지역", "")

    # coding test
    coding_test = ""
    ct_match = re.search(r"코딩테스트\s*([^\n]*)", body)
    if ct_match:
        v = ct_match.group(1).strip()
        coding_test = v if v else "없음(별도 표기 없음)"

    employment_type = ""
    et_match = re.search(r"고용형태\s*[:：]?\s*([^\n]+)", body)
    if et_match:
        employment_type = et_match.group(1).strip()

    salary = ""
    s_match = re.search(r"급여\s*[:：]?\s*([^\n]+)", body)
    if s_match:
        salary = s_match.group(1).strip()

    responsibilities = extract_section(body, "주요업무", END_LABELS_RESP)
    qualifications = extract_section(body, "자격요건", END_LABELS_QUAL)
    preferred = extract_section(body, "우대사항", END_LABELS_PREF)

    tech_stack = ""
    ts_match = re.search(r"기술스택\s*\n?(.+?)(?:\n주요업무|\n자격요건|\n우대사항|\n복지|\n근무조건|\Z)", body, re.S)
    if ts_match:
        tech_stack = ts_match.group(1).strip()

    return {
        "url": url,
        "position_id": position_id,
        "title": title,
        "company": fallback_company,
        "location": location,
        "career": career,
        "education": education,
        "coding_test": coding_test,
        "employment_type": employment_type,
        "salary": salary,
        "responsibilities": responsibilities,
        "qualifications": qualifications,
        "preferred": preferred,
        "tech_stack": tech_stack,
        "full_body_text": body,
    }


for pid, ftitle, fcomp in JOBS:
    raw_path = os.path.join(RAW_DIR, f"_raw_{pid}.json")
    out_path = os.path.join(RAW_DIR, f"{pid}.json")
    parsed = parse(raw_path, pid, ftitle, fcomp)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)
    print(f"wrote {out_path}:")
    print(f"  title={parsed['title']!r}")
    print(f"  company={parsed['company']!r}")
    print(f"  career={parsed['career']!r} edu={parsed['education']!r}")
    print(f"  location={parsed['location']!r}")
    print(f"  coding_test={parsed['coding_test']!r}")
    print(f"  employment_type={parsed['employment_type']!r} salary={parsed['salary']!r}")
    print(f"  tech_stack={parsed['tech_stack']!r}")
    print(f"  responsibilities[:80]={parsed['responsibilities'][:80]!r}")
    print(f"  qualifications[:80]={parsed['qualifications'][:80]!r}")
    print(f"  preferred[:80]={parsed['preferred'][:80]!r}")
    print()