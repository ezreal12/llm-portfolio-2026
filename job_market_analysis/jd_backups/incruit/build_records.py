#!/usr/bin/env python3
"""Build final JSON records from already-extracted raw iframe data."""
import json
import sys
from pathlib import Path

OUT = Path("/tmp/jobs/incruit")
RAW = OUT / "raw"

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

URL_TPL = "https://job.incruit.com/jobdb_info/jobpost.asp?job={job_id}&src=etc*search"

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
    if not text:
        return {"responsibilities": "", "qualifications": "", "preferred": ""}
    # Try line-based splitting first
    lines = text.split("\n")
    matches = []
    for i, line in enumerate(lines):
        for marker, key in SECTION_MARKERS:
            if marker in line and len(line) < 80:
                matches.append((i, marker, key))
                break
    matches.sort()
    if matches:
        result = {"responsibilities": "", "qualifications": "", "preferred": ""}
        for idx, (i, marker, key) in enumerate(matches):
            end = matches[idx + 1][0] if idx + 1 < len(matches) else len(lines)
            start = i + 1
            chunk = "\n".join(lines[start:end]).strip()
            if result[key]:
                result[key] += "\n\n" + chunk
            else:
                result[key] = chunk
        return result
    # Prose-based splitting fallback
    qual_keywords = ["자격요건", "지원자격", "필수 요건", "필수요건", "필수 자격", "지원을 위한 필수", "필수 역량", "자격요건으로는"]
    pref_keywords = ["우대사항", "우대 사항", "우대 조건", "우대사항으로는"]
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    result = {"responsibilities": "", "qualifications": "", "preferred": ""}
    cur_section = "responsibilities"
    for p in paragraphs:
        is_qual = any(k in p for k in qual_keywords)
        is_pref = any(k in p for k in pref_keywords)
        if is_pref:
            cur_section = "preferred"
        elif is_qual:
            cur_section = "qualifications"
        if result[cur_section]:
            result[cur_section] += "\n\n" + p
        else:
            result[cur_section] = p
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
                     "Claude Code", "Codex", "Cursor", "Copilot", "Pretendard",
                     "Midjourney", "Comfy", "LoRA", "ControlNet", "VAE",
                     "Apollo", "Pretendard", "SageMaker", "Bedrock",
                     "Jupyter", "Git", "CI/CD", "Terraform", "Airflow"]
    found = []
    text_lower = text.lower()
    for kw in tech_keywords:
        if kw.lower() in text_lower:
            found.append(kw)
    return ", ".join(found)


def build_record(raw, job_id, company, fallback_title):
    parent = raw.get("parent", {})
    iframe = raw.get("iframe", {})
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
            "extraction_source": "incruit_iframe_text" if iframe_text and len(iframe_text) > 10 else ("incruit_image_only" if iframe_has_image else "incruit_summary_only"),
            "iframe_has_image": iframe_has_image,
            "iframe_body_len": len(iframe_text),
            "iframe_images": iframe.get("images", []),
            "raw_data": raw,
        },
    }
    return record


def main():
    for job_id, company, fallback_title in JOBS:
        raw_path = RAW / f"{job_id}.json"
        if not raw_path.exists():
            print(f"  MISSING raw for {job_id}")
            continue
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        record = build_record(raw, job_id, company, fallback_title)
        out_path = OUT / f"{job_id}.json"
        out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        iframe_len = record["_meta"]["iframe_body_len"]
        src = record["_meta"]["extraction_source"]
        print(f"  {job_id}: saved iframe_len={iframe_len} src={src} resp={len(record['responsibilities'])} qual={len(record['qualifications'])} pref={len(record['preferred'])} tech={len(record['tech_stack'])}")


if __name__ == "__main__":
    main()