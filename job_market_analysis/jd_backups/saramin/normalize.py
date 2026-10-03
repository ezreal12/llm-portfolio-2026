#!/usr/bin/env python3
import json, re, os, sys

SRC = "/tmp/jobs/saramin"
files = sorted(f for f in os.listdir(SRC) if f.endswith(".raw.json"))

def slice_after(body, *keys, max_chars=400):
    for k in keys:
        idx = body.find(k)
        if idx == -1:
            continue
        end = idx + max_chars
        nl = body.find("\n\n", idx + len(k))
        if 0 < nl - idx < max_chars:
            end = nl
        return body[idx:end].strip()
    return ""

def slice_between(body, start_key, end_keys):
    idx = body.find(start_key)
    if idx == -1:
        return ""
    end = len(body)
    for ek in end_keys:
        ei = body.find(ek, idx + len(start_key))
        if ei != -1 and ei < end:
            end = ei
    return body[idx:end].strip()

for fn in files:
    rec_idx = fn.replace(".raw.json", "")
    raw = json.load(open(os.path.join(SRC, fn)))
    body = raw.get("full_body", "")
    title = raw.get("title", "")

    # Company: usually appears in the JD summary block at the top
    company = ""
    m = re.search(r"\n([\w\W가-힣()·\.\- ]{2,40})\n\s*기업정보", body)
    if m:
        company = m.group(1).strip()
    if not company:
        # fallback: between title and first section
        company = ""

    education = raw.get("education", "")
    career = raw.get("career", "")
    salary = raw.get("salary", "")
    location = raw.get("location", "")
    employment_type = raw.get("employment_type", "")
    coding_test = raw.get("coding_test", "")

    # Try richer section extraction for responsibilities / qualifications / preferred
    responsibilities = slice_between(body, "주요업무", ["자격요건", "우대사항", "전형절차", "지원방법", "공유하기", "복사하기"])
    qualifications = slice_between(body, "자격요건", ["우대사항", "전형절차", "지원방법", "주요업무", "복사하기"])
    preferred = slice_between(body, "우대사항", ["전형절차", "지원방법", "혜택", "복지", "복사하기"])

    out = {
        "url": raw.get("url", f"https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx={rec_idx}"),
        "rec_idx": rec_idx,
        "title": title,
        "company": company,
        "location": location,
        "career": career,
        "education": education,
        "coding_test": coding_test,
        "employment_type": employment_type,
        "salary": salary,
        "responsibilities": responsibilities,
        "qualifications": qualifications,
        "preferred": preferred,
        "tech_stack": "",
        "full_body_text": body,
    }
    out_path = os.path.join(SRC, f"{rec_idx}.json")
    json.dump(out, open(out_path, "w"), ensure_ascii=False, indent=2)
    print(f"{rec_idx}: {len(body)} body chars -> {out_path}")