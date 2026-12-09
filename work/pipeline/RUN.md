# 오정인 업무 대시보드 — 매일 갱신 실행 지침

매일 07:5x(KST) 예약 실행이 이 문서를 처음부터 끝까지 읽고 그대로 수행합니다. 한국어로 진행, 시간대 Asia/Seoul.
결과 페이지: https://doctorville.github.io/portal/work/ (공개 저장소 `doctorville/portal`의 `work/` 폴더)

## 절대 규칙
- **개인정보(자문위원 이름·메일·근무처 원본, 남도처 거래처 상세)는 GitHub에 올리지 않는다.** 저장소에는 `build.py`가 마스킹한 `work/data.json`만 커밋한다. `raw/`, `out/*.csv`, `advisor_state.json`은 커밋 금지.
- 원본 로그는 Google Drive(doctorville123@gmail.com) 폴더 **"오정인 업무 대시보드 로그"**(folderId `1XTID-uEQFD1-OLAkNKTePnNLBQEAmJzg`)에만 저장한다. 공유 설정은 바꾸지 않는다.
- 메일은 읽기만 한다(읽음 처리·회신·전달·삭제·발송 금지). 캘린더는 조회만 한다. 다른 예약 업무는 수정하지 않는다.
- 작업 디렉터리 `WD=/tmp/wd` (raw, out 하위 폴더). 스크립트는 `portal/work/pipeline/`에 있다.

## 0. 준비
1. `add_repo`(owner `doctorville`, repo `portal`, access `push`) → 안내대로 `git clone --depth 1` 후 `cd portal`.
2. `TODAY=$(TZ=Asia/Seoul date +%F)`, `mkdir -p /tmp/wd/raw /tmp/wd/out`, `cp work/data.json /tmp/wd/prev.json`.

## 1. 예약 업무 목록 → raw/triggers.json
- `list_triggers`(limit 50). 각 항목을 `{"id","name","cron":cron_expression,"enabled","next_run_at","last_run":{"status","fired_at","finished_at"},"needs_device": bound_device 존재 여부}`로 정리. 이 대시보드 갱신 작업 자신('오정인 업무 대시보드 매일 갱신')은 제외(빌드가 따로 추가).
- 이름에 'HIRA'가 들어간 작업은 이름 끝에 "(심사청구 콘텐츠)"를 붙인다.

## 2. 일일 메일요약 → raw/mail_summaries.json, raw/mail_latest.json
- `mail_search`(query "일일 메일요약", folderId 1, 최근 45일, count 100). 각 메일 `{"mailId","date":receivedTime 앞 16자,"subject":<mark> 제거,"warning": 미리보기에 '⚠'로 시작하는 문장이 있으면 그 문장(사람 이름 제외), 없으면 ""}`.
- 가장 최근 요약 메일 1통만 `mail_read` → `mail_latest.json`: `{"mailId","date","urgent":[{"from":"소속(이름 쓰지 말 것)","subject","request","deadline"}],"partners":["제목 요약"…],"notRegistered":"등록하지 못한 일정 요약 한 줄","note":""}`. 비밀번호·계정·금액·전화번호는 옮기지 않는다.

## 3. 구글 캘린더 → raw/calendar.json
- `list_events`(calendarId `ojungin@gmail.com`, startTime=이번 달 1일 00:00, endTime=+45일, orderBy startTime, pageSize 250, 다음 페이지까지).
- 각 일정 `{"title","start":dateTime 앞 16자(종일이면 date),"end":(종일이면 구글 end.date 그대로 = 다음날),"location","source"}`. source: 설명에 '메일 자동등록' → "mail", '캘린더 동기화' → "works", 그 외 "manual".
- 제목 속 사람 이름(괄호 안 'OOO 교수', '대웅 OOO' 등)은 지우고 적는다. 상태가 cancelled인 일정, 가족·생일 등 개인 일정은 넣지 않는다.
- 파일 형태: `{"calendarId":"ojungin@gmail.com","calendarName":"업무","range":[시작일,종료일],"events":[…]}`

## 4. 남도처 → raw/namdo_mails.json, raw/namdo_sheet.json
- `mail_search` 키워드 "남도처", "고객관리대행", "이관 승인" (최근 120일, count 100). mailId로 합치고 남도처·고객관리대행서비스와 무관한 메일(해피톡 이관, 통합회원 이관 등)은 제외. "[일일 메일요약]" 제외.
- 각 메일 `{"mailId","folderId","date":"YYYY-MM-DDTHH:MM","fromName","fromOrg","subject","kind","summary"}`. kind: 외부의 승인/처리 요청 = "요청", 오정인 발송 회신 = "회신", 오정인 외 엠서클 인원의 회신 = "회신(타인)", 요청자의 확인 답장 = "수신확인", 수수료·세금계산서 = "정산", 그 외 오정인 발송 = "발송". summary는 금액·사업자번호 없이 한 줄.
- 시트 `read_file_content`(fileId `100HNUprPz4ZMUuyF43aLNVP4UjjzfmcYu96gL9CigOM`) → `{"sheetId":…, "lastUpdated":작성기준 탭 '최종 갱신', "trackingStart":"2026-12-05", "requests":[{"no","date","type","direction","client","count","status","resNo","resDate","mailId":비고의 mailId 숫자}], "responses":[{"no","date","reqNo","result","followup"}]}`. 사업자번호·코드·금액은 옮기지 않는다.

## 5. 심사청구 콘텐츠(HIRA) → raw/hira.json
- Drive `search_files`(`parentId = '1OJoZnKkpZxtDREHB3yM8gRzfbyp-1pA-'`, excludeContentSnippets, orderBy modifiedTime desc) → 날짜 폴더 목록.
- 가장 최근 폴더(최근 7일 이내 생성분이 있으면 그 폴더 전부)의 파일 목록을 조회해 `files:[{"title","size"}]` 기록.
- 형태: `{"rootFolderId":"1OJoZnKkpZxtDREHB3yM8gRzfbyp-1pA-","folders":[{"name","id","files"?}]}`. (이전 주 파일 수는 prev.json에서 이어받음)

## 6. 자문위원 → raw/advisor_search.json, raw/advisor_details.json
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

## 7. 빌드
`DASH_NOW=$(TZ=Asia/Seoul date -Iseconds) python3 work/pipeline/build.py /tmp/wd/raw /tmp/wd/out /tmp/wd/prev.json` → 출력 요약 확인.
- 검증: `grep -E '"name": "[가-힣]{3}"' /tmp/wd/out/data.json`가 비어 있어야 하고, 마스킹되지 않은 외부 메일주소(`[a-z0-9._-]{3,}@`)가 ojungin 계정 외에 없어야 한다. 하나라도 있으면 커밋하지 말고 보고.
- `python3 work/pipeline/state.py pack /tmp/wd/raw /tmp/wd/out`

## 8. Google Drive 저장 (doctorville123@gmail.com)
- 업로드 전 `search_files`(`parentId = '1XTID-uEQFD1-OLAkNKTePnNLBQEAmJzg'`)의 owner가 doctorville123@gmail.com인지 확인. 다르면 업로드하지 말고 보고.
- 아래 4개를 `create_file`로 새로 올린다(내용은 `base64Content`에 `sha256:<sha256sum 값>:<절대경로>` 파일 참조 사용, 직접 옮겨 적지 않음):
  `자문위원_등록로그`(text/csv → 시트 변환), `자문위원_요청목록`(text/csv), `남도처_메일_수발신로그`(text/csv), `advisor_state.json`(application/json, disableConversionToGoogleType true).
- 업로드 성공 후, 같은 폴더에서 제목이 같은 **이전 파일**만 `trash_file`(이 커넥터가 만든 파일만 가능). 새 파일 업로드가 실패하면 이전 파일은 지우지 않는다.

## 9. GitHub 반영
- `cp /tmp/wd/out/data.json work/data.json` → `git add work/data.json` (다른 파일 추가 금지) → `git commit -m "work-dashboard: daily refresh $TODAY"` → `git -c push.negotiate=true push origin HEAD:main`. 거부되면 `git fetch --depth=50 origin main && git rebase origin/main` 후 1회 재시도, 또 실패하면 `claude/work-dashboard-$TODAY` 브랜치로 푸시하고 보고.

## 10. 보고
- 최종 응답: 갱신 시각, 경고(alerts) 목록, 자문위원 명단 반영 n/m, Drive 업로드 결과, 커밋 해시.
- alerts에 level "error"가 있거나 실패 단계가 있으면 푸시 알림으로 핵심 2~3줄을 보낸다.
