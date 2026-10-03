(function() {
  var out = { url: location.href, parent: {}, iframe: {} };
  // ---- PARENT PAGE SUMMARY ----
  var parentBody = document.body.innerText || '';
  out.parent.url = location.href;
  out.parent.job_id = (location.search.match(/job=(\d+)/) || [])[1] || '';
  // Title: first h1 or heading
  var h1 = document.querySelector('h1');
  out.parent.title = h1 ? h1.innerText.trim() : '';
  // Company: typically next to NHN 관심기업 link
  var compAnchor = Array.from(document.querySelectorAll('a, strong, span')).find(function(e){
    var t = (e.innerText || '').trim();
    return /^NHN$|^\(주\)|^\[NHN|관심기업$/i.test(t) && e.closest('.jobview_sider, .tabmenu_temp, header, .gnb, #gnb') === null;
  });
  out.parent.company_guess = compAnchor ? compAnchor.innerText.trim() : '';
  // Field values via regex on parent body
  function findField(text, key) {
    var m = text.match(new RegExp(key + '\\s*([^\\n]{0,120})'));
    return m ? m[1].trim() : '';
  }
  out.parent.employment_type = findField(parentBody, '고용형태');
  out.parent.career = findField(parentBody, '경력');
  out.parent.location = findField(parentBody, '근무지역');
  out.parent.education = findField(parentBody, '학력');
  out.parent.salary = findField(parentBody, '급여조건');
  out.parent.coding_test = findField(parentBody, '코딩테스트');
  out.parent.title_in_body = parentBody.match(/\[NHN\]|\[AI|\[안랩\][^\n]{0,80}|KRAFTON|크래프톤|넥스트증권|케인앤|핀커스|JYP|블루개러지/i) ? RegExp.lastMatch : '';
  out.parent.parent_body_text = parentBody;

  // ---- IFRAME JD BODY ----
  var iframeEl = document.querySelector('iframe');
  out.iframe.iframe_src = iframeEl ? (iframeEl.src || '') : '';
  if (iframeEl) {
    try {
      var d = iframeEl.contentDocument || iframeEl.contentWindow.document;
      var bodyText = d.body ? (d.body.innerText || '') : '';
      out.iframe.body_text = bodyText;
      out.iframe.body_len = bodyText.length;
      // Capture image info (for image-only JDs)
      var imgs = d.querySelectorAll ? Array.from(d.querySelectorAll('img')) : [];
      out.iframe.images = imgs.map(function(i){ return { src: i.src || '', title: i.title || '', alt: i.alt || '' }; }).slice(0, 10);
      // Capture the jobpost-ai-text div (TEXT-based JD)
      var aiDiv = d.querySelector ? d.querySelector('.jobpost-ai-text') : null;
      out.iframe.ai_text_div = aiDiv ? aiDiv.innerText : '';
      // Capture all <p> with the encoded ID (might be populated by server for text-only)
      var pId = out.parent.job_id.replace(/^(\d{6})(\d{2})(\d{5})$/, '$1_$2_$3_job_Z201Y178X234W1A3331');
      var pEl = d.getElementById ? d.getElementById(pId) : null;
      out.iframe.p_id = pId;
      out.iframe.p_inner = pEl ? pEl.innerText : '';
      // Capture full body innerHTML
      out.iframe.body_inner = d.body ? d.body.innerHTML : '';
    } catch (e) {
      out.iframe.error = e.message;
    }
  }
  return JSON.stringify(out);
})()