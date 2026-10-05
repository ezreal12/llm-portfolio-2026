# -*- coding: utf-8 -*-
"""
02_profile.py — 사용자 프로필, 기술 렉시콘, 중복/노이즈/하드게이트 레지스트리.

모든 값의 출처를 명시한다.
  source="user_given"  : 사용자가 제공한 프로필 값 (★★★/★★/★ 목록)
  source="inferred"    : 제공 목록에서 논리적으로 따라오는 값 (추론 — 추측 아님, 근거 명시)
  source="jd_verified" : 원본 JD 본문에서 직접 확인
  source="user_table"  : 사용자가 제공한 검증표를 그대로 채택 (원본 재확인 결과 포함)
"""

# ==========================================================================
# 사용자 프로필
# ==========================================================================
USER_PROFILE = {
    "career_years_total": 6,            # 풀스택 4년 + AI 에이전트 2년
    "career_years_ai": 2,
    "career_breakdown": "풀스택 4년 + AI 에이전트 2년",
    "education": "학사 (4년제). 대학원 없음",
    "education_level": 2,               # 1=고졸 2=학사 3=석사 4=박사
    "location": "한국 거주",
    "constraints": [
        "코딩테스트 회피 (전형에 코테가 있으면 사실상 지원 불가 수준의 기피)",
        "연봉 중심 (연봉 시그널이 없는 공고는 우선순위 하락)",
        "한국 거주 (국내 근무 또는 원격 가능 포지션만)",
        "대학원 학위 없음 (석사 이상 필수 요건은 통과 불가)",
    ],
    "_source": "user_given",
}

STAR3, STAR2, STAR1 = 3, 2, 1

# ==========================================================================
# 기술 렉시콘
#   user:  3 / 2 / 1 = ★★★ / ★★ / ★,  0 = 미보유
#   src:   user_given | inferred (+ why)
#   rare:  사용자 희소 역량 여부 (_rare_match 판정에 사용)
# ==========================================================================
def T(key, pats, user, src="user_given", why="", rare=False, group="tech"):
    return {"key": key, "pats": pats, "user": user, "src": src, "why": why,
            "rare": rare, "group": group}


LEXICON = [
    # ---------- ★★★ (사용자 제공) ----------
    T("LangChain", [r"LangChain", r"랭체인"], STAR3),
    T("LangGraph", [r"LangGraph"], STAR3),
    T("Multi-Agent", [r"[Mm]ulti[\s\-]?[Aa]gent", r"멀티[\s\-]?에이전트", r"[Aa]gent\s*[Ss]warm"], STAR3),
    T("MCP", [r"\bMCP\b", r"Model Context Protocol", r"모델 컨텍스트 프로토콜"], STAR3, rare=True),
    T("LLM Fine-tuning", [r"[Ff]ine[\s\-]?tun", r"파인튜닝", r"미세조정", r"\bLoRA\b",
                          r"\bSFT\b", r"\bDPO\b", r"\bRLHF\b", r"[Pp]re[\s\-]?train"], STAR3),
    T("AIRGAP/On-prem Local LLM", [r"air[\s\-]?gap", r"폐쇄망", r"에어갭", r"망분리",
                                   r"on[\s\-]?prem", r"온프레미스", r"내부망", r"sLLM",
                                   r"로컬 LLM", r"자체 (호스팅|구축)형? ?LLM", r"소버린", r"[Ss]overeign",
                                   r"[Pp]rivate [Cc]loud", r"프라이빗 클라우드"], STAR3, rare=True),
    T("FastAPI", [r"FastAPI"], STAR3),
    T("Agent Harness", [r"[Hh]arness", r"하네스"], STAR3, rare=True),
    T("업무 자동화/반자동화", [r"업무 자동화", r"반복 ?업무", r"워크플로우 자동화", r"workflow automation",
                        r"[Rr]obotic [Pp]rocess", r"업무 효율화", r"프로세스 자동화", r"운영 자동화"], STAR3),
    T("FDE/고객대면·제안", [r"Forward Deployed", r"\bFDE\b", r"고객 ?대면", r"customer.?facing",
                       r"제안서", r"\bRFP\b", r"프리세일즈", r"[Pp]re.?sales", r"\bPoC\b",
                       r"기술 영업", r"[Ss]olutions? [Ee]ngineer"], STAR3),
    T("Agent (일반)", [r"\b[Aa]gent(ic|s)?\b", r"에이전트"], STAR3),
    T("LLM/생성형 AI", [r"\bLLM\b", r"[Ll]arge [Ll]anguage [Mm]odel", r"생성형 AI",
                    r"[Gg]enerative AI", r"\bGenAI\b"], STAR3),
    T("Prompt Engineering", [r"[Pp]rompt [Ee]ngineering", r"프롬프트 엔지니어링", r"프롬프트 설계",
                             r"\bprompt(ing)?\b", r"프롬프트"], STAR3, src="inferred",
      why="LangChain/LangGraph/Multi-Agent ★★★ 보유자가 프롬프트 설계 역량이 없을 수 없음"),
    T("Function Calling/Tool Use", [r"[Ff]unction [Cc]alling", r"[Tt]ool [Cc]alling",
                                    r"[Tt]ool [Uu]se", r"도구 ?호출", r"[Tt]ool 정의"], STAR3,
      src="inferred", why="MCP 자체 구현(Figma 플러그인 연동) 경험에 내포됨"),
    T("Python", [r"\bPython\b", r"파이썬"], STAR3, src="inferred",
      why="FastAPI/PyTorch/LangChain ★★★ 보유에 내포됨 (프로필 목록에 명시 안 됨)"),

    # ---------- ★★ (사용자 제공) ----------
    T("OpenAI API", [r"OpenAI", r"ChatGPT", r"\bGPT-?[0-9o]", r"\bGPT\b"], STAR2),
    T("Claude API", [r"Claude", r"Anthropic"], STAR2),
    T("Agent Orchestration", [r"[Oo]rchestrat", r"오케스트레이션", r"워크플로우 엔진",
                              r"[Ww]orkflow [Ee]ngine", r"\bDAG\b", r"상태 ?머신", r"[Ss]tate [Mm]achine"], STAR2),
    T("RAG", [r"\bRAG\b", r"[Rr]etrieval[\s\-]?[Aa]ugmented", r"검색 증강", r"[Rr]etrieval"], STAR2),
    T("PyTorch", [r"PyTorch", r"파이토치"], STAR2),
    T("TypeScript", [r"TypeScript", r"타입스크립트", r"\bTS\b"], STAR2),
    T("React/Frontend", [r"\bReact\b", r"Next\.?js", r"프론트엔드", r"[Ff]rontend"], STAR2,
      src="inferred", why="'TypeScript 풀스택 ★★'에 포함"),
    T("Node.js", [r"Node\.?js", r"NestJS", r"Express"], STAR2, src="inferred",
      why="'TypeScript 풀스택 ★★'에 포함"),
    T("Stable Diffusion/이미지생성", [r"Stable Diffusion", r"[Dd]iffusion", r"이미지 생성",
                                r"[Tt]ext[\s\-]?to[\s\-]?[Ii]mage", r"생성 이미지"], STAR2,
      src="user_given", why="LLM 파인튜닝(LLaMA·Stable Diffusion) ★★★ 중 SD 부분"),
    T("LLM 평가/Evaluation", [r"[Ee]valuation", r"\beval\b", r"벤치마크", r"[Bb]enchmark",
                           r"평가 ?(체계|지표|시스템|파이프라인)", r"RAGAS", r"[Ll]angSmith",
                           r"[Ll]angfuse",
                           # 2026-10-05: 원문 수동 대조에서 놓친 표현 보강
                           #   넥스트증권 필수 'LLM 산출물의 품질을 정량적으로 평가하는 체계'
                           #   복스에이아이 FDE 자격 'LLM 프롬프팅과 출력 평가에 대한 본인만의 노하우'
                           r"평가하는 ?체계", r"출력 ?(품질을? ?)?평가", r"품질을? ?(정량적으로 )?평가",
                           r"\bgraders?\b"], STAR2, src="inferred",
      why="'자체 하네스 구축/배포 ★★★'은 평가 하네스를 포함"),
    T("SQL", [r"\bSQL\b", r"HiveQL", r"Text2SQL"], STAR2, src="inferred",
      why="PostgreSQL ★ + TypeScript 풀스택 ★★ 에 내포"),
    T("Multimodal", [r"멀티모달", r"[Mm]ultimodal", r"\bVLM\b", r"[Vv]ision[\s\-][Ll]anguage"], STAR2,
      src="inferred", why="Stable Diffusion 파인튜닝 경험의 인접 역량"),

    # ---------- ★ (사용자 제공) ----------
    T("Vector DB", [r"[Vv]ector ?DB", r"벡터 ?DB", r"Pinecone", r"Weaviate", r"Qdrant",
                    r"Milvus", r"\bFAISS\b", r"[Cc]hroma", r"pgvector"], STAR1),
    T("Docker", [r"Docker", r"컨테이너", r"[Cc]ontainer"], STAR1),
    T("PostgreSQL", [r"PostgreSQL", r"Postgres"], STAR1),
    T("Kubernetes", [r"Kubernetes", r"\bK8s\b", r"쿠버네티스", r"\bEKS\b", r"\bGKE\b"], STAR1),
    T("Cloud (AWS/GCP/Azure)", [r"\bAWS\b", r"\bGCP\b", r"Azure", r"클라우드", r"[Cc]loud"], STAR1,
      src="inferred", why="Docker/K8s ★ 보유 + 자체 하네스 배포 경험에 수반"),
    T("CI/CD", [r"CI/?CD", r"GitHub Actions", r"Jenkins", r"ArgoCD", r"GitLab CI"], STAR1,
      src="inferred", why="'자체 하네스 구축/배포 ★★★'에 수반"),
    T("Observability", [r"[Oo]bservability", r"관측", r"모니터링", r"[Mm]onitoring",
                        r"OpenTelemetry", r"Grafana", r"Prometheus", r"Datadog"], STAR1,
      src="inferred", why="자체 하네스 운영 경험의 인접 역량 (전문성 주장 근거는 약함)"),
    T("MySQL/RDB", [r"MySQL", r"MariaDB", r"\bRDB\b", r"[Rr]elational"], STAR1, src="inferred",
      why="PostgreSQL ★ 의 인접 기술"),

    # ---------- 미보유 (0) : 수요 분모 산정용 ----------
    T("Rust", [r"\bRust\b"], 0),
    T("Go", [r"\bGo\b(?!\w)", r"\bGolang\b"], 0),
    T("Java", [r"\bJava\b(?!Script)"], 0),
    T("Kotlin", [r"Kotlin", r"코틀린"], 0),
    T("Spring", [r"Spring( Boot| Framework)?"], 0),
    T("C#/.NET", [r"\bC#", r"\.NET"], 0),
    T("C/C++", [r"\bC\+\+", r"\bC\b(?![#+\w])"], 0),
    T("PHP", [r"\bPHP\b"], 0),
    T("Scala", [r"\bScala\b"], 0),
    # 2026-10-05: 서빙 엔진(vLLM/SGLang/Triton Inference Server)·추론 엔진 패턴을 아래
    #   'LLM 서빙/추론 최적화' 로 분리했다. 이 항목은 커널·저수준 최적화만 센다.
    T("GPU 최적화 (CUDA/Triton/TensorRT)", [r"\bCUDA\b", r"Triton ?(커널|[Kk]ernel|언어|[Ll]ang)",
                                       r"OpenAI Triton", r"TensorRT", r"GPU 최적화", r"커널 최적화"], 0),
    # 2026-10-05 신설: 구 렉시콘에는 '모델 서빙 및 추론 성능·비용 최적화'(넥스트증권 필수) 같은
    #   추론 서빙 수요를 담는 항목이 없었다. 단어 '추론'은 reasoning 뜻으로도 쓰이므로
    #   뒤에 서빙·성능 관련 명사가 붙은 경우만 센다.
    T("LLM 서빙/추론 최적화", [r"\bvLLM\b", r"\bSGLang\b", r"\bTGI\b", r"[Tt]ext [Gg]eneration [Ii]nference",
                          r"Triton(?! ?(커널|[Kk]ernel|언어|[Ll]ang))", r"모델 ?서빙", r"[Mm]odel [Ss]erving",
                          r"LLM [Ss]erving", r"추론 ?서빙", r"서빙 ?인프라",
                          r"추론 ?(성능|최적화|가속|비용|엔진|서버|환경|클러스터)",
                          r"[Ii]nference ([Ee]ngine|[Ss]erver|[Ss]erving|[Oo]ptimi|[Ff]ramework|[Cc]ontrol|[Aa]utopilot)",
                          r"[Dd]isaggregated [Ii]nference", r"LLM [Ii]nference", r"[Pp]refix.?cache",
                          r"KV ?[Cc]ache"], STAR1, src="inferred",
      why="'AIRGAP 오프라인 로컬 LLM 호스팅 ★★★'은 모델 서빙 경험을 내포한다. 단 사용 엔진·동시성 규모·"
          "추론 최적화 경험은 프로필에 없으므로 ★로 보수 산정 (사용자 확인 필요)"),
    T("GPU 인프라 운영", [r"GPU ?(서버|클러스터|[Cc]luster|[Ww]orkload|워크로드|자원|리소스|인프라|환경|"
                     r"프로파일링|[Pp]rofil|학습|추론)", r"GPUaaS", r"GPU as a Service", r"\bNCCL\b",
                     r"\bSlurm\b", r"\bDCGM\b", r"\bMIG\b"], 0),
    T("Quantization/경량화", [r"[Qq]uantization", r"양자화", r"경량화", r"\bINT[48]\b",
                         r"\bGGUF\b", r"[Pp]runing", r"[Dd]istillation", r"증류"], 0),
    T("Ray/Spark/Kafka/Airflow", [r"\bRay\b", r"\bSpark\b", r"\bKafka\b", r"Airflow",
                                  r"Hadoop", r"\bFlink\b"], 0),
    T("Computer Vision", [r"[Cc]omputer [Vv]ision", r"컴퓨터 ?비전", r"OpenCV", r"\bYOLO\b",
                          r"객체 ?(검출|탐지)", r"[Oo]bject [Dd]etection", r"\bOCR\b",
                          r"결함 ?(탐지|검출)"], 0),
    T("TensorFlow/Keras", [r"TensorFlow", r"\bKeras\b"], 0),
    T("추천시스템", [r"추천 ?(시스템|엔진|모델)", r"[Rr]ecommend(er|ation)"], 0),
    T("Elasticsearch/OpenSearch", [r"Elasticsearch", r"OpenSearch", r"\bSolr\b", r"\bLucene\b"], 0),
    # 2026-10-05: '모델 서빙' 패턴은 'LLM 서빙/추론 최적화' 로 이동
    T("MLOps/Kubeflow", [r"MLOps", r"Kubeflow", r"MLflow", r"[Ff]eature [Ss]tore"], 0),
    T("NLP 전통기법", [r"\bNER\b", r"형태소", r"토크나이저", r"[Tt]okenizer", r"[Ww]ord2[Vv]ec",
                   r"클러스터링", r"[Cc]lustering", r"[Tt]opic [Mm]odel"], 0),
    T("Knowledge Graph/Ontology", [r"[Kk]nowledge [Gg]raph", r"지식 ?그래프", r"[Oo]ntology",
                                   r"온톨로지", r"Neo4j", r"\bSPARQL\b"], 0),
    T("Terraform/IaC", [r"Terraform", r"\bIaC\b", r"Ansible", r"Helm"], 0),
    T("영어 업무 수행", [r"[Ff]luent in English", r"영어 ?(능통|회화|가능)", r"[Ee]nglish (proficiency|fluency)",
                   r"외국어 능통", r"비즈니스 영어"], 0),
    T("MSA/대규모 트래픽", [r"\bMSA\b", r"마이크로서비스", r"[Mm]icroservice", r"대규모 트래픽",
                      r"[Hh]igh.?traffic", r"대용량 ?트래픽", r"[Ss]calab"], 0),
    T("보안/컴플라이언스", [r"\bRBAC\b", r"\bABAC\b", r"접근 ?제어", r"[Aa]ccess [Cc]ontrol",
                     r"컴플라이언스", r"[Cc]ompliance", r"준법", r"감사 ?로그", r"정보보안"], 0),
    T("WebRTC/VoIP/실시간", [r"WebRTC", r"\bVoIP\b", r"\bSIP\b", r"\bSSE\b", r"WebSocket",
                        r"실시간 스트리밍", r"[Ss]treaming"], 0),
    T("CAD/기계설계", [r"\bCAD\b", r"CAD/CAM", r"기계 ?설계", r"도면", r"기계제도"], 0),
    T("ERP/SI 운영", [r"\bERP\b", r"\bSI\b 운영", r"전자결재", r"그룹웨어", r"\bSAP\b"], 0),
    T("생산/품질관리", [r"생산 ?관리", r"품질 ?관리", r"공정 ?관리", r"\bHACCP\b", r"설비 ?관리",
                   r"현장 ?관리"], 0),
    T("영업/마케팅", [r"제품 ?영업", r"영업 ?관리", r"거래처", r"매출 ?관리", r"[Ss]ales [Rr]ep"], 0),
    T("인테리어/공간설계", [r"[Ii]nterior [Dd]esign", r"인테리어", r"공간 ?설계", r"[Ss]pace [Pp]lanning",
                    r"AutoCAD", r"SketchUp", r"[Rr]evit"], 0),
    T("리더십/멘토링", [r"멘토링", r"[Mm]entor", r"리더십", r"[Ll]eadership", r"팀 ?리드",
                   r"[Tt]ech [Ll]ead", r"코드 ?리뷰", r"[Cc]ode [Rr]eview", r"조직 ?관리"], 0),
    T("도메인 (금융/의료/제조)", [r"금융 ?도메인", r"의료 ?도메인", r"제조 ?도메인", r"바이오",
                          r"신약", r"헬스케어", r"반도체", r"\bFSI\b", r"보험", r"증권"], 0),
]

LEX_BY_KEY = {t["key"]: t for t in LEXICON}

# ==========================================================================
# 중복 레지스트리  (파일 -> 대표(canonical) 파일)
#   전부 원본 대조로 확인함. 근거는 reason 에 기록.
# ==========================================================================
DUPLICATES = {
    # (1-4) jumpit 의 _raw_ 접두 파일은 같은 공고의 원시 덤프
    "jumpit/_raw_54917021.json": ("jumpit/54917021.json",
                                  "동일 position_id·동일 full_body. _raw_ 는 파싱 전 원시 덤프"),
    "jumpit/_raw_54941667.json": ("jumpit/54941667.json",
                                  "동일 position_id·동일 full_body"),
    "jumpit/_raw_54973704.json": ("jumpit/54973704.json",
                                  "동일 position_id·동일 full_body"),
    "jumpit/_raw_55010143.json": ("jumpit/55010143.json",
                                  "동일 position_id·동일 full_body"),
    # (5) wanted/385904 의 url 과 본문은 사람인 에너자이 페이지
    "wanted/385904.json": ("saramin/55077421.json",
                           "url=saramin rec_idx=55077421, 본문=(주)에너자이 'AI 컴파일러 엔지니어 (경력)' "
                           "사람인 페이지. 원티드 공고가 아님"),
    # (6) wanted/372675 는 LinkedIn 마감 페이지
    "wanted/372675.json": ("linkedin/4468503184 (데이터셋 내 파일 없음)",
                           "url=linkedin.com/jobs/view/4468503184, 본문='Doit — Product Engineer - "
                           "AI Stockbroking App' + '채용공고 마감됨'. 요건 원문 없음"),
    # (7) wanted/375108 == linkedin/4416503482 (모레)
    "wanted/375108.json": ("linkedin/4416503482.json",
                           "동일 포지션(모레 LLM Platform Engineer). linkedin 파일의 source_note 가 "
                           "'LinkedIn URL redirected to Wanted 375108' 로 자기 기술. "
                           "linkedin 레코드가 자격요건/우대/기술스택 파싱이 더 완전하므로 그쪽을 대표로 둠"),
    # (8) jobkorea/49941022 == incruit/2609140000544 (NHN)
    "jobkorea/49941022.json": ("incruit/2609140000544.json",
                               "동일 공고 '[NHN] LLM 기술 개발 (LLM / Agent)'. jobkorea 본문에는 "
                               "요건 원문이 없고 incruit 쪽이 더 완전"),
    # (9) jobkorea/50029861 ≈ saramin/55055044 (팜스코)
    "jobkorea/50029861.json": ("saramin/55055044.json",
                               "동일 기업·동일 2026 공개채용(AI엔지니어 직군). saramin 쪽이 전체 공채 "
                               "원문을 담고 있음"),
    # (10) OpenAI FDE Seoul 2중 게시
    "linkedin/4469947626.json": ("linkedin/4431428608.json",
                                 "해당 파일의 source_note 가 'LinkedIn job 4469947626 redirected to "
                                 "actual listing 4431428608' 로 명시. 본문 904B vs 8712B"),
    # (11) BJAK AI Finance Agent 2중 게시
    "linkedin/4440938650.json": ("linkedin/4429347091.json",
                                 "동일 제목 'Applied AI Engineer - AI Finance Agent'·동일 기업. "
                                 "4429347091 쪽이 자격요건/전형절차 파싱 완료"),
}

# ==========================================================================
# 노이즈 (업종·직무가 사용자 타깃과 무관)
# ==========================================================================
NOISE = {
    "jobkorea/49997142.json": "업종=산업용 냉장/냉동 장비 제조업, 직무=환경·기계 CAD 설계 및 현장관리 (JD 확인)",
    "jobkorea/50027373.json": "업종=인쇄회로기판용 적층판 제조업, 직무=생산관리 사무원 (JD 확인)",
    "saramin/55051610.json": "엔지니어링(건설·플랜트) 신입/경력 수시채용. AI 직무 아님 (JD 확인)",
    "saramin/55037890.json": "쌍용건설 ERP 운영 및 Java 웹개발 (건설 SI 운영). AI 직무 아님 (JD 확인)",
    "saramin/55055044.json": "업종=배합 사료 제조업. 2026 공개채용 전직군 묶음 공고(영업·생산·품질 포함) (JD 확인)",
    "linkedin/4470278525.json": "Senior Lead, Interior Design (인테리어 설계). AI 직무 아님 (JD 확인)",
}
# 사용자가 지정한 '확인된 6건' 외의 노이즈 후보 (valid_unique_jds=59 를 유지하기 위해 _noise 로 올리지 않음)
NOISE_CANDIDATE = {
    "saramin/54573076.json": "한국쓰리엠(주) — 화학·소비재 제조 전직군 묶음 공채. AI/LLM 포지션이 아니며 "
                             "gap_analysis 의 '영문 커뮤니케이션' 근거에서는 노이즈로 제외 처리함. "
                             "다만 사용자가 확정한 노이즈 6건 목록에 없어 _noise 로 승격하지 않음 "
                             "(승격 시 valid_unique_jds 가 58이 됨)",
}

# ==========================================================================
# 하드 게이트 (통과 불가 / 결정적 불리 요건) — 전부 JD 본문에서 확인
# ==========================================================================
HARD_GATES = {
    "linkedin/4439084546.json": [
        {"type": "education", "detail": "'You hold a PhD / master in AI / data science.' (About You 필수)",
         "severity": "blocking", "_source": "jd_verified"}],
    "wanted/376924.json": [
        {"type": "education", "detail": "자격요건 '• 관련분야 석사 이상 학위 소지자'",
         "severity": "blocking", "_source": "jd_verified"}],
    "wanted/384653.json": [
        {"type": "education", "detail": "자격요건 '• 컴퓨터 공학, 데이터 과학, AI 관련 분야 석사 졸업생 또는 졸업 예정이신 분'",
         "severity": "blocking", "_source": "jd_verified"},
        {"type": "military_service", "detail": "자격요건 '• 전문연구요원으로 병역 특례 신규 편입 혹은 전직이 가능하신 분'",
         "severity": "blocking", "_source": "jd_verified"}],
    "saramin/54983982.json": [
        {"type": "education", "detail": "자격요건 '• 대학교졸업(4년)이상 (석사 이상)' / '데이터사이언스 유사전공 석사 이상 전문연구요원 자격요건 해당자'",
         "severity": "blocking", "_source": "jd_verified"},
        {"type": "military_service", "detail": "병역특례 전문연구요원 전용 공고",
         "severity": "blocking", "_source": "jd_verified"}],
    "saramin/55077421.json": [
        {"type": "coding_test", "detail": "'전형절차 : 서류 심사 -> 코딩테스트 -> 1차 면접(Tech) -> 2차 면접(Culture-Fit)'",
         "severity": "high", "_source": "jd_verified"}],
    "saramin/55077446.json": [
        {"type": "coding_test", "detail": "'전형절차 : 서류 심사 -> 코딩테스트 -> 1차 면접(Tech) -> 2차 면접(Culture-Fit)'",
         "severity": "high", "_source": "jd_verified"}],
    "saramin/55077460.json": [
        {"type": "coding_test", "detail": "'전형절차 : 서류 심사 -> 코딩테스트 -> 1차 면접(Tech) -> 2차 면접(Culture-Fit)'",
         "severity": "high", "_source": "jd_verified"}],
    "wanted/385904.json": [
        {"type": "coding_test", "detail": "saramin/55077421 과 동일 공고 (코딩테스트 명시)",
         "severity": "high", "_source": "jd_verified"}],
    "linkedin/4416503482.json": [
        {"type": "language", "detail": "자격요건 'Programming: Rust 또는 Go 중 하나 이상의 언어를 사용한 소프트웨어 개발 역량' — 사용자 미보유",
         "severity": "high", "_source": "jd_verified"}],
    "wanted/375108.json": [
        {"type": "language", "detail": "모레 동일 공고. Rust/Go 필수",
         "severity": "high", "_source": "jd_verified"}],
    "linkedin/4468714389.json": [
        {"type": "language", "detail": "자격요건 'Kotlin/Java 기반 Backend 개발 경험', 'Spring Framework 사용 경험' — 사용자 미보유",
         "severity": "high", "_source": "jd_verified"}],
}

# ==========================================================================
# 고용형태 경고
# ==========================================================================
EMPLOYMENT_WARNINGS = {
    "jobkorea/49891292.json": "계약직 (근무기간 12개월). ㈜네오플(넥슨 계열) 전략분석실 (JD 확인)",
    "linkedin/4469930853.json": "micro1 — 'No prior experience in AI is required — your domain knowledge is "
                                "what matters' / 'help train next-generation AI systems'. 실질적으로 "
                                "RL 학습데이터·환경 라벨링 계약직(Contractor) 성격 (JD 확인)",
    "linkedin/4469938832.json": "micro1 — 동일 문구. Backend C#/.NET 라벨링 계약직 성격 (JD 확인)",
    "jobkorea/49978514.json": "정규직(수습 3개월) 또는 계약직(근무기간 3개월, 정규직 전환 가능). "
                              "리팟인터내셔널㈜ (JD 확인)",
    "incruit/2609230003041.json": "인턴 (education 필드 '무관 인턴'). JYP/블루개러지 (JD 확인)",
    "jumpit/54917021.json": "신입 공고 + 수습기간 6개월 (수습 우수자만 정규직 전환). 6년 경력자의 "
                            "연봉 중심 이직에 부적합 (JD 확인)",
    "jumpit/_raw_54917021.json": "위와 동일 공고의 원시 덤프",
    "jobkorea/49843194.json": "신입 공고 + 정규직(수습 3개월). ㈜비아이매트릭스 하반기 신입 채용 (JD 확인)",
    "wanted/384653.json": "병역특례 전문연구요원 + 석사 요건. 신입 (JD 확인)",
    "jobkorea/49919535.json": "급여 '연봉 3,000만원 이상 (면접 후 결정)' — 6년 경력자 기준 현저한 저연봉. "
                              "㈜케이앤에스엉클즈, 정규직(수습 2개월) (JD 확인)",
}

# ==========================================================================
# 희소 역량 매칭 (JD 가 사용자 희소 역량을 '명시적으로' 요구) — 전부 본문 재확인
# ==========================================================================
RARE_MATCH = {
    # ---- MCP (6건, 사용자 제시 목록과 완전 일치) ----
    "jumpit/54917021.json": [{"skill": "MCP", "zone": "자격요건+우대사항",
                              "quote": "자격요건 '에이전트·LLM 시스템 감각 (MCP·Function Calling·RAG)' / "
                                       "우대 '자체 에이전트·MCP 서버 설계·운영 경험'", "strength": "strong"}],
    # 2026-10-05 정정: 구 기술 'MCP 언급 11회, 자격요건' 은 JSON 필드 중복 집계였다. 본문 MCP 3회,
    #   둘 다 자격요건 목록 안의 '…있으신 분 우대' 항목(8)·9))이다. 경력 10년 이상(10~20년) 공고.
    "incruit/2609170001053.json": [{"skill": "MCP", "zone": "우대사항 8)",
                                    "quote": "'MCP 서버 구축·운영 경험 (내부 시스템·데이터를 에이전트가 쓸 수 있는 "
                                             "도구로 노출) 있으신 분 우대' — 본문 MCP 3회", "strength": "strong"},
                                   {"skill": "Agent Harness", "zone": "우대사항 9)",
                                    "quote": "'에이전트/오케스트레이션 프레임워크 실무 경험 (LangGraph, PydanticAI, "
                                             "CrewAI 등 또는 자체 하네스 구축) 있으신 분 우대'", "strength": "strong"}],
    "wanted/379774.json": [{"skill": "MCP", "zone": "본문",
                            "quote": "MCP 2회 (포지션 상세 본문)", "strength": "medium"}],
    "linkedin/4468714389.json": [{"skill": "MCP", "zone": "우대사항+기술스택",
                                  "quote": "'백오피스 MCP 서버 개발, 운영 도메인별 Tool 정의와 구현' / "
                                           "기술스택 'MCP (Model Context Protocol)'", "strength": "strong"}],
    "wanted/376493.json": [{"skill": "MCP", "zone": "본문", "quote": "MCP 2회", "strength": "medium"}],
    "linkedin/4464447291.json": [{"skill": "MCP", "zone": "본문", "quote": "MCP 2회", "strength": "medium"}],
    # ---- AIRGAP / 폐쇄망 ----
    "wanted/374789.json": [{"skill": "AIRGAP/On-prem Local LLM", "zone": "본문(팀 소개·주요업무)",
                            "quote": "'AgentX팀은 온프레미스·폐쇄망(air-gapped) 환경에서 AI Agent를 개발하고 "
                                     "안정적으로 운영할 수 있는 플랫폼을 책임지는 팀' / '폐쇄망 환경에서 안정적으로 "
                                     "동작하도록 개선'", "strength": "strong"}],
    "rocketpunch/quantumai-technical-presales-engineer.json": [
        {"skill": "AIRGAP/On-prem Local LLM", "zone": "우대사항",
         "quote": "'금융권의 엄격한 보안 컴플라이언스를 충족하는 폐쇄망(On-premise) 시스템 아키텍처 설계 역량 보유자'",
         "strength": "strong"}],
    "incruit/2609180003857.json": [
        {"skill": "AIRGAP/On-prem Local LLM", "zone": "지원자격",
         "quote": "'팔란티어 apollo를 통해 클라우드·온프레미스·폐쇄망 어디서든 자동 배포·업데이트 가능 역량'",
         "strength": "strong"}],
    "incruit/2609220003255.json": [
        {"skill": "AIRGAP/On-prem Local LLM", "zone": "주요업무",
         "quote": "'Cloud 및 On-Premise 환경의 AI 솔루션 배포·구축 및 최적화' — 'On-Premise' 명시이며 "
                  "'폐쇄망/air-gap' 단어는 없음", "strength": "adjacent"}],
    "wanted/371314.json": [
        {"skill": "AIRGAP/On-prem Local LLM", "zone": "본문",
         "quote": "'Hyperscale AI Private Cloud', 'Data 주권을 보장하는 소버린 환경' — Private Cloud/"
                  "Sovereign 이며 '폐쇄망/air-gap' 단어는 없음", "strength": "adjacent"}],
    # ---- Agent Harness ----
    "incruit/2608080000053.json": [{"skill": "Agent Harness", "zone": "우대사항",
                                    "quote": "'harness' 10회. KRAFTON AI Research Div.", "strength": "strong"}],
    "incruit/2608080000050.json": [{"skill": "Agent Harness", "zone": "본문",
                                    "quote": "'harness' 2회. 넥스트증권 ML엔지니어", "strength": "medium"}],
    "linkedin/4418857631.json": [{"skill": "Agent Harness", "zone": "주요업무",
                                  "quote": "'Work hands-on in code to build prototypes, evaluation harnesses, "
                                           "reference implementations...' — OpenAI Applied AI Engineer. "
                                           "사용자 제시 목록(4건)에는 없었으나 본문에서 확인됨", "strength": "strong"}],
}
# 누리미디어는 harness 가 본문에 1회 있으나 석사+병역특례 하드게이트로 지원 불가 → RARE_MATCH 에 넣되 별도 표기
RARE_MATCH.setdefault("wanted/384653.json", []).append(
    {"skill": "Agent Harness", "zone": "본문", "quote": "'harness' 1회",
     "strength": "weak", "note": "석사+병역특례 하드게이트로 지원 불가"})
