# ⛔ 이 폴더의 파일은 사실 판정에 사용하지 마십시오

**아카이브 일자**: 2026-10-03
**근거**: `ERRATA_V4_1.md`
**파일 수**: 24개 (루트 6 + P1~P6 각 3)

---

## 왜 아카이브했는가

이 폴더의 적대적 검증 문서들은 **실제로 존재하는 2026년 모델명·버전·기술을 "날조(fabricated)"로 잘못 판정**했습니다.
그 오판에 따라 v2 정리 단계에서 정당한 내용이 삭제됐고, v3가 과잉 삭제를 발견하고
v4가 GitHub API·공식 문서로 직접 교차검증한 결과 **검증한 7건 전부가 실재(날조 0건)**로 확인됐습니다.
최종적으로 `ERRATA_V4_1.md`에서 **25건(고유 14개 항목)이 전부 실재로 확인되어 복원**됐습니다.

### 오판의 근본 원인

v2 검증 보고서가 **"세션 중 확인하지 못함(could not verify)"을 "날조(fabrication)"와 같은 말로 표기**했습니다.
확인 실패와 사실이 아님은 전혀 다른 판정인데 이를 구분하지 않아, 실재하는 항목이 대량으로 지워졌습니다.

### 복원된 항목 (전부 실재 확인)

| 항목 | 근거 |
|---|---|
| `gpt-6-astra` / `gpt-6-sol` / `gpt-6-luna` / `gpt-live-1` | OpenAI 공식 모델 카탈로그, Phoenix 20.16.0 릴리스 노트(#16391) |
| `gpt-5.5-pro` / `gpt-5.4` / `gpt-5.2` / `gpt-5.1-codex-max` / `-mini` | OpenAI prompt-caching 가이드 |
| Claude Sonnet 5.5 / Opus 5.5 / Fable 5.1 / Mythos 5.1 | Inspect AI CHANGELOG, PR #5513 |
| `Qwen3.5-397B-A17B` / `Qwen3.6-27B` | HuggingFace 체크포인트 (2026-02-16 / 2026-04-22, Apache-2.0) |
| `MiniMax-M3` / `MiniMax-H3` | FlashInfer v0.7.0 릴리스 태그 (PR #4355, #5060, #4481, #4708) |
| `GLM-5.3 Flash` / `Kimi K3` | Braintrust 공식 billing FAQ |
| `DeepSeek V3.2` | V4의 실재 선행 모델로 확정 |
| Opik 기여자 `@kimnamu` | GitHub PR #8527, #8523 |
| `NCCL-EP 0.2 PR #18689` | GitHub MERGED (2026-09-20) |
| `FlashInfer PR #54049` (CuteDSL MegaMoE) | vllm-project/vllm OPEN (2026-08-27) |
| GitHub 유저 `nv-yunzheq` | 실존 계정 (id 221618108) |

---

## 구체적으로 무엇을 믿으면 안 되는가

- ❌ **`fabricated` / `fabrication` 판정 전체** — 위 사유로 신뢰 불가
- ❌ **`LATEST` / `PARTIALLY_OUTDATED` 등급** — 오판에 근거한 감점이 섞여 있음
- ❌ **`confidence` / `coverage_score` / `hiring_manager_readiness_score` 수치** — 동일
- ❌ **`[REMOVED_FABRICATION:...]` 복원 지시** — 이미 ERRATA가 처리 완료. 이 폴더의 26개 마커 서술은 **이력 기록일 뿐**이며 리서치 본문에는 살아있는 마커가 없음 (2026-10-03 전수 검증)

## 무엇은 여전히 유효한가

- ✅ **JSON 구문 오류 발견 기록** — `P1-D research_huggingface_quantization_api.json`의 라인 362·403 따옴표 누락은 실제 오류였고 수동 복구됐습니다
- ✅ **누락 지적** — "Opik 완전 누락", "KServe가 8개 마이너 버전 뒤처짐", "Playwright MCP·Cilium 누락" 등 **빠진 것을 지적한 부분**은 타당했고 v2/v3 보강으로 이어졌습니다
- ✅ **URL 404 발견** — `blog.vllm.ai` 일부 링크가 죽은 것은 사실이며 해당 리서치 파일에 표기됐습니다
- ✅ **v3의 과잉 삭제 발견** — `over_aggressive_cleanup_issue`는 정확한 지적이었고 v4/ERRATA로 이어졌습니다
- ✅ **P6의 CVE 수정 확인** — Envoy CVE 개수 off-by-one(14→13) 등은 실제 오류였고 v3에서 수정 완료가 확인됐습니다

즉 **"무엇이 빠졌는가"는 믿을 수 있고, "무엇이 가짜인가"는 믿을 수 없습니다.**

---

## 대신 무엇을 볼 것인가

```
1순위  ERRATA_V4_1.md                        ← 최종 교정 기준
2순위  P*/research_v2_*.json, research_v3_*.json
3순위  P6_integration/INTEGRATION_MAP.md     ← §0.1 미검증 항목 표를 먼저 읽을 것
       P*/research_*.json (v1)               ← 각 파일 `_staleness` 블록 확인
```

전체 참조 순서는 리포지토리 루트의 `README.md`를 보십시오.

---

## 교훈

이 아카이브가 남기는 가장 중요한 교훈은 **검증 단계도 틀릴 수 있고, 검증의 오류는 원본의 오류보다 더 위험하다**는 것입니다.
원본 리서치는 "모르는 것을 모른다고" 적었지만, 검증 단계가 그것을 "틀렸다"로 바꿔 삭제하면서
실재하는 정보가 사라졌습니다. 앞으로 검증을 수행할 때는 **`UNVERIFIED`(확인 실패)와 `FALSE`(사실 아님)를 반드시 분리**해야 합니다.
