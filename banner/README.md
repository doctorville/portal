# 배너광고 디자인 생성기

- 주소: https://doctorville.github.io/portal/banner/ (업무 포털 로그인 필요, 제안서 생성기와 같은 권한)
- 규격·템플릿 기준: 비공개 저장소 `doctorville/dv-pv-design-archive` (배너 디자인 아카이브)
- AI 추천 템플릿(GPT): 템플릿 목록의 **✦ AI 추천 (GPT)** 선택 → 요구사항 입력 → 시안 생성. GPT가 새 템플릿(배색·오브젝트·구성) 3개를 설계하고, 마음에 드는 템플릿은 '내 AI 템플릿'으로 저장(브라우저별 보관)
  - 서버: Nhost 함수 `portal/banner-ai` (소스 `doctorville/doctorville_dash` → `functions/portal/banner-ai.js`), Nhost Secrets의 `OPENAI_API_KEY` 사용 — 키는 브라우저로 내려오지 않음
  - 모델: `OPENAI_BANNER_MODEL` (없으면 `OPENAI_REPORT_MODEL`, 기본 gpt-4.1-mini)
  - GPT 연결이 안 되면 제안서 생성기 AI 프록시(`config.js`의 `/analyze`), 그것도 안 되면 규칙 기반으로 생성
- 이미지 원본은 AI로 보내지 않고 크기·주요 색만 전달합니다.

이 폴더는 공개 저장소에 있으므로 광고주 소재·캡처·계약 정보를 넣지 마세요. 지면 규격과 템플릿 색상만 포함합니다.
수정 위치(index.html): `SLOTS`(지면) · `TPLS`/`ART`(템플릿) · `COMMON_RULES` · `rulesFor()` · `buildDesign()`
