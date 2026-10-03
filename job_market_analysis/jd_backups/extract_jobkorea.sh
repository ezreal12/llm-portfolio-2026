#!/bin/bash
# Tight extraction loop for 잡코리아: create tab, navigate, evaluate, retry if mismatch
SESSION="ofnh"
OUT_DIR="/tmp/jobs/jobkorea"
mkdir -p "$OUT_DIR"

JOB_IDS=(
  "50033675"
  "49941022"
  "49972963"
  "49978514"
  "49997142"
  "49834664"
  "49891292"
  "49843194"
  "49919535"
  "50029861"
  "49951775"
  "50027373"
)

EXTRACT_JS='(function() {
  try {
    var body = document.body ? (document.body.innerText || "") : "";
    var title = (document.querySelector("h1") || document.querySelector(".tit") || {}).innerText || "";
    var eduM = body.match(/학력\s*[^\n]{0,150}/);
    var carM = body.match(/경력\s*[^\n]{0,150}/);
    var salM = body.match(/급여\s*[^\n]{0,150}/);
    var locM = body.match(/근무지역\s*[^\n]{0,150}/);
    var typeM = body.match(/고용형태\s*[^\n]{0,150}/);
    var codeM = body.match(/코딩테스트[^.\n]{0,150}/);
    var respM = body.match(/주요업무[\s\S]{0,3000}/);
    var qualM = body.match(/자격요건[\s\S]{0,3000}/);
    var prefM = body.match(/우대사항[\s\S]{0,3000}/);
    var companyM = body.match(/회사명[^\n]{0,80}/);
    return JSON.stringify({
      url: location.href,
      job_id: (location.pathname.match(/GI_Read\/(\d+)/) || [])[1] || null,
      title: title,
      company: companyM ? companyM[0] : "",
      education: eduM ? eduM[0] : "",
      career: carM ? carM[0] : "",
      salary: salM ? salM[0] : "",
      location: locM ? locM[0] : "",
      employment_type: typeM ? typeM[0] : "",
      coding_test: codeM ? codeM[0] : "",
      responsibilities: respM ? respM[0] : "",
      qualifications: qualM ? qualM[0] : "",
      preferred: prefM ? prefM[0] : "",
      full_body: body.slice(0, 15000)
    });
  } catch (e) {
    return JSON.stringify({error: String(e), url: (typeof location !== "undefined") ? location.href : null});
  }
})()'

for job_id in "${JOB_IDS[@]}"; do
  url="https://www.jobkorea.co.kr/Recruit/GI_Read/${job_id}?Oem_Code=C1"
  out_file="${OUT_DIR}/${job_id}.json"
  echo "=== Processing $job_id ==="

  success=0
  for attempt in 1 2 3 4 5; do
    create_out=$(bsk tab create --session "$SESSION" --quiet --url "$url" 2>&1)
    tab_id=$(echo "$create_out" | grep -oP 'tab_id=\K[0-9]+' | head -1)
    if [ -z "$tab_id" ]; then
      echo "  attempt $attempt: tab create failed: $create_out"
      sleep 5
      continue
    fi

    sleep 4

    result=$(bsk evaluate --session "$SESSION" --tab-id "$tab_id" --quiet --return-by-value true --timeout 30s "$EXTRACT_JS" 2>&1)

    actual_id=$(echo "$result" | grep -oP '"job_id":"\K[0-9]+' | head -1)
    if [ "$actual_id" = "$job_id" ] && echo "$result" | grep -q '"full_body"'; then
      echo "$result" > "$out_file"
      size=$(wc -c < "$out_file")
      echo "  attempt $attempt: OK saved $out_file ($size bytes)"
      success=1
      bsk tab close --session "$SESSION" --quiet "$tab_id" 2>&1 >/dev/null || true
      break
    else
      echo "  attempt $attempt: URL mismatch (got=$actual_id expected=$job_id)"
      echo "  raw: $(echo "$result" | head -c 200)"
      bsk tab close --session "$SESSION" --quiet "$tab_id" 2>&1 >/dev/null || true
      sleep 3
    fi
  done

  if [ $success -eq 0 ]; then
    echo "  FAILED for $job_id after 5 attempts"
  fi
done

echo "=== DONE ==="
ls -la "$OUT_DIR"