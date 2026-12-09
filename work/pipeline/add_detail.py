"""자문위원 명단/회신 정보를 raw/advisor_details.json에 추가한다(개인정보 — Drive 보관용).
사용 예)
  python3 add_detail.py raw detail '{"mailId":7581,"consultId":"41","consultTitle":"…","rows":[{"hospital":"…","name":"…","email":"…"}]}'
  python3 add_detail.py raw reply  '{"mailId":7583,"ownText":"4명 전부 등록 완료","exceptions":[{"name":"홍길동","status":"등록불가","note":"비회원"}]}'
  python3 add_detail.py raw parsed <parse_mail.py 출력 JSON 파일> [요청메일ID]   # 표 파싱 결과를 요청메일ID로 저장
"""
import json, os, sys
raw, kind, arg = sys.argv[1], sys.argv[2], sys.argv[3]
p = os.path.join(raw, 'advisor_details.json')
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'details': {}, 'replies': {}}
if kind == 'parsed':
    x = json.load(open(arg, encoding='utf-8'))
    rid = sys.argv[4] if len(sys.argv) > 4 else str(x['mailId'])
    d['details'][rid] = {'mailId': int(rid), 'consultId': x.get('consultId', ''), 'consultTitle': x.get('consultTitle', ''),
                         'rows': [{k: r.get(k, '') for k in ('hospital', 'name', 'email')} for r in x['rows']], 'source': f"parse:{x['mailId']}"}
    if str(x['mailId']) != rid and x.get('ownText'):
        d['replies'].setdefault(str(x['mailId']), {'ownText': x['ownText'][:600], 'exceptions': []})
else:
    x = json.loads(arg)
    key = 'details' if kind == 'detail' else 'replies'
    d[key][str(x['mailId'])] = x
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('details', len(d['details']), 'replies', len(d['replies']))
