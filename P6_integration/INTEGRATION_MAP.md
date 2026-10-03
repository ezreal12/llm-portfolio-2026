# 시스템 통합 매핑 (P1↔P2↔P3↔P4↔P5↔P6)

> **버전**: 2026-09-29 · **대상 스택**: vLLM v0.30.0 · KServe v0.21.0 · FlashInfer v0.7.0 · Langfuse v4.47+ · Envoy v1.39.1
> **목적**: 6개 프로젝트 모듈을 단일 N-클라이언트 실시간 스트리밍 LLM 서빙 플랫폼으로 통합하는 매핑 문서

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
 │                          │   (HTTPRoute + ScaledObj)│                  │
 │                          └────────────┬────────────┘                  │
 │                                       ▼                               │
 │                          ┌─────────────────────────┐                  │
 │                          │   P5 Streaming Layer    │ ◄── FastAPI SSE/WS
 │                          │  (asyncio backpressure) │                  │
 │                          └────────────┬────────────┘                  │
 │                                       ▼                               │
 │   ┌────────────────────────────────────────────────────────────────┐  │
 │   │              P6 vLLM v0.30.0 Inference Engine                  │  │
 │   │  ┌─────────────────┐ ┌──────────────────┐ ┌────────────────┐  │  │
 │   │  │ P1 Quantized    │ │ P2 GPU Opt       │ │ P3 Observability│ │  │
 │   │  │ GGUF/AWQ/NVFP4  │ │ Triton+FlashInfer│ │ Langfuse+OTel  │  │  │
 │   │  │ model loader    │ │ attention kernel │ │ RAGAS triggers  │  │  │
 │   │  └─────────────────┘ └──────────────────┘ └────────────────┘  │  │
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

P6는 **어댑터 계층** 역할만 수행한다 — 각 P1-P5 모듈은 자체 CLI/SDK로 독립 실행 가능하며, P6는 이들을 vLLM과 OpenTelemetry/OpenInference 컨텍스트 안에서 glue 한다.

---

## 2. P1 → P6 통합 (Quantization)

### 데이터 흐름
1. P1이 HF 모델을 받아 **GGUF Q4_K_M / AWQ / NVFP4** 산출물 생성
2. 산출물을 S3/OCI 호환 오브젝트 스토리지(PVC + s3-csi)에 업로드
3. P6 vLLM이 `--model <uri>` 플래그로 자동 로드 (vLLM v0.30.0 native AWQ/NVFP4 지원)

### 코드 스니펫

```python
# p6/loaders/quantized_loader.py
from vllm import LLM, SamplingParams

def load_from_p1(model_uri: str, quantization: str = "nvfp4"):
    """P1 양자화 산출물을 vLLM v0.30.0 으로 로드.
    vLLM v0.30.0 NVFP4 엔진: --quantization nvfp4 (Blackwell 필수)."""
    return LLM(
        model=model_uri,
        quantization=quantization,         # "gguf" | "awq" | "nvfp4" | "fp8"
        kv_cache_dtype="fp8",              # PagedAttention + FlashInfer 조합
        max_model_len=8192,
        tensor_parallel_size=2,
        enforce_eager=False,               # CUDA Graphs 활성
        trust_remote_code=True,
    )
```

### 매핑 테이블

| P1 산출물 | vLLM `--quantization` | GPU 메모리 (7B 기준) | 품질 손실 |
|-----------|----------------------|---------------------|----------|
| GGUF Q4_K_M | `gguf` | ~5.5 GB | <1.0 PPL |
| AWQ INT4 | `awq` | ~6.0 GB | <0.5 PPL |
| NVFP4 (B100) | `nvfp4` | ~4.5 GB | <0.3 PPL |
| BitsAndBytes NF4 | `bitsandbytes` | ~6.5 GB | <0.7 PPL |

---

## 3. P2 → P6 통합 (GPU Optimization)

P2의 Triton 커널과 FlashInfer 어텐션은 vLLM v0.30.0의 **AttentionBackend 플러그인 인터페이스**를 통해 직접 주입된다.

### 통합 포인트

```python
# p6/runtime/attention_backend.py
import torch
from vllm.attention.backends.flashinfer import FlashInferAttentionBackend
from p2.triton_kernels import rotary_embedding_kernel, rms_norm_fused

class P6HybridAttention:
    """P2 Triton rotary/rmsnorm + FlashInfer v0.7.0 attention."""

    def __init__(self, model):
        self.backend = FlashInferAttentionBackend(
            version="0.7.0",
            page_size=16,                    # PagedAttention 페이지 크기
            use_tensor_cores=True,
        )
        model.register_forward_pre_hook(self._apply_triton_pre)
        model.register_forward_hook(self._capture_flashinfer_post)

    def _apply_triton_pre(self, module, inputs):
        # P2 Triton 융합 커널: rotary + rmsnorm + quant in-place
        hidden, pos_ids = inputs
        rms_norm_fused(hidden)
        rotary_embedding_kernel(hidden, pos_ids)
        return (hidden,)

    def _capture_flashinfer_post(self, module, inputs, output):
        # FlashInfer v0.7.0 페이지드 KV 캐시 기록
        return self.backend.step(output)
```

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
P3의 Langfuse v4.47+ 와 OpenLLMetry(OpenInference) v0.40+ SDK가 vLLM 내부 콜백 훅에 바인딩되고, RAGAS 0.2+ 가 주기적 batch evaluation을 trigger한다.

```python
# p6/observability/langfuse_hook.py
from langfuse import Langfuse
from openinference.instrumentation.vllm import VLLMInstrumentor
from ragas import evaluate
from ragas.metrics import faithfulness, context_relevancy

langfuse = Langfuse(public_key="pk-lf-...", secret_key="sk-lf-...")
VLLMInstrumentor().instrument()   # OpenTelemetry 자동 계측

class P3Observer:
    def __init__(self):
        self.langfuse = langfuse
        self.trace = None

    async def on_request_start(self, request_id, prompt):
        self.trace = self.langfuse.trace(
            name="vllm.generate",
            id=request_id,
            metadata={"model": "qwen3-8b-nvfp4"},
        )
        self.span = self.trace.span(name="prefill", input={"prompt": prompt})

    async def on_token(self, token: str):
        # SSE 청크 단위 Langfuse 토큰 스트리밍 span 업데이트
        self.span.end(output={"completion": self.span.output.get("text", "") + token})

    async def on_request_end(self, trace_data):
        # 비동기 RAGAS 트리거 (배치 100건마다 1회)
        if self._batch_full():
            await self._run_ragas_batch(trace_data)

    async def _run_ragas_batch(self, samples):
        result = evaluate(
            samples,
            metrics=[faithfulness, context_relevancy],
            llm="gpt-4o-judge",   # LLM-as-judge
        )
        self.langfuse.score(trace_id=samples[0]["trace_id"],
                            name="ragas.faithfulness", value=result["faithfulness"])
```

### 매핑

| P3 컴포넌트 | vLLM 통합 지점 | 트리거 |
|------------|---------------|--------|
| Langfuse v4.47+ | `VLLMInstrumentor` | 매 요청 |
| OpenLLMetry OTel | OTel Collector (OTLP gRPC :4317) | 매 span |
| RAGAS 0.2+ | batch scheduler (cron 5m) | 100 req / 5min |
| LM Eval Harness | KServe canary (10% 트래픽) | release gate |

---

## 5. P4 → P6 통합 (MLOps / K8s Deployment)

P4는 KServe v0.21.0 InferenceService CRD로 vLLM을 패키징하고, Karpenter v1.3+ / KEDA v2.16+ 으로 GPU 오토스케일링한다.

```yaml
# p6/k8s/inference_service.yaml
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: vllm-p6
  annotations:
    autoscaling.knative.dev/metric: "concurrency"
    autoscaling.knative.dev/target: "32"
spec:
  predictor:
    model:
      modelFormat:
        name: vllm
      runtime: kserve-vllm
      protocolVersion: v2
      resources:
        limits:
          nvidia.com/gpu: "2"
          nvidia.com/gpu.product: NVIDIA-H100-80GB-HBM3
      env:
      - name: VLLM_ATTENTION_BACKEND
        value: FLASHINFER
      - name: VLLM_KV_CACHE_DTYPE
        value: fp8
      - name: LANGFUSE_PUBLIC_KEY
        valueFrom: { secretKeyRef: { name: langfuse, key: pk } }
---
# Karpenter NodePool: GPU 노드 즉시 프로비저닝
apiVersion: karpenter.sh/v1beta1
kind: NodePool
metadata: { name: gpu-inference }
spec:
  template:
    spec:
      requirements:
      - key: karpenter.sh/capacity-type
        operator: In
        values: ["on-demand", "spot"]
      - key: nvidia.com/gpu.product
        operator: In
        values: ["NVIDIA-H100-80GB-HBM3", "NVIDIA-B100-192GB"]
      nodeClassRef: { name: gpu-nc }
---
# KEDA ScaledObject: Langfuse 큐 깊이 기반 스케일링
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata: { name: vllm-pending-queue }
spec:
  scaleTargetRef: { name: vllm-p6-predictor }
  triggers:
  - type: prometheus
    metadata:
      serverAddress: http://prometheus.monitoring:9090
      query: |
        sum(rate(vllm:num_requests_waiting[2m]))
      threshold: "10"
```

### 매핑

| P4 도구 | vLLM 연동 | 비고 |
|---------|----------|------|
| KServe v0.21.0 | InferenceService CRD + vLLM runtime | OpenAI 호환 endpoint |
| Karpenter v1.3+ | NodePool + GPU EC2NodeClass | spot/on-demand 혼합 |
| KEDA v2.16+ | Prometheus scaler (queue depth) | TTFT 가드 |
| Cilium v1.17 | L7 policy (token-auth) | mTLS 자동 |
| Argo Rollouts v1.8 | canary 5→25→100% | RAGAS gate |

---

## 6. P5 → P6 통합 (Streaming API)

P5의 FastAPI SSE/WebSocket 게이트웨이가 vLLM의 OpenAI 호환 streaming endpoint(`/v1/chat/completions` with `stream:true`) 위에 위치한다.

```python
# p6/api/streaming_server.py
import asyncio
from fastapi import FastAPI, WebSocket, Depends
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

app = FastAPI(title="P6 Streaming Gateway")
sem = asyncio.Semaphore(1024)            # asyncio backpressure

@app.post("/v1/chat/stream")
async def chat_stream(req: ChatRequest):
    async def token_generator():
        async with sem:                  # 1024 동시 스트림 cap
            async for chunk in vllm_client.stream(req):
                # P5 token-level PII redaction
                safe = p5_redact(chunk.choices[0].delta.content or "")
                yield {"event": "token", "data": safe}
                await asyncio.sleep(0)   # 양보
    return EventSourceResponse(token_generator())

@app.websocket("/v1/chat/ws")
async def chat_ws(ws: WebSocket):
    await ws.accept()
    async with sem:
        while True:
            msg = await ws.receive_json()
            async for tok in vllm_client.stream(msg):
                await ws.send_json({"t": tok})
```

### 매핑

| P5 컴포넌트 | P6 vLLM 연동 |
|------------|--------------|
| FastAPI SSE | `EventSourceResponse` → vLLM `stream=true` |
| WebSocket | `ws.send_json` → vLLM chunked HTTP/2 |
| asyncio.Semaphore(1024) | 동시 스트림 cap → 1024 KV-cache slots |
| PII redaction | 매 token 후처리 hook |
| Rate limiter | token-bucket per `api_key` |

---

## 7. 독립 모듈 운영 (Independent Operation)

P1-P5 각각은 P6 없이 단독 실행 가능하며, 이는 마이크로서비스 원칙("smart endpoints, dumb pipes")과 12-Factor App disposability를 따른다.

| 모듈 | 단독 실행 진입점 | 산출물 |
|------|-----------------|--------|
| P1 | `python -m p1.quantize --model Qwen/Qwen2.5-7B-Instruct --method gguf_q4_k_m` | `model-q4_k_m.gguf` |
| P2 | `python -m p2.bench --kernel triton_rotary --shape (1,4096)` | latency JSON |
| P3 | `python -m p3.eval --dataset ragas_test --metrics faithfulness` | RAGAS report HTML |
| P4 | `kubectl apply -f p4/k8s/inference_service.yaml` | K8s 리소스 |
| P5 | `uvicorn p5.server:app --port 9000` | FastAPI on :9000 |

**독립성 보장 원칙**
- P1↔P2: 모델 파일(`.gguf`) 인터페이스만 공유, 코드 의존성 없음
- P2↔P3: OTel span attribute(`vllm.*`)만 공유
- P3↔P4: Langfuse API key만 공유
- P4↔P5: KServe HTTP endpoint만 공유

---

## 8. N-클라이언트 실시간 스트리밍 아키텍처

```
   N Clients (N ≤ 4096, gateway cap)
       │
       ▼
 ┌─────────────────────────────────────────┐
 │ Envoy v1.39.1 Front Gateway             │
 │ • TLS termination (mTLS via Cilium)     │
 │ • HTTP/2 multiplexing                   │
 │ • WebSocket upgrade                     │
 │ • Per-IP token bucket (100 rps)         │
 │ • /metrics → Prometheus                 │
 └────────────────────┬────────────────────┘
                      │
            ┌─────────┼─────────┐
            ▼         ▼         ▼
        ┌──────┐  ┌──────┐  ┌──────┐
        │ API₁ │  │ API₂ │  │ API₃ │  ← KServe v0.21.0 Router
        │ pod  │  │ pod  │  │ pod  │     (Envoy filter chain)
        └──┬───┘  └──┬───┘  └──┬───┘
           └─────────┼─────────┘
                     ▼
            ┌─────────────────────┐
            │  P5 Streaming Layer │ ← asyncio.Semaphore(1024)
            │  FastAPI + SSE/WS   │   backpressure
            └──────────┬──────────┘
                       ▼
            ┌─────────────────────┐
            │ vLLM v0.30.0 Engine │ ← continuous batching
            │  ┌───────────────┐  │   PagedAttention (block=16)
            │  │ P1 NVFP4 model│  │   FlashInfer v0.7.0 backend
            │  │ Triton fused  │  │   CUDA Graphs
            │  └───────────────┘  │
            └──────────┬──────────┘
                       ▼
            ┌─────────────────────┐
            │ Observability Sink  │
            │ OTel→Tempo          │
            │ Prom→Mimir          │
            │ Loki→Grafana        │
            │ Langfuse v4.47+ UI  │
            └─────────────────────┘
```

**처리량 목표** (H100 80GB × 2, Qwen3-8B NVFP4 기준)
- TTFT p50: <80ms, p99: <250ms
- ITL (inter-token latency) p99: <35ms
- 동시 스트림: 1024 / pod
- 처리량: ~12,000 tok/s aggregate

---

## N-1. 통합 코드 예시

```python
# p6/main.py — P1-P5 통합 진입점 (composition root)
import asyncio
from contextlib import asynccontextmanager

# === P1: 양자화 모델 로더 ===
from p1_quantization import load_quantized_model

# === P2: GPU 최적화 백엔드 ===
from p2_gpu_opt import TritonRotaryRMSNorm, FlashInferBackend
from p2_gpu_opt.kernels import rms_norm_fused, rotary_embedding_kernel

# === P3: 평가 + 옵저버빌리티 ===
from p3_eval import LangfuseObserver, RagasBatchEvaluator
from openinference.instrumentation.vllm import VLLMInstrumentor

# === P4: MLOps / K8s 헬퍼 ===
from p4_mlops import KserveDeployment, KarpenterNodePool, KedaScaler

# === P5: 스트리밍 API ===
from p5_streaming import FastAPIStreamingServer, PIIRedactor, RateLimiter
from p5_streaming.backpressure import AsyncSemaphoreBackpressure

# === vLLM v0.30.0 ===
from vllm import AsyncLLMEngine, AsyncEngineArgs, SamplingParams


@asynccontextmanager
async def lifespan(app):
    # 1) P1: NVFP4 양자화 모델 로드
    engine_args = AsyncEngineArgs(
        model="oci://bucket/qwen3-8b-nvfp4",      # P1 산출물
        quantization="nvfp4",
        kv_cache_dtype="fp8",
        tensor_parallel_size=2,
        max_model_len=8192,
        enforce_eager=False,                      # CUDA Graphs
    )
    engine = AsyncLLMEngine.from_engine_args(engine_args)

    # 2) P2: FlashInfer v0.7.0 attention + Triton fused kernels
    flashinfer = FlashInferBackend(version="0.7.0", page_size=16)
    triton_pre = TritonRotaryRMSNorm(eps=1e-6)

    # 3) P3: Langfuse v4.47+ 옵저버 + RAGAS 배치 평가
    VLLMInstrumentor().instrument()              # OpenTelemetry 자동
    observer = LangfuseObserver(public_key="pk-...", secret_key="sk-...")
    ragas = RagasBatchEvaluator(batch_size=100, every_sec=300)

    # 4) P4: KServe/KEDA 헬스 핸들러 등록 (pod runtime)
    kserve = KserveDeployment(inference_service="vllm-p6")
    kserve.register_liveness(lambda: engine.check_health())
    kserve.register_readiness(lambda: engine.check_health())

    # 5) P5: 스트리밍 게이트웨이 + 백프레셔
    backpressure = AsyncSemaphoreBackpressure(max_concurrent=1024)
    redactor = PIIRedactor(patterns=["email", "ssn", "kr-rrn"])
    limiter = RateLimiter(rps=100, burst=200)
    app.state.streaming = FastAPIStreamingServer(
        engine=engine, backpressure=backpressure,
        redactor=redactor, limiter=limiter, observer=observer,
    )

    # 6) 백그라운드 RAGAS evaluator
    asyncio.create_task(ragas.run_forever())

    yield
    await engine.shutdown()


app = FastAPI(title="P6 Integrated LLM Serving", lifespan=lifespan)
app.include_router(chat_router)                  # P5 SSE/WS endpoints
```

---

## N-2. 검증 체크리스트

| 항목 | 검증 방법 | 합격 기준 |
|------|----------|----------|
| P1 → vLLM 로드 | `vllm bench --model ...` | TTFT p99 <250ms |
| P2 FlashInfer 활성 | `VLLM_ATTENTION_BACKEND=FLASHINFER` 로그 | "Using FlashInfer" |
| P3 Langfuse 트레이스 | Langfuse UI trace 존재 | trace_rate = 1.0 |
| P4 KServe rollout | `kubectl get isvc vllm-p6` | Ready=True |
| P5 동시 스트림 | `wrk -t 8 -c 1024 -d 60s` | error_rate <0.1% |
| 독립 운영 | `python -m p1.quantize` 단독 실행 | exit 0 |

---

**참조 문서**
- P1: `portfolio_projects/P1_quantization/` (llama.cpp, AWQ, NVFP4)
- P2: `portfolio_projects/P2_gpu_optimization/` (Triton, FlashInfer v0.7.0)
- P3: `portfolio_projects/P3_evaluation/` (RAGAS, Langfuse v4.47+)
- P4: `portfolio_projects/P4_mlops/` (KServe v0.21.0, Karpenter)
- P5: `portfolio_projects/P5_streaming/` (FastAPI SSE/WS)
- v2 정밀 버전: `P6_integration/research_v2_precise_versions_2026.json`
