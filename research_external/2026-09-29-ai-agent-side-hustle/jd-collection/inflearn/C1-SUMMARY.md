# 인프런 강의 JD 수집 요약

## 수집 결과
- **총 수집 강의 수**: 252개
- **수집 일자**: 2026-09-29
- **사이트**: 인프런 (inflearn.com)
- **탭 ID**: 542881952
- **세션**: nngp

## 수집 방법
1. 인프런 사이트맵 XML 6개 다운로드 (sitemap-courseDetail-0~5.xml)
2. 총 26,732개 URL → 한국어 URL 7,109개 → AI 관련 802개 → 우선순위 252개 추출
3. 각 코스 페이지에서 `__NEXT_DATA__` JSON 추출
4. 다음 API 쿼리 데이터 활용:
   - `/client/api/v1/course/{cid}/meta` - 메타데이터, 태그, 카테고리
   - `/client/api/v1/course/{cid}/online/info` - 가격, 평점, 강사, 통계
   - `/client/api/v2/courses/{cid}/curriculum` - 커리큘럼
   - `/client/api/v1/course/{cid}/contents?lang=ko` - 본문 (HTML)

## 주제별 분포
- **GPT**: 76개
- **Agent**: 59개
- **ChatGPT**: 58개
- **LLM**: 44개
- **Claude**: 39개
- **RAG**: 16개
- **MCP**: 15개
- **Prompt**: 15개
- **Cursor**: 12개
- **VibeCoding**: 11개
- **OpenAI**: 9개
- **LangChain**: 9개
- **Copilot**: 7개
- **LangGraph**: 5개
- **Fine-tuning**: 3개
- **LLAMA**: 3개
- **Gemini**: 2개

## 가격 분포
- **유료**: 231개
- **무료**: 21개

## 평점 분포 (수강평 10개 이상)
- **5.0 만점**: 49개
- **4.5 이상**: 165개
- **4.0 이상**: 194개

## 저장 파일
- `jds/JD-001-*.md` ... `jds/JD-252-*.md` (개별 JD, 252개)
- `all_jds_combined.md` (전체 통합)
- `courses_summary.csv` (CSV 요약)
- `SUMMARY.md` (이 파일)

## 추천 JDs (Match Score >= 6, 64개)
- [JD-001](https://www.inflearn.com/course/%EB%9E%AD%EA%B7%B8%EB%9E%98%ED%94%84-%ED%99%9C%EC%9A%A9%ED%95%9C-llm%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8-%EA%B0%9C%EB%B0%9C?cid=335334) - LangGraph를 활용한 AI Agent 개발 (feat. MCP) (score: 10, kw: LLM, Agent, MCP, LangGraph)
- [JD-002](https://www.inflearn.com/course/langchain-version-10?cid=340024) - 실전! LangChain과 LangGraph로 구축하는 중급 AI 에이전트 서비스: RAG부터 멀티 에이전트 (score: 10, kw: RAG, Agent, LangChain, LangGraph)
- [JD-003](https://www.inflearn.com/course/llm-%ED%95%B5%EC%8B%AC-%EC%9D%B4%EB%A1%A0-%EA%B5%AC%EC%A1%B0%EB%A1%9C-%EC%9D%B4%ED%95%B4%ED%95%98%EA%B8%B0-c?cid=340427) - LLM 핵심 이론, 구조로 이해하기 -ChatGPT·RAG·Agent의 작동 원리를 한 번에- (score: 10, kw: RAG, LLM, Agent, GPT/OpenAI)
- [JD-004](https://www.inflearn.com/course/ai%EC%9D%B4%EC%9A%A9-%EB%B0%94%EC%9D%B4%EB%B8%8C%EC%BD%94%EB%94%A9-cursor-mcp%EC%84%9C%EB%B2%84%EB%A7%8C%EB%93%A4%EA%B8%B0?cid=331820) - 개발자의 미래! AI를 이용한 바이브 코딩 Part 1 - Cursor를 이용한 나만의 MCP 서버 만들기 (score: 9, kw: MCP, Cursor, Vibe Coding)
- [JD-005](https://www.inflearn.com/course/rag-llm-application%EA%B0%9C%EB%B0%9C-langchain?cid=333796) - RAG를 활용한 LLM Application 개발 (feat. LangChain) (score: 9, kw: RAG, LLM, LangChain)
- [JD-006](https://www.inflearn.com/course/ai%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8-%EA%B5%AC%ED%98%84-rag%EC%8B%9C%EC%8A%A4%ED%85%9C-%EB%9E%AD%EA%B7%B8%EB%9E%98%ED%94%84?cid=335103) - AI 에이전트로 구현하는 RAG 시스템(w. LangGraph) (score: 9, kw: RAG, Agent, LangGraph)
- [JD-007](https://www.inflearn.com/course/%ED%95%B5%EC%8B%AC%EB%A7%8C-rag-langchain-%EC%B4%88%EB%B3%B4%EC%97%90%EC%84%9C-llm%EC%A0%84%EB%AC%B8%EA%B0%80%EB%A1%9C?cid=335515) - LLM 기초부터 최신 RAG·LangChain까지: 단 5시간 만에 LLM 기초과정 마스터! (score: 9, kw: RAG, LLM, LangChain)
- [JD-008](https://www.inflearn.com/course/ai-llm-%EC%BD%94%EB%94%A9?cid=336725) - [AI] 프롬프트만으로 아이디어 구현하기_바이브코딩 입문 (score: 9, kw: LLM, Prompt, Vibe Coding)
- [JD-009](https://www.inflearn.com/course/cursor-chatgpt-%EB%B0%94%EC%9D%B4%EB%B8%8C%EC%BD%94%EB%94%A9%EC%8B%9C%EC%9E%91?cid=336799) - (2026 업데이트)Cursor와 ChatGPT로 시작하는 바이브코딩 (score: 9, kw: Cursor, GPT/OpenAI, Vibe Coding)
- [JD-010](https://www.inflearn.com/course/%EB%B0%94%EC%9D%B4%EB%B8%8C%EC%BD%94%EB%94%A9-mcp-cursorai?cid=337435) - 대세는 바이브 코딩과 MCP_Cursor AI로 시작하기 (score: 9, kw: MCP, Cursor, Vibe Coding)
- [JD-011](https://www.inflearn.com/course/%EC%B2%98%EC%9D%8C-%EC%8B%9C%EC%9E%91%ED%95%98%EB%8A%94-%EB%B6%84%EC%9D%84-%EC%9C%84%ED%95%9C-rag-%EC%8B%A4%EC%A0%84?cid=338377) - 맞춤형 LLM 만들기 : 처음 시작하는 분을 위한 RAG 기초 개념부터 멀티모달·Agent 실습까지 (score: 9, kw: RAG, LLM, Agent)
- [JD-012](https://www.inflearn.com/course/openai%EB%A5%BC-%ED%99%9C%EC%9A%A9%ED%95%9C-%EB%82%98%EB%A7%8C%EC%9D%98-ai-%EC%97%90?cid=338885) - OpenAI를 활용한 나만의 AI 에이전트 만들기 (Agent Builder, GPT-5, Chatkit,  (score: 9, kw: Agent, MCP, GPT/OpenAI)
- [JD-013](https://www.inflearn.com/course/agenticmodular-rag-w?cid=340097) - Agentic(Modular) RAG with LangGraph version 1 기초부터 고급까지 (score: 9, kw: RAG, Agent, LangGraph)
- [JD-014](https://www.inflearn.com/course/%EB%B0%94%EC%9D%B4%EB%B8%8C%EC%BD%94%EB%94%A9-%EC%98%AC%EC%9D%B8%EC%9B%90-%ED%81%B4%EB%9E%98%EC%8A%A4-claudecode?cid=342984) - 진짜 바이브코딩 올인원 클래스: Claude Code 기초부터 런칭, 운영, 에이전트 자동화까지 (score: 9, kw: Agent, Claude, Vibe Coding)
- [JD-015](https://www.inflearn.com/course/%EC%A7%81%EC%9E%A5%EC%9D%B8-chatgpt-%EC%83%9D%EC%84%B1%ED%98%95ai-%EC%97%85%EB%AC%B4%ED%9A%A8%EC%9C%A8?cid=335072) - 기업을 위한 클로드 코드 및 바이브코딩으로 AX 전환하기 (score: 7, kw: GPT/OpenAI, Vibe Coding)
- [JD-016](https://www.inflearn.com/course/claude-code-developm?cid=341284) - AI 체계적으로 일 시키기(SDD 에이전트 구축) — Claude Code 에이전틱 자동화 (score: 7, kw: Agent, Claude)
- [JD-017](https://www.inflearn.com/course/obsidian-x-claude-co?cid=341958) - Obsidian x Claude Code 나만의 LLM Wiki 만들기 (score: 7, kw: LLM, Claude)
- [JD-018](https://www.inflearn.com/course/mastering-ai-agent-p?cid=343248) - AI 에이전트 원리 정복 + Claude Code 실전 완성 (score: 7, kw: Agent, Claude)
- [JD-019](https://www.inflearn.com/course/ai-agent-claude-code?cid=343704) - AI 에이전트 Claude Code × n8n 실전 (score: 7, kw: Agent, Claude)
- [JD-020](https://www.inflearn.com/course/mastering-claude-ai-2?cid=343866) - Claude AI 완벽 마스터: 프롬프트, 아티팩트, 디자인, 프로젝트 활용까지 (score: 7, kw: Claude, Prompt)
- [JD-021](https://www.inflearn.com/course/mastering-claude-cod-1?cid=344400) - Claude Code 완벽 마스터: AI 개발, GitHub 자동화, 멀티 에이전트 협업 실전 (score: 7, kw: Agent, Claude)
- [JD-022](https://www.inflearn.com/course/%EB%8C%80%EA%B7%9C%EB%AA%A8-%EC%96%B8%EC%96%B4%EB%AA%A8%EB%8D%B8-llm-part1?cid=331821) - 모두를 위한 대규모 언어 모델 LLM(Large Language Model) Part 1 - Llama 2  (score: 6, kw: LLM, Fine-tuning)
- [JD-023](https://www.inflearn.com/course/chatgpt-%ED%94%84%EB%A1%AC%ED%94%84%ED%8A%B8-%EA%B3%B5%EC%8B%9D?cid=332211) - 공식으로 배우는 챗GPT 프롬프트 만들기 사용법 강의 (score: 6, kw: GPT/OpenAI, Prompt)
- [JD-024](https://www.inflearn.com/course/%EB%8C%80%EA%B7%9C%EB%AA%A8-%EC%96%B8%EC%96%B4%EB%AA%A8%EB%8D%B8-llm-part3?cid=332911) - 모두를 위한 대규모 언어 모델 LLM Part 3 - 구글 제미나이(Google Gemini) API, Op (score: 6, kw: LLM, GPT/OpenAI)
- [JD-025](https://www.inflearn.com/course/%EC%B1%97gpt-%ED%81%AC%EB%A6%AC%EC%97%90%EC%9D%B4%ED%8A%B8-llm-%EC%83%88%EC%8B%B9?cid=334121) - 챗 GPT 크리에이트 (ChatGPT) (score: 6, kw: LLM, GPT/OpenAI)
- [JD-026](https://www.inflearn.com/course/genai-rag-%EC%8B%A4%EC%A0%84%EA%B0%80%EC%9D%B4%EB%93%9C-%EB%9E%AD%EC%B2%B4%EC%9D%B8%ED%99%9C%EC%9A%A9-%EC%B1%97%EB%B4%87?cid=334708) - Gen AI RAG 실전 가이드, Langchain을 활용한 AI 챗봇 완전정복 (score: 6, kw: RAG, LangChain)
- [JD-027](https://www.inflearn.com/course/chatgpt-%EC%82%AC%EC%9A%A9%ED%95%98%EA%B8%B0-%ED%94%84%EB%A1%AC%ED%94%84%ED%8A%B8-%EC%97%94%EC%A7%80%EB%8B%88%EC%96%B4%EB%A7%81?cid=334794) - ChatGPT 더 잘 사용하기_프롬프트 엔지니어링 (score: 6, kw: GPT/OpenAI, Prompt)
- [JD-028](https://www.inflearn.com/course/%EB%9E%AD%EC%B2%B4%EC%9D%B8%EC%9C%BC%EB%A1%9C-%EB%A7%8C%EB%93%9C%EB%8A%94-rag-%ED%99%9C%EC%9A%A9-%ED%8F%89%EA%B0%80?cid=334934) - RAG 마스터: 기초부터 고급기법까지 (feat. LangChain) (score: 6, kw: RAG, LangChain)
- [JD-029](https://www.inflearn.com/course/gpts-%EC%83%9D%EC%82%B0%EC%84%B1-10%EB%B0%B0?cid=335029) - GPTs로 생산성 10배 높이기 - 프롬프트 프레임워크 활용으로 차원이 다른 결과를 만들자 (score: 6, kw: GPT/OpenAI, Prompt)
- [JD-030](https://www.inflearn.com/course/chatgpt-%ED%94%84%EB%A1%AC%ED%94%84%ED%8A%B8-%EB%B0%94%EC%9D%B4%EB%B8%94?cid=335882) - ChatGPT 최신 모델 프롬프트 엔지니어링 바이블 (score: 6, kw: GPT/OpenAI, Prompt)

전체 64개 고매칭 강의
