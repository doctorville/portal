# 배너광고 디자인 생성기

- 주소: https://doctorville.github.io/portal/banner/ (업무 포털 로그인 필요, 제안서 생성기와 같은 권한)
- 규격·템플릿 기준: 비공개 저장소 `doctorville/dv-pv-design-archive` (배너 디자인 아카이브)
- 색감·폰트 기준: Figma `doctorvill_UI_system` SYSTEM 페이지 (2026-12-18 화면에서 확인한 값, `index.html`의 `DS`)
  - 서체 Pretendard 단일 · 줄간격 150% · 자간 -0.5px
  - 컬러: Primary #2979FF·#4DA1FF·#6B93DA / Point #FF471C·#FF550C·#EB8214·#6F13E6·#F1E7FD / Gray 900~50·White / Gra_1 #1771FF→#8634F7(화면 추출 근사값)
  - 사용 지양 컬러(#2729D9·#17A5FB 등) → 대체 컬러 매핑, 라운드 2·4·6·10·16·100px 6단계
  - 템플릿 'UI 시스템' 6종, 색상 선택기에 UI 팔레트 추천, 규칙 검수(서체·팔레트·라운드·줄간격/자간), 'UI 색으로 맞추기'
  - Figma 값이 바뀌면 `DS` 상수만 고치면 됩니다
- **AI 배경 생성(GPT)**: 템플릿 목록의 **✦ AI 배경 생성 (GPT)** 선택 → 배경 구성 요구사항 입력 → 시안 생성
  1. GPT가 요구사항·문구·고려사항·지면 규격을 분석해 시안 3개의 배경 구성(장면·소재·색·구도)과 글자 배색을 설계
  2. 시안마다 OpenAI 이미지 생성으로 배경을 새로 그림(글자·로고 없음, 문구 쪽은 차분하게) — 시안당 약 20~60초, 그동안 대표색 배경으로 편집 가능
  3. 배경 위 글자 대비를 자동 보정(글자색 → 가독성 그라디언트). 시안별 '배경 다시 생성'·프롬프트 수정·배경 이미지 내려받기
  - 서버: Nhost 함수 `portal/banner-ai` (소스 `doctorville/doctorville_dash` → `functions/portal/banner-ai.js`), Nhost Secrets의 `OPENAI_API_KEY` 사용 — 키는 브라우저로 내려오지 않음
  - 모델: `OPENAI_BANNER_MODEL` (없으면 `OPENAI_REPORT_MODEL`, 기본 gpt-4.1-mini) · 이미지 품질 `OPENAI_BANNER_IMAGE_QUALITY` (기본 medium)
  - 다른 템플릿에서 'AI로 해석'을 켜면 제안서 생성기 AI 프록시(`config.js`의 `/analyze`), 안 되면 규칙 기반으로 생성
- 이미지 원본은 AI로 보내지 않고 크기·주요 색만 전달합니다.

이 폴더는 공개 저장소에 있으므로 광고주 소재·캡처·계약 정보를 넣지 마세요. 지면 규격과 템플릿 색상만 포함합니다.
수정 위치(index.html): `SLOTS`(지면) · `TPLS`/`ART`(템플릿) · `COMMON_RULES` · `rulesFor()` · `buildDesign()`
