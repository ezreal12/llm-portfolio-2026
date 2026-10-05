# 아키텍처 설계서

| 항목 | 내용 |
|---|---|
| 문서명 | ARCHITECTURE (아키텍처 설계) |
| 프로젝트 | S1 K-AgentEval |
| 상태 | 초안 v0.1 (2026-10-05) |
| 관련 문서 | `REQUIREMENTS.md`, `EVAL_PROTOCOL.md`, `COST.md`, `ADR/`, `../integration/INTEGRATION_CONTRACT.md` |

---

## 1. 설계 원칙

| 원칙 | 근거 |
|---|---|
| 플랫폼을 만들지 않고 조립한다 | `ADR/ADR-0001`, REQUIREMENTS §4-2 |
| 모든 모델 호출은 OpenAI 호환 API 한 가지로 | FR-01, `ADR/ADR-0005`, 연동 계약 v0 |
| 심판을 쓰기 전에 심판을 측정한다 | FR-03~FR-06 |
| 독립 개발: S2·A1 없이 단독 동작 | `../../PORTFOLIO_PROJECTS.md` §5 (2026-10-05 사용자 결정) |

## 2. 구성도 (개발 단계 — 단독 동작)

```mermaid
flowchart LR
  subgraph S1["S1 K-AgentEval (WSL2 Ubuntu 24.04, Docker Compose)"]
    CFG["설정<br/>models.yaml / rubrics/ / datasets.yaml"]
    RUN["Runner<br/>실행 계획·seed 관리"]
    DS["Dataset Loader<br/>한국어 벤치 · 사람 판정 · 에이전트 출력"]
    JUD["Judge Layer<br/>Likert · pairwise+swap · logprob · PoLL"]
    CAS["Cascade Router<br/>±0.2 경계 → 승급"]
    MET["Meta-Eval & Stats<br/>κ · α · position consistency · bootstrap · McNemar · Correctness Agreement"]
    LME["lm-eval 커스텀 태스크<br/>KMMLU-Pro · KoBEST · KoBALT"]
    REP["Report Writer<br/>JUDGE_REPORT · RESULTS"]
    OBS["Trace Exporter<br/>OTLP"]
  end
  LOCAL["로컬 심판 서버<br/>llama.cpp (OpenAI 호환)<br/>양자화 7B 또는 3B"]
  API["상용 API 심판<br/>(OpenAI 호환 엔드포인트)"]
  TRACE["Langfuse(MIT) 또는 Opik(Apache-2.0)<br/>셀프호스트"]

  CFG --> RUN --> DS --> JUD
  JUD --> CAS
  CAS -- "1차" --> LOCAL
  CAS -- "승급" --> API
  JUD --> MET --> REP
  RUN --> LME --> LOCAL
  LME --> REP
  JUD -.-> OBS -.-> TRACE
```

ASCII 요약:

```
설정 → Runner → Dataset Loader → Judge Layer ─┬─ Cascade Router ─┬─ 로컬 심판(llama.cpp, :LLM_BASE_URL)
                                              │                  └─ API 심판(승급)
                                              └─ Meta-Eval & Stats → Report Writer
        Runner → lm-eval 커스텀 태스크 → (평가 대상 모델) → Report Writer
        모든 호출 ··> Trace Exporter(OTLP) ··> Langfuse 또는 Opik
```

## 3. 구성요소

| 구성요소 | 역할 | 충족 요구사항 | 후보 도구 (리서치 기준 버전) |
|---|---|---|---|
| 설정 | 모델 목록(`base_url`·`model`·`api_key` 쌍), 루브릭, 데이터셋 버전 | FR-01, NFR-02 | YAML |
| Runner | 실행 계획, seed 3개 반복, 실행 ID 발급 | FR-10, FR-12 | Python 3.12 |
| Dataset Loader | 벤치·사람 판정·에이전트 출력 로드, 라이선스 태그 부착 | NFR-04 | HF `datasets` (⏸ 보류 H-05·H-06: 각 데이터셋 접근 조건) |
| Judge Layer | Likert(G-Eval 방식, `evaluation_steps`), pairwise + swap-and-vote, logprob 가중, PoLL | FR-02, FR-03, FR-06, FR-08 | DeepEval G-Eval (리서치: DeepEval 4.2.6, 2026-09-24 — `P3_evaluation/research_v2_confident_deepeval.json`, C) |
| Cascade Router | 1차 로컬 → 경계 ±0.2면 승급, 승급률·비용 기록 | FR-09 | 자체 구현 (작은 라우터). 대안: Inspect AI의 `cascade()` scorer (`P3_evaluation/research_v2_inspect_ai.json`, C 참조) |
| Meta-Eval & Stats | κ, α, position consistency, repetition stability, preference fairness, bootstrap CI, McNemar, Correctness Agreement | FR-04, FR-05, FR-10, FR-11 | scipy / statsmodels (`P3_evaluation/research_lm_eval_harness.json`(PS): *"scipy.stats / statsmodels for paired bootstrap, McNemar, permutation tests"*) |
| lm-eval 커스텀 태스크 | 한국어 벤치 3종 등록·실행 | FR-07 | EleutherAI lm-eval (`--seed`, `--log_samples`) — ⏸ 보류 H-07 |
| RAG 메트릭(선택) | 컨텍스트·충실도 지표가 필요할 때 | (선택) | RAGAS `ragas.metrics.collections` (`ADR/ADR-0004`) |
| Report Writer | `JUDGE_REPORT.md`·`RESULTS.md` 표 자동 생성 | FR-10 | Python |
| Trace Exporter | OTLP로 추적 송신 | FR-12, NFR-05 | Langfuse Python SDK(리서치: 4.15.6, *"OpenTelemetry-based (v4 rewrite, March 2026)"* — `P4_mlops/research_v2_helicone_langfuse_v447.json`, C) 또는 Opik |
| 로컬 심판 서버 | OpenAI 호환 API로 로컬 심판 제공 | NFR-01 | llama.cpp server (`ADR/ADR-0003`) |

> ⏸ 보류(웹 리서치 필요): 착수 시점의 DeepEval·Langfuse·Opik·lm-eval·RAGAS 최신 버전과 API 변경 (README H-08, H-07).

## 4. 데이터 흐름

### 4-1. 심판 메타평가 (주 흐름)

1. Dataset Loader가 **평가 항목**(질문, 후보 답변 A/B, 사람 판정)을 읽는다.
2. Judge Layer가 심판마다 아래를 실행한다.
   - Likert: 루브릭 + `evaluation_steps` → 점수(정수 또는 logprob 가중).
   - Pairwise: (A, B) 순서와 (B, A) 순서로 각각 판정 → swap 일치 여부.
3. Runner가 seed 3개로 1~2를 반복한다.
4. Meta-Eval이 심판 판정 ↔ 사람 판정 일치도(κ, α), 위치 일관성, 반복 안정성을 계산한다.
5. Report Writer가 `JUDGE_REPORT.md` 표를 채운다.

### 4-2. 캐스케이드 채점

```
항목 → 로컬 심판 1차 점수 s
      ├─ |s − 판정 경계| > 0.2 → 확정 (로컬)
      └─ |s − 판정 경계| ≤ 0.2 → API 심판으로 승급 → 확정 (API)
기록: 항목별 경로(로컬/승급), 토큰 수, 비용(usd), 지연(ms)
```

판정 경계(예: pass/fail 기준 점수)의 정의는 `EVAL_PROTOCOL.md` §5.

### 4-3. 한국어 벤치

Runner → lm-eval(커스텀 태스크, `--seed`, `--log_samples`) → 평가 대상 모델(OpenAI 호환 API) → 항목별 정답/오답 → bootstrap CI·McNemar → `RESULTS.md`.

## 5. 관측 (OpenTelemetry)

| 속성 | 값 | 비고 |
|---|---|---|
| `tenant.id` | `tenant-eval` | 연동 계약 v0 |
| `request.id` | 요청마다 UUID (`X-Request-ID`와 동일) | 연동 계약 v0 |
| `run.id` | 실행 ID | S1 자체 |
| `judge.role` | `primary` / `panel` / `cascade-local` / `cascade-escalated` | S1 자체 |
| `cost.usd` | 호출 비용 | 연동 계약 v0 |
| `gen_ai.*` | 모델명·입출력 토큰 등 | ⏸ 보류(웹 리서치 필요): GenAI semantic conventions 정확한 속성명 (README H-09). 리서치에는 `gen_ai.invoke_agent.duration`·`gen_ai.execute_tool.duration` 등 에이전트 메트릭명만 있음 (`PORTFOLIO_PROJECTS.md` S2) |

송신: OTLP gRPC 4317 또는 HTTP 4318. 개발 단계 수신처는 S1 자체 Langfuse/Opik. 연동 단계에서 S2 수집기로 바꾼다(엔드포인트 설정 변경만).

## 6. 배치 (개발 단계)

| 컨테이너 | 포트 | 비고 |
|---|---|---|
| s1-runner | (없음, 배치 실행) | 선택적으로 API 서비스화 시 8200 + `/metrics` |
| llama.cpp 서버 | 로컬 임의 포트 (A1의 8000~8009와 겹치지 않게, 예: 8210) | `LLM_BASE_URL`로 지정 (추론: 포트 값은 연동 계약 범위 밖이라 S1 내부 결정) |
| Langfuse 또는 Opik | 각 도구 기본 포트 | 셀프호스트 |

## 7. 연동 지점 (연동 단계에서만 사용)

| 연동 | 바꾸는 것 | 코드 변경 |
|---|---|---|
| S1 → A1 | 로컬 심판의 `LLM_BASE_URL`을 A1 게이트웨이(`:8000`)로 | 없음 (설정만) |
| S1 → S2 | OTLP 엔드포인트를 S2 수집기로 | 없음 (설정만) |
| A1 간섭 실험 | S1의 대량 채점 배치를 A1의 배치 테넌트 부하로 사용 | A1 쪽 실험 설정 |

`../../PORTFOLIO_PROJECTS.md` §5-2.
