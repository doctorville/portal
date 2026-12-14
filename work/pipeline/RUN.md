# 오정인 통합 업무 — 매일 실행 지침 (메일 요약 · 남도처 관리대장 · 대시보드)

매일 07:46(KST) 예약 실행 '오정인 통합 업무 매일 실행'이 이 문서를 처음부터 끝까지 읽고 **Part A → Part B → Part C** 순서로 수행합니다. 한국어, 시간대 Asia/Seoul.
결과 페이지: https://doctorville.github.io/portal/work/ (공개 저장소 `doctorville/portal`의 `work/` 폴더, 비밀번호 로그인)

**대시보드 비밀번호**: 예약 작업 프롬프트에 적힌 값을 환경변수 `DASH_PW`로만 쓴다(`export DASH_PW=...`). 이 문서·파일·커밋·보고·푸시 알림 어디에도 비밀번호를 적지 않는다. 데이터는 `pipeline/crypt.py`로 암호화한 `work/data.enc.json`만 커밋한다(평문 `data.json` 커밋 금지).
한 Part가 실패해도 다음 Part는 계속 진행하고, 실패 내용은 최종 보고·대시보드에 남긴다.

## 절대 규칙
- **개인정보(자문위원 이름·메일·근무처 원본, 남도처 거래처 상세)는 GitHub에 올리지 않는다.** 저장소에는 `build.py`가 마스킹한 데이터를 비밀번호로 암호화한 `work/data.enc.json`만 커밋한다. `raw/`, `out/*.csv`, `advisor_state.json`은 커밋 금지. 마스킹 규칙: 이름 가운데 글자, 메일 @ 앞 3글자.
- 원본 로그는 Google Drive(doctorville123@gmail.com) 폴더 **"오정인 업무 대시보드 로그"**(folderId `1XTID-uEQFD1-OLAkNKTePnNLBQEAmJzg`)에만 저장한다. 공유 설정은 바꾸지 않는다.
- 메일은 읽음 처리·회신·전달·삭제하지 않는다(본문 확인으로 읽음이 된 메일은 C2-1 규칙대로 즉시 '읽지 않음'으로 되돌린다). 메일 발송은 A5의 본인 앞 요약 메일 1통만 허용.
- 구글 캘린더 쓰기는 A3·A4의 일정 추가(ojungin@gmail.com의 "업무" 캘린더, calendarId `ojungin@gmail.com`)만 허용. 참석자 초대 금지, 기존 일정 수정·삭제 금지. doctorville123 등 다른 계정·캘린더에는 절대 등록하지 않는다.
- 다른 예약 업무는 수정하지 않는다. 작업 디렉터리 `/tmp/wd` (raw, out). 스크립트는 `portal/work/pipeline/`.

## 0. 준비
1. `add_repo`(owner `doctorville`, repo `portal`, access `push`) → 안내대로 `git clone --depth 1` 후 `cd portal`.
2. `TODAY=$(TZ=Asia/Seoul date +%F)`, `mkdir -p /tmp/wd/raw /tmp/wd/out`, `python3 work/pipeline/crypt.py dec work/data.enc.json /tmp/wd/prev.json` (실패하면 prev 없이 진행).


## 수동 갱신 모드 (예약 작업 '오정인 업무 대시보드 수동 갱신')
- 일정 없이 '지금 실행'으로 돌리는 실행이다. **요약 메일(A5)은 절대 보내지 않는다** — 하루 1통 규칙 유지.
- 기본: Part B → Part C. 추가 메시지 "C만" → Part C만. "캘린더 포함" → A3·A4(구글 캘린더 등록)를 Part B 앞에 수행(중복 확인 필수).
- C2의 mail_latest.json은 기존 최신 요약 메일 기준으로 만든다. C1 triggers.json에는 이 수동 갱신 작업도 넣는다(빌드가 표시).
- 커밋 메시지: "work-dashboard: manual refresh $TODAY HH:MM".

# Part A. 네이버웍스 미확인 메일 요약 + 구글 캘린더 등록 (평일만 — 토·일은 건너뜀)

## A1. 메일 수집 (네이버웍스 mail_*)
- `mail_list_folders` 후 받은메일함(0)과 사용자 폴더(콘텐츠운영팀 101, 마케팅팀 102, 엠서클 104, 제휴협력(외부) 105, 팜빌 106, AI invoice 107 등)에서 읽지 않은 메일을 조회한다(결과의 status가 "Unread"인 것만 직접 거른다).
- 대상: 직전 평일 실행 이후(최근 24시간, 월요일은 금요일 07:46 이후) 수신된 읽지 않은 메일. 목록이 부족하면 `mail_search`(query "*", folderId, startTime/endTime UTC Z)로 보완. 미리보기로 충분하면 mail_read 생략.
- 제목이 "[일일 메일요약]"으로 시작하는 메일 제외. 뉴스 다이제스트·주요기사·해외의학정보·발송실패·Redmine·모두싸인·광고·인증번호·보안링크는 '기타'로 한 줄 처리.
- 필요한 메일만 `mail_read`. 결과가 파일로 저장되면 python으로 HTML을 제거해 읽는다.

## A2. 요약 정리
- [즉시 대응 필요] 팀장님께 직접 요청·회신 기한이 있는 메일: 발신자 / 제목 / 요청사항 / 기한
- [협력사·외부] 합의사항·일정·담당자 / [내부 공유·보고] / [팀원 진행 업무] / [기타] 건수와 제목 / [일정 미정]
- 구두(유선) 합의 언급이 있으나 문서화되지 않은 건은 '기록화 필요', 계약 조건·전략 내용은 '외부 공유 전 승인 필요'로 표시.
- 비밀번호·계정·줌 암호·카드/계좌번호 등 민감정보는 요약·캘린더에 옮기지 않는다.

## A3. 메일 기반 일정 → 구글 캘린더 (Google Calendar 커넥터, Chrome 사용 안 함)
- 대상: 오늘 이후 날짜가 명시된 회의·미팅·세미나·행사, 제출·회신 마감. 지난 일정·날짜 불명확 일정은 등록하지 않는다(→ [일정 미정]).
- 제목: "[마감] …", "[회의] …", "[행사] …". 설명: 출처 메일(발신자 소속, 제목, 수신일) + 핵심 1~2줄 + 마지막 줄 "네이버웍스 메일 자동등록".
- 시간이 있으면 해당 시각(기본 1시간), 없으면 종일(allDay true, endTime = 다음날 00:00, availability FREE).
- **이전 요약 메일의 '등록하지 못한/등록 대기 일정' 중 아직 오지 않은 일정도 함께 등록한다**(직전 3회분 요약 메일 확인).

## A4. 네이버웍스 캘린더 → 구글 캘린더 동기화
- `calendar_list_personal_calendars` → 각 캘린더(오정인, 닥터빌_콘텐츠운영팀, 닥터빌사업부 팀장방, [25] 닥터빌사업부 등)에 `calendar_list_events`(오늘 00:00 ~ 30일 후, 형식 예 `2026-12-10T00:00:00%2B09:00`).
- 대상: 현재 이후 시작 일정. 오정인(ojungin@mcircle.biz) partstat이 DECLINED면 제외.
- recurringEventId가 있는 회차는 개별 등록. RRULE만 있는 원본 시리즈는 구글에 같은 제목의 반복 일정이 없을 때만 `recurrenceData`로 1개 등록.
- 제목 "[회의] " + 원래 제목(이미 [ ]로 시작하면 그대로, 종일이면 "[행사] "). 장소 그대로. 설명: "출처: 네이버웍스 캘린더(<캘린더명>)", 주최자 이름(소속), 목적 한 줄, 마지막 줄 "네이버웍스 캘린더 동기화". 참석자 목록·링크 암호는 넣지 않는다.
- 웍스 일정의 시간/장소가 이전 동기화분과 달라졌거나 사라졌으면 구글 일정을 고치지 말고 요약의 [변경 확인 필요]에 남긴다.

## A3·A4 공통 — 등록 방법
- 먼저 `list_events`(calendarId `ojungin@gmail.com`, 오늘 ~ +45일)로 기존 일정을 읽어 둔다. 같은 날짜에 같은 제목 또는 같은 시간대 같은 내용이 있으면 건너뛴다(메일 기반·웍스 동기화 사이도 서로 중복 확인).
- `create_event`(calendarId `ojungin@gmail.com`, summary, startTime/endTime은 오프셋 없는 현지시각, location, description, notificationLevel "NONE"). attendees는 절대 넣지 않는다.
- 커넥터 오류 시 1회 재시도, 그래도 실패하면 등록실패로 [등록하지 못한 일정]에 남긴다.

## A5. 요약 메일 발송 (네이버웍스 mail_send)
- 수신자 ojungin@mcircle.biz 1명만(참조·숨은참조 없음).
- 제목: "[일일 메일요약] YYYY-MM-DD(요일) 읽지 않은 메일 N건 / 일정 등록 M건(메일 a·웍스 b)"
- 본문(HTML): A2 내용 + [오늘 등록한 일정 - 메일 기반] 표 + [오늘 등록한 일정 - 웍스 동기화] 표 + [등록하지 못한 일정](사유) + [건너뛴 일정] + [변경 확인 필요]. 등록 실패가 있으면 본문 첫 줄에 "⚠ 구글 캘린더 등록 실패: <사유>"를 넣는다(대시보드가 이 문장을 경고로 읽음).
- 읽지 않은 메일 0건이어도 "신규 미확인 메일 없음" + 동기화 결과로 발송.

## A6. 대시보드 입력
- `/tmp/wd/raw/mail_latest.json`: `{"mailId":발송 메일 ID(모르면 0),"date":TODAY,"urgent":[{"from":"소속(이름 쓰지 말 것)","subject","request","deadline"}],"partners":["제목 요약"],"notRegistered":"등록 못한 일정 요약 한 줄(없으면 '')","note":""}`

# Part B. 남도처 관리대장 등록 (매일)

시트 "남도처 요청·회신 관리대장"(doctorville123@gmail.com 소유) ID `100HNUprPz4ZMUuyF43aLNVP4UjjzfmcYu96gL9CigOM`, URL https://docs.google.com/spreadsheets/d/100HNUprPz4ZMUuyF43aLNVP4UjjzfmcYu96gL9CigOM/edit . 새 시트·새 파일을 만들지 않는다. 기존 행은 수정·삭제하지 않는다(B4의 세 칸 갱신만 예외).

## B1. 메일 수집
- `mail_search` 최근 3일, 키워드 "남도처", "이관", "재이관", "고객관리대행" 각각 → mailId로 합친다. 남도처/고객관리대행서비스와 무관한 메일 제외. 필요한 메일만 `mail_read`로 표의 구분·사업자번호·코드·거래처명·이관기준점·월 누적 기준점 추출.
## B2. 분류
- 요청: 외부(예: 대웅제약 영업지원팀)의 승인/처리 요청 → '요청사항' 탭. 회신: 오정인이 보낸 RE: 메일 또는 요청 건 답장 → '회신내용' 탭.
## B3. 중복 확인
- `read_file_content`로 두 탭을 읽고, '메일 제목'+'접수일시(회신일시)'가 같거나 비고에 같은 mailId가 있으면 건너뛴다.
## B4. 행 추가 형식 (값은 텍스트, 사업자번호·코드 앞자리 0 보존)
- 요청사항: No(REQ-nnn) | 접수일시(YYYY-MM-DD HH:MM) | 요청자 | 요청자 소속 | 요청자 메일 | 참조(CC) "이름(소속)" | 메일 제목 | 요청 구분(이관/재이관/기타) | 이관 방향 | 거래처명(현재) | 거래처명(표기) | 사업자번호 | 거래처코드 | 처수 | 이관기준점 | 해당 월 누적 기준점 | 요청 상세 | 처리상태(접수/검토중/승인 완료/반려/보류) | 회신 No | 회신일시 | 비고("mailId:nnnn" + 불일치·확인 필요)
- 회신내용: No(RES-nnn) | 회신일시 | 회신자 | 수신자 | 참조(CC) | 관련 요청 No | 메일 제목 | 회신 결과(승인/반려/보류/추가자료 요청/안내) | 회신 요지 | 후속 조치 | 비고("mailId:nnnn")
- 거래처가 여럿이면 거래처별 한 행, 같은 요청 No 뒤에 -1, -2. 새 회신이 기존 요청에 대한 것이면 그 요청 행의 처리상태·회신 No·회신일시만 갱신. 본문과 표가 다르면 비고에 "확인 필요".
## B5. 시트 쓰기 (순서대로 시도)
- (a) Google Sheets 커넥터 도구가 있으면 RAW 입력으로 마지막 행 아래 추가.
- (b) 없으면 Claude in Chrome으로 위 URL + `?authuser=doctorville123@gmail.com`을 열어 계정이 doctorville123@gmail.com인지 확인 후 첫 빈 행에 입력. 계정이 다르거나 미로그인이면 입력하지 않는다. 비밀번호 입력 금지. 작업 후 탭 닫기.
- (c) 둘 다 불가하면 시트에 쓰지 않고, 등록할 행 내용을 최종 보고와 푸시 알림에 남긴다(대시보드에는 '관리대장 미반영'으로 표시됨).
- 시트 '작성기준' 탭의 '최종 갱신'을 TODAY로 바꾼다(쓰기 가능할 때만).

# Part C. 대시보드 갱신 (매일)

## C1. 예약 업무 목록 → raw/triggers.json
- `list_triggers`(limit 50). 각 항목을 `{"id","name","cron":cron_expression,"enabled","next_run_at","last_run":{"status","fired_at","finished_at"},"needs_device": bound_device 존재 여부}`로 정리. 이 통합 업무 자신도 포함한다(빌드가 하위 3개 업무로 나눠 표시). 비활성화된 기존 개별 업무는 config.json의 retiredTriggers로 화면에서 빠진다.
- 이름에 'HIRA'가 들어간 작업은 이름 끝에 "(심사청구 콘텐츠)"를 붙인다.

## C2. 일일 메일요약 → raw/mail_summaries.json, raw/mail_latest.json
- `mail_search`(query "일일 메일요약", folderId 1, 최근 45일, count 100). 각 메일 `{"mailId","date":receivedTime 앞 16자,"subject":<mark> 제거,"warning": 미리보기에 '⚠'로 시작하는 문장이 있으면 그 문장(사람 이름 제외), 없으면 ""}`.
- Part A를 오늘 수행했다면 A6에서 만든 `mail_latest.json`을 그대로 쓴다. 아니면 가장 최근 요약 메일 1통만 `mail_read` → `mail_latest.json`: `{"mailId","date","urgent":[{"from":"소속(이름 쓰지 말 것)","subject","request","deadline"}],"partners":["제목 요약"…],"notRegistered":"등록하지 못한 일정 요약 한 줄","note":""}`. 비밀번호·계정·금액·전화번호는 옮기지 않는다.

## C2-1. 미확인 메일 간략 내용 → raw/unread_mails.json (매일·수동 모두)
- `mail_list_folders`로 unreadMailCount가 있는 폴더(보낸메일함·임시보관함·휴지통·스팸 제외)만 `mail_list_folder_messages`(isRead false, count 50)로 조회하고 status "Unread"만 남긴다. 최근 14일 이내, 최대 40건(최신순). "[일일 메일요약]" 제외.
- 각 메일 한 줄 요약: 제목·미리보기로 충분하면 그대로, 부족하면 `mail_read`로 본문 확인. **`mail_read`로 연 메일은 즉시 `mail_mark_status`(readStatus false)로 '읽지 않음'으로 되돌린다**(이 용도 외 mail_mark_status 사용 금지). 결과가 파일로 저장되면 python으로 HTML을 제거해 읽는다.
- 형태: `{"asOf":"YYYY-MM-DD HH:MM","items":[{"mailId","folder":폴더명,"received":"YYYY-MM-DD HH:MM","fromName","fromOrg","subject","category","summary","deadline","action"}]}`
  - category: "즉시 대응"(팀장님께 직접 요청·기한) / "협력사·외부" / "내부 공유" / "팀원 진행" / "기타"(뉴스·알림·광고·보안링크·인증번호)
  - summary: 핵심 1~2문장. **사람 이름은 쓰지 말고 역할로**(예: 배너 세팅 담당, 발신자). 메일주소·전화번호·비밀번호·계좌·금액·계약 조건은 넣지 않는다. 구두 합의 언급이 있으면 "기록화 필요"를 붙인다.
  - deadline: 명시된 기한(없으면 ""), action: 팀장님 조치 한 줄(없으면 "참고" 또는 "").

## C3. 구글 캘린더 → raw/calendar.json
- `list_events`(calendarId `ojungin@gmail.com`, startTime=이번 달 1일 00:00, endTime=+45일, orderBy startTime, pageSize 250, 다음 페이지까지).
- 각 일정 `{"title","start":dateTime 앞 16자(종일이면 date),"end":(종일이면 구글 end.date 그대로 = 다음날),"location","source"}`. source: 설명에 '메일 자동등록' → "mail", '캘린더 동기화' → "works", 그 외 "manual".
- 제목 속 사람 이름(괄호 안 'OOO 교수', '대웅 OOO' 등)은 지우고 적는다. 상태가 cancelled인 일정, 가족·생일 등 개인 일정은 넣지 않는다.
- 파일 형태: `{"calendarId":"ojungin@gmail.com","calendarName":"업무","range":[시작일,종료일],"events":[…]}`

## C4. 남도처 → raw/namdo_mails.json, raw/namdo_sheet.json
- `mail_search` 키워드 "남도처", "고객관리대행", "이관 승인" (최근 120일, count 100). mailId로 합치고 남도처·고객관리대행서비스와 무관한 메일(해피톡 이관, 통합회원 이관 등)은 제외. "[일일 메일요약]" 제외.
- 각 메일 `{"mailId","folderId","date":"YYYY-MM-DDTHH:MM","fromName","fromOrg","subject","kind","summary"}`. kind: 외부의 승인/처리 요청 = "요청", 오정인 발송 회신 = "회신", 오정인 외 엠서클 인원의 회신 = "회신(타인)", 요청자의 확인 답장 = "수신확인", 수수료·세금계산서 = "정산", 그 외 오정인 발송 = "발송". summary는 금액·사업자번호 없이 한 줄.
- Part B 처리 후 시트 `read_file_content`(fileId `100HNUprPz4ZMUuyF43aLNVP4UjjzfmcYu96gL9CigOM`) → `{"sheetId":…, "lastUpdated":작성기준 탭 '최종 갱신', "trackingStart":"2026-12-05", "requests":[{"no","date","type","direction","client","count","status","resNo","resDate","mailId":비고의 mailId 숫자}], "responses":[{"no","date","reqNo","result","followup"}]}`. 사업자번호·코드·금액은 옮기지 않는다.

## C5. 심사청구 콘텐츠(HIRA) → raw/hira.json
- Drive `search_files`(`parentId = '1OJoZnKkpZxtDREHB3yM8gRzfbyp-1pA-'`, excludeContentSnippets, orderBy modifiedTime desc) → 날짜 폴더 목록.
- 가장 최근 폴더(최근 7일 이내 생성분이 있으면 그 폴더 전부)의 파일 목록을 조회해 `files:[{"title","size"}]` 기록.
- 형태: `{"rootFolderId":"1OJoZnKkpZxtDREHB3yM8gRzfbyp-1pA-","folders":[{"name","id","files"?}]}`. (이전 주 파일 수는 prev.json에서 이어받음)

## C6. 자문위원 → raw/advisor_search.json, raw/advisor_details.json
1. **상태 복원**: Drive 폴더 `1XTID-uEQFD1-OLAkNKTePnNLBQEAmJzg`에서 `title = 'advisor_state.json'` 검색(최신 1개) → `download_file_content` → 저장된 파일 경로로 `python3 work/pipeline/state.py unpack <경로> /tmp/wd/raw`. (내용을 대화에 옮겨 적지 않는다)
2. **검색**: `mail_search`(query "자문위원", 최근 1년, count 200, nextCursor 끝까지). 결과가 파일로 저장되면 그 경로를, 대화에 바로 나온 작은 페이지는 `/tmp/wd/raw/search_extra.json`에 mails 배열(필드: mailId, folderId, from{name,email}, subject, receivedTime, body 앞 200자)로 정리한 뒤
   `python3 work/pipeline/merge_search.py /tmp/wd/raw/advisor_search.json <파일들…>`
3. 임시 빌드로 미반영 목록 확인: `python3 work/pipeline/build.py /tmp/wd/raw /tmp/wd/out /tmp/wd/prev.json` → `out/data.json`의 `advisors.unparsed`(최신순 요청 mailId).
4. **명단 채우기(실행당 최대 12건, 최신 요청부터)**: 각 요청에 대해
   - 그 스레드의 오정인 회신 메일이 있으면 **회신 메일**을 `mail_read`(인용된 요청 표 + 회신 본문이 함께 있음), 없으면 요청 메일을 `mail_read`.
   - 결과가 파일로 저장되면: `python3 work/pipeline/parse_mail.py <파일> --quoted > /tmp/wd/p.json` → `python3 work/pipeline/add_detail.py /tmp/wd/raw parsed /tmp/wd/p.json <요청mailId>`. 표가 여러 요청분을 인용해 섞여 있으면 `--quoted` 없이 요청 메일을 다시 파싱한다.
   - 대화에 바로 나오면: 표의 병원명·성함·닥터빌 아이디(메일)를 `add_detail.py … detail '{"mailId":요청ID,"consultId","consultTitle","rows":[…]}'`로 저장.
   - 회신 본문(Original Message 위 본인 작성분)에 특정 선생님 예외(비회원·통합회원 없음·등록 불가 등)가 있으면 `add_detail.py … reply '{"mailId":회신ID,"ownText":"요지","exceptions":[{"name","status":"등록불가|확인필요|등록완료","note"}]}'`. 예외 없이 완료면 exceptions는 빈 배열.
5. 최근 14일 내 오정인 회신 중 미리보기에 "한분/일부/불가/필요/비회원"이 있는데 replies에 없는 회신도 같은 방식으로 읽어 기록한다.

## C7. 빌드
`DASH_NOW=$(TZ=Asia/Seoul date -Iseconds) python3 work/pipeline/build.py /tmp/wd/raw /tmp/wd/out /tmp/wd/prev.json` → 출력 요약 확인.
- 검증: `grep -E '"name": "[가-힣]{3}"' /tmp/wd/out/data.json`가 비어 있어야 하고, 마스킹되지 않은 외부 메일주소(`[a-z0-9._-]{3,}@`)가 ojungin 계정 외에 없어야 한다. 하나라도 있으면 커밋하지 말고 보고.
- `python3 work/pipeline/state.py pack /tmp/wd/raw /tmp/wd/out`

## C8. Google Drive 저장 (doctorville123@gmail.com)
- 업로드 전 `search_files`(`parentId = '1XTID-uEQFD1-OLAkNKTePnNLBQEAmJzg'`)의 owner가 doctorville123@gmail.com인지 확인. 다르면 업로드하지 말고 보고.
- 아래 4개를 `create_file`로 새로 올린다(내용은 `base64Content`에 `sha256:<sha256sum 값>:<절대경로>` 파일 참조 사용, 직접 옮겨 적지 않음):
  `자문위원_등록로그`(text/csv → 시트 변환), `자문위원_요청목록`(text/csv), `남도처_메일_수발신로그`(text/csv), `advisor_state.json`(application/json, disableConversionToGoogleType true).
- 업로드 성공 후, 같은 폴더에서 제목이 같은 **이전 파일**만 `trash_file`(이 커넥터가 만든 파일만 가능). 새 파일 업로드가 실패하면 이전 파일은 지우지 않는다.

## C9. GitHub 반영
- `python3 work/pipeline/crypt.py enc /tmp/wd/out/data.json work/data.enc.json` → `git add work/data.enc.json` (다른 파일 추가 금지, `cryptography` 모듈이 없으면 `pip install --break-system-packages cryptography`) → `git commit -m "work-dashboard: daily refresh $TODAY"` → `git -c push.negotiate=true push origin HEAD:main`. 거부되면 `git fetch --depth=50 origin main && git rebase origin/main` 후 1회 재시도, 또 실패하면 `claude/work-dashboard-$TODAY` 브랜치로 푸시하고 보고.

## C10. 보고
- 최종 응답: 갱신 시각, 경고(alerts) 목록, 자문위원 명단 반영 n/m, Drive 업로드 결과, 커밋 해시.
- alerts에 level "error"가 있거나 실패 단계가 있으면 푸시 알림으로 핵심 2~3줄을 보낸다.
