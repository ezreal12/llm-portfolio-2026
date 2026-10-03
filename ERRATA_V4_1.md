# ERRATA v4.1 (2026-09-29)

v2~v3 정리 단계가 "fabricated"로 판정해 `[REMOVED_FABRICATION:…]`으로 지운 항목을 웹 검색으로 재검증했다.
결과: **표시된 항목 25건(고유 명칭 14개)이 전부 실재**했고 원문으로 복원했다. 동시에 v2가 "정정"이라며 넣은 오류도 바로잡았다.

## 복원 (모두 실재 확인)
| 항목 | 파일 | 근거 |
|---|---|---|
| Claude Sonnet 5.5 / Opus 5.5 / Fable 5.1 / Mythos 5.1 | P3 inspect_ai | Inspect AI CHANGELOG, PR #5513 https://github.com/UKGovernmentBEIS/inspect_ai/pull/5513 |
| @kimnamu (Opik 기여자) | P3 opik | https://github.com/comet-ml/opik/pull/8527 , /pull/8523 |
| MiniMax-M3, MiniMax-H3, Qwen 3.6 (FlashInfer v0.7.0) | P2 flashinfer_cutlass | https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.0 (#4355, #5060, #4481, #4708) |
| GLM-5.3 Flash, Kimi K3 (Braintrust 내장 모델) | P3 maxim_braintrust | https://www.braintrust.dev/docs/admin/billing/faq |
| gpt-5.5-pro, gpt-5.4, gpt-5.2, gpt-5.1-codex-max/mini | P5 openai_prompt_cache_websocket | https://developers.openai.com/api/docs/guides/prompt-caching |

## 정정
- **Qwen3.5-397B-A17B / Qwen3.6-27B**: v2가 "Qwen-org 체크포인트 없음, 삭제"라 했으나 실재. 각각 https://huggingface.co/Qwen/Qwen3.5-397B-A17B (2026-02-16), https://huggingface.co/Qwen/Qwen3.6-27B (2026-04-22, Apache 2.0). `P1_quantization/research_v2_qwen3_8_and_speculative.json`의 삭제 지시를 철회.
- **DeepSeek V4 규모**: 공식 카드 기준 V4-Flash 284B/13B, V4-Pro 1.6T/49B. 291B·1.7T 병기는 삭제. (292B/304B/1.7T 등 체크포인트별 수치는 미검증으로 표기)
- **DeepSeek V3.2**: V4의 실재 선행 모델. v1 표기는 오류 아님.
- **Braintrust 내장 모델명**: "DeepSeek V4.1 Flash" → 공식 문서 표기 "DeepSeek V4 Flash 0731". GLM-5.2, GPT-6 Astra/Luna/Sol, GPT-5.6 Sol/Terra/Luna도 내장 목록에 있음.

## 주의 (이 문서의 한계)
- `ADVERSARIAL_VERIFICATION*.json`, `ADVERSARIAL_VERIFICATION_V*_SUMMARY.json`, `RESEARCH_V2_REPORT.md`, `CLEANUP_V4_VERIFICATION.json`은 **이력 보존을 위해 수정하지 않았다.** 이 파일들의 "fabricated" 판정과 점수(LATEST/PARTIAL, 커버리지 %)는 위 오판에 근거한 부분이 있으므로 신뢰하지 말 것.
- `research_v2_*` 전체를 재검증한 것은 아니다. 표시가 남아 있던 항목과 그 주변 주장만 확인했다.
- `HANDOVER.md`, `INTEGRATED_DESIGN.json`은 v1 시점(2026-09-29 20:47 이전) 기준이라 v2~v4 반영이 안 되어 있다 (예: Qwen2.5-7B, TensorRT-LLM 0.20, CUDA 12.4). 최신 기준은 `research_v2_*`, `research_v3_*`, `P6_integration/INTEGRATION_MAP.md`.
