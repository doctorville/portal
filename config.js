// 통합 포털 설정 (공개값만 — 비밀키 넣지 말 것)
window.PORTAL_CONFIG = {
  nhostSubdomain: 'ofujfkotwuqgiqiiygpq',
  nhostRegion: 'ap-southeast-1',
  handoffTtlSec: 120, // 서비스 이동용 1회 토큰 유효시간
  // mode: open(포털 로그인 사용자 전원) · nhost/ops/seminar/supabase(자동 로그인) · external(외부 모듈, 사이트 자체 로그인) · post(앱 자체 사용자 확인 후 자동 로그인)
  services: [
    { key: 'proposal', name: '제안서 생성기', desc: '기관별 맞춤 제안서·웹브로셔·PPT 자동 생성', url: 'https://doctorville.github.io/drville-proposal/', mode: 'open' },
    // 배너 생성기: 제안서 생성기와 같은 '포털 로그인 사용자' 권한(proposal)을 공유. AI 프록시도 같은 권한으로 확인
    { key: 'banner', svcKey: 'proposal', name: '배너광고 디자인 생성기', desc: '닥터빌·팜빌 지면 규격·템플릿 기반 배너 시안 생성·편집·PNG 내보내기', url: 'https://doctorville.github.io/portal/banner/', mode: 'open' },
    { key: 'dash', name: '닥터빌 · 팜빌 운영 대시보드', desc: '매출·회원·세미나·광고 지표', url: 'https://doctorville.github.io/doctorville_dash/', mode: 'nhost' },
    { key: 'monthly', name: '팀워크 · 주간 업무 보고', desc: '주간보고·목표·인수인계', url: 'https://doctorville.github.io/monthly/', mode: 'nhost' },
    { key: 'ops', name: '사업부 업무·위험 모니터', desc: '주요업무·KPI·위험신호·요약보고', url: 'https://doctorville-ops-monitor.vercel.app/', mode: 'ops' },
    { key: 'seminar', name: '세미나 관리자', desc: '세미나 일정·신청 현황·진행업체·회원 관리', url: 'https://doctorville.github.io/doctorville-seminar/admin/', mode: 'seminar' },
    // 세미나 신청 사이트: 세미나 관리자는 자동 로그인(관리자 권한), 그 외는 사이트로 이동만 (회원 아이디 로그인)
    { key: 'seminarSite', svcKey: 'seminar', name: '세미나 신청 사이트', desc: '라이브세미나·웹심포지움 일정 신청 (회원·진행업체용)', url: 'https://doctorville.github.io/doctorville-seminar/', mode: 'seminar', target: 'site', fallback: 'external' },
    // 팜빌 협업 관리 (이전 팜빌 활성화 PM, 별도 Supabase): 앱에 등록된 사용 중 계정만 자동 로그인
    { key: 'pharm', name: '팜빌 협업 관리', desc: '협력팀 목표(OKR)·실행전략·업무·보고서 관리', url: 'https://doctorville.github.io/pharmville-pm/', mode: 'supabase', handoff: 'handoff-pharm' },
    // 외부 모듈: 아직 SSO 미연동 → 클릭 시 사이트 자체 로그인. 사이트에 POST /auth/portal 이 생기면 mode 를 'ops' 로 바꾸면 자동 로그인
    { key: 'ad', name: '광고 데이터', desc: '배너·광고 원본 데이터 리포트 (외부 모듈)', url: 'https://doctorville-ad-report.hamme.chatgpt.site/', mode: 'external' },
    { key: 'monreport', name: '엠서클 월간 성과 보고', desc: '월간 성과 보고 통합 솔루션 (외부 사이트)', url: 'https://ax.mcircle.co.kr/monreport/login', mode: 'external' },
    // post: 포털 토큰(pat)을 postUrl 로 폼 POST → 해당 앱이 자기 사용자 목록으로 판단해 자동 로그인 (미등록자는 앱이 거절)
    { key: 'contract', name: '플랫폼 계정·계약관리', desc: '플랫폼 운영 계정·계약·외부담당자 관리 (등록된 사용자만)', url: 'https://script.google.com/macros/s/AKfycbw_HIUtx_zDdbTDZ6Gifkjux2eRj4JlPZ_CU1fol6YvXSrOcp6JQinYWOrJNfPpEBxq/exec', mode: 'post' },
  ],
}
