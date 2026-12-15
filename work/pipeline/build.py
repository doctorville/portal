#!/usr/bin/env python3
"""오정인 업무 대시보드 — 데이터 빌드 스크립트

입력(raw 폴더, 정기 실행 때 커넥터 결과를 정리해 저장 / 저장소에 커밋하지 않음):
  triggers.json        예약 업무 목록(list_triggers 요약)
  mail_summaries.json  [일일 메일요약] 발송 메일 목록
  mail_latest.json     최신 요약 메일 하이라이트
  calendar.json        구글 캘린더(ojungin@gmail.com '업무') 일정
  namdo_mails.json     남도처·고객관리대행 관련 수신/발송 메일
  namdo_sheet.json     '남도처 요청·회신 관리대장' 시트 요약
  hira.json            HIRA 고시 모니터링 Drive 폴더(심사청구 콘텐츠) 현황
  advisor_search.json  '자문위원' 메일 검색 결과(제목·미리보기)
  advisor_details.json 요청 메일별 자문위원 명단(이름·메일·근무처) + 회신 예외  ※개인정보

출력(out 폴더):
  data.json                  대시보드용(개인정보 마스킹) → GitHub 공개 저장소
  자문위원_등록로그.csv       원본 로그(개인정보 포함) → Google Drive 전용
  남도처_메일_수발신로그.csv  원본 로그 → Google Drive 전용
사용: python3 build.py <raw폴더> <out폴더> [이전 data.json]
"""
import csv, json, os, re, sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json'), encoding='utf-8')) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')) else {}
ACK = CFG.get('hiraAck', {})
OWNER = 'ojungin@mcircle.biz'
EXC = re.compile(r'한\s*분|두\s*분은|일부|불가|안\s*되었|안되었|필요합|필요\s|없는 것|미가입|비회원|확인이\s*안')

def now():
    v = os.environ.get('DASH_NOW')
    return datetime.fromisoformat(v).astimezone(KST) if v else datetime.now(KST)

def load(d, n, default):
    p = os.path.join(d, n)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default

def dt(s):
    if not s: return None
    s = s.replace('Z', '+00:00')
    if len(s) == 16: s += ':00'
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=KST)

def strip(s): return re.sub(r'<[^>]+>', '', s or '').strip()

# ---------- 마스킹 ----------
def mask_name(n):
    # 규칙: 이름 가운데 글자 마스킹 (홍길동→홍*동, 남궁민수→남**수, 2글자는 끝 글자)
    n = (n or '').strip()
    if len(n) <= 1: return n
    if len(n) == 2: return n[0] + '*'
    return n[0] + '*' * (len(n) - 2) + n[-1]

def mask_email(e):
    # 규칙: 메일주소 @ 앞 3글자 마스킹 (3글자 이하면 전부)
    e = (e or '').strip()
    if '@' not in e: return mask_name(e) if e else ''
    u, d = e.split('@', 1)
    return (u[:-3] if len(u) > 3 else '') + '***@' + d

def mask_text(t):
    t = re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', lambda m: mask_email(m.group(0)), t or '')
    t = re.sub(r'\d{3}-?\d{2}-?\d{5}', '***-**-*****', t)  # 사업자번호
    return t

def mask_client(c):
    c = (c or '').strip()
    if len(c) <= 3: return c[:1] + '**'
    return c[:2] + '*' * max(1, len(c) - 5) + c[-3:]

# ---------- 예약 업무 ----------
def cron_label(c):
    c = c.replace('CRON_TZ=Asia/Seoul ', '')
    tz_utc = 'CRON_TZ' not in c and not c.startswith('CRON_TZ')
    m, h, dom, mon, dow = c.split()[:5]
    hh, mm = int(h), int(m)
    if 'Asia/Seoul' not in c and tz_utc and not c.startswith('CRON'):
        pass
    days = {'*': '매일', '1-5': '평일', '1': '매주 월'}.get(dow, f'요일 {dow}')
    if dom != '*': days = f'매월 {dom}일'
    return days, hh, mm

def task_rows(triggers, ctx, t):
    rows = []
    for tr in triggers:
        cron = tr.get('cron') or ''
        utc = not cron.startswith('CRON_TZ=Asia/Seoul')
        days, hh, mm = cron_label(cron) if cron else ('-', 0, 0)
        if utc and cron: hh = (hh + 9) % 24
        sched = f'{days} {hh:02d}:{mm:02d}' if cron else '수동'
        lr = tr.get('last_run') or {}
        last = dt(lr.get('fired_at'))
        nxt = dt(tr.get('next_run_at'))
        health, notes = '정상', []
        if not tr.get('enabled'):
            health = '중지'; notes.append('비활성화 상태')
        elif lr.get('status') and 'SUCCEEDED' not in lr['status']:
            health = '실패'; notes.append(f"최근 실행 {lr['status']}")
        name = tr['name']
        chk = ctx.get(tr['id']) or {}
        if chk.get('health') and health == '정상':
            health = chk['health']
        notes += chk.get('notes', [])
        if tr.get('enabled') and nxt and nxt < t - timedelta(hours=2):
            notes.append('다음 실행 예정 시각이 지났는데 갱신되지 않음')
            if health == '정상': health = '주의'
        rows.append({'id': tr['id'], 'name': name, 'schedule': sched, 'enabled': tr.get('enabled', False),
                     'lastRun': last.astimezone(KST).strftime('%Y-%m-%d %H:%M') if last else '',
                     'lastStatus': (lr.get('status') or '').replace('ROUTINE_RUN_STATUS_', ''),
                     'nextRun': nxt.astimezone(KST).strftime('%Y-%m-%d %H:%M') if nxt else '',
                     'needsDevice': tr.get('needs_device', False),
                     'health': health, 'notes': notes, 'output': chk.get('output', '') or ('필요할 때 지금 실행 — 상단 ⚡ 버튼 안내' if not cron else '')})
    return rows

# ---------- 메일 요약 ----------
SUBJ = re.compile(r'(\d{4}-\d{2}-\d{2})\((.)\).*?읽지 않은 메일\s*(\d+)건\s*/\s*일정 등록\s*(\d+)건(?:\(메일\s*(\d+)·웍스\s*(\d+)\))?')

CAT_ORDER = {'즉시 대응': 0, '협력사·외부': 1, '내부 공유': 2, '팀원 진행': 3, '기타': 4}

def unread_section(u):
    items = []
    for m in (u or {}).get('items', []):
        org = m.get('fromOrg', '')
        name = m.get('fromName', '')
        sender = mask_name(name) if re.fullmatch(r'[가-힣]{2,4}', (name or '').strip()) else name  # 사람 이름(한글 2~4자)만 마스킹
        items.append({'received': m.get('received', ''), 'folder': m.get('folder', ''), 'from': sender, 'org': org,
                      'subject': mask_text(strip(m.get('subject', ''))), 'category': m.get('category', '기타'),
                      'summary': mask_text(m.get('summary', '')), 'deadline': m.get('deadline', ''), 'action': mask_text(m.get('action', ''))})
    items.sort(key=lambda x: x['received'], reverse=True)
    items.sort(key=lambda x: CAT_ORDER.get(x['category'], 9))
    cnt = {}
    for i in items: cnt[i['category']] = cnt.get(i['category'], 0) + 1
    return {'asOf': (u or {}).get('asOf', ''), 'items': items, 'counts': cnt}

def mail_section(summ, latest, t):
    rows, seen = [], set()
    for m in sorted(summ, key=lambda x: x['date'], reverse=True):
        g = SUBJ.search(strip(m['subject']))
        if not g: continue
        key = (g.group(1), g.group(3), g.group(4))
        if key in seen: continue
        seen.add(key)
        rows.append({'date': g.group(1), 'dow': g.group(2), 'sentAt': m['date'][11:16], 'unread': int(g.group(3)),
                     'registered': int(g.group(4)), 'regMail': int(g.group(5)) if g.group(5) else None,
                     'regWorks': int(g.group(6)) if g.group(6) else None, 'warning': mask_text(m.get('warning', '')),
                     'mailId': m['mailId']})
    today = t.strftime('%Y-%m-%d')
    lat = dict(latest or {})
    for k in ('urgent', 'partners', 'notRegistered'):
        if isinstance(lat.get(k), list):
            lat[k] = [{kk: mask_text(str(vv)) for kk, vv in i.items()} if isinstance(i, dict) else mask_text(str(i)) for i in lat[k]]
    return {'summaries': rows, 'latest': lat, 'todaySent': any(r['date'] == today for r in rows)}

# ---------- 캘린더 ----------
PRIVATE = re.compile(r'생신|생일|가족|병원 예약|개인')

def cal_section(cal):
    ev = []
    for e in cal.get('events', []):
        if PRIVATE.search(e.get('title', '')): continue
        end = e.get('end')
        if end and len(e['start']) == 10 and len(end) == 10:  # 종일 일정 종료일은 구글 형식(다음날)으로 저장 → 포함 종료일로 변환
            end = (datetime.fromisoformat(end) - timedelta(days=1)).strftime('%Y-%m-%d')
            if end <= e['start']: end = None
        ev.append({'title': mask_text(e['title']), 'start': e['start'], 'end': end,
                   'allDay': len(e['start']) == 10, 'location': e.get('location', ''), 'source': e.get('source', 'manual')})
    return {'calendarName': cal.get('calendarName', '업무'), 'range': cal.get('range'), 'events': ev}

# ---------- 남도처 ----------
def norm_subj(s):
    s = strip(s)
    s = re.sub(r'^\s*((RE|FW|FWD|Re|Fw|Fwd)\s*:\s*)+', '', s, flags=re.I)
    return re.sub(r'\s+', ' ', s).strip()

def namdo_section(mails, sheet, t):
    rows = sorted(mails, key=lambda m: m['date'], reverse=True)
    out, csvrows = [], []
    owner_replies = [m for m in rows if m.get('folderId') == 1 or m.get('fromName') == '오정인' or str(m.get('kind', '')).startswith('회신')]
    pending = []
    for m in rows:
        direction = '발송' if m.get('folderId') == 1 or m.get('fromName') == '오정인' else '수신'
        out.append({'date': m['date'][:16].replace('T', ' '), 'direction': direction, 'from': mask_name(m.get('fromName')),
                    'org': m.get('fromOrg', ''), 'subject': mask_text(strip(m['subject'])), 'kind': m.get('kind', ''),
                    'summary': mask_text(m.get('summary', ''))})
        csvrows.append([m['date'][:16].replace('T', ' '), direction, m.get('fromName', ''), m.get('fromOrg', ''),
                        strip(m['subject']), m.get('kind', ''), m.get('summary', ''), m['mailId']])
        if direction == '수신' and m.get('kind') == '요청':
            key = norm_subj(m['subject'])
            rep = [r for r in owner_replies if norm_subj(r['subject']) == key and r['date'] > m['date']]
            if not rep:
                age = (t - dt(m['date'])).total_seconds() / 3600
                pending.append({'date': m['date'][:16].replace('T', ' '), 'subject': mask_text(strip(m['subject'])),
                                'summary': mask_text(m.get('summary', '')), 'hours': round(age)})
    sheet_mail_ids = {str(r.get('mailId')) for r in sheet.get('requests', [])}
    since = sheet.get('trackingStart', '')
    unsynced = [o for o, m in zip(out, rows) if m.get('kind') == '요청' and str(m['mailId']) not in sheet_mail_ids and m['date'][:10] >= since]
    reqs = [{'no': r['no'], 'date': r['date'], 'type': r.get('type', ''), 'direction': r.get('direction', ''),
             'client': mask_client(r.get('client')), 'count': r.get('count', ''), 'status': r.get('status', ''),
             'resNo': r.get('resNo', ''), 'resDate': r.get('resDate', '')} for r in sheet.get('requests', [])]
    return {'mails': out, 'pending': pending, 'unsynced': unsynced,
            'sheet': {'lastUpdated': sheet.get('lastUpdated', ''), 'requests': reqs,
                      'responses': sheet.get('responses', []),
                      'url': f"https://docs.google.com/spreadsheets/d/{sheet.get('sheetId','')}/edit" if sheet.get('sheetId') else ''},
            'counts': {'수신': sum(1 for o in out if o['direction'] == '수신'), '발송': sum(1 for o in out if o['direction'] == '발송')}}, csvrows

# ---------- HIRA / 심사청구 ----------
def hira_section(h, prev, t):
    folders = {f['name']: f for f in h.get('folders', [])}
    hist = {x['date']: x for x in (prev or {}).get('weeks', [])}
    start = datetime(2026, 10, 5, tzinfo=KST)
    d = start
    weeks = []
    while d <= t:
        ds = d.strftime('%Y-%m-%d')
        if d.date() == t.date() and t.hour < 10:
            d += timedelta(days=7); continue  # 오늘 월요일 실행 전
        f = None
        for k in range(0, 4):
            f = folders.get((d + timedelta(days=k)).strftime('%Y-%m-%d'))
            if f: break
        files = (f or {}).get('files')
        docx = sum(1 for x in files if x['title'].endswith('.docx')) if files is not None else hist.get(ds, {}).get('docx')
        png = sum(1 for x in files if x['title'].endswith('.png')) if files is not None else hist.get(ds, {}).get('png')
        rec = h.get('repoArchive', {}).get(f['name']) if f else None
        if rec: docx = max(docx or 0, rec.get('docx', 0)); png = max(png or 0, rec.get('png', 0))
        if not f and ds in ACK:
            weeks.append({'date': ds, 'folder': '', 'folderUrl': '', 'docx': None, 'png': None, 'status': '오류(수정 완료)', 'note': ACK[ds]})
            d += timedelta(days=7); continue
        status = '미저장' if not f else ('콘텐츠 생성' if docx else ('생성 대상 없음/미확인' if docx == 0 else '저장됨(파일 미확인)'))
        weeks.append({'date': ds, 'folder': f['name'] if f else '', 'folderUrl': f"https://drive.google.com/drive/folders/{f['id']}" if f else '',
                      'docx': docx, 'png': png, 'status': status})
        d += timedelta(days=7)
    weeks.reverse()
    latest = weeks[0] if weeks else None
    return {'weeks': weeks, 'latest': latest, 'missing': [w['date'] for w in weeks if w['status'] == '미저장'],
            'rootUrl': f"https://drive.google.com/drive/folders/{h.get('rootFolderId','')}"}

# ---------- 자문위원 ----------
TYPE = [('회수', '회수'), ('재등록', '재등록'), ('정보 확인', '정보확인'), ('계정 확인', '정보확인'), ('배포', '배포·등록'), ('기간 연장', '연장·등록'), ('등록', '등록')]

def req_type(s):
    for k, v in TYPE:
        if k in s: return v
    return '기타'

def advisor_section(search, det, t):
    R = det.get('replies', {})
    mails = sorted(search, key=lambda m: m['receivedTime'])
    rel = [m for m in mails if '자문' in strip(m['subject']) and re.search(r'등록|회수|정보 확인|계정 확인', strip(m['subject']))
           and not strip(m['subject']).startswith(('[일일', '[확인필요'))]
    owner = [m for m in rel if m['from']['email'].lower() == OWNER]
    reqs = []
    for m in rel:
        s = strip(m['subject'])
        if m['from']['email'].lower() == OWNER or re.match(r'^\s*(RE|FW|FWD)\s*:', s, re.I): continue
        key = norm_subj(s)
        rdt = dt(m['receivedTime'])
        replies = [r for r in owner if norm_subj(r['subject']) == key and dt(r['receivedTime']) > rdt]
        txt = lambda r: (R.get(str(r['mailId']), {}).get('ownText', '') + ' ' + r['body'].split('-----')[0])
        done = [r for r in replies if '완료' in txt(r) or '승인' in txt(r)]
        cid = re.search(r'ID\s*[:：]\s*(\d+)', s)
        typ = req_type(s)
        if not replies: status = '미회신'
        elif done:
            last = replies[-1]
            status = ('회수완료' if typ == '회수' else '등록완료')
            info = R.get(str(done[0]['mailId']))
            if info is not None:
                exc = any(not e.get('status', '').startswith('등록완료') for e in info.get('exceptions', []))
            else:
                exc = bool(EXC.search(txt(done[0]))) and not re.search(r'이슈\s*없이', txt(last))
            if exc: status += '(예외있음)'
        else: status = '회신(확인중)'
        reqs.append({'mailId': m['mailId'], 'date': m['receivedTime'][:16].replace('T', ' '), 'consultId': cid.group(1) if cid else '',
                     'subject': s, 'type': typ, 'requester': m['from'].get('name', ''), 'requesterEmail': m['from']['email'],
                     'replyDate': done[0]['receivedTime'][:16].replace('T', ' ') if done else (replies[0]['receivedTime'][:16].replace('T', ' ') if replies else ''),
                     'replyIds': [r['mailId'] for r in replies], 'status': status,
                     'ageHours': round((t - rdt).total_seconds() / 3600)})
    D = det.get('details', {})
    persons = []
    for r in reqs:
        d = D.get(str(r['mailId']))
        r['parsed'] = bool(d); r['persons'] = len(d['rows']) if d else None
        if d and d.get('consultTitle'): r['consultTitle'] = d['consultTitle']
        if not d: continue
        mentions = {}
        for rid in r['replyIds']:
            for e in R.get(str(rid), {}).get('exceptions', []):
                mentions[e['name']] = (e, next((x['receivedTime'] for x in owner if x['mailId'] == rid), ''))
        for p in d['rows']:
            st, note, reg = r['status'].replace('(예외있음)', ''), '', r['replyDate'] if r['status'].startswith(('등록완료', '회수완료')) else ''
            if p['name'] in mentions:
                e, when = mentions[p['name']]
                st = e.get('status', st); note = e.get('note', '')
                if st.startswith('등록완료') and when: reg = when[:16].replace('T', ' ')
                if not st.startswith(('등록완료', '회수완료')): reg = ''
            elif '(예외있음)' in r['status'] and not any(str(x) in R for x in r['replyIds']):
                note = '회신에 일부 예외 언급 — 회신 메일 확인 필요'
            if r['status'] == '미회신': st = '요청(미회신)'
            persons.append({'consultId': d.get('consultId') or r['consultId'], 'consultTitle': d.get('consultTitle', ''),
                            'name': p['name'], 'email': p['email'], 'hospital': p.get('hospital', ''),
                            'reqDate': r['date'], 'reqMailId': r['mailId'], 'requester': r['requester'],
                            'regDate': reg, 'status': st, 'note': note, 'type': r['type']})
    # 사람별 최신 상태(같은 자문ID·메일 기준) — 이후 회신에서 완료되면 완료로 갱신
    latest = {}
    for p in sorted(persons, key=lambda x: x['reqDate']):
        k = (p['consultId'], p['email'] or p['name'])
        if k in latest and latest[k]['status'].startswith('등록완료') and not p['status'].startswith('등록완료'):
            continue
        latest[k] = p
    by = {}
    for r in reqs:
        c = r['consultId'] or '기타'
        b = by.setdefault(c, {'consultId': c, 'title': '', 'requests': 0, 'done': 0, 'pending': 0, 'persons': 0, 'personsDone': 0,
                               'firstDate': r['date'][:10], 'lastDate': r['date'][:10]})
        b['requests'] += 1; b['lastDate'] = r['date'][:10]
        b['title'] = b['title'] or r.get('consultTitle', '')
        if r['status'].startswith(('등록완료', '회수완료')): b['done'] += 1
        if r['status'] in ('미회신', '회신(확인중)'): b['pending'] += 1
    for p in latest.values():
        b = by.get(p['consultId'])
        if b:
            b['persons'] += 1
            b['personsDone'] += p['status'].startswith('등록완료')
    pub_reqs = [{k: v for k, v in r.items() if k not in ('requesterEmail', 'replyIds')} | {'requester': mask_name(r['requester'])} for r in reversed(reqs)]
    pub_persons = [{'consultId': p['consultId'], 'name': mask_name(p['name']), 'email': mask_email(p['email']),
                    'hospital': p['hospital'], 'reqDate': p['reqDate'], 'regDate': p['regDate'], 'status': p['status'],
                    'note': p['note'], 'type': p['type']} for p in sorted(persons, key=lambda x: x['reqDate'], reverse=True)]
    csvrows = [[p['consultId'], p['consultTitle'], p['name'], p['email'], p['hospital'], p['reqDate'], p['reqMailId'],
                p['requester'], p['regDate'], p['status'], p['note']] for p in sorted(persons, key=lambda x: x['reqDate'])]
    parsed = sum(1 for r in reqs if r['parsed'])
    return {'requests': pub_reqs, 'persons': pub_persons, 'byConsult': sorted(by.values(), key=lambda b: b['lastDate'], reverse=True),
            'coverage': {'requests': len(reqs), 'parsed': parsed, 'remaining': len(reqs) - parsed,
                         'oldest': reqs[0]['date'][:10] if reqs else ''},
            'unparsed': [r['mailId'] for r in sorted(reqs, key=lambda x: x['date'], reverse=True) if not r['parsed'] and r['type'] != '회수']}, csvrows


# ---------- To-do (우선순위 분류) ----------
import hashlib
PRI = ['긴급', '높음', '보통', '낮음']

def make_todos(D, t):
    today = t.strftime('%Y-%m-%d')
    out = []
    def add(src, key, pri, area, title, detail='', due='', link=''):
        tid = hashlib.sha1(f'{src}|{key}'.encode('utf-8')).hexdigest()[:12]
        out.append({'id': tid, 'priority': pri, 'area': area, 'title': title, 'detail': detail, 'due': due, 'link': link})
    def days_to(d):
        try: return (datetime.fromisoformat(d[:10]).date() - t.date()).days
        except Exception: return None
    # 1) 예약 업무 경고
    for a in D.get('alerts', []):
        if a.get('area') == '예약업무':
            add('alert', a['text'][:60], '긴급' if a['level'] == 'error' else '높음', '예약 업무', a['text'], '', '', '#tasks')
    # 2) 미확인 메일
    for m in D.get('mail', {}).get('unread', {}).get('items', []):
        cat, act = m.get('category'), (m.get('action') or '').strip()
        dl = m.get('deadline') or ''
        dd = days_to(dl) if re.match(r'\d{4}-\d{2}-\d{2}', dl) else None
        if cat == '즉시 대응':
            pri = '긴급' if (dd is None or dd <= 1) else '높음'
        elif cat == '협력사·외부':
            pri = '높음' if (dd is not None and dd <= 3) else ('보통' if act not in ('', '참고') else '낮음')
        elif cat == '내부 공유':
            pri = '보통' if act not in ('', '참고') else '낮음'
        elif cat == '팀원 진행':
            if act in ('', '참고') and not dl: continue
            pri = '보통'
        else:
            continue
        title = (act if act not in ('', '참고') else '확인') + ' — ' + m.get('subject', '')
        add('mail', m.get('subject', '') + m.get('received', ''), pri, '메일·' + cat, title, m.get('summary', ''), dl, '#mail')
    # 3) 마감 일정(오늘~7일)
    for e in D.get('calendar', {}).get('events', []):
        if not e['title'].startswith('[마감]'): continue
        end = (e.get('end') or e['start'])[:10]
        if end < today: continue
        dd = days_to(e['start'])
        if dd is None or dd > 7: continue
        pri = '긴급' if dd <= 0 else ('높음' if dd <= 2 else '보통')
        add('cal', e['title'] + e['start'], pri, '마감 일정', e['title'].replace('[마감] ', ''), e.get('location', ''), e['start'][:10], '#calendar')
    # 4) 남도처
    N = D.get('namdo', {})
    for p in N.get('pending', []):
        add('namdo', p['date'] + p['subject'], '긴급' if p.get('hours', 0) > 24 else '높음', '남도처',
            '회신 필요 — ' + p['subject'], p.get('summary', ''), p['date'][:10], '#namdo')
    for u in N.get('unsynced', []):
        add('namdo-sync', u['date'] + u['subject'], '보통', '남도처', '관리대장 반영 확인 — ' + u['subject'], '', u['date'][:10], '#namdo')
    # 5) 자문위원
    for r in D.get('advisors', {}).get('requests', []):
        age = r.get('ageHours', 99999)
        if r['status'] in ('미회신', '회신(확인중)') and age < 24 * 14:
            add('adv', str(r['mailId']), '긴급' if age > 24 else '높음', '자문위원',
                f"ID:{r.get('consultId') or '-'} {r['type']} 요청 처리 — {r['status']}", r['date'], r['date'][:10], '#advisor')
        elif '(예외있음)' in r['status'] and age < 24 * 14:
            add('adv-exc', str(r['mailId']), '보통', '자문위원', f"ID:{r.get('consultId') or '-'} 등록 예외 대상 후속 확인",
                '회신에 등록 불가·확인 필요 대상이 있음', r['date'][:10], '#advisor')
    # 6) 심사청구 콘텐츠
    lw = D.get('hira', {}).get('latest') or {}
    if lw.get('status') == '미저장':
        add('hira', lw['date'], '높음', '심사청구', f"{lw['date']} 주차 콘텐츠 생성 확인", 'Drive 결과 폴더 없음', lw['date'], '#hira')
    out.sort(key=lambda x: (PRI.index(x['priority']), x['due'] or '9999'))
    cnt = {p: sum(1 for x in out if x['priority'] == p) for p in PRI}
    return {'items': out, 'counts': cnt}

# ---------- main ----------
def main():
    raw, out = sys.argv[1], sys.argv[2]
    prev = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else {}
    os.makedirs(out, exist_ok=True)
    t = now()
    mail = mail_section(load(raw, 'mail_summaries.json', []), load(raw, 'mail_latest.json', {}), t)
    mail['unread'] = unread_section(load(raw, 'unread_mails.json', {}))
    cal = cal_section(load(raw, 'calendar.json', {}))
    namdo, ncsv = namdo_section(load(raw, 'namdo_mails.json', []), load(raw, 'namdo_sheet.json', {}), t)
    hira = hira_section(load(raw, 'hira.json', {}), prev.get('hira'), t)
    adv, acsv = advisor_section(load(raw, 'advisor_search.json', []), load(raw, 'advisor_details.json', {}), t)

    trig = [tr for tr in load(raw, 'triggers.json', []) if tr['id'] not in CFG.get('retiredTriggers', [])]
    parts = {}
    last = mail['summaries'][0] if mail['summaries'] else None
    notes, h = [], None
    if last and last['warning'] and last['date'] > CFG.get('mailWarningResolvedUntil', ''):
        h = '주의'; notes.append(f"{last['date']} 요약: {last['warning']}")
        fails = [s for s in mail['summaries'][:5] if s['warning']]
        if len(fails) >= 3: notes.append(f'최근 5회 중 {len(fails)}회 캘린더 등록 실패')
    if last and last['warning'] and not h and CFG.get('mailWarningResolvedNote'):
        notes.append('해결됨: ' + CFG['mailWarningResolvedNote'])
    parts['mail'] = {'health': h, 'notes': notes,
                     'output': f"최근 요약 {last['date']} · 미확인 {last['unread']}건 · 일정등록 {last['registered']}건" if last else '요약 메일 없음'}
    notes, h = [], None
    if namdo['unsynced']: h = '주의'; notes.append(f"관리대장 미반영 요청 메일 {len(namdo['unsynced'])}건")
    if namdo['pending']: notes.append(f"미회신 요청 {len(namdo['pending'])}건")
    parts['namdo'] = {'health': h, 'notes': notes, 'output': f"관리대장 최종 갱신 {namdo['sheet']['lastUpdated']} · 요청 {len(namdo['sheet']['requests'])}행"}
    parts['dash'] = {'health': None, 'notes': [], 'output': f"자문 요청 {adv['coverage']['parsed']}/{adv['coverage']['requests']}건 명단 반영"}
    lw = hira['latest']; notes, h = [], None
    if lw and lw['status'] == '미저장': h = '주의'; notes.append(f"{lw['date']} 주차 결과 폴더 없음")
    if hira['missing']: notes.append('결과 없는 주차: ' + ', '.join(hira['missing']))
    hira_ctx = {'health': h, 'notes': notes,
                'output': f"최근 {lw['date']} · 블로그 docx {lw['docx'] if lw['docx'] is not None else '?'}건" if lw else ''}
    ctx = {}
    for tr in trig:
        n = tr['name']
        if 'HIRA' in n or '심사청구' in n: ctx[tr['id']] = hira_ctx
        elif '메일 요약' in n and '통합' not in n: ctx[tr['id']] = parts['mail']
        elif '남도처' in n and '통합' not in n: ctx[tr['id']] = parts['namdo']
    tasks = []
    for row, tr in zip(task_rows(trig, ctx, t), trig):
        tasks.append(row)
        if '통합' in tr['name']:
            row['output'] = '아래 3개 업무를 순서대로 처리'
            for p in CFG.get('combinedParts', []):
                c = parts.get(p['key'], {})
                tasks.append({'id': tr['id'] + ':' + p['key'], 'name': p['name'], 'schedule': '평일만' if p.get('weekdaysOnly') else '매일',
                              'enabled': tr.get('enabled', False), 'lastRun': row['lastRun'], 'lastStatus': row['lastStatus'],
                              'nextRun': row['nextRun'], 'needsDevice': p['key'] == 'namdo', 'sub': True,
                              'health': c.get('health') or ('정상' if row['health'] == '정상' else row['health']),
                              'notes': c.get('notes', []), 'output': c.get('output', '')})
    if not any('통합' in tr['name'] for tr in trig):
        tasks.append({'id': 'dashboard', 'name': '업무 대시보드 갱신(이 페이지)', 'schedule': '매일 07:46', 'enabled': True,
                      'lastRun': t.strftime('%Y-%m-%d %H:%M'), 'lastStatus': 'SUCCEEDED', 'nextRun': '', 'needsDevice': False,
                      'health': '정상', 'notes': [], 'output': parts['dash']['output']})

    alerts = []
    for tk in tasks:
        if tk['health'] in ('주의', '실패'):
            alerts.append({'level': 'warn' if tk['health'] == '주의' else 'error', 'area': '예약업무', 'text': f"{tk['name'].lstrip('└ ')}: {' / '.join(tk['notes'][:2])}"})
    for p in namdo['pending']:
        alerts.append({'level': 'error' if p['hours'] > 24 else 'warn', 'area': '남도처', 'text': f"미회신 요청 {p['date']} — {p['subject']} ({p['hours']}시간 경과)"})
    for r in adv['requests']:
        if r['status'] in ('미회신', '회신(확인중)') and r['ageHours'] < 24 * 21:
            alerts.append({'level': 'error' if r['ageHours'] > 24 else 'warn', 'area': '자문위원',
                           'text': f"ID:{r['consultId']} {r['type']} 요청 {r['date']} — {r['status']}"})

    data = {'generatedAt': t.strftime('%Y-%m-%d %H:%M'), 'tasks': tasks, 'alerts': alerts, 'mail': mail, 'calendar': cal,
            'namdo': namdo, 'hira': hira, 'advisors': adv}
    data['todos'] = make_todos(data, t)
    json.dump(data, open(os.path.join(out, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(out, '자문위원_등록로그.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['자문ID', '자문명', '이름', '메일주소', '근무처', '요청일', '요청메일ID', '요청자', '등록일(회신)', '상태', '비고']); w.writerows(acsv)
    with open(os.path.join(out, '자문위원_요청목록.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['자문ID', '요청유형', '요청일', '요청메일ID', '제목', '요청자', '회신(등록)일', '상태', '명단파싱', '인원'])
        for r in reversed(adv['requests']):
            w.writerow([r['consultId'], r['type'], r['date'], r['mailId'], r['subject'], '', r['replyDate'], r['status'], 'Y' if r['parsed'] else 'N', r['persons'] or ''])
    with open(os.path.join(out, '남도처_메일_수발신로그.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['일시', '구분', '발신자', '소속', '제목', '유형', '요지', 'mailId']); w.writerows(ncsv)
    print(json.dumps({'alerts': len(alerts), 'advisorRequests': adv['coverage'], 'persons': len(adv['persons']),
                      'namdoMails': len(namdo['mails']), 'pendingNamdo': len(namdo['pending']), 'unsynced': len(namdo['unsynced']),
                      'hiraMissing': hira['missing'], 'events': len(cal['events'])}, ensure_ascii=False))

if __name__ == '__main__':
    main()
