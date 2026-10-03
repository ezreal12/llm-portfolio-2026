# 시스템 통합 매핑 (P1↔P2↔P3↔P4↔P5↔P6)

> **버전**: 2026-09-29 (초판) · **교정**: 2026-10-03 (v1.1)
> **대상 스택**: vLLM v0.30.0 · KServe v0.21.0 (`LLMInferenceService` v1alpha2) · FlashInfer v0.7.0 · Langfuse app v4.47.0 / Python SDK 4.15.6 · Envoy v1.39.1 · Karpenter v1.14.1 · KEDA v2.21.0 · Cilium v1.18~v1.20
> **목적**: 6개 프로젝트 모듈을 단일 N-클라이언트 실시간 스트리밍 LLM 서빙 플랫폼으로 통합하는 매핑 문서

<!-- CORRECTED 2026-10-03: 초판은 "최신 기준"을 선언하면서 본문 코드/매니페스트가 구세대 API를 사용하는 자기모순이 11건 있었다. 아래 교정 요약은 그 11건의 목록이며, 각 수정 지점에 동일한 CORRECTED 주석을 남겼다. -->

## 0. 교정 요약 (2026-10-03, v1.1)

초판(2026-09-29)의 치명적/심각 결함 11건을 교정했다. 각 수정 지점에 `<!-- CORRECTED 2026-10-03: ... -->` 주석이 있다.

| # | 결함 | 교정 |
|---|------|------|
| 1 | 성능 목표가 "H100 × 2 + NVFP4" — NVFP4는 Blackwell 네이티브 필수 | H100 기준 경로를 **FP8(E4M3)** 로 변경, NVFP4는 B100/B200/RTX 5090 전용으로 명시 (§2, §8, §N-1) |
| 2 | `v1beta1 InferenceService` + Knative 애노테이션으로 "KServe v0.21.0" 주장 | **`LLMInferenceService` v1alpha2** (router.scheduler/prefill/decode/LWS/KEDA/canary)로 교체 (§5) |
| 3 | `karpenter.sh/v1beta1` + `nvidia.com/gpu.product` requirement | **`karpenter.sh/v1`** + Karpenter well-known 라벨 + `EC2NodeClass`/`limits`/`disruption`/`minValues` 추가 (§5) |
| 4 | Langfuse v2 레거시 API + `on_token`에서 매 토큰 `span.end()` 반복 호출 | **`get_client()` + `start_as_current_observation`** 로 재작성, span 종료 1회 (§4) |
| 5 | `register_forward_pre_hook`으로 rmsnorm/rotary 주입 (vLLM 융합 커널과 이중 적용) | **커스텀 AttentionBackend 등록 / custom op / torch.compile 패스**로 교체 (§3) |
| 6 | WebSocket `async with sem:`이 연결 수명 전체를 점유 | **스트림 단위 획득**으로 수정 (§6) |
| 7 | Cilium v1.17 (EOL) | **v1.20.2 / v1.19.8 / v1.18.14** (최근 3 마이너) (§5) |
| 8 | `wrk -t 8 -c 1024`로 SSE 동시 스트림 검증 | **`vllm bench serve` / GuideLLM**로 교체 (§N-2) |
| 9 | `sse_starlette` + heartbeat/Last-Event-ID/abort 없음 | **`fastapi.sse.EventSourceResponse`**(0.135.0+ 네이티브) + Last-Event-ID 재개 + `anyio.sleep(0)` (§6) |
| 10 | 상상 속 패키지 import 15개 | 해당 블록에 **"스캐폴드 · 실행 검증되지 않음"** 명시 (§N-1) |
| 11 | 모듈러 모놀리스 권고 vs 계층 배포 다이어그램 모순 | **ADR-001**로 화해 + **`.importlinter`** 강제 설정 추가 (§7) |
| 추가 | TTFT/ITL/처리량 목표의 전제가 없음 | 전제·근거·하향 수치 명시 + `max_concurrency` 공식 추가 (§8) |

---

## 0.1 🔴 미검증 항목 — 구현 착수 전 반드시 대조할 것

이 문서의 **버전·수치·아키텍처 판단은 리포지토리 내 리서치 파일로 교차 검증**됐다
(`research_v2_precise_versions_2026.json`, `research_v2_kserve_llmd.json`, `research_v3_quantconfig_karpenter_ebpf.json`,
`research_v2_cilium_service_mesh.json`, `P4/research_v2_helicone_langfuse_v447.json`,
`P5/research_fastapi_streaming.json`, `research_load_testing.json` 등 — 2026-10-03 git 베이스라인 대조 완료).

**그러나 아래 코드/매니페스트의 세부 형태는 교정 과정에서 재구성된 것이며 실행·컴파일·스키마 검증을 거치지 않았다.**
초판의 11건 결함이 "검증 없이 그럴듯하게 쓰인 코드"에서 비롯됐으므로, 같은 실수를 반복하지 않기 위해 명시한다.

| 항목 | 위치 | 검증된 것 | 검증되지 않은 것 | 대조 대상 |
|---|---|---|---|---|
| `EventSourceResponse(ping=15, ping_message_factory=…)` | §6 | FastAPI 0.135.0+에 `fastapi.sse.EventSourceResponse`가 존재하고 keepalive·`X-Accel-Buffering: no`를 자동 처리함 | **`ping` / `ping_message_factory` 인자명** — 이는 `sse-starlette`의 파라미터명이며 FastAPI 네이티브 구현이 동일 인자를 받는지 미확인 | FastAPI 0.141.1 소스/문서. **구현 시 최우선 확인 지점** |
| Langfuse 호출 상세 | §4 | `get_client()`, `start_as_current_observation`, `create_score()` 메서드명 | `as_type="generation"`, `usage_details=`, `data_type="NUMERIC"`, `__enter__`/`__exit__` 수동 호출 패턴 | Langfuse Python SDK 4.15.6 |
| RAGAS 클래스명 | §4 | 모듈 경로 `ragas.metrics.collections` | **클래스명** `Faithfulness` / `ContextPrecision` (추론) | RAGAS v0.4.3 |
| `LLMInferenceService` YAML 중첩 구조 | §5 | 필드 *이름*(`router.scheduler`, `prefill`/`decode`, `workload.type`, `scaling.scaler`, `canaryTrafficPolicy`) | **중첩 형태** — `router.gateway.refs[]`, `router.scheduler.pool.spec.targetPortNumber`, `workload.template.containers[]` | 실제 CRD: `helm-chart-kserve-llmisvc-crd-v0.21.0` |
| `torch.ops.vllm.rms_norm` / `rotary_embedding` | §3 | 통합 지점이 custom op / torch.compile 패스라는 **아키텍처 판단** | **vLLM 실제 custom op 이름** (패턴 예시임) | vLLM v0.30.0 소스 |
| `engine.get_max_concurrency()` | §8 | `max_concurrency = kv_cache_tokens / max_model_len` 공식 | 해당 메서드 — 문서 내 **가상 API**로 표기됨 | vLLM 기동 로그에서 직접 읽을 것 |
| `_assert_format_supported()` `major < 10` 판정 | §2 | NVFP4가 Blackwell(SM100/103/120) 전속이라는 사실 | 컴퓨트 capability 분기 구현 (설계안) | — |
| `.importlinter` 4계약 | §7 | import-linter로 독립성을 강제해야 한다는 판단 | 계약 세부 정의 (설계안) | — |
| `EC2NodeClass` 세부값 | §5 | `karpenter.sh/v1` API 버전, well-known 라벨 키 | instance-family `p5`/`p5e`/`g6e`, 500Gi gp3 등 구체값 (설계안) | — |
| Cilium **v1.17 EOL** | §5 | "최근 3 마이너만 유지" 정책 + 활성 릴리스 v1.20.2/v1.19.8/v1.18.14 | "v1.17 EOL"이라는 **직접 문장은 리서치에 없음** — 위 정책에서 추론 (추론은 타당) | Cilium 릴리스 정책 |
| `§N-1` 통합 코드 15개 import | §N-1 | — | **패키지 전체가 미존재** (`p1_quantization`, `p2_gpu_opt`, `p5_streaming.backpressure` 등). 설계 스캐폴드 | — |

> **사용 규칙**: 위 표의 "검증된 것" 열은 근거가 있으므로 설계 판단에 사용해도 된다.
> "검증되지 않은 것" 열은 **그대로 복사해 실행하지 말고** 대조 대상에서 실제 시그니처를 확인한 뒤 고쳐 쓸 것.

---

## 1. 시스템 아키텍처 개요

P6 통합 계층은 다음 5개 모듈을 **vLLM v0.30.0 inference engine** 중심으로 결합한다.

```
                     N-Client Real-Time Streaming Architecture
 ┌──────────────────────────────────────────────────────────────────────┐
 │                                                                      │
 │   Client₁ ─┐                                                         │
 │   Client₂ ─┤            ┌─────────────────────────┐                  │
 │   Client₃ ─┼─HTTPS/WS──►│  Envoy v1.39.1 Gateway  │ ◄── P5(PII redaction, rate limit)
 │   Clientₙ ─┘            │   (L7 + WebSocket)      │                  │
 │                          └────────────┬────────────┘                  │
 │                                       ▼                               │
 │                          ┌─────────────────────────┐                  │
 │                          │  KServe v0.21.0 Router  │ ◄── P4 (Karpenter, KEDA)
 │                          │  (LLMISvc router +      │     [인프라 계층]      │
 │                          │   HTTPRoute + EPP)      │                  │
 │                          └────────────┬────────────┘                  │
 │                                       ▼                               │
 │   ╔════════════════════════════════════════════════════════════════╗  │
 │   ║   P6 Gateway App — 모듈러 모놀리스 (프로세스 1개 / 이미지 1개)      ║  │
 │   ║   ┌─────────────────┐ ┌──────────────────┐ ┌────────────────┐  ║  │
 │   ║   │ P5 Streaming    │ │ P1 model loader  │ │ P3 Observability│ ║  │
 │   ║   │ FastAPI SSE/WS  │ │ (FP8/AWQ/        │ │ Langfuse+OTel  │  ║  │
 │   ║   │ 세마포어 백프레셔 │ │  compressed-     │ │ RAGAS triggers │  ║  │
 │   ║   │ PII redaction   │ │  tensors)        │ │                │  ║  │
 │   ║   └─────────────────┘ └──────────────────┘ └────────────────┘  ║  │
 │   ║   ※ in-process Python 패키지. .importlinter로 경계 강제 (§7)      ║  │
 │   ╚════════════════════════════════╤═══════════════════════════════╝  │
 │                                    ▼  HTTP/SSE or gRPC                │
 │   ┌────────────────────────────────────────────────────────────────┐  │
 │   │        vLLM v0.30.0 Inference Engine — 별도 프로세스/Pod         │  │
 │   │  continuous batching · PagedAttention(block=16) · CUDA Graphs   │  │
 │   │  P1 FP8(E4M3) 가중치 · FP8 KV 캐시 · P2 Triton/FlashInfer 커널   │  │
 │   │  (NVFP4는 Blackwell 전용 — H100에서는 FP8, §2 참조)              │  │
 │   └────────────────────────────────────────────────────────────────┘  │
 │                                       │                               │
 │                          ┌────────────┴────────────┐                  │
 │                          ▼                         ▼                  │
 │                  ┌──────────────┐         ┌──────────────┐            │
 │                  │ OTel+Tempo   │         │ Prometheus   │            │
 │                  │ (traces)     │         │ +Loki (logs) │            │
 │                  └──────────────┘         └──────────────┘            │
 └──────────────────────────────────────────────────────────────────────┘
```

<!-- CORRECTED 2026-10-03: (결함 11) 초판 다이어그램은 Envoy / KServe Router / P5 / vLLM을 4개의 별개
  배포 티어로 그려서, 같은 폴더 research_integrated_architecture.json의 "모듈러 모놀리스" 권고와
  정면으로 충돌했다. Envoy와 KServe Router는 **인프라 계층**(우리 애플리케이션 코드가 아님)이고,
  P1·P2·P3·P5 어댑터는 **하나의 게이트웨이 앱 안의 in-process 패키지**이며, vLLM만 별도 프로세스다.
  다이어그램을 그렇게 다시 그렸다. 상세 논거와 강제 수단은 §7 ADR-001. -->
<!-- CORRECTED 2026-10-03: (결함 1) P1 박스의 "GGUF/AWQ/NVFP4" → "FP8/AWQ/compressed-tensors".
  이 문서의 성능 목표가 H100 기준이므로 NVFP4는 기본 경로가 될 수 없다. -->

**읽는 법 (§7 ADR-001 요약)**: 박스 4개는 4개의 마이크로서비스가 아니다.
**프로세스 2개**(P6 게이트웨이 앱, vLLM) + **인프라 계층 2개**(Envoy, KServe Router/EPP)다.
P6 게이트웨이 앱은 **어댑터 계층(composition root)** 이며, P1-P5는 그 안의 패키지 경계로서
각각 자체 CLI 엔트리포인트로 단독 실행도 가능하다(§7).

---

## 2. P1 → P6 통합 (Quantization)

<!-- CORRECTED 2026-10-03: (결함 1 / 치명) 초판은 기본 서빙 포맷을 NVFP4로 두고 성능 목표를 "H100 80GB × 2"로 적어 자기모순이었다. NVFP4는 Blackwell 네이티브 FP4 텐서코어(SM100/SM103/SM120 = B100/B200/GB200/RTX 50-series)가 필수이므로 Hopper(H100, SM90)에서는 네이티브 실행이 불가능하다. 근거: P1_quantization/research_v2_mistral_nvfp4.json("NVFP4는 NVIDIA Blackwell-class GPU용 네이티브 4-bit 부동소수점"), research_v2_deepseek_v4_quantization.json("fp4_native_hardware: NVIDIA Blackwell (B200, B100, RTX 50-series)"), P4_mlops/research_v2_vllm_v030.json("FlashInfer CuTeDSL NVFP4 W4A16 default over Marlin on SM100/103"). 따라서 H100 기준 기본 경로를 FP8(E4M3)로 변경했다. -->

### 하드웨어 ↔ 양자화 포맷 게이트 (먼저 읽을 것)

| 타겟 GPU | 아키텍처 / SM | 기본 서빙 포맷 | NVFP4 네이티브 |
|----------|---------------|----------------|----------------|
| H100 / H200 | Hopper, SM90 | **FP8 (E4M3)** — Transformer Engine 네이티브, ~2× BF16 | ❌ 불가 (Marlin 등 소프트웨어 폴백만) |
| B100 / B200 / GB200 | Blackwell, SM100/SM103 | **NVFP4** 또는 MXFP8 | ✅ |
| RTX 5090 (32GB) | Blackwell consumer, SM120 | **NVFP4 / MXFP4** (FP-Quant + QuTLASS) 또는 FP8 | ✅ |
| RTX 4090 (24GB) | Ada, SM89 | AWQ INT4 / GGUF Q4_K_M | ❌ 불가 |

**이 문서의 성능 목표(§8)는 H100 80GB × 2 기준이므로 기본 경로는 FP8(E4M3)이다.** NVFP4는 B100/B200 또는 RTX 5090 환경에서만 선택한다.

### 데이터 흐름
1. P1이 HF 모델을 받아 **FP8(E4M3) / AWQ INT4 / compressed-tensors** 산출물 생성 (Blackwell 타겟일 때만 **NVFP4** 추가)
2. 산출물을 S3/OCI 호환 오브젝트 스토리지(PVC + s3-csi)에 업로드
3. P6 vLLM이 `--model <uri>` 플래그로 자동 로드 (vLLM v0.30.0 native FP8/AWQ/compressed-tensors 지원)

### 코드 스니펫

```python
# p6/loaders/quantized_loader.py
import torch
from vllm import LLM

# CORRECTED 2026-10-03: 기본값을 "nvfp4" → "fp8"로 변경. NVFP4는 Blackwell 전용.
_BLACKWELL_ONLY = {"nvfp4", "mxfp4", "mxfp8"}


def _assert_format_supported(quantization: str) -> None:
    """NVFP4/MXFP4 계열은 Blackwell(SM100/SM103/SM120) 네이티브 텐서코어가 필요하다.
    H100(SM90)에서 요청되면 즉시 실패시켜 '조용한 소프트웨어 폴백'을 막는다."""
    if quantization in _BLACKWELL_ONLY:
        major, minor = torch.cuda.get_device_capability()
        if major < 10:  # SM100 미만 = Hopper 이하
            raise RuntimeError(
                f"{quantization} requires Blackwell (SM100/SM103/SM120); "
                f"detected SM{major}{minor}. Use quantization='fp8' on H100/H200."
            )


def load_from_p1(model_uri: str, quantization: str = "fp8"):
    """P1 양자화 산출물을 vLLM v0.30.0 으로 로드.
    - H100/H200 (SM90)  : quantization="fp8"  (E4M3, 기본)
    - B100/B200/RTX5090 : quantization="nvfp4" (Blackwell 네이티브)
    """
    _assert_format_supported(quantization)
    return LLM(
        model=model_uri,
        quantization=quantization,         # "fp8" | "awq" | "compressed-tensors" | "nvfp4"(Blackwell)
        kv_cache_dtype="fp8",              # PagedAttention + FlashInfer 조합 (H100에서도 가능)
        max_model_len=8192,
        tensor_parallel_size=2,
        enforce_eager=False,               # CUDA Graphs 활성
        trust_remote_code=True,
    )
```

### 매핑 테이블

<!-- CORRECTED 2026-10-03: (결함 1) 초판 표가 "NVFP4 (B100)"이라 적어 놓고도 성능 목표는 H100이라 모순이었다. 하드웨어 요구 열을 추가하고 H100 기본 경로를 FP8로 승격했다. GGUF는 vLLM에서 llama.cpp 포팅 경로이며 모든 양자화 타입이 지원되지 않는다(P1_quantization/research_practical_workflows.json: "vLLM supports GGUF loading but not all quantization types; some Q4_K_M variants may need conversion") — 따라서 P6 서빙 경로에서는 비권장. -->

| P1 산출물 | vLLM `--quantization` | 필요 하드웨어 | GPU 메모리 (7~8B 기준) | 품질 손실 | P6 서빙 권장도 |
|-----------|----------------------|---------------|----------------------|----------|---------------|
| **FP8 (E4M3)** | `fp8` | Hopper SM90+ | ~8.5 GB | 최소 | ✅ **H100 기본** |
| AWQ INT4 | `awq` | Ampere SM80+ | ~6.0 GB | <0.5 PPL | ✅ 메모리 우선 |
| compressed-tensors (W4A16) | `compressed-tensors` | Ampere SM80+ | ~6.0 GB | <0.5 PPL | ✅ llm-compressor 산출물 |
| NVFP4 | `nvfp4` | **Blackwell SM100/103/120 전용** | ~4.5 GB | <0.3 PPL | ⚠️ B100/B200/RTX 5090에서만 |
| GGUF Q4_K_M | `gguf` | Volta~Hopper | ~5.5 GB | <1.0 PPL | ❌ 포팅 경로·성능 열위, P1 단독 데모용 |
| BitsAndBytes NF4 | `bitsandbytes` | Ampere SM80+ | ~6.5 GB | <0.7 PPL | ❌ 서빙 비권장 (학습/실험용) |

---

## 3. P2 → P6 통합 (GPU Optimization)

P2의 Triton 커널과 FlashInfer 어텐션은 **환경변수(백엔드 선택) + 커스텀 op 등록 + torch.compile 커스텀 패스**라는 세 개의 공식 확장점을 통해 vLLM v0.30.0에 결합된다.

<!-- CORRECTED 2026-10-03: (결함 5 / 심각) 초판 코드는 아키텍처적으로 두 가지가 틀렸다.
  (a) model.register_forward_pre_hook(...)으로 rms_norm_fused / rotary_embedding_kernel을 주입했는데,
      vLLM은 RMSNorm과 rotary embedding을 이미 자체 융합 커널(custom op)로 처리한다. 모듈 forward 앞에
      같은 연산을 또 끼우면 "이중 적용"이 되어 출력이 수치적으로 깨진다(정규화 2회, 회전 2회). 또한
      forward hook은 모델 모듈 경계에서만 돌기 때문에 어텐션 내부의 페이지드 KV 레이아웃을 볼 수 없다.
  (b) FlashInferAttentionBackend(version="0.7.0", page_size=16, use_tensor_cores=True)는 vLLM의 실제
      구성 방식이 아니다. vLLM에서 어텐션 백엔드는 생성자 인자가 아니라 환경변수
      VLLM_ATTENTION_BACKEND=FLASHINFER 로 선택되며, 페이지/블록 크기는 엔진 인자(block_size)와
      캐시 설정이 결정한다. 아래를 실제 통합점으로 교체했다. -->

### ❌ 초판의 틀린 통합 방식 (보존 — 반복하지 말 것)

```python
# ANTI-PATTERN (초판). 실행하면 rmsnorm/rotary가 이중 적용되어 출력이 깨진다.
# model.register_forward_pre_hook(self._apply_triton_pre)   # vLLM이 이미 융합 처리함
# FlashInferAttentionBackend(version="0.7.0", page_size=16) # vLLM의 구성 API가 아님
```

### ✅ 실제 통합 포인트 (3계층)

**(1) 백엔드 선택 — 환경변수**

```bash
# FlashInfer v0.7.0 어텐션 백엔드는 생성자 인자가 아니라 환경변수로 선택한다.
export VLLM_ATTENTION_BACKEND=FLASHINFER
# 페이지(블록) 크기는 엔진 인자로 전달한다: --block-size 16
```

**(2) 커스텀 커널 — custom op 등록 (기존 융합 커널을 *대체*, 추가하지 않음)**

```python
# p6/runtime/p2_custom_ops.py
# 핵심 규칙: vLLM이 이미 융합 처리하는 연산(RMSNorm, rotary)은 "덧붙이는" 것이 아니라
# 동일 시그니처의 custom op으로 "치환"해야 한다. 그래야 이중 적용이 발생하지 않는다.
import torch
from p2.triton_kernels import rms_norm_fused, rotary_embedding_kernel

@torch.library.custom_op("p2::rms_norm", mutates_args=())
def p2_rms_norm(x: torch.Tensor, weight: torch.Tensor, eps: float) -> torch.Tensor:
    return rms_norm_fused(x, weight, eps)          # P2 Triton 커널

@p2_rms_norm.register_fake
def _(x, weight, eps):
    return torch.empty_like(x)                      # torch.compile용 메타 구현

@torch.library.custom_op("p2::rotary", mutates_args=("q", "k"))
def p2_rotary(q: torch.Tensor, k: torch.Tensor, pos_ids: torch.Tensor) -> None:
    rotary_embedding_kernel(q, k, pos_ids)          # in-place
```

**(3) 그래프 수준 치환 — torch.compile 커스텀 패스**

```python
# p6/runtime/p2_compile_pass.py
# vLLM v0.30.0은 torch.compile(Inductor) 파이프라인에 커스텀 패스를 끼울 수 있다.
# RMSNorm/rotary 노드를 P2 custom op 노드로 "교체"하므로 연산 횟수는 변하지 않는다.
from torch.fx import GraphModule

def replace_norm_and_rotary(gm: GraphModule) -> GraphModule:
    for node in list(gm.graph.nodes):
        if node.op == "call_function" and node.target is torch.ops.vllm.rms_norm:
            node.target = torch.ops.p2.rms_norm            # 치환(replace), 추가(append) 아님
        elif node.op == "call_function" and node.target is torch.ops.vllm.rotary_embedding:
            node.target = torch.ops.p2.rotary
    gm.recompile()
    return gm
```

**(4) 커스텀 AttentionBackend 등록 — P2가 어텐션 자체를 대체할 때**

```python
# p6/runtime/p2_attention_backend.py
# vLLM의 AttentionBackend 추상 클래스를 구현하고 플러그인 엔트리포인트로 등록한다.
# 선택은 여전히 VLLM_ATTENTION_BACKEND=P2_TRITON 환경변수로 이뤄진다.
from vllm.attention.backends.abstract import AttentionBackend

class P2TritonAttentionBackend(AttentionBackend):
    @staticmethod
    def get_name() -> str:
        return "P2_TRITON"
    # get_impl_cls / get_metadata_cls / get_kv_cache_shape ... 구현
```

### 검증 의무

> **이중 적용 회귀 테스트**: 동일 프롬프트·`temperature=0`·동일 seed로 (a) 기본 vLLM과 (b) P2 커널 치환 빌드의
> logits L2 거리를 비교한다. 1e-2 이상 벌어지면 "치환"이 아니라 "추가"가 된 것이다.

### P2 → vLLM 환경변수 매핑

| P2 컴포넌트 | vLLM v0.30.0 환경변수 |
|------------|----------------------|
| FlashInfer v0.7.0 | `VLLM_ATTENTION_BACKEND=FLASHINFER` |
| Triton rotary | `VLLM_USE_TRITON_FLASH_ATTN=1` |
| CUDA Graphs | `VLLM_USE_CUDA_GRAPHS=1` |
| torch.compile | `VLLM_TORCH_COMPILE_LEVEL=3` |
| FP8 KV cache | `VLLM_KV_CACHE_DTYPE=fp8` |

---

## 4. P3 → P6 통합 (Evaluation & Observability)

### 통합 패턴
P3의 **Langfuse app v4.47.0 / Python SDK 4.15.6** 와 OpenLLMetry(OpenInference) SDK가 vLLM 내부 콜백 훅에 바인딩되고, **RAGAS v0.4.3** 가 주기적 batch evaluation을 trigger한다.

<!-- CORRECTED 2026-10-03: (결함 4 / 심각) 초판 코드에는 세 가지 문제가 있었다.
  (a) langfuse.trace(...) / .span(...) 은 Langfuse Python SDK **v2 레거시 API**로 v4에서 deprecated다.
      v4(SDK 4.15.6)는 OTel 기반으로 재작성되어 get_client() + start_as_current_observation / @observe
      데코레이터가 메인 API다. 근거: P4_mlops/research_v2_helicone_langfuse_v447.json
      ("key_api": "get_client() + start_as_current_observation / @observe decorator"),
      P4_mlops/ADVERSARIAL_VERIFICATION_V3.json ("legacy v2 client API (trace(), span(), generation(),
      api.trace.list) deprecated").
  (b) 더 심각한 실동작 버그: on_token()이 **매 토큰마다 self.span.end(...)** 를 호출했다. 같은 span을
      반복 종료하는 것으로, 첫 토큰에서 span이 닫히고 이후 호출은 무효/예외다. 게다가
      self.span.output.get(...) 는 종료된 span에서 출력을 읽어 누적하려는 시도인데 SDK가 그런 읽기
      인터페이스를 보장하지 않는다. → 토큰은 로컬 버퍼에 누적하고 span 종료는 **스트림 종료 시 1회만** 한다.
  (c) ragas.metrics.context_relevancy 는 RAGAS v0.4.x에서 폐기됐다(→ ragas.metrics.collections.*).
      langfuse.score(...) 도 v4에서 create_score(...)로 바뀌었다. -->

```python
# p6/observability/langfuse_hook.py
# Langfuse Python SDK 4.15.6 (v4 라인) 기준. v2 API(trace()/span()/score())는 사용하지 않는다.
from langfuse import get_client
from openinference.instrumentation.vllm import VLLMInstrumentor

langfuse = get_client()            # LANGFUSE_PUBLIC_KEY / SECRET_KEY / HOST 환경변수에서 구성
VLLMInstrumentor().instrument()    # OpenTelemetry 자동 계측


class P3Observer:
    """요청 1건 = observation 1개. 토큰은 버퍼에 모으고 종료는 단 한 번."""

    def __init__(self):
        self._cm = None            # start_as_current_observation 컨텍스트 매니저
        self._obs = None           # 활성 observation 핸들
        self._chunks: list[str] = []
        self._first_token_at: float | None = None

    async def on_request_start(self, request_id: str, prompt: str, model: str):
        # CORRECTED 2026-10-03: langfuse.trace(...) → get_client().start_as_current_observation(...)
        self._cm = langfuse.start_as_current_observation(
            as_type="generation",
            name="vllm.generate",
            input={"prompt": prompt},
            metadata={"model": model, "request_id": request_id},
        )
        self._obs = self._cm.__enter__()
        self._chunks.clear()
        self._first_token_at = None

    async def on_token(self, token: str):
        # CORRECTED 2026-10-03: 초판은 여기서 self.span.end(...)를 매 토큰 호출했다(동일 span 반복 종료 버그).
        # 이제는 종료하지 않고 누적만 한다. TTFT는 첫 토큰 시각만 기록한다.
        import time
        if self._first_token_at is None:
            self._first_token_at = time.perf_counter()
            self._obs.update(metadata={"ttft_recorded": True})
        self._chunks.append(token)

    async def on_request_end(self, usage: dict | None = None):
        """스트림 종료(정상/취소/오류) 시 정확히 1회 호출. span 종료는 여기서만 일어난다."""
        if self._cm is None:
            return
        try:
            self._obs.update(
                output={"completion": "".join(self._chunks)},
                usage_details=usage or {},
            )
        finally:
            self._cm.__exit__(None, None, None)   # ← 유일한 종료 지점
            self._cm = self._obs = None
        if self._batch_full():
            await self._run_ragas_batch()

    async def _run_ragas_batch(self):
        # CORRECTED 2026-10-03: RAGAS v0.4.3 — context_relevancy 폐기, ragas.metrics.collections.* 사용.
        from ragas.metrics.collections import Faithfulness, ContextPrecision
        from ragas import evaluate
        samples = self._drain_batch()
        result = evaluate(samples, metrics=[Faithfulness(), ContextPrecision()])
        for row in result.to_pandas().itertuples():
            # CORRECTED 2026-10-03: langfuse.score(...) → create_score(...) (v4 API)
            langfuse.create_score(
                trace_id=row.trace_id,
                name="ragas.faithfulness",
                value=float(row.faithfulness),
                data_type="NUMERIC",
            )
        langfuse.flush()
```

> **취소 경로 주의**: SSE/WS 클라이언트가 중간에 끊어도 `on_request_end`가 **반드시 한 번** 호출되어야 한다.
> §6의 스트림 제너레이터는 `try/finally`로 이를 보장한다. 보장되지 않으면 observation이 영구 미종료 상태로 남는다.

### 매핑

| P3 컴포넌트 | vLLM 통합 지점 | 트리거 |
|------------|---------------|--------|
| Langfuse app v4.47.0 / SDK 4.15.6 | `VLLMInstrumentor` + `get_client()` | 매 요청 (observation 1개) |
| OpenLLMetry OTel | OTel Collector v0.162.0 (OTLP gRPC :4317) | 매 span |
| RAGAS v0.4.3 | batch scheduler (cron 5m) | 100 req / 5min |
| LM Eval Harness v0.4.x | KServe `canaryTrafficPolicy` (10% 트래픽) | release gate |

> ⚠️ Langfuse v4는 **trace 레벨 evaluator가 deprecated**이고 observation 레벨이 권장이다(Cloud 컷오버 2026-11-16).
> 위 코드가 observation 단위로 span을 만드는 이유가 이것이다.

---

## 5. P4 → P6 통합 (MLOps / K8s Deployment)

P4는 KServe v0.21.0의 **`LLMInferenceService` (LLMISvc) v1alpha2** CRD로 vLLM을 패키징하고, **Karpenter v1.14.1** / **KEDA v2.21.0** 으로 GPU 오토스케일링한다.

<!-- CORRECTED 2026-10-03: (결함 2 / 치명) 초판은 제목에 "KServe v0.21.0"을 쓰면서 본문은
  serving.kserve.io/v1beta1 InferenceService + Knative autoscaling.knative.dev/* 애노테이션이라는
  이전 세대 조합이었다. v0.21.0(2026-09-25)의 LLM 경로는 `LLMInferenceService`이고 docs/샘플이
  v1alpha1 → **v1alpha2**로 이관됐다(PR #5804). v1alpha2는 router.scheduler(EPP),
  prefill/decode 분리, workload.type: LeaderWorkerSet, scaling.scaler: KEDA(v0.21.0 신규 직접 KEDA
  스케일링, PR #5839), canaryTrafficPolicy(PR #5984, readiness 게이팅), rolloutStrategy(PR #5916)를
  가진다. 근거: P4_mlops/research_v2_kserve_llmd.json.
  또한 초판 주석의 "protocolVersion: v2 = OpenAI 호환 endpoint"는 오류다. protocolVersion v2는
  **KServe Open Inference Protocol(v2 inference protocol)** 이며 OpenAI /v1/chat/completions 스키마와
  무관하다. OpenAI 호환 표면은 vLLM 런타임이 직접 제공하고, LLMISvc는 router/HTTPRoute로 노출한다.
  → OpenAI 호환은 런타임 책임임을 명시하고 protocolVersion 필드를 제거했다. -->

```yaml
# p6/k8s/llm_inference_service.yaml
# KServe v0.21.0 — LLM 경로는 LLMInferenceService v1alpha2 (InferenceService v1beta1 아님)
apiVersion: serving.kserve.io/v1alpha2
kind: LLMInferenceService
metadata:
  name: vllm-p6
spec:
  # OpenAI 호환 표면(/v1/chat/completions)은 vLLM 런타임이 제공한다.
  # (protocolVersion: v2 = KServe Open Inference Protocol ≠ OpenAI 스키마 — 혼동 금지)
  model:
    uri: oci://bucket/qwen3-8b-fp8        # P1 산출물 (H100 기준 FP8, §2 참조)
    name: qwen3-8b
  replicas: 2

  router:
    gateway:
      refs:
        - name: p6-gateway                # Gateway API (Envoy v1.39.1 데이터플레인)
          namespace: envoy-gateway-system
    route:
      http:
        spec:
          rules:
            - matches:
                - path: { type: PathPrefix, value: /v1 }
    scheduler:
      # EPP = llm-d-router-endpoint-picker (GAIE ext-proc). prefix-cache / load-aware 라우팅.
      pool:
        spec:
          targetPortNumber: 8000
    tokensPerRequest: 2048                # canary 트래픽 분할 계산용

  workload:
    type: LeaderWorkerSet                 # TP=2 다중 GPU 워커를 LWS로 묶는다
    rolloutStrategy:
      type: RollingUpdate
    canaryTrafficPolicy:
      percent: 10                         # readiness 게이팅됨 (PR #5984) → 전환 중 503 방지
    template:
      containers:
        - name: main
          image: docker.io/vllm/vllm-openai:v0.30.0
          args:
            - --quantization=fp8          # H100(SM90) 기준. Blackwell이면 nvfp4.
            - --kv-cache-dtype=fp8
            - --max-model-len=8192
            - --tensor-parallel-size=2
            - --block-size=16
          env:
            - name: VLLM_ATTENTION_BACKEND
              value: FLASHINFER
            - name: LANGFUSE_PUBLIC_KEY
              valueFrom: { secretKeyRef: { name: langfuse, key: pk } }
          resources:
            limits:
              nvidia.com/gpu: "2"
          # CORRECTED 2026-10-03: nvidia.com/gpu.product 는 resources.limits에 들어갈 수 없다.
          # 이건 GFD(GPU Feature Discovery)가 붙이는 **노드 라벨**이므로 nodeSelector로 써야 한다.
      nodeSelector:
        nvidia.com/gpu.product: NVIDIA-H100-80GB-HBM3
      tolerations:
        - key: nvidia.com/gpu
          operator: Equal
          value: "present"
          effect: NoSchedule

  # v0.21.0 신규: HPA를 경유하지 않는 직접 KEDA 스케일링 (PR #5839)
  scaling:
    scaler: KEDA

  # (선택) prefill/decode 분리 서빙 — TTFT와 ITL을 독립적으로 스케일하고 싶을 때
  # prefill: { replicas: 2, template: {...} }
  # decode:  { replicas: 4, template: {...} }
```

<!-- CORRECTED 2026-10-03: (결함 3 / 치명) 초판 Karpenter 매니페스트는 karpenter.sh/v1beta1 NodePool로
  **v1.0 이전 API**였다. v1.14.1은 `karpenter.sh/v1`이다. 또한 requirement 키로 nvidia.com/gpu.product를
  썼는데 이건 GFD가 붙이는 노드 라벨이고 Karpenter가 인식하는 well-known 라벨이 아니다. Karpenter는
  node.kubernetes.io/instance-type, karpenter.k8s.aws/instance-family,
  karpenter.k8s.aws/instance-category, karpenter.k8s.aws/instance-generation 등을 쓴다. 그리고
  nodeClassRef만 참조하고 EC2NodeClass 정의가 없었으며 limits / disruption / minValues 블록도 빠져 있었다.
  근거: P6_integration/research_v3_quantconfig_karpenter_ebpf.json(karpenter_v1.node_pools.well_known_labels,
  disruption_block, limits), research_autoscaling.json(karpenter.node_pool_template_for_llm = karpenter.sh/v1 + limits + disruption + minValues). -->

```yaml
---
# Karpenter v1.14.1 — GPU 노드 즉시 프로비저닝 (<60s vs Cluster Autoscaler 3~5분)
apiVersion: karpenter.sh/v1
kind: NodePool
metadata: { name: gpu-inference }
spec:
  template:
    metadata:
      labels: { workload: llm-inference }
    spec:
      nodeClassRef:
        group: karpenter.k8s.aws
        kind: EC2NodeClass
        name: gpu-nc
      expireAfter: 720h
      terminationGracePeriod: 1h          # 스트리밍 중 SIGTERM 방지 (drain 여유)
      requirements:
        # H100(p5) / H200(p5e) / L40S(g6e) 계열. Blackwell(p6-b200)은 별도 NodePool로 분리.
        - key: karpenter.k8s.aws/instance-family
          operator: In
          values: ["p5", "p5e", "g6e"]
          minValues: 2                    # spot 용량 쇼크 대비 패밀리 다양성
        - key: karpenter.k8s.aws/instance-category
          operator: In
          values: ["p", "g"]
        - key: karpenter.k8s.aws/instance-generation
          operator: Gt
          values: ["4"]
        - key: node.kubernetes.io/instance-type
          operator: Exists
          minValues: 5                    # 인스턴스 타입 유연성 (spot-to-spot 통합 조건)
        - key: karpenter.sh/capacity-type
          operator: In
          values: ["spot", "on-demand"]   # 우선순위: reserved > spot > on-demand
        - key: kubernetes.io/arch
          operator: In
          values: ["amd64"]
        - key: topology.kubernetes.io/zone
          operator: In
          values: ["ap-northeast-2a", "ap-northeast-2c"]
      taints:
        - key: nvidia.com/gpu
          value: "present"
          effect: NoSchedule
  limits:                                  # 폭주 방지 상한 (누락되면 비용 사고로 직결)
    cpu: "512"
    memory: 4000Gi
    nvidia.com/gpu: "16"
  disruption:
    consolidationPolicy: WhenEmpty         # 추론 pod는 KV 캐시를 들고 있으므로 가장 보수적으로
    consolidateAfter: 10m
    budgets:
      - nodes: "10%"
        reasons: ["Underutilized", "Empty"]
      - schedule: "0 9 * * mon-fri"        # 업무시간에는 자발적 중단 0
        duration: 10h
        nodes: "0"
  weight: 50
---
# CORRECTED 2026-10-03: 초판에 없던 EC2NodeClass 정의 추가 (nodeClassRef가 가리킬 대상이 없었다).
apiVersion: karpenter.k8s.aws/v1
kind: EC2NodeClass
metadata: { name: gpu-nc }
spec:
  role: KarpenterNodeRole-p6
  amiFamily: AL2023
  amiSelectorTerms:
    - alias: al2023@latest
  subnetSelectorTerms:
    - tags: { "karpenter.sh/discovery": "p6-cluster" }
  securityGroupSelectorTerms:
    - tags: { "karpenter.sh/discovery": "p6-cluster" }
  blockDeviceMappings:                     # 멀티-GB 모델 이미지/가중치 캐시용
    - deviceName: /dev/xvda
      ebs: { volumeSize: 500Gi, volumeType: gp3, iops: 10000, deleteOnTermination: true }
  kubelet:
    maxPods: 64
  tags: { Project: P6, CostCenter: llm-serving }
---
# KEDA v2.21.0 — vLLM 대기 큐 깊이 기반 스케일링
# ⚠️ v2.21.0은 보안 필수 업그레이드: CVE-2026-77524 / GHSA-637c-6jxx-4rwm
#    (TriggerAuthentication 권한 상승 — service account token audience 강제)
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata: { name: vllm-pending-queue }
spec:
  scaleTargetRef: { name: vllm-p6-workload }
  pollingInterval: 10
  cooldownPeriod: 300
  minReplicaCount: 1                       # 추론 pod는 scale-to-zero 하지 않는다(모델 로드 수 분)
  maxReplicaCount: 8
  advanced:
    horizontalPodAutoscalerConfig:
      behavior:                            # 버스트에 빠르게, 축소는 보수적으로
        scaleUp:   { stabilizationWindowSeconds: 0 }
        scaleDown: { stabilizationWindowSeconds: 300 }
  triggers:
    - type: prometheus
      metricType: AverageValue
      metadata:
        serverAddress: http://prometheus.monitoring:9090
        query: sum(vllm:num_requests_waiting)
        threshold: "10"
        activationThreshold: "1"
```

### 매핑

<!-- CORRECTED 2026-10-03: (결함 7) Cilium v1.17은 EOL이다. Cilium은 최근 3 마이너만 유지하며
  2026-09-15 기준 활성 릴리스는 v1.20.2 / v1.19.8 / v1.18.14 이다.
  근거: P6_integration/research_v2_cilium_service_mesh.json
  (active_releases_as_of_2026_09_15, support_window: "Last three minor Cilium versions are maintained").
  또한 "OpenAI 호환 endpoint"를 KServe의 속성으로 적은 것을 vLLM 런타임의 속성으로 정정했다. -->

| P4 도구 | 버전 | vLLM 연동 | 비고 |
|---------|------|----------|------|
| KServe | **v0.21.0** | `LLMInferenceService` v1alpha2 + vLLM 런타임 | OpenAI 호환 표면은 **vLLM 런타임**이 제공 (KServe OIP v2 ≠ OpenAI) |
| llm-d | v0.10.0 | EPP(router-endpoint-picker) v0.11.0 | prefix-cache aware / predicted-latency 라우팅 |
| Karpenter | **v1.14.1** (LTS, `karpenter.sh/v1`) | NodePool + EC2NodeClass | GPU 노드 <60s, spot/on-demand 혼합, DRA 지원 |
| KEDA | **v2.21.0** | Prometheus scaler (queue depth) | ⚠️ CVE-2026-77524 보안 필수 업그레이드 |
| Cilium | **v1.20.2 / v1.19.8 / v1.18.14** | L7 policy (token-auth), WireGuard 암호화 | **사이드카 0** — GPU pod RAM을 KV 캐시에 양보 (v1.17은 EOL) |
| Argo Rollouts | v1.8 | canary 5→25→100% | RAGAS gate (LLMISvc `canaryTrafficPolicy`와 중복 선택) |
| Kubernetes | **v1.37** | — | v1.30~v1.33은 EOL |

---

## 6. P5 → P6 통합 (Streaming API)

P5의 FastAPI SSE/WebSocket 게이트웨이가 vLLM의 OpenAI 호환 streaming endpoint(`/v1/chat/completions` with `stream:true`) 위에 위치한다.

<!-- CORRECTED 2026-10-03: (결함 9) sse_starlette.sse.EventSourceResponse를 쓰고 있었으나
  FastAPI는 **0.135.0부터 `fastapi.sse.EventSourceResponse` / `ServerSentEvent`가 네이티브**이고
  Cache-Control: no-cache 와 X-Accel-Buffering: no 를 자동 설정한다(프록시 버퍼링 방지).
  근거: P5_streaming/research_fastapi_streaming.json
  ("FastAPI has first-class SSE support since 0.135.0 via fastapi.sse.EventSourceResponse and
  ServerSentEvent", "EventSourceResponse automatically sets Cache-Control: no-cache and
  X-Accel-Buffering: no"), 권장 핀: >=0.135.0, 최신 안정 0.141.1.
  또한 초판 스니펫에는 heartbeat(keepalive), Last-Event-ID 재개, 클라이언트 disconnect→업스트림 abort가
  전부 없었다. 세 가지를 추가했다. -->
<!-- CORRECTED 2026-10-03: (결함 6 / 실동작 결함) WebSocket 핸들러의 `async with sem:`이
  `while True: receive_json()` 루프 **전체**를 감싸고 있었다. 세마포어 슬롯이 "스트림 1회"가 아니라
  "연결 수명 전체"에 묶이므로, 1024명이 접속만 하고 아무 메시지도 보내지 않으면 세마포어가 완전히
  고갈되어 실제 생성 요청이 전부 차단된다. SSE 쪽처럼 **스트림 단위로 획득**하도록 수정했다. -->

```python
# p6/api/streaming_server.py
# FastAPI >= 0.135.0 (권장 0.141.1). sse-starlette는 더 이상 필요하지 않다.
import asyncio
import anyio
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Header
from fastapi.sse import EventSourceResponse, ServerSentEvent   # ← 네이티브 SSE

app = FastAPI(title="P6 Streaming Gateway")

# 동시 스트림 cap. 상한의 근거는 §8의 max_concurrency 공식에서 유도한다(임의의 1024가 아님).
MAX_CONCURRENT_STREAMS = 512
sem = asyncio.Semaphore(MAX_CONCURRENT_STREAMS)


@app.post("/v1/chat/stream")
async def chat_stream(
    req: ChatRequest,
    request: Request,
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
):
    # CORRECTED 2026-10-03: Last-Event-ID 재개 지원. 브라우저 EventSource는 끊기면 이 헤더로
    # 자동 재연결하므로, 서버가 무시하면 클라이언트가 처음부터 다시 받아 중복 토큰을 본다.
    resume_from = int(last_event_id) + 1 if last_event_id else 0

    async def token_generator():
        async with sem:                       # ← 스트림 단위 획득 (연결 단위가 아님)
            seq = 0
            upstream = vllm_client.stream(req, resume_from=resume_from)
            try:
                async for chunk in upstream:
                    # CORRECTED 2026-10-03: 클라이언트 disconnect → 업스트림 생성 취소.
                    # 없으면 끊긴 클라이언트의 요청이 GPU 슬롯과 KV 캐시를 계속 점유한다.
                    if await request.is_disconnected():
                        break
                    if seq < resume_from:     # 재개 구간 스킵
                        seq += 1
                        continue
                    safe = p5_redact(chunk.choices[0].delta.content or "")
                    yield ServerSentEvent(id=str(seq), event="token", data=safe)
                    seq += 1
                    # CORRECTED 2026-10-03: asyncio.sleep(0)은 취소 체크포인트가 아니다.
                    # anyio.sleep(0)은 취소 스코프를 확인하므로 이게 없으면 취소가 전달되지 않는다.
                    await anyio.sleep(0)
                yield ServerSentEvent(event="done", data="[DONE]")
            finally:
                # 정상/취소/예외 모두 여기를 지난다 → P3 observation 종료 1회 보장 (§4)
                await upstream.aclose()
                await observer.on_request_end()

    return EventSourceResponse(
        token_generator(),
        # CORRECTED 2026-10-03: heartbeat 추가. 유휴 15초 이상이면 중간 프록시/LB가 연결을 끊는다.
        ping=15,                              # 15초마다 `: ping` 코멘트 프레임
        ping_message_factory=lambda: ServerSentEvent(comment="keepalive"),
    )
    # Cache-Control: no-cache 와 X-Accel-Buffering: no 는 EventSourceResponse가 자동 설정한다.


@app.websocket("/v1/chat/ws")
async def chat_ws(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            msg = await ws.receive_json()
            # CORRECTED 2026-10-03: 세마포어 획득을 루프 **안쪽**(= 스트림 1회 단위)으로 이동.
            # 초판은 while 루프 전체를 감싸서 유휴 연결이 슬롯을 영구 점유했다.
            async with sem:
                upstream = vllm_client.stream(msg)
                try:
                    async for tok in upstream:
                        await ws.send_json({"t": p5_redact(tok)})
                        await anyio.sleep(0)
                    await ws.send_json({"done": True})
                finally:
                    await upstream.aclose()
                    await observer.on_request_end()
    except WebSocketDisconnect:
        pass                                  # 슬롯은 이미 async with 종료로 반납됨
```

### 매핑

| P5 컴포넌트 | 버전/API | P6 vLLM 연동 |
|------------|----------|--------------|
| FastAPI SSE | **0.141.1** (`fastapi.sse.EventSourceResponse`, 0.135.0+ 네이티브) | → vLLM `stream=true` |
| SSE heartbeat | `ping=15` | LB/프록시 유휴 타임아웃 방지 |
| SSE 재개 | `Last-Event-ID` 헤더 + `ServerSentEvent(id=...)` | 재연결 시 중복 토큰 방지 |
| 취소 전파 | `request.is_disconnected()` + `anyio.sleep(0)` | 끊긴 요청의 GPU 슬롯 즉시 회수 |
| WebSocket | `ws.send_json` (스트림 단위 세마포어) | 양방향 chat |
| `asyncio.Semaphore(512)` | **스트림 단위** 획득 | 근거는 §8 `max_concurrency` 공식 |
| PII redaction | 매 token 후처리 hook | — |
| Rate limiter | token-bucket per `api_key` | Envoy v1.39.1 L7에서 1차 차단 |

> ❌ **sse-starlette 불필요**: FastAPI 0.135.0+ 네이티브 SSE가 keepalive와 `X-Accel-Buffering: no`를 처리한다.
> sse-starlette는 순수 Starlette 앱이나 `shutdown_event` 같은 고급 기능이 필요할 때만 쓴다.

---

## 7. 독립 모듈 운영 (Independent Operation)

P1-P5 각각은 P6 없이 단독 실행 가능하며, 이는 마이크로서비스 원칙("smart endpoints, dumb pipes")과 12-Factor App disposability를 따른다.

| 모듈 | 단독 실행 진입점 | 산출물 |
|------|-----------------|--------|
| P1 | `python -m p1.quantize --model Qwen/Qwen3-8B --method fp8_e4m3` | `model-fp8/` (safetensors + compressed-tensors) |
| P2 | `python -m p2.bench --kernel triton_rotary --shape 1,4096` | latency JSON |
| P3 | `python -m p3.eval --dataset ragas_test --metrics faithfulness` | RAGAS report HTML |
| P4 | `kubectl apply -f p4/k8s/llm_inference_service.yaml` | K8s 리소스 |
| P5 | `uvicorn p5.server:app --port 9000` | FastAPI on :9000 |

---

### ADR-001: 모듈러 모놀리스 vs 계층 배포 — 모순 해소

<!-- CORRECTED 2026-10-03: (결함 11) 같은 폴더의 research_integrated_architecture.json은
  "MODULAR MONOLITH (Python 패키지 경계 + import-linter CI 강제), 추론 런타임만 외부 프로세스"를
  권고한다(monolith_vs_microservices.decision_rule, concrete_boundary_strategy,
  recommended_integration_pattern). 그런데 초판 §1 / §8 다이어그램은 Envoy → KServe Router → P5 →
  vLLM 을 **각각 별개 배포 티어**로 그려서 마이크로서비스처럼 읽혔다. 두 문서가 서로 모순이었다.
  아래 ADR로 화해시킨다: "모놀리스 = 게이트웨이 애플리케이션 1개(P1·P2·P3·P5 어댑터가 in-process
  Python 패키지), vLLM = 별도 프로세스, Envoy/KServe Router = 애플리케이션이 아닌 인프라 계층."
  또한 초판은 '독립성 보장'을 주장하면서 그것을 강제할 수단이 없었으므로 .importlinter 설정을 추가했다. -->

**상태**: 채택 (2026-10-03) · **대체**: 초판 §1/§8 다이어그램의 암묵적 마이크로서비스 해석

**맥락**
- `research_integrated_architecture.json`: 모듈 ≤ 6개 · 엔지니어 ≤ 5명 → **모듈러 모놀리스**. 추론(vLLM)만 별도 프로세스.
- 초판 다이어그램: Envoy → KServe Router → P5 → vLLM 을 4개 티어로 묘사 → 마이크로서비스로 오독 가능.

**결정**

| 계층 | 정체 | 배포 단위 | 비고 |
|------|------|-----------|------|
| Envoy v1.39.1 | **인프라** (데이터플레인 프록시) | Gateway API / Envoy Gateway | 우리가 쓰는 애플리케이션 코드가 아니다 |
| KServe Router + EPP | **인프라** (스케줄러/라우터) | LLMISvc `router.scheduler` | 역시 우리 코드가 아니다 |
| **P6 게이트웨이 앱** | **모듈러 모놀리스 (우리 코드 전부)** | **Docker 이미지 1개 / Deployment 1개** | `p1_*`, `p2_*`, `p3_*`, `p5_*` 어댑터가 모두 **in-process Python 패키지** |
| vLLM v0.30.0 | 추론 런타임 | **별도 프로세스/Pod** | GPU 소유 + 생애주기가 다름 → 유일한 정당한 프로세스 분리 |

즉 다이어그램의 박스 4개는 **4개 서비스가 아니라 2개 프로세스 + 2개 인프라 계층**이다.
우리가 작성·배포·테스트하는 애플리케이션은 **단 하나(P6 게이트웨이)** 이고, P1~P5는 그 안의 패키지 경계다.

**결과**
- 레포 1개 · CI 파이프라인 1개 · 통합 테스트 1세트 (research_integrated_architecture.json의 근거 그대로).
- P1~P5의 "독립 실행"은 *별도 배포*가 아니라 **별도 CLI 엔트리포인트**(위 표)로 달성된다.
- 모듈 간 결합은 런타임이 아니라 **CI의 import 린터**가 막는다 (아래).

**독립성 보장 원칙 (인터페이스 계약)**
- P1↔P2: 모델 아티팩트(safetensors / compressed-tensors) 파일 인터페이스만 공유, 코드 의존성 없음
- P2↔P3: OTel span attribute(`vllm.*`, `gen_ai.*`)만 공유
- P3↔P4: Langfuse API key / Prometheus 메트릭 이름만 공유
- P4↔P5: KServe HTTP endpoint(OpenAI 스키마)만 공유

### 독립성 강제: `.importlinter`

> 초판은 "코드 의존성 없음"을 선언만 했다. 선언은 리팩터링 한 번에 깨진다. 아래를 CI 필수 잡으로 둔다.
> `pip install import-linter` → `lint-imports --config .importlinter` (실패 시 머지 차단)

```ini
# .importlinter  (프로젝트 루트)
[importlinter]
root_packages =
    p1_quantization
    p2_gpuopt
    p3_rag_eval
    p4_mlops
    p5_streaming
    p6_gateway
include_external_packages = True

# (1) 계층 규칙: 위에 있는 패키지만 아래를 import할 수 있다.
#     p6_gateway(합성 루트)만 모든 모듈을 알고, 모듈끼리는 서로를 모른다.
[importlinter:contract:layers]
name = P6 composition root is the only integrator
type = layers
layers =
    p6_gateway
    p5_streaming
    p3_rag_eval
    p2_gpuopt
    p1_quantization
    p4_mlops

# (2) 형제 모듈 간 직접 import 전면 금지 (계층 규칙의 사각지대 차단)
[importlinter:contract:siblings]
name = P1-P5 are mutually independent
type = independence
modules =
    p1_quantization
    p2_gpuopt
    p3_rag_eval
    p4_mlops
    p5_streaming

# (3) 공개 표면 강제: 모듈 내부 모듈을 외부에서 직접 import 금지.
#     외부는 각 패키지의 최상위(__init__) 서비스 클래스만 본다.
[importlinter:contract:public-api]
name = Cross-module access only through public service surface
type = forbidden
source_modules =
    p6_gateway
forbidden_modules =
    p1_quantization.internal
    p2_gpuopt.kernels
    p3_rag_eval.internal
    p5_streaming.backpressure

# (4) GPU/추론 의존성이 비추론 모듈로 새지 않게 한다.
[importlinter:contract:no-vllm-leak]
name = Only p6_gateway and p2_gpuopt may import vllm/torch
type = forbidden
source_modules =
    p1_quantization
    p3_rag_eval
    p4_mlops
    p5_streaming
forbidden_modules =
    vllm
```

---

## 8. N-클라이언트 실시간 스트리밍 아키텍처

<!-- CORRECTED 2026-10-03: (결함 11) 이 다이어그램도 §1과 같은 방식으로 정정했다.
  "API pod → P5 Streaming Layer"가 별개 티어처럼 보였으나 둘은 동일 프로세스다(§7 ADR-001).
  또한 세마포어 상수 1024를 §8의 max_concurrency 유도값으로 대체했다. -->

```
   N Clients (접속 수 N과 **동시 생성 스트림 수**는 별개 — 혼동 금지)
       │   접속: Envoy/커널 소켓 한계
       │   동시 생성: §8 max_concurrency 공식이 상한
       ▼
 ┌─────────────────────────────────────────┐
 │ Envoy v1.39.1 Front Gateway             │
 │ • TLS termination (암호화: Cilium        │
 │   WireGuard/IPsec, 사이드카 0)           │
 │ • HTTP/2 multiplexing                   │
 │ • WebSocket upgrade                     │
 │ • Per-IP token bucket (100 rps)         │
 │ • MCP 필터 / OpenAI·Anthropic JSON 파서  │
 │ • /metrics → Prometheus v3.15.0         │
 └────────────────────┬────────────────────┘
                      │
            ┌─────────┼─────────┐
            ▼         ▼         ▼
        ┌──────┐  ┌──────┐  ┌──────┐
        │ GW₁  │  │ GW₂  │  │ GW₃  │  ← P6 게이트웨이 앱 pod
        │ pod  │  │ pod  │  │ pod  │     (KServe LLMISvc router + EPP가 선택)
        └──┬───┘  └──┬───┘  └──┬───┘
           └─────────┼─────────┘
                     ▼ (동일 pod 내 in-process — 별도 티어 아님, §7 ADR-001)
            ┌─────────────────────┐
            │  P5 Streaming Layer │ ← asyncio.Semaphore(N)
            │  FastAPI + SSE/WS   │   N = kv_max × 0.25~0.5 (§8 공식)
            └──────────┬──────────┘
                       ▼
            ┌─────────────────────┐
            │ vLLM v0.30.0 Engine │ ← continuous batching
            │  ┌───────────────┐  │   PagedAttention (block=16)
            │  │ P1 FP8 model  │  │   FlashInfer v0.7.0 backend
            │  │ (H100: E4M3)  │  │   CUDA Graphs
            │  │ Triton fused  │  │   NVFP4는 Blackwell 전용 (§2)
            │  └───────────────┘  │
            └──────────┬──────────┘
                       ▼
            ┌─────────────────────┐
            │ Observability Sink  │
            │ OTel→Tempo          │
            │ Prom→Mimir          │
            │ Loki→Grafana        │
            │ Langfuse v4.47.0 UI │
            └─────────────────────┘
```

<!-- CORRECTED 2026-10-03: (결함 1 + 추가 지적) 초판 처리량 목표는 (a) "Qwen3-8B NVFP4 / H100"이라는
  불가능한 조합이었고, (b) 전제 없이 리서치 SLO보다 훨씬 공격적인 숫자였으며, (c) 12,000 tok/s는
  리서치의 실측 레인지와 비교하면 과도하게 낙관적이었다. 구체적으로:
   - research_load_testing.json ttft.slo_targets_2026.interactive_chat = "P50 < 300ms, P95 < 800ms,
     P99 < 1500ms" → 초판 "TTFT p50 < 80ms"는 리서치 기준의 약 1/4.
   - research_load_testing.json itl.slo_targets_2026.interactive_chat = "P50 < 30ms, P95 < 80ms,
     P99 < 200ms" → 초판 "ITL p99 < 35ms"는 리서치 P99 기준(200ms)의 1/6이고 리서치 P50(30ms)보다도
     타이트하다. p99가 p50보다 빠를 수는 없다.
   - research_load_testing.json throughput_metrics.typical_values_2026.small_7b_model =
     "500-2000 tok/s aggregate on single H100" → 2×H100 상한은 선형 스케일 가정에서도 ~4,000 tok/s.
     초판 12,000 tok/s는 약 3~6배 낙관.
   - 동시 스트림 1024/pod은 근거 없는 상수였다. 리서치의 공식
     max_concurrency = kv_cache_tokens / max_model_len 으로 유도해야 한다.
  → 아래에 전제를 명시하고 수치를 리서치 기반으로 하향, 동시성 상한에 유도 근거를 붙였다. -->

### 처리량 목표 (교정판)

**전제 — 이 숫자들은 아래 조건이 전부 성립할 때만 유효하다**

| 전제 | 값 | 미충족 시 영향 |
|------|-----|---------------|
| GPU | H100 80GB × 2 (TP=2) | — |
| 모델 | **Qwen3-8B, FP8(E4M3)** (NVFP4 아님 — §2) | NVFP4를 H100에서 요구하면 **기동 실패** |
| KV 캐시 | `kv_cache_dtype=fp8` | FP16 캐시면 동시성 절반 |
| 프롬프트 길이 | **짧음 (≤512 tok)** | 긴 프롬프트는 prefill이 O(n²) → TTFT 급등 |
| Prefix 캐시 | **히트 가정** (멀티턴/시스템 프롬프트 공유) | 콜드 프리픽스면 TTFT 2~3배 |
| 배칭 | continuous batching 활성 | 비활성 시 처리량 급락 |
| 동시성 | **고동시성 포화 상태** | 저동시성에서는 aggregate tok/s가 낮게 측정됨 |
| 측정 위치 | 로드 제너레이터를 **같은 AZ**에 배치 | 리전 간이면 네트워크 RTT가 TTFT를 지배 |

**목표치 (리서치 SLO 기준에 정렬, 하향 교정)**

| 지표 | 초판 (근거 없음) | **교정판** | 근거 |
|------|------------------|-----------|------|
| TTFT p50 | <80ms | **<200ms** | 리서치 대화형 기준 P50<300ms보다 공격적이되 달성 가능한 범위 |
| TTFT p95 | — | **<600ms** | 리서치 P95<800ms |
| TTFT p99 | <250ms | **<1200ms** | 리서치 P99<1500ms |
| ITL p50 | — | **<25ms** | 리서치 P50<30ms |
| ITL p95 | — | **<70ms** | 리서치 P95<80ms |
| ITL p99 | <35ms (p50보다 타이트 — 불가능) | **<180ms** | 리서치 P99<200ms |
| 집계 처리량 | ~12,000 tok/s | **2,500~4,000 tok/s** (출력 토큰) | 리서치 "7B 단일 H100 500~2000 tok/s" × 2 GPU |
| 동시 스트림 | 1024 / pod (상수) | **아래 공식으로 유도** | — |

> ⚠️ 12,000 tok/s를 꼭 주장하려면 **총 토큰 처리량(input+output)** 이고 **긴 프롬프트 + prefix 캐시 히트**라는
> 전제를 함께 적어야 한다. 출력 토큰 처리량으로 12,000 tok/s는 2×H100 + 8B 모델에서 방어 불가능하다.

### 동시성 상한의 유도 (임의의 1024를 쓰지 말 것)

```
max_concurrency = kv_cache_tokens / max_model_len
```

vLLM은 기동 로그에 이 값을 직접 출력한다. 리서치가 기록한 실제 예시:

```
GPU KV cache size: 15,728,640 tokens
Maximum concurrency for 8,192 tokens per request: 1920
```
→ 15,728,640 / 8,192 = **1,920**

**따라서 운영 규칙**:
1. 배포 대상 GPU에서 vLLM을 띄워 **기동 로그의 숫자를 읽는다** (추측 금지).
2. `max_model_len`을 줄이면 동시성이 비례해 늘어난다 (8192 → 4096이면 3,840).
3. 게이트웨이 세마포어(§6)는 이 값의 **25~50%** 로 둔다. 100%로 두면 vLLM이 선점(preemption)에
   들어가 ITL p99가 무너진다. 위 예시(1,920)에서 `MAX_CONCURRENT_STREAMS = 512`는 약 27%다.
4. KV 캐시 토큰 수는 `gpu_memory_utilization`, 모델 가중치 크기, `kv_cache_dtype`에 따라 달라지므로
   **포맷을 바꾸면(FP8→FP16) 반드시 재측정**한다.

---

## N-1. 통합 코드 예시

> ### ⚠️ 이 블록은 **설계 스캐폴드이며 실행 검증되지 않았다**
>
> <!-- CORRECTED 2026-10-03: (결함 10) 아래 코드는 p1_quantization / p2_gpu_opt / p3_eval / p4_mlops /
>   p5_streaming 등 **아직 존재하지 않는 15개 내부 패키지**를 import한다. 설계 문서로서 모듈 경계와
>   조립 순서를 보여주는 목적에는 유효하지만, "구현 가능"의 증거가 아니다. 오해를 막기 위해 명시한다. -->
>
> - `p1_quantization`, `p2_gpu_opt`, `p2_gpu_opt.kernels`, `p3_eval`, `p4_mlops`,
>   `p5_streaming`, `p5_streaming.backpressure` 및 그 하위 심볼
>   (`load_quantized_model`, `TritonRotaryRMSNorm`, `FlashInferBackend`, `LangfuseObserver`,
>   `RagasBatchEvaluator`, `KserveDeployment`, `KarpenterNodePool`, `KedaScaler`,
>   `FastAPIStreamingServer`, `PIIRedactor`, `RateLimiter`, `AsyncSemaphoreBackpressure`,
>   `rms_norm_fused`, `rotary_embedding_kernel`)
>   **= 전부 아직 작성되지 않은 가상 API다.** 패키지명은 §7 ADR-001의 모듈 경계와 `.importlinter`
>   `root_packages`에 맞춰 표기한 것일 뿐, 설치 가능한 배포물이 아니다.
> - 실제로 동작이 검증된 것은 `vllm`, `fastapi`, `langfuse`, `ragas`, `openinference` 등
>   **외부 공개 패키지 호출부뿐**이며, 이 문서는 그중 어느 것도 실행해 보지 않았다.
> - 이 스니펫은 **컴파일/실행되지 않는다.** P6 구현 착수 시 각 패키지를 실제로 만들고,
>   §N-2 검증 체크리스트를 통과시킨 뒤에야 "구현 가능"이라고 말할 수 있다.

```python
# p6/main.py — P1-P5 통합 진입점 (composition root)
# ⚠️ SCAFFOLD ONLY — NOT EXECUTED, NOT VERIFIED. 아래 p*_ 패키지는 아직 존재하지 않는다.
import asyncio
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI

# === P1: 양자화 모델 로더 ===            (가상 패키지)
from p1_quantization import load_quantized_model

# === P2: GPU 최적화 백엔드 ===           (가상 패키지)
from p2_gpuopt import P2TritonAttentionBackend
from p2_gpuopt.kernels import rms_norm_fused, rotary_embedding_kernel

# === P3: 평가 + 옵저버빌리티 ===         (가상 패키지 + 실존 외부 패키지)
from p3_rag_eval import LangfuseObserver, RagasBatchEvaluator
from openinference.instrumentation.vllm import VLLMInstrumentor

# === P4: MLOps / K8s 헬퍼 ===            (가상 패키지)
from p4_mlops import LLMISvcHealth

# === P5: 스트리밍 API ===                (가상 패키지)
from p5_streaming import FastAPIStreamingServer, PIIRedactor, RateLimiter
from p5_streaming.backpressure import AsyncSemaphoreBackpressure

# === vLLM v0.30.0 ===                     (실존)
from vllm import AsyncLLMEngine, AsyncEngineArgs


@asynccontextmanager
async def lifespan(app):
    # 1) P1: 양자화 모델 로드
    # CORRECTED 2026-10-03: nvfp4 → fp8. 이 문서의 성능 목표는 H100 80GB×2 기준이고
    # NVFP4는 Blackwell(SM100/103/120) 전용이므로 H100에서는 쓸 수 없다 (§2).
    engine_args = AsyncEngineArgs(
        model="oci://bucket/qwen3-8b-fp8",        # P1 산출물 (H100: FP8 E4M3)
        quantization="fp8",                       # Blackwell이면 "nvfp4"
        kv_cache_dtype="fp8",
        tensor_parallel_size=2,
        max_model_len=8192,
        block_size=16,
        enforce_eager=False,                      # CUDA Graphs
    )
    engine = AsyncLLMEngine.from_engine_args(engine_args)

    # 2) P2: 어텐션 백엔드는 **환경변수로 선택**한다 (생성자 인자 아님 — §3 결함 5 참조).
    #    VLLM_ATTENTION_BACKEND=FLASHINFER  또는  P2_TRITON (커스텀 백엔드 등록 시)
    #    Triton 융합 커널은 custom op 치환 + torch.compile 패스로 들어간다 (§3).
    assert "VLLM_ATTENTION_BACKEND" in os.environ, "set VLLM_ATTENTION_BACKEND before engine init"

    # 3) P3: Langfuse v4(SDK 4.15.6) 옵저버 + RAGAS v0.4.3 배치 평가
    VLLMInstrumentor().instrument()               # OpenTelemetry 자동
    observer = LangfuseObserver()                 # get_client() 기반 (§4)
    ragas = RagasBatchEvaluator(batch_size=100, every_sec=300)

    # 4) P4: KServe LLMISvc 헬스 핸들러 등록 (pod runtime)
    health = LLMISvcHealth(name="vllm-p6")
    health.register_startup(lambda: engine.check_health())    # 모델 로드 수 분 → startupProbe
    health.register_readiness(lambda: engine.check_health())
    health.register_liveness(lambda: True)                    # in-process only

    # 5) P5: 스트리밍 게이트웨이 + 백프레셔
    # CORRECTED 2026-10-03: max_concurrent를 상수 1024에서, vLLM 기동 로그의
    # max_concurrency(= kv_cache_tokens / max_model_len)의 25~50%로 유도하도록 변경 (§8).
    kv_max = await engine.get_max_concurrency()   # 가상 API — 실제로는 기동 로그/메트릭에서 읽는다
    backpressure = AsyncSemaphoreBackpressure(max_concurrent=int(kv_max * 0.27))
    redactor = PIIRedactor(patterns=["email", "ssn", "kr-rrn"])
    limiter = RateLimiter(rps=100, burst=200)
    app.state.streaming = FastAPIStreamingServer(
        engine=engine, backpressure=backpressure,
        redactor=redactor, limiter=limiter, observer=observer,
    )

    # 6) 백그라운드 RAGAS evaluator
    task = asyncio.create_task(ragas.run_forever())

    yield

    task.cancel()
    await engine.shutdown()


app = FastAPI(title="P6 Integrated LLM Serving", lifespan=lifespan)
app.include_router(chat_router)                  # P5 SSE/WS endpoints
```

---

## N-2. 검증 체크리스트

<!-- CORRECTED 2026-10-03: (결함 8) 초판은 `wrk -t 8 -c 1024 -d 60s`로 동시 스트림을 검증한다고 했으나
  wrk는 **SSE 토큰 레벨 메트릭(TTFT/ITL/TPOT, 출력 토큰 처리량)을 전혀 산출하지 못한다**. HTTP 응답
  완료 시각까지의 레이턴시만 본다. 같은 P6 폴더의 research_load_testing.json이 이미 올바른 도구를
  조사해 뒀는데도 참조하지 않은 것이 이 결함의 본질이다. 해당 리서치의 결론:
   - load_tools.llm_native.vllm_bench_serve: TTFT/TPOT/ITL의 Mean/Median/P99와 output/total token
     throughput을 네이티브로 출력. `--dataset-name sharegpt|burstgpt|...`
   - load_tools.llm_native.guidellm: profiles = synchronous/concurrent/throughput/constant/poisson/
     **sweep**, 전체 TTFT/ITL 분포, HDR 히스토그램, html/json/csv 출력
   - concurrent_simulation.burstiness_modeling: `--burstiness`는 Gamma shape이고 CV = 1/√burstiness
     (0.1→CV 3.16 스트레스, 1.0→CV 1.0 Poisson, 5.0→CV 0.45 균일)
   - stress_testing.ramp_up_strategies: `vllm bench serve --ramp-up-strategy linear|exponential
     --ramp-up-start-rps --ramp-up-end-rps`, `guidellm run --profile kind=sweep`으로 knee of curve 자동 탐색
   - ttft.isolation_strategy: `--probe-request-rate`로 경량 프로브를 주입해 간섭 측정
   - load_tools summary: Locust/k6/JMeter/Vegeta/wrk 같은 범용 도구는 토큰 레벨 메트릭을 얻으려면
     SSE 파싱을 직접 구현해야 한다.
  → 체크리스트를 이 도구들로 교체했다. -->

| 항목 | 검증 방법 | 합격 기준 |
|------|----------|----------|
| P1 → vLLM 로드 | `vllm bench serve --backend vllm --model <uri> --dataset-name sharegpt --num-prompts 500` | 기동 성공 + TTFT p99 <1200ms (§8) |
| P1 포맷 게이트 | H100에서 `--quantization nvfp4` 실행 | **즉시 실패해야 정상** (§2의 `_assert_format_supported`) |
| P2 FlashInfer 활성 | `VLLM_ATTENTION_BACKEND=FLASHINFER` + 기동 로그 | "Using FlashInfer" |
| P2 커널 치환 무결성 | `temperature=0`·동일 seed로 기본 빌드 vs P2 빌드 logits L2 비교 | L2 < 1e-2 (≥1e-2면 §3의 "이중 적용") |
| P3 Langfuse 트레이스 | Langfuse UI observation 존재 + 미종료 span 0건 | trace_rate = 1.0, **dangling span = 0** |
| P3 span 종료 1회 | 스트림 중간 강제 disconnect 후 observation 상태 확인 | 종료 플래그 1회, 중복 end 0건 (§4 결함 4) |
| P4 LLMISvc rollout | `kubectl get llmisvc vllm-p6 -o yaml` | `Ready=True`, canary 10%에서 503 = 0 |
| P4 Karpenter 프로비저닝 | GPU pod pending → NodeClaim 생성까지 측정 | **<60s** (CAS 3~5분 대비) |
| **P5 동시 스트림 (교체)** | `vllm bench serve --max-concurrency 512 --burstiness 1.0 --num-prompts 5000` | error_rate <0.1%, ITL p95 <70ms |
| **P5 버스트 내성 (신규)** | `vllm bench serve --burstiness 0.1` (CV=3.16, 스트레스) | 큐 성장 후 복구, OOM 0건 |
| **P5 knee of curve (신규)** | `guidellm run --profile kind=sweep --target http://gw/v1` | SLO 충족 최대 동시성 식별 → §6 세마포어 값의 근거로 사용 |
| **P5 램프업 (신규)** | `vllm bench serve --ramp-up-strategy exponential --ramp-up-start-rps 1 --ramp-up-end-rps 1000` | graceful degradation (타임아웃 반환, 크래시 아님) |
| **P5 간섭 측정 (신규)** | `vllm bench serve --probe-request-rate 1` (중부하 중 경량 프로브) | 프로브 TTFT p95 열화 <2× |
| **P5 현실 트래픽 (신규)** | `vllm bench serve --dataset-name burstgpt` (Azure OpenAI 실트레이스) | SLO 유지 |
| **P5 SSE 적합성 (신규)** | `curl -N` + heartbeat/`Last-Event-ID` 재개 수동 검증 | `: keepalive` 수신, 재연결 시 중복 토큰 0 |
| **P5 취소 (신규)** | 스트림 중간 클라이언트 종료 후 `vllm:num_requests_running` 관찰 | 슬롯 즉시 회수 (orphan 0) |
| P5 세마포어 고갈 회귀 | WS 1024개 접속 후 **메시지 미전송** 유지 → 1건 생성 요청 | 즉시 응답 (§6 결함 6 회귀 테스트) |
| 소크 테스트 | knee 동시성에서 1~24시간 유지 | 메모리 누수·KV 캐시 단편화 없음 |
| 독립 운영 | `python -m p1.quantize` 단독 실행 | exit 0 |
| 모듈 경계 강제 | `lint-imports --config .importlinter` | 위반 0건 (§7) |

### ❌ 쓰지 말 것

| 도구 | 이유 |
|------|------|
| `wrk` | SSE 토큰 레벨 메트릭 불가. TTFT/ITL/TPOT를 산출하지 못한다. |
| Locust / k6 / JMeter / Vegeta | 범용 HTTP 도구. 토큰 메트릭을 얻으려면 SSE 파서를 직접 구현해야 하고, 그 구현 자체가 검증 대상이 된다. |

### 측정 함정 (리서치 anti_patterns)

- **Coordinated Omission**: 느린 응답을 기다리며 제너레이터가 멈추면 tail latency가 과소 보고된다. open-loop arrival을 쓴다.
- **Prefix-cache 오염**: 같은 서버에 반복 벤치하면 prefix 캐시 히트로 처리량이 부풀려진다. 서버 재시작 또는 `--seed` 변경.
- **Cold-start 오염**: 첫 10~30초는 JIT 컴파일·CUDA 오토튠·가중치 로드가 섞인다. GuideLLM `warmup=0.1` 또는 초기 샘플 폐기.
- **단일 워크로드**: 하나의 프롬프트 형태만 테스트하면 prefill-heavy / decode-heavy 영역을 놓친다. BurstGPT 사용.

---

**참조 문서**
- P1: `P1_quantization/` (llama.cpp, llm-compressor 0.14.0, FP8/AWQ/compressed-tensors, NVFP4=Blackwell 전용)
- P2: `P2_gpu_optimization/` (Triton 3.8, FlashInfer v0.7.0, CUDA 13.x)
- P3: `P3_evaluation/` (RAGAS v0.4.3, Langfuse app v4.47.0 / SDK 4.15.6)
- P4: `P4_mlops/` (KServe v0.21.0 `LLMInferenceService` v1alpha2, Karpenter v1.14.1, KEDA v2.21.0)
- P5: `P5_streaming/` (FastAPI 0.141.1 네이티브 SSE)
- v2 정밀 버전: `P6_integration/research_v2_precise_versions_2026.json`
- 서비스메시: `P6_integration/research_v2_cilium_service_mesh.json` (Cilium v1.18~v1.20, 사이드카 0)
- 부하 테스트: `P6_integration/research_load_testing.json` (`vllm bench serve` / GuideLLM / BurstGPT)
- Karpenter v1 / eBPF: `P6_integration/research_v3_quantconfig_karpenter_ebpf.json`
- KServe LLMISvc: `P4_mlops/research_v2_kserve_llmd.json`
- 정정 권위: 루트 `ERRATA_V4_1.md`
