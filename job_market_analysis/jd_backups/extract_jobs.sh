#!/bin/bash
# Tight extraction loop: navigate then evaluate immediately, retry if URL doesn't match

SESSION="yvxc"
OUT_DIR="/tmp/jobs/linkedin"
mkdir -p "$OUT_DIR"

JOB_IDS=(
  "4468503184"
  "4429347079"
  "4424557263"
  "4439973572"
  "4468372457"
  "4469405012"
  "4468190283"
  "4455859367"
  "4458760266"
  "4469434356"
)

EXTRACT_JS='(function() {
  try {
    var body = document.body ? (document.body.innerText || "") : "";
    var title = (document.querySelector("h1") || {}).innerText || "";
    var company = "";
    var companySelectors = [".job-details-jobs-unified-top-card__company-name", ".top-card-layout__entity-info a", ".jobs-unified-top-card__company-name", ".jobs-unified-top-card__company-name a", "a[data-tracking-control-name='\''public_jobs_topcard-company-name'\'']"];
    for (var i = 0; i < companySelectors.length; i++) {
      var el = document.querySelector(companySelectors[i]);
      if (el) { company = el.innerText; break; }
    }
    var location = "";
    var locSelectors = [".job-details-jobs-unified-top-card__primary-description-container", ".top-card-layout__second-subline", ".jobs-unified-top-card__primary-description-container"];
    for (var i = 0; i < locSelectors.length; i++) {
      var el = document.querySelector(locSelectors[i]);
      if (el) { location = el.innerText; break; }
    }
    var jdContainer = document.querySelector(".jobs-description__content, .jobs-box__html-content, .description__text");
    var jdText = jdContainer ? jdContainer.innerText : body;
    return JSON.stringify({
      url: location.href,
      job_id: (location.pathname.match(/view\/(\d+)/) || [])[1] || null,
      title: title,
      company: company,
      location: location,
      full_body: body.slice(0, 15000),
      jd_text: jdText.slice(0, 15000)
    });
  } catch (e) {
    return JSON.stringify({error: String(e), url: (typeof location !== "undefined") ? location.href : null});
  }
})()'

for job_id in "${JOB_IDS[@]}"; do
  url="https://www.linkedin.com/jobs/view/${job_id}/"
  out_file="${OUT_DIR}/${job_id}.json"
  echo "=== Processing $job_id ==="

  success=0
  for attempt in 1 2 3 4 5; do
    # Create a fresh tab
    create_out=$(bsk tab create --session "$SESSION" --quiet --url "$url" 2>&1)
    tab_id=$(echo "$create_out" | grep -oP 'tab_id=\K[0-9]+' | head -1)
    if [ -z "$tab_id" ]; then
      echo "  attempt $attempt: tab create failed: $create_out"
      sleep 10
      continue
    fi

    # Brief wait for page load (LinkedIn needs time)
    sleep 4

    # Extract
    result=$(bsk evaluate --session "$SESSION" --tab-id "$tab_id" --quiet --return-by-value true --timeout 30s "$EXTRACT_JS" 2>&1)

    # Check if extracted URL matches target
    actual_id=$(echo "$result" | grep -oP '"job_id":"\K[0-9]+' | head -1)
    if [ "$actual_id" = "$job_id" ] && echo "$result" | grep -q '"jd_text"'; then
      echo "$result" > "$out_file"
      size=$(wc -c < "$out_file")
      echo "  attempt $attempt: OK saved $out_file ($size bytes)"
      success=1
      bsk tab close --session "$SESSION" --quiet "$tab_id" 2>&1 >/dev/null || true
      break
    else
      echo "  attempt $attempt: URL mismatch (got=$actual_id expected=$job_id) - tab likely hijacked"
      echo "  raw: $(echo "$result" | head -c 200)"
      bsk tab close --session "$SESSION" --quiet "$tab_id" 2>&1 >/dev/null || true
      sleep 5
    fi
  done

  if [ $success -eq 0 ]; then
    echo "  FAILED for $job_id after 5 attempts"
  fi
done

echo "=== DONE ==="
ls -la "$OUT_DIR"
