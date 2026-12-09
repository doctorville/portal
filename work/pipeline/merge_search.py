"""네이버웍스 mail_search 결과(자동 저장된 tool-result 파일들 + 직접 정리한 JSON)를 하나로 합친다.
사용: python3 merge_search.py <출력 json> <입력 파일...>
입력 파일은 mail_search 응답 JSON(또는 [{"type":"text","text":...}] 래핑) 또는 mails 배열.
"""
import json, sys
out, ins = sys.argv[1], sys.argv[2:]
mails = {}
for f in ins:
    try:
        j = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    if isinstance(j, list) and j and isinstance(j[0], dict) and 'text' in j[0]:
        j = json.loads(j[0]['text'])
    arr = j.get('mails', []) if isinstance(j, dict) else j
    for m in arr:
        if 'mailId' in m:
            m['body'] = (m.get('body') or '')[:400]
            mails[m['mailId']] = m
json.dump(sorted(mails.values(), key=lambda m: m['receivedTime']), open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(mails), 'mails')
