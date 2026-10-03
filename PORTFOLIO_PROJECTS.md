# 포트폴리오 프로젝트안 — 근거 기반 설계

**작성**: 2026-10-03 · **근거**: 채용공고 유효 59건 전수 + 기술 리서치 64개 파일 전수
**대상**: 풀스택 4년 + AI 에이전트 2년 / 학사 / 코테 회피 / 연봉 중심 / 한국 거주 / 단일 GPU / 재직 중(주 10~15h)

> 모든 수치와 인용은 `job_market_analysis/jd_backups/` 원문과 `P*/research_*.json`에서 확인된 것입니다.
> 추론이 섞인 항목은 **(추론)** 으로 표기했습니다.

---

## 0. 설계 원칙 — 왜 이 조합인가

프로젝트 선정 기준을 네 개로 고정했습니다. 네 개를 동시에 만족하지 못하면 기각했습니다.

| 기준 | 근거 |
|---|---|
| **① 시장이 자격요건으로 요구하는가** | 우대(indirect)가 아니라 **자격요건(direct)**에 등장하는지. gap_analysis의 direct/indirect 분리 기준 |
| **② 리서치에 공개 데이터가 없는가** | 있으면 재현이고, 없으면 기여다. 전수 조사에서 **공개 데이터 0건인 영역 17개**를 식별했다 |
| **③ 단일 GPU + 재직 중에 끝나는가** | 4090 24GB 기준. NVFP4는 Blackwell 필수, FA-3는 Hopper 전용, TensorRT-LLM은 4090 공식 미지원 |
| **④ 기존 자산을 재활용하는가** | ★★★ 자산(MCP·AIRGAP·하네스·FDE)에서 출발하면 투자 효율이 가장 높다 |

### 포지셔닝 (모든 프로젝트의 상위 서사)

```
❌ "LangChain / LangGraph / MCP 전문가"            → 공략 수요 6~7건
✅ "프로덕션 Agent 시스템을 설계·배포·평가·운영하는   → 공략 수요 Agent 30 + RAG 19 + FDE 15
    엔지니어 (폐쇄망 포함)"
```

---

## 1. 🔴 기각한 아이디어 — 근거와 함께

**무엇을 하지 않을지 정하는 것이 더 중요합니다.** 아래는 전부 "해보고 싶지만 시장이 요구하지 않는" 영역입니다.

| 기각 아이디어 | 기각 근거 |
|---|---|
| **양자화 파이프라인 단독 프로젝트** | 자격요건 **direct 0건** (우대 2건, 전부 온디바이스 특화 기업). 게다가 Qwen2.5-7B 하나에 커뮤니티 GGUF 변종이 **427개** 존재 → 재현 가치 없음 |
| **CUDA/Triton 커널 최적화 단독** | 자격요건 **direct 0건**(우대 3건). **FlashAttention-3는 Hopper sm_90 전용**으로 4090·5090 모두 불가, **TensorRT-LLM은 RTX 4090(sm_89)이 공식 supported-hardware 목록에 없음**. 장비 없이 범위를 넓히면 면접에서 거짓말이 된다 |
| **대규모 파인튜닝 (DPO/RLHF)** | 자격요건 **direct 1건**(Anthropic만). 사용자 ★★★ 자산이지만 시장 수요 최저 → 헤드라인에서 내리고 "PyTorch·모델 내부 이해의 증거"로 서브 불릿에 배치 |
| **Ray Serve / Triton Inference Server 운영** | 수요 **0~1건**. 설계서가 "대안1/대안2"로만 언급해 실제 구현 대상도 모호 |
| **MIG GPU 파티셔닝** | 소비자용 RTX에서 **하드웨어적으로 불가**(A100/H100/H200/B200 전용). 언급만 하고 "time-slicing/MPS로 대체 + DCGM 컨테이너 귀속 불가 한계까지 확인"이 오히려 깊이 있다 |
| **멀티노드 EP / MegaMoE / WideEP** | 8×B200 또는 GB200 NVL72 필요 |
| **Istio 전체 서비스메시 구성** | GPU pod에 사이드카는 2026 안티패턴 — Istio는 pod당 **~50-150MB RSS + 0.1-0.5 CPU**를 KV 캐시에서 빼앗는다. Cilium(사이드카 0)으로 갈 것 |
| **자체 SaaS / 서비스 런칭** | 완성·수익이 불확실해 포트폴리오로 제출할 시점을 통제할 수 없다 |
| **평가 플랫폼을 처음부터 자작** | DeepEval + RAGAS + Langfuse 조합으로 충분. 바퀴 재발명은 감점 |

---

## 2. Tier S — 간판 프로젝트 3개

### S1. `K-AgentEval` — 한국어 에이전트 평가 하네스

> **한 줄**: 에이전트 출력을 판정하는 심판을, 먼저 평가해서 신뢰도를 숫자로 증명하는 한국어 평가 하네스.

**시장 근거 — 전 데이터셋 최대 수요이면서 사용자 등급이 아예 없는 유일한 영역**

평가 언급 **18건**, 그중 자격요건 직접 요구 **8건+**. 사용자 자기평가에는 이 항목의 **★ 등급 자체가 없습니다.**

| 기업 | JD 원문 인용 |
|---|---|
| KRAFTON | *"Agent의 성능과 한계를 체계적으로 측정하기 위한 **Benchmark를 설계·구축**하고, 이를 기반으로 Agent를 반복적으로 개선"* / 우대 *"Agent Benchmark 공략 혹은 구축 경험"* |
| 케인앤클루 | 자격요건 5번 *"**평가 하네스 구축**: 골든 테스트 셋 설계, LLM-as-a-judge, 회귀 테스트"* |
| 누리미디어(DBpia) | *"'에이전트가 이 작업을 잘 해냈는가'를 **판정하는 기준 자체를 만들어야** 합니다"* |
| 오토메타 | *"검증 가능한 agent system을 위한 unit / integration / **golden trace** / e2e 테스트 작성"* |
| 알프레드 | *"에이전트 응답 품질과 신뢰성을 **정량적으로 평가(Evaluation)하는 체계 구축**"* |
| 하이텔레서비스 | *"**LLM Evaluation 체계 구축**"*, *"AI Assistant의 품질 측정 체계 및 운영 지표 설계"* |
| OpenAI (Applied AI Engineer) | *"Understand how to **evaluate AI systems systematically** using representative data, graders, production signals, and human judgment"* / *"build prototypes, **evaluation harnesses**, reference implementations"* |
| 스페이스에이아이 | 우대 *"ML benchmark · **evaluation framework** · leaderboard"* |

**리서치 공백 — 공개 데이터 0건**

1. **한국어 LLM-as-judge 정렬 데이터 0건** — KoBEST/KMMLU에 심판 정렬을 측정한 공개 데이터가 없습니다. M-Prometheus가 다국어지만 한국어 구체 수치는 없습니다.
2. **Ko-IFEval / 한국어 추론 스위트가 "개발 중"으로만 언급** → 직접 만들 기회
3. **`Correctness Agreement` 메트릭의 공개 구현 레퍼런스 없음** (arXiv 2607.08734 *"Illusion of Equivalency"* — PPL/정확도가 보존되어도 **결정 수준 드리프트**가 발생)

**차별화의 핵심 — "심판을 믿기 전에 심판을 평가했다"**

독립 벤치(AIMultiple, 2026-03, 1,460 질문 / 14,600+ 채점)의 결론이 이 프로젝트의 출발점입니다:

- **TruLens가 NDCG@5 0.932로 1위지만 Top-1 strict는 0.253으로 최하위** — 원인은 스코어링 해상도 설계(4점 Likert vs 이진)
- **5개 툴 전부 "사실이 틀린 컨텍스트"와 "맞는 컨텍스트"를 구분하지 못한다** → context relevance는 answer faithfulness와 **반드시 쌍으로** 써야 한다

그래서 구현할 것:

| 구성 | 근거 |
|---|---|
| **swap-and-vote + position consistency 측정** | Shi et al.(AACL-IJCNLP 2025) 15개 심판 × 150,000+ 평가. **품질 격차가 position bias의 최강 조절변수**이고 추론/수학 태스크가 창작보다 편향이 크다 |
| **Cohen's κ / Krippendorff α 로 인간 정렬** | Langfuse human-vs-AI confusion matrix + Cohen's Kappa, TruLens `alignment_report` |
| **logprob weighted scoring** | `top_logprobs=5`로 '1'~'5' 토큰 확률 가중합 → 정수 bias 제거 + **~10x 안정**. G-Eval 논문 원리를 실제로 구현한 공개 사례가 드물다 |
| **PoLL 소형 심판 패널** | Verga et al. 2024 — 소형 다양 심판 패널 > 단일 GPT-4, **7x 저렴**, intra-model bias 감소 |
| **티어드 캐스케이드** | Prometheus 2 7B 로컬 1차 → 임계값 ±0.2만 프런티어 승급 = **70~85% 절감** |
| **통계 유의성** | 3 seed + bootstrap 95% CI + **paired McNemar**. 관행 표기: `"+0.4pp (95% CI: -0.3 to +1.1, n.s.)"` |

**측정 축 (한국어)**

- **KMMLU** 35,030문항 / 45과목 / 원본 한국어 시험(번역 아님) / **인간 평균 62.6%, 합격선 80%** / lm-eval 통합됨
- **KoBEST** — ⚠️ **KB-HellaSwag는 한국어 주어 생략 때문에 4지선다로 재구성**된 버전을 쓸 것 (번역판 Ko-HellaSwag보다 선호됨)
- KMMLU-Pro, KoBALT, Ko-LongBench, Ko-LongRAG(600 rows), KoMT-Bench(80 rows)

**범위 — 하지 말 것**

- ❌ 평가 플랫폼 자작 → DeepEval(pytest-native) + Langfuse v4.47 + lm-eval 플러그인으로 조립
- ❌ Arize Phoenix 채택 → **Elastic License 2.0(OSI 아님, 관리형 재판매 금지)**은 한국 기업 법무 심사에서 마찰. **Opik(Apache-2.0 전체)** 또는 **Langfuse(MIT core)** 를 쓰고 그 선택 근거를 말할 것
- ❌ `ragas.metrics.X` 레거시 API → **v1.0에서 제거 예정**. `ragas.metrics.collections.*` 사용
- ❌ 프로덕션 메트릭 5개 초과 → RAGAS와 DeepEval이 동시에 **3~5개만** 권고

**KPI (면접에서 숫자로 말할 것)**

| 지표 | 목표 |
|---|---|
| 심판-인간 일치 (Cohen's κ) | 0.6+ (GPT-4 pairwise 인간 일치 >80% 기준선 참조) |
| position consistency | 측정값 보고 (Auto-J swap consistency 83.41%가 레퍼런스) |
| 심판 비용 절감 | 캐스케이드로 **70~85%** |
| 분산 저감 | `evaluation_steps` 명시로 run간 분산 **~30% 감소** (DeepEval 프로덕션 데이터) |
| 한국어 벤치 커버 | KMMLU-Pro + KoBEST + KoBALT 3종 lm-eval 커스텀 태스크 등록 |

**비용·기간**: 로컬 심판(Prometheus 2 7B 16GB / HHEM-2.1 CPU 가능) **$0** + API 심판 `gemini-2.5-flash-lite` **$0.02~0.08 / 1k judgments**. **2~3주**

**커버 기업**: KRAFTON · 케인앤클루 · 알프레드 · 오토메타 · 하이텔레서비스 · 스페이스에이아이 · 복스에이아이 · OpenAI — **8곳+**

---

### S2. `MCP-Gate` — MCP Streamable HTTP 프로덕션 게이트웨이

> **한 줄**: stdio 토이 서버가 아니라, 세션·재개·인증·관측을 갖춘 프로덕션 MCP 전송 계층.

**시장 근거 — 빈도는 낮지만 요구처가 전부 고연봉 (저빈도 고배당)**

MCP **6건**, 전부 질 높은 공고입니다.

| 기업 | 강도 | JD 원문 |
|---|---|---|
| 연합인포맥스 | strong | 우대 1번 *"**자체 에이전트·MCP 서버 설계·운영 경험**"* |
| 케인앤클루 | strong (**11회 언급**) | 우대 *"**MCP 서버 구축·운영 경험** (내부 시스템·데이터를 에이전트가 쓸 수 있는 도구로 노출)"* — **연봉 7,000~9,000만원 명시** |
| TVING | strong | *"백오피스 **MCP 서버 개발**, 운영 도메인별 Tool 정의와 구현"* |
| 마드라스체크(플로우) | medium | *"**MCP 도구 서버** 및 검색 연동"*, *"flow Data API 및 MCP 서버 개발"* |
| 알프레드 | medium | *"**MCP 기반의 툴/데이터 연동 레이어 및 A2A(Agent-to-Agent) 협업 프로토콜 설계**"* |
| Enhans | medium | *"멀티 에이전트 구성, HITL, 쿼리 모듈, 온톨로지 저장, **MCP·외부 툴 연동**"* |

**기존 자산 연결 — 투자 효율 1위**

사용자는 **이미 MCP 서버를 만들었습니다(Figma 플러그인 연동, ★★★)**. 그리고 리서치가 밝힌 사실:
**MCP Streamable HTTP는 본질적으로 SSE + 세션 관리 + Last-Event-ID 재개**입니다.
→ **P5 스트리밍 리서치 전체가 이 프로젝트에 1:1로 매핑됩니다.** 새로 배울 것은 HTTP 전송 계층뿐입니다.

**리서치 공백 — 여기에 아무도 없는 영역이 3개**

1. **서버측 resumability 실제 구현 코드 없음** — "Redis에 event id를 TTL로 저장" 수준의 운영 패턴만 있고, **스트림별 격리 리플레이 로직이 없습니다**(다른 스트림 이벤트를 중복 전송하면 안 됨)
2. 🇰🇷 **한국어 토크나이저가 SSE 청크 경계에서 깨지는 문제 — 리서치 전체에 단 한 줄도 없음.** 멀티바이트 UTF-8 / 자모 분리가 토큰 경계와 어긋나면 클라이언트에 깨진 글자가 렌더링됩니다. **국내 면접에서 매우 실무적인 차별 포인트**
3. 🇰🇷 **PII 마스킹이 스트리밍 청크 경계에 걸칠 때의 누출 미조사** — 주민번호·이메일이 두 청크에 걸치면 그대로 새어 나갑니다. **슬라이딩 윈도우 버퍼 + lookahead 지연**이 필요하고 이건 TTFT와 트레이드오프입니다

**구현 범위**

| 항목 | 상세 |
|---|---|
| 단일 `/mcp` 엔드포인트 | `POST`(요청/알림) + `GET`(서버→클라이언트 SSE) 디스패치, `Accept: application/json, text/event-stream` 콘텐츠 네고 |
| **`Mcp-Session-Id` 라이프사이클** | InitializeResult에서 암호학적 안전 ID 발급 → 이후 모든 요청 에코 → 없으면 400 → `DELETE`로 종료 → 404면 재초기화 |
| **`MCP-Protocol-Version` 네고** | 미지원 버전 400 |
| **per-stream Last-Event-ID 리플레이** | Redis TTL에 event id 저장(메모리 무한 증가 방지). **해당 스트림의 이벤트만** 리플레이 |
| **OAuth 2.1** | `/.well-known/oauth-authorization-server` + Dynamic Client Registration |
| **Origin 헤더 검증** | DNS rebinding 방어. 로컬은 127.0.0.1 바인딩 |
| 취소 의미론 | **클라이언트 disconnect ≠ 취소** — `CancelledNotification`만 취소로 처리. 장시간 툴에 `notifications/progress` |
| 🇰🇷 한글 안전 청킹 | UTF-8 경계 + 자모 결합 보존 버퍼 |
| 🇰🇷 PII 경계 마스킹 | 슬라이딩 윈도우 + lookahead. **지연 비용을 수치로 보고** |
| 관측 | 열린 SSE 스트림 수 · 스트림당 바이트 · events/sec · **Last-Event-ID resume rate** · session churn. **OpenLLMetry 0.62.4가 MCP를 자동 계측**하므로 거의 공짜 |

**확장 사다리 (면접 심화 질문 대응)**

- **Envoy v1.39.1이 MCP 필터 / MCP router(elicitation + server-to-client 요청 라우팅) / MCP JSON-REST Bridge를 네이티브 지원** → "엣지에서 MCP 게이트웨이" 데모 가능
- 레퍼런스 구현: **Playwright MCP (37.7k stars, Microsoft)** 가 stdio + HTTP/SSE 양쪽, capability flag(`--caps=vision,pdf,devtools`), 보안 가드레일(`--allowed-hosts`, secrets file)을 보여줌 → 설계 참고 + E2E 테스트 도구로 이중 활용
- SDK: Python v2(24.4k) / TS v2(13.5k) / MCP Inspector(11k, 시각 디버거)

**범위 — 하지 말 것**

- ❌ `sse_starlette` → **FastAPI 0.135+는 `fastapi.sse.EventSourceResponse`가 네이티브**이고 15초 keepalive·`Cache-Control: no-cache`·`X-Accel-Buffering: no`를 자동 처리
- ❌ `await anyio.sleep(0)` 누락 → **없으면 async generator가 취소 불가**. 클라이언트가 끊겨도 생성이 계속되고 GPU 슬롯이 반환되지 않음. 그리고 **엔진 측 `abort(request_id)`까지 호출**해야 슬롯이 실제로 회수됨
- ❌ "Granian RSGI 도입" 주장 → **RSGI는 ASGI와 별개 프로토콜**이고 FastAPI는 `--interface asgi`로만 동작해 **RSGI 성능 이점을 얻을 수 없다.** 게다가 long-I/O 체제(LLM 스트리밍)에서는 Granian·uvicorn·hypercorn이 **모두 ~5,000 rps로 수렴**

**KPI**

| 지표 | 목표 |
|---|---|
| Last-Event-ID resume 성공률 | 100% (강제 끊김 N회 주입 테스트) |
| 🇰🇷 한글 깨짐 | **0건** (경계 fuzz 1,000회) |
| 🇰🇷 PII 경계 누출 | **0건** + 추가 지연 실측치 보고 |
| 동시 SSE 스트림 | 256~512 (단일 GPU 현실선) |
| 취소 → GPU 슬롯 반환 시간 | 측정값. `anyio.sleep(0)` 유무 **대조 실험** 포함 |

**비용·기간**: **$0** · **3~4주**

**커버 기업**: 연합인포맥스 · 케인앤클루 · TVING · 마드라스체크 · 알프레드 · Enhans — **6곳 (전부 고연봉/희소)**

---

### S3. `AirgapStack` — 에어갭 온프레미스 LLM 플랫폼 번들

> **한 줄**: 인터넷 없는 환경에 LLM 에이전트 플랫폼을 설치·서명검증·관측까지 끝내는 오프라인 번들 + 제안서.

**시장 근거 — 경쟁자가 거의 없는 영역**

온프레/폐쇄망 **8건**(strong 3 + adjacent 2 + 관련 3), K8s 11건, MLOps 10건, Observability 10건.

| 기업 | 강도 | JD 원문 |
|---|---|---|
| **애자일소다 (AgentX팀)** | **strong** | *"AgentX팀은 **온프레미스·폐쇄망(air-gapped) 환경에서 AI Agent를 개발하고 안정적으로 운영**할 수 있는 플랫폼을 책임지는 팀입니다"* / *"폐쇄망이라는 제약 안에서 최신 AI 기술을 어떻게 안정적으로 녹여낼지 함께 고민합니다"* ← **사용자 경력 설명과 거의 동일 문장**. 매칭 91.6, 연봉상위 6~10% + 스톡옵션 |
| 퀀텀에이아이 | strong | 우대 *"금융권의 엄격한 보안 컴플라이언스를 충족하는 **폐쇄망(On-premise) 시스템 아키텍처 설계** 역량"* |
| [주요SI업체] | strong | *"팔란티어 apollo를 통해 **클라우드·온프레미스·폐쇄망 어디서든** 자동 배포·업데이트 가능 역량"* — 전형 "서류→면접" 확인됨 |
| 핀커스코리아 | adjacent | *"**Cloud 및 On-Premise 환경**의 AI 솔루션 배포·구축 및 최적화"* (폐쇄망 단어 없음) |
| 다키클라우드코리아 | adjacent | *"Data 주권을 보장하는 **소버린 환경**"*, `Hyperscale AI Private Cloud` (폐쇄망 단어 없음) |

**시장 논거 — 이게 그대로 면접 답변이 됩니다**

> Modal · Replicate · RunPod **모두 한국 리전이 없고, KRW 결제가 없고, 한국어 문서가 없습니다.**
> 그리고 **PIPA 때문에 PII 프로덕션은 Naver Cloud / KT Cloud를 선호**합니다.
> → 국방·공공·금융에서 **에어갭 수요가 구조적으로 존재**하고, 글로벌 서버리스 GPU는 그 수요를 채울 수 없습니다.

**리서치 공백 4개**

1. **air-gap 번들링 구체 절차 없음** — Trivy DB 오프라인 갱신, **cosign 키 기반 서명**(keyless는 OIDC=온라인이라 불가 — 이 구분 자체가 전문성 신호), MLflow+MinIO 오프라인 부트스트랩, HF 캐시 사전 적재
2. **Karpenter 온프레 경로(`karpenter-provider-cluster-api`) 구체 매니페스트 없음** — 리서치는 "존재한다"만 적었고, **이게 에어갭에서 성립하는 유일한 Karpenter 스토리**
3. **DRA(`k8s 1.32 GA`) ResourceClaim end-to-end 예제 YAML 한 줄도 없음** — GPU Operator `k8s-dra-driver-gpu` + KServe `resourceClaims` + Karpenter DRA allocator + Kueue `deviceClassMappings`를 엮은 예제가 **2026 최대 차별 포인트**
4. **한국 클라우드(NCP/KT/NHN) GPU 가격·가용성 전무** — 국내 면접의 "국내 환경에서는?" 질문에 답할 수 없음

**구성 (전부 오프라인, 전부 셀프호스트)**

| 계층 | 선택 | 근거 |
|---|---|---|
| 모델 배포 | 이미지에 weight `COPY` (자기완결) 또는 init container `dvc pull` | Docker 리서치의 Option B/C |
| 레지스트리 | **MLflow(Postgres+MinIO) + DVC** — HF Hub 사용 불가 | alias `champion`/`challenger`로 **초 단위 롤백** 데모 |
| GPU | **GPU Operator v26.x** 베어메탈 + `NVIDIADriver` CRD + DCGM + GFD | time-slicing ConfigMap. ⚠️ **time-slicing 시 DCGM이 컨테이너별 메트릭을 귀속하지 못한다** — 이 한계를 결과로 보고할 것 |
| 네트워크 | **Cilium** — CNI 교체 + kube-proxy-free + **BGP/L2 LoadBalancer IPAM(베어메탈)** + **WireGuard 커널 암호화**(클라우드 KMS 불필요) + Hubble | 클라우드 LB 없이 성립. 사이드카 0 |
| 공급망 | Trivy(오프라인 DB) + **cosign 키 기반 서명** + SBOM(SPDX) + SLSA provenance | Docker v29.6+ attestation |
| 관측 | **Langfuse(MIT)** + **OpenObserve(단일 Rust 바이너리 + MinIO)** 또는 SigNoz | SaaS 0개. OpenObserve가 운영 복잡도 최저 |
| 노드 | **Karpenter Cluster API provider** | 온프레 유일 경로 |

**FDE 결합 — 연봉 레버리지**

기술 번들만으로 끝내지 말고 **제안서 1부 + C-Level용 PT 10장 + ROI 계산**을 함께 산출하십시오.
퀀텀에이아이는 *"PoC 기획, 수행 및 **기술 제안서(RFP 대응) 작성 주도**"*, *"고객사 C-Level 및 기술 의사결정권자 대상 **기술 프리젠테이션(PT) 진행**"*을 **자격요건**에 적었습니다.
→ 사용자의 FDE 경험(★★★)이 여기서 직접 값으로 바뀝니다.

**KPI**

| 지표 | 목표 |
|---|---|
| 오프라인 설치 | **인터넷 차단 상태에서 `exit 0`** (네트워크 네임스페이스 격리로 증명) |
| 서명 검증 | cosign 키 기반 검증 통과 + admission controller로 미서명 이미지 차단 |
| 롤백 시간 | MLflow alias 재지정 **초 단위** |
| GPU 활용률 | DCGM 기준. **time-slicing 시 귀속 불가 한계 명시** |
| 번들 크기 | 이미지 실측 — `cudnn-runtime` **2.28GB** vs `cudnn-devel` **4.71GB** vs `tensorrt-devel` **7.33GB** 비교 |

**비용·기간**: **$0** (k3s 단일 노드 + 로컬 GPU) · **2~3주**

**커버 기업**: 애자일소다 · 퀀텀에이아이 · [주요SI업체] · 핀커스코리아 · 다키클라우드 — **5곳**. 그리고 **gap #2(MLOps 운영)·Observability·Production Deploy 3개 갭을 동시에 해소**

---

## 3. Tier A — 보강 프로젝트 3개

### A1. `ConsumerBench` — 소비자 GPU 서빙 베이스라인 + 회귀 CI

> **한 줄**: 리서치의 모든 수치가 H100/B200 기준인 상황에서, RTX 4090/5090 레퍼런스를 만들고 CI로 회귀를 막는다.

**리서치 공백**: **4090/5090 단일 GPU 커널·서빙 벤치 레퍼런스 데이터가 전무**합니다. 리서치의 모든 TFLOPS/tok/s가 H100·H200·B200·MI300X·H20 기준입니다. 그리고 **벤치마크 베이스라인 JSON이 실존하지 않아** 회귀 CI를 설계만 해두고 비교 대상이 없습니다.

**차별화 — 안티패턴을 의도적으로 재현하고 고치는 커밋을 남긴다**

| 안티패턴 | 증상 |
|---|---|
| **Coordinated Omission** | closed-loop think-time → tail latency 과소보고 |
| **prefix-cache 오염** | 동일 프롬프트 반복 시 처리량 부풀림 (vLLM 문서가 직접 경고) → `--seed` 변경 또는 서버 리셋 |
| **cold-start 오염** | 초기 10~30초 JIT/autotune 결과 폐기 |
| **단일 워크로드만 테스트** | burstiness 미고려 |

**도구 — 범용 도구를 쓰면 안 됨**

- ✅ **`vllm bench serve`** — `--burstiness`(**CV = 1/√burstiness**: 0.1→3.16 스트레스, 1.0→Poisson, 5.0→0.45 균일), `--ramp-up-strategy {linear|exponential}`, **`--probe-request-rate`**(경량 프로브로 간섭 측정), `--dataset-name burstgpt`
- ✅ **GuideLLM** — `sweep` 프로파일이 **knee of curve를 자동 탐색**
- ✅ **BurstGPT** — Azure OpenAI 실트레이스 **10.31M건 / 213일**
- ❌ **wrk / Locust / k6 / JMeter / Vegeta** — SSE **토큰 레벨 메트릭을 못 낸다**

**반드시 구분할 것 (면접 함정)**: **ITL은 스트림 청크 간 간격**, **TPOT = `(e2e - TTFT)/(output_tokens - 1)`**. 투기적 디코딩으로 한 청크에 3토큰이 오면 **ITL 평균 40ms인데 TPOT는 20ms/token** — 디코딩 전략이 다른 시스템 비교에 필수.

**KPI**

| 지표 | 기준 |
|---|---|
| TTFT / ITL | SLO 기준선 대조 — 대화형 채팅 **TTFT P50<300ms / P95<800ms, ITL P50<30ms / P95<80ms, 사용자당 >30 tok/s** |
| 동시성 상한 검증 | **`max_concurrency = kv_cache_tokens / max_model_len`** 공식을 vLLM 기동 로그로 실증 (예: 15,728,640 / 8,192 = **1,920**) |
| prefix cache hit | **>60%** |
| preemption rate | **<0.1%** |
| 회귀 CI 게이트 | PR에서 **P95 TTFT 회귀 >5%면 fail**, nightly **>10% 알림**. 검정: Welch t-test p<0.01 / Mann-Whitney U / **P95·P99에 10k bootstrap CI** / Levene |
| ITL 지터 | 변동계수(CV) — 리서치가 지표만 정의하고 **도구가 없는 영역** |

**확장 — 비용 $0으로 8-GPU 용량 예측**

**SGLang Simulator는 CPU-only**로 실제 스케줄러 + radix cache를 구동하고 **TTFT 오차 ~6%**(prefix 재사용 오차 0.05pp 이내)입니다. llm-d `inference-sim`, Dynamo `AISimulate`도 있습니다.
→ *"단일 GPU 베이스라인을 시뮬레이터로 확장해 8-GPU 용량 곡선을 예측하고, RunPod 2노드에서 예측 오차를 검증했다"* — **비용 ~$50**(A100 SXM $1.39/hr × 2 × 수시간), 스토리가 강력.
⚠️ 리서치 자체의 경고를 그대로 인용할 것: *"시뮬레이터는 용량 사이징용이며 작은 라이브 canary를 대체하지 않는다."*

**비용·기간**: **$0** (+ 선택적 RunPod ~$50) · **1~2주**

---

### A2. `AgentLedger` — 에이전트 비용·거버넌스 대시보드

> **한 줄**: 토큰·비용·가드레일·감사로그를 한 화면에서 추적하고, $/1k tokens를 직접 계산한다.

**시장 근거**: Guardrail/거버넌스/감사로그 **14건**, Observability **10건**, 비즈니스 임팩트.

| 기업 | JD 원문 |
|---|---|
| 오토메타 | *"agent 실행 로그, tool-call telemetry, 실패 패턴, **비용·token budget**, 품질 지표 수집 및 개선"* |
| 복스에이아이 | *"메트릭·로그·트레이스 기반의 **SLO, 에러 버짓, 알림 체계**를 설계"*, *"블루/그린, 카나리, 단계적 롤아웃"* |
| 케인앤클루 | 우대 *"LLM 옵저버빌리티·LLMOps 실무 (Langfuse, LangSmith 등 **트레이싱·비용 추적·프롬프트 레지스트리**)"* |
| 모레 | *"OpenTelemetry 기반 traces, metrics, logs를 설계하고, 분산 환경의 장애와 성능 저하를 재현하여 근본 원인 분석"* |
| TVING | *"자동화에서 어려운 건 실행이 아니라 **신뢰**이며, AI가 잘못했을 때 **되돌릴 수 있게** 만드는 것이 본질"* |

**리서치 공백 2개**

1. **GPU 비용 attribution PromQL 없음** — `DCGM_FI_DEV_POWER_USAGE` 적분 → kWh → pod/namespace 라벨 귀속 → **$/1k tokens** 쿼리
2. **$/1k tokens 자가 계산식 없음** (로컬 전기요금 + GPU 감가 + DCGM 전력 적분)

**기존 자산 연결**: 사용자의 **멀티에이전트 + LangGraph ★★★**에 `Traceloop.init()` + Langfuse v4 `@observe` 몇 줄만 추가하면 **OTel GenAI semconv 표준 준수 에이전트 텔레메트리**가 나옵니다. OpenLLMetry 0.62.4가 **LangChain/LangGraph/CrewAI/LiteLLM/MCP를 자동 계측**하고, semconv에 이미 에이전트 메트릭이 정의돼 있습니다 — `gen_ai.invoke_agent.duration` / `.inference_calls` / `.tool_calls`, `gen_ai.execute_tool.duration`, `gen_ai.invoke_workflow.duration`.

**비용 서사 (면접 소재)**: OpenAI 프롬프트 캐싱 — cache read **0.1x** / write **1.25x**, TTL 30m, 최소 prefix 1,024 토큰.
**1 write + 1 read = 1.35x (vs 캐시 없이 2.0x), 10회 = 2.15x (vs 10x) → 최대 90% 할인.**
실제 배포 사례: LLM-as-judge에서 **고정 루브릭 + few-shot을 breakpoint 앞에 두어 토큰 캐시 히트율 ~70%**.

**KPI**: $/1k tokens 자가 계산값 · 캐시 히트율 · 토큰 예산 초과 차단율 · 에러 예산 소진율(99.9%/30일 = **43분**) · 번레이트 알림(multi-window 1h@14.4x + 5m@6x, **>14.4x면 페이지**)

**비용·기간**: **$0** · **1주** (기존 하네스 재활용률 최고)

---

### A3. `StreamGate` — FastAPI 네이티브 SSE + 6계층 백프레셔

> **한 줄**: "SSE 뚫었다"가 아니라 백프레셔·취소 전파·슬롯 회수를 메트릭으로 증명한다.

**시장 근거**: 실시간 시스템 **3건 direct**, 스트리밍/WebRTC/SSE 관련 **7건**.

- OpenAI Applied AI Architect / Engineer — 실시간 시스템 direct 요구 2건
- **Enhans**: *"**수천 개의 동시 세션**에서 AI 에이전트의 사고와 실행을 지연 없이 처리하는 스트리밍 아키텍처, 데이터 레이크 레벨까지 고려한 멀티테넌트 격리"* ← 자격요건에 **FastAPI 명시**
- 복스에이아이: *"**20ms마다 새로운 오디오 패킷**이 들어오고, 1초 이내에 사람처럼 응답해야 합니다"*

**6계층 백프레셔 (v3 리서치가 정리한 프로덕션 패턴)**

```
L1 엣지 레이트리밋  : token bucket / sliding window (API key 단위)
L2 GPU admission    : asyncio.Semaphore(= vllm max_num_seqs)
L3 백프레셔         : bounded asyncio.Queue(maxsize) / anyio memory_object_stream
L4 fan-out/fan-in   : asyncio.TaskGroup (PEP 654) + except* 로 부분실패 격리
L5 커넥션 풀        : 단일 httpx.AsyncClient(Limits, 명시 Timeout, http2=True)
L6 취소             : anyio cancel_scope / asyncio.timeout()
```

**증명할 것 (대조 실험이 핵심)**

1. `anyio.sleep(0)` 유무로 **취소 가능/불가 실측 대조**
2. **AbortController → TCP FIN → vLLM `abort(request_id)` → GPU 슬롯 반환**을 메트릭으로 증명 (취소된 요청 vs 완료된 요청의 슬롯 해제 시간 비교)
3. `asyncio.gather`는 형제 태스크를 취소하지 않음 → **TaskGroup 사용**. `asyncio.shield` 오용은 **2023-03-20 ChatGPT 장애 원인**(redis-py, AnyIO 문서가 직접 인용)
4. **세마포어는 스트림 단위로 획득** — 연결 수명 전체를 감싸면 1024명 접속만으로 고갈 (INTEGRATION_MAP 초판의 실제 버그)
5. Granian ASGI vs uvicorn[standard]를 **long-I/O 체제에서 수렴한다는 것까지** 측정 → 벤치마크를 맹신하지 않는다는 신호

**KPI**: 동시 SSE 스트림 256~512 · 취소→슬롯 반환 시간 · `asyncio.Semaphore`를 `max_num_seqs`의 **25~50%**로 두는 운영 규칙 검증 · ITL p99

**비용·기간**: **$0** · **1주**

---

## 4. Tier B — 저비용 보강 2개

### B1. `HarnessOps` — AI 코딩 에이전트 팀 도입 사례

> **한 줄**: 개인 생산성 도구가 아니라, **N명이 쓰고 X시간을 줄인** 조직 변화 사례로 재서술한다.

**시장 근거 — 자격요건으로 승격된 13건 + 최다 갭(리더십 6건)을 동시에 메우는 유일한 길**

| 기업 | JD 원문 (전부 **자격요건**) |
|---|---|
| imweb | *"AI 기반 코딩 도구(Claude Code, Codex, Cursor, Windsurf 등)를 실무에 활용한 경험"* |
| 다키클라우드 | *"**Agentic coding 역량** — Claude Code 등 AI 코딩 에이전트를 일상 워크플로우로 능숙하게 활용하고, 동시에 LLM 기반 에이전트형 시스템을 직접 설계·구현할 수 있는 분"* / *"AI 코딩 에이전트를 활용한 개발 워크플로우를 **팀에 정착시키고**, 코드 품질·리뷰·자동화 수준을 끌어올리는 **기술 리더십**"* |
| 더블유매치그룹 | *"AI(Claude Code·Codex 등)가 만든 코드를 실서비스에 배포하고 운영해 본 경험 **(결과물·PR 링크 제출)**"* |
| 파인우드리빙 | *"**AI를 도구가 아니라 인력처럼 쓰는 사람**… 챗봇에게 질문해 본 수준이 아니라, 반복 업무를 관찰해서 정형화하고, 프롬프트와 스크립트로 사람 손을 걷어낸 경험"* |
| KRAFTON | 자격요건 *"Claude Code, Codex 등 코딩 에이전트 활용 능력"* / 우대 *"회사 AX 전환 주도 경험"* |

**문제 진단**: 사용자의 **"반복 업무를 자체 스킬 개발로 반자동화"(★★★)** 가 이 13건에 정면으로 꽂히는데, **현재 표현으로는 리더십 신호가 아니라 개인 생산성 도구로 읽힙니다.**

**산출물** (코드가 아니라 문서 + 수치)

- 스킬 N개 / 대상 업무 / **사용 인원** / **절감 시간** / 도입 전후 리드타임
- 오픈소스 PR 리뷰 이력 + 사내 기술 세미나 자료 + 주니어 온보딩 문서 → **리더십 갭 6건을 실조직 리드 없이 서술 가능하게 만드는 최소 세트**
- Playwright MCP 기반 E2E로 "AI 생성 코드의 회귀를 어떻게 막았나" (`page.route()` mock + 스트리밍 토큰 렌더링 assert)

**비용·기간**: **$0** · **상시 (문서화 수일)**

---

### B2. `DemoKit` — FDE 제안서 + 라이브 데모 (비용 거의 $0)

> **한 줄**: 리크루터가 클릭 한 번으로 볼 수 있는 라이브 데모 + ROI가 계산된 제안서.

**시장 근거**: FDE/Applied AI **13건(20%)**, 고객대면 **15건**. 그리고 **비즈니스 임팩트 정량화**는 FDE 직군 전체의 암묵 요건입니다.

- **OpenAI**: *"Success is measured by **production systems, sustained adoption, and meaningful customer impact** — not simply activity or successful demonstrations"*
- **BJAK** (거부 조건 명시): *"This Role Is Not For: Candidates who treat AI as **demos instead of working systems**. Engineers who do not care about evaluation, reliability or user impact. **People who overclaim AI impact without evidence.**"*
- 퀀텀에이아이: 자격요건 *"기술 제안서(RFP 대응) 작성 주도"*, *"C-Level 대상 기술 프리젠테이션(PT)"*

**호스팅 — 사실상 $0**

- **Cloudflare Workers AI**: Free 플랜에서도 **10,000 Neurons/day 무료**. `llama-3.3-70b-instruct-fp8-fast` $0.293/$2.253 per M tokens
- **Durable Objects WebSocket Hibernation**: `ctx.acceptWebSocket(server)` → idle 과금 0. 실측 **100 DO × 100 hibernating WS = $20.65/월 vs 하이버네이션 없이 $419.30 (20x 절감)**. 무료 티어 100k req/day + 13,000 GB-s/day
- ⚠️ 함정: incoming WS 메시지는 **20:1 비율 과금**, DO는 실사용과 무관하게 **128MB로 과금**, **코드 배포 시 모든 WebSocket 끊김**, `setTimeout/setInterval`은 하이버네이션 차단(Alarms API 사용)

**산출물**: 30초 데모 영상 + 라이브 URL + 1장 ROI 시트(절감 시간 × 인건비 vs 토큰 비용) + 제안서 1부

**비용·기간**: **~$0** · **3~5일**

---

## 5. 로드맵 — 재직 중 주 10~15h 기준

| 주차 | 프로젝트 | 산출물 | 누적 커버 갭 |
|---|---|---|---|
| **1~2** | `A1 ConsumerBench` | 4090 베이스라인 + 안티패턴 4개 재현·수정 커밋 + 회귀 CI | 대용량 트래픽 |
| **3** | `A3 StreamGate` | 6계층 백프레셔 + 취소 전파 대조 실측 | + 실시간 시스템 |
| **4~6** | 🏆 `S2 MCP-Gate` | 세션·재개·OAuth·🇰🇷한글 경계·🇰🇷PII 경계 | + **희소성 최상** |
| **7~9** | 🏆 `S1 K-AgentEval` | 심판 메타평가 + 한국어 벤치 3종 + 캐스케이드 | + **최대 갭(평가)** |
| **10~12** | 🏆 `S3 AirgapStack` | 오프라인 번들 + 서명검증 + 제안서 | + MLOps·Observability·Production |
| **13** | `A2 AgentLedger` | $/1k tokens + SLO·번레이트 | + 비즈니스 임팩트 |
| **14** | `B2 DemoKit` | 라이브 데모 + ROI 시트 | + FDE 증거 |
| 상시 | `B1 HarnessOps` | 스킬 N개 수치화 + 리뷰·멘토링 이력 | + **리더십(최다 갭)** |

**총 클라우드 비용: ~$50** (A1의 RunPod 2노드 검증 세션만). 나머지는 로컬 + 무료 티어.
**총 기간: 약 14주 (3.5개월)** — 설계서의 "P1~P6 10~13주"가 5인 팀 전제였던 것과 달리, 이 안은 1인 재직 중 기준입니다.

### 우선순위를 하나만 고른다면

**`S2 MCP-Gate`** 입니다. 기존 Figma MCP 자산을 재활용하고, 수요처 6곳이 전부 고연봉이며,
**한글 토크나이저 경계와 PII 스트리밍 경계는 리서치 전체에 한 줄도 없는 영역**이라 국내 면접에서 즉시 변별됩니다.

---

## 6. 기업별 매핑 — 어느 프로젝트가 어디에 먹히는가

| 기업 (매칭) | S1 평가 | S2 MCP | S3 Airgap | A1 Bench | A2 Ledger | A3 Stream | B1 Harness |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **KRAFTON** (95.7) | ●● | ● | | ● | | | ●● |
| **알프레드** (95.0) | ●● | ●● | | | ● | ● | |
| **마드라스체크** (94.4) | | ●● | | | | ● | ● |
| **애자일소다** (91.6) | | ● | ●● | ● | ● | ● | |
| **어쎈드** (90.6) | ●● | ● | | | | ● | |
| **현대카드** (89.9) | ● | | | | ● | | ● |
| **OpenAI FDE** (88.2) | ●● | | | ● | ●● | ●● | |
| **[주요SI업체]** (87.8) | | | ●● | | | | |
| **복스에이아이** (87.5) | ●● | | ● | ● | ●● | ●● | |
| **퀀텀에이아이** (86.9) | | | ●● | | | | |
| **오토메타** (86.5) | ●● | ● | | | ●● | ● | |
| **Enhans** (86.5) | | ●● | | ● | | ●● | |
| **NHN** (85.2) | ● | | ● | ● | | ● | |
| **베스핀글로벌** (81.1) | | ● | ● | | ● | | |
| **케인앤클루** (79.2) | ●● | ●● | ● | | ●● | | |
| **TVING** (42.0, 중기) | | ●● | | | ● | | ● |

`●●` = 자격요건/우대에 직접 명시 · `●` = 관련

---

## 7. 공통 산출물 규격 — 모든 프로젝트에 적용

설계서에 **가장 크게 빠져 있던 것이 기술이 아니라 측정 방법론**이었습니다. 아래를 레포마다 고정하십시오.

### 7-1. 베이스라인 측정 프로토콜 (없으면 "30% 향상"의 분모가 없다)

반드시 명시: **GPU 모델 · 배치 크기 · 입력/출력 시퀀스 길이 · 반복 횟수 · seed(3개 이상) · 신뢰구간**

### 7-2. 수치 보고 포맷

- 양자화/모델 품질: ① 유효 bpw ② ΔPPL vs F16 ③ **per-task 정확도**(PPL만 쓰면 틀림) ④ Correctness Agreement ⑤ 타깃 HW tok/s ⑥ peak RSS ⑦ 캘리브레이션 셋 공개
- 서빙: TTFT(p50/p95/p99) · **ITL과 TPOT을 분리** · 처리량 · prefix cache hit · preemption rate
- 통계: `"+0.4pp (95% CI: -0.3 to +1.1, n.s.)"` 형식. **<1~2pp 차이는 노이즈**로 처리

### 7-3. 레포 구성 (설계서에 전혀 없던 항목)

```
<module>/
├── README.md          ← 30초에 읽히는 요약 + Grafana 스크린샷 + 데모 GIF
├── BASELINE.md        ← 측정 프로토콜 + baseline JSON
├── ADR/               ← 설계 결정 기록 (왜 Cilium인가, 왜 Opik인가)
├── src/
├── tests/             ← 커널 정확성 / 경계 fuzz / E2E
├── bench/             ← vllm bench serve · GuideLLM 설정 + baseline 결과
├── .importlinter      ← 모듈 독립성 CI 강제 (주장만 하면 주장일 뿐)
└── .github/workflows/ ← P95 TTFT 회귀 >5% fail 게이트
```

### 7-4. 라이선스 주의

- **EXAONE-4.5-33B는 NC 라이선스** → 상업 배포 불가, **연구·포트폴리오 공개는 가능**
- 상업적 안전 선택지: **Qwen3.8-27B / Qwen3.6-27B (Apache-2.0)**, **Phi-4 14B (MIT)**, **K-EXAONE-2.0 (Apache-2.0)**
- **Arize Phoenix = Elastic License 2.0 (OSI 아님)** → 한국 기업 법무 마찰. Opik(Apache-2.0) / Langfuse(MIT) 권장

### 7-5. 절대 쓰지 말 것 (즉시 "최신 아님" 신호)

`AutoAWQ` · `AutoGPTQ` (전부 아카이브) · `TensorRT-LLM 0.20+`(계열 자체가 없음, 현행 1.3.0) · `ragas.metrics.X` 레거시 API · `langfuse.trace()`/`.span()` v2 API · `karpenter.sh/v1beta1` · `KServe v1beta1 InferenceService`(LLM 경로는 `LLMInferenceService v1alpha2`) · `Cilium v1.17`(EOL) · `sse_starlette`(FastAPI 0.135+ 네이티브 존재) · `wrk`로 SSE 측정 · `Q2_K`/`IQ2` 양자화(PPL +267%)

---

## 8. 남은 의사결정 (사용자 판단 필요)

| 항목 | 선택지 |
|---|---|
| **영어** | 글로벌 5건(OpenAI·Anthropic·Mistral·BJAK = 연봉 최상단)을 추구하는가. 추구하면 **이것이 유일한 상한선**이고, 포기하면 투자 불필요 |
| **도메인 특정** | FDE 직군에서 "여러 고객사"는 감점. **금융 / 제조 / 공공 중 하나**로 특정할 것 — 금융이 JD 수요 1위. 선택 시 S1·A2의 평가 코퍼스를 그 도메인으로 잡으면 공짜로 커버됨 |
| **Go 학습** | 모레·다키클라우드(연봉상위 2~5%) 진입의 유일한 경로. 중기 과제로 둘 것인가 |
| **5090 구매** | NVFP4 네이티브가 열려 S3·A1의 범위가 확장됨. 4090이면 FP8까지만 |
| **한국쓰리엠 노이즈 승격** | 승격 시 유효 JD 59 → 58 |
