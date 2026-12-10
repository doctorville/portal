// 배너 생성기 설정 (공개값만 — 비밀키 넣지 말 것)
// apiBase: AI 프록시(Cloudflare Worker) 주소. 제안서 생성기와 같은 프록시의 /analyze 를 사용합니다.
//  - 업무 포털 로그인 토큰이 있어야 동작하며, https://doctorville.github.io 에서만 허용됩니다.
//  - 비워 두면 AI 없이 규칙 기반 생성만 사용합니다.
window.BANNER_CONFIG = {
  apiBase: 'https://drville-proposal-api.doctorville123.workers.dev',
};
