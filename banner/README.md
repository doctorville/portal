# 배너광고 디자인 생성기

- 주소: https://doctorville.github.io/portal/banner/ (업무 포털 로그인 필요, 제안서 생성기와 같은 권한)
- 규격·템플릿 기준: 비공개 저장소 `doctorville/dv-pv-design-archive` (배너 디자인 아카이브)
- AI: 제안서 생성기 AI 프록시 `/analyze` 사용 (`config.js`). 이미지 원본은 보내지 않고 크기·주요 색만 전달.

이 폴더는 공개 저장소에 있으므로 광고주 소재·캡처·계약 정보를 넣지 마세요. 지면 규격과 템플릿 색상만 포함합니다.
수정 위치(index.html): `SLOTS`(지면) · `TPLS`/`ART`(템플릿) · `COMMON_RULES` · `rulesFor()` · `buildDesign()`
