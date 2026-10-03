#!/usr/bin/env python3
"""Orchestrate 인크루트 JD extraction via bsk session."""
import json
import subprocess
import time
import sys
from pathlib import Path

OUT = Path("/tmp/jobs/incruit")
RAW = OUT / "raw"
OUT.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("2609140000544", "NHN", "[NHN] LLM 기술 개발 (LLM / Agent)"),
    ("2608080000053", "KRAFTON", "[AI Research Div.] AI Agent Engineer (2년↑)"),
    ("2608080000050", "넥스트증권", "ML엔지니어(NLP·LLM)"),
    ("2609170001053", "케인앤클루컨설팅", "AI Research Engineer (ML/LLM)"),
    ("2609220003255", "핀커스코리아", "Forward Deployed Engineer(AI Engineer)"),
    ("2609230003041", "JYP/블루개러지", "AI Artist / AI Content Creator"),
    ("2609180003857", "[주요SI업체]", "Forward Deployed Engineer"),
    ("2609240000368", "신약개발", "AI/ML 및 LLM/Agent 개발 경험자"),
]

SESSION = "ofnh"
TAB_ID = "542881833"  # the agent window's incruit tab
URL_TPL = "https://job.incruit.com/jobdb_info/jobpost.asp?job={job_id}&src=etc*search"


def sh(cmd, capture=True, timeout=60):
    r = subprocess.run(cmd, capture_output=capture, text=True, timeout=timeout)
    return r.stdout, r.stderr, r.returncode


def navigate(job_id):
    url = URL_TPL.format(job_id=job_id)
    cmd = ["bsk", "navigate", "--session", SESSION, "--tab-id", TAB_ID,
           url, "--wait-until", "domcontentloaded"]
    out, err, rc = sh(cmd)
    if rc != 0:
        print(f"  NAV ERROR job={job_id}: {err.strip()[:200]}", file=sys.stderr)
        return False
    return True


def evaluate(js):
    cmd = ["bsk", "evaluate", "--session", SESSION, "--tab-id", TAB_ID,
           "--return-by-value", "true", js]
    out, err, rc = sh(cmd)
    if rc != 0:
        print(f"  EVAL ERROR: {err.strip()[:300]}", file=sys.stderr)
        return None
    out = out.strip()
    # output starts with JSON object
    if out.startswith("{"):
        try:
            return json.loads(out)
        except Exception:
            pass
    # find a JSON line
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except Exception:
                pass
    print(f"  JSON parse failed. raw out[:400]={out[:400]}", file=sys.stderr)
    return None


def extract():
    js = (Path("/tmp/jobs/incruit/extract.js")).read_text(encoding="utf-8")
    return evaluate(js)


# Section splitter for Korean JD text
SECTION_MARKERS = [
    ("주요업무", "responsibilities"),
    ("담당업무", "responsibilities"),
    ("업무내용", "responsibilities"),
    ("Role", "responsibilities"),
    ("자격요건", "qualifications"),
    ("지원자격", "qualifications"),
    ("필수요건", "qualifications"),
    ("필수 자격", "qualifications"),
    ("Requirements", "qualifications"),
    ("우대사항", "preferred"),
    ("우대 조건", "preferred"),
    ("Preferred", "preferred"),
]


def split_sections(text):
    """Split Korean JD text into responsibility/qualification/preferred sections."""
    if not text:
        return {"responsibilities": "", "qualifications": "", "preferred": ""}
    lines = text.split("\n")
    # find indices of markers
    matches = []
    for i, line in enumerate(lines):
        for marker, key in SECTION_MARKERS:
            if marker in line and len(line) < 60:  # avoid mid-sentence matches
                matches.append((i, marker, key))
                break
    matches.sort()
    if not matches:
        return {"responsibilities": text, "qualifications": "", "preferred": ""}
    result = {"responsibilities": "", "qualifications": "", "preferred": ""}
    for idx, (i, marker, key) in enumerate(matches):
        # find end of this section
        if idx + 1 < len(matches):
            end = matches[idx + 1][0]
        else:
            end = len(lines)
        # find section start - skip the marker line itself
        start = i + 1
        chunk = "\n".join(lines[start:end]).strip()
        # merge duplicates if same key already has content (e.g., 주요업무 + 담당업무 both map to responsibilities)
        if result[key]:
            result[key] += "\n\n" + chunk
        else:
            result[key] = chunk
    return result


def extract_tech_stack(text):
    tech_keywords = ["Python", "PyTorch", "TensorFlow", "LLM", "NLP", "RAG",
                     "LangChain", "LlamaIndex", "Hugging Face", "OpenAI", "Anthropic",
                     "Agent", "MLOps", "Kubernetes", "Docker", "SQL", "TypeScript",
                     "JavaScript", "Java", "Kotlin", "Swift", "React", "Next.js",
                     "AWS", "GCP", "Azure", "Pandas", "NumPy", "Spark", "Kafka",
                 "Elasticsearch", "MongoDB", "PostgreSQL", "MySQL", "Redis",
                 "Transformer", "Diffusion", "Fine-tuning", "RLHF", "DPO",
                 "Claude", "GPT", "Gemini", "Mistral", "Llama", "Qwen",
                 "Stable Diffusion", "ComfyUI", "LangGraph", "MCP", "FastAPI",
                 "REST", "GraphQL", "Vector DB", "Pinecone", "Weaviate", "Milvus",
                 "CUDA", "GPU", "Triton", "vLLM", "ONNX", "SageMaker",
                 "Claude Code", "Codex", "Cursor", "Copilot", "Pretendard"]
    found = []
    text_lower = text.lower()
    for kw in tech_keywords:
        if kw.lower() in text_lower:
            found.append(kw)
    return ", ".join(found)


def build_record(raw, job_id, company, fallback_title):
    parent = raw.get("parent", {})
    iframe = raw.get("iframe", {})
    # Determine best JD body text
    iframe_text = iframe.get("ai_text_div") or iframe.get("body_text") or ""
    iframe_has_image = bool(iframe.get("images"))
    full_body = (parent.get("parent_body_text", "") + "\n\n=== IFRAME JD ===\n" + iframe_text).strip()
    sections = split_sections(iframe_text)
    title = parent.get("title") or fallback_title
    tech_stack = extract_tech_stack(iframe_text)
    record = {
        "url": URL_TPL.format(job_id=job_id),
        "job_id": job_id,
        "title": title,
        "company": company,
        "location": parent.get("location", ""),
        "career": parent.get("career", ""),
        "education": parent.get("education", ""),
        "coding_test": parent.get("coding_test", ""),
        "employment_type": parent.get("employment_type", ""),
        "salary": parent.get("salary", ""),
        "responsibilities": sections["responsibilities"],
        "qualifications": sections["qualifications"],
        "preferred": sections["preferred"],
        "tech_stack": tech_stack,
        "full_body_text": full_body,
        "_meta": {
            "extraction_source": "incruit_iframe_text" if iframe_text else "incruit_summary_only",
            "iframe_has_image": iframe_has_image,
            "iframe_body_len": len(iframe_text),
            "iframe_images": iframe.get("images", []),
            "raw_data": raw,  # keep raw for downstream use
        },
    }
    return record


def main():
    results = []
    for job_id, company, fallback_title in JOBS:
        print(f"\n=== {job_id} {company} ===", flush=True)
        if not navigate(job_id):
            results.append((job_id, "navigate_failed"))
            continue
        # wait for iframe to load (4-5s per spec)
        time.sleep(5)
        raw = extract()
        if raw is None:
            results.append((job_id, "evaluate_failed"))
            continue
        # save raw
        (RAW / f"{job_id}.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        record = build_record(raw, job_id, company, fallback_title)
        out_path = OUT / f"{job_id}.json"
        out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        iframe_text = record["_meta"]["iframe_body_len"]
        has_img = record["_meta"]["iframe_has_image"]
        print(f"  saved {out_path} iframe_len={iframe_text} has_image={has_img} tech={len(record['tech_stack'])} chars", flush=True)
        results.append((job_id, "ok"))
    print("\n=== SUMMARY ===")
    for jid, status in results:
        print(f"  {jid}: {status}")


if __name__ == "__main__":
    main()