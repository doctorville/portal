"""Drive 보관용 상태 파일(advisor_state.json, 개인정보 포함) 저장/복원.
- pack:   raw/advisor_details.json → out/advisor_state.json (150KB 이상으로 패딩: 내려받을 때 대화 대신 파일로 저장되도록)
- unpack: download_file_content 결과 파일(자동 저장된 tool-result) → raw/advisor_details.json
사용: python3 state.py pack <raw> <out> | python3 state.py unpack <tool_result_file> <raw>
"""
import base64, json, re, sys, os
PAD = 150_000
def pack(raw, out):
    d = json.load(open(os.path.join(raw, 'advisor_details.json'), encoding='utf-8'))
    s = json.dumps(d, ensure_ascii=False)
    s = s + ' ' * max(0, PAD - len(s.encode('utf-8')))
    open(os.path.join(out, 'advisor_state.json'), 'w', encoding='utf-8').write(s)
def unpack(src, raw):
    t = open(src, encoding='utf-8').read()
    try:  # Drive 다운로드가 원본 파일로 저장된 경우
        d = json.loads(t)
        if 'details' in d:
            json.dump(d, open(os.path.join(raw, 'advisor_details.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('restored', len(d['details']), 'requests'); return
    except Exception:
        pass
    cands = re.findall(r'[A-Za-z0-9+/=]{2000,}', t)
    for c in sorted(cands, key=len, reverse=True):
        try:
            d = json.loads(base64.b64decode(c).decode('utf-8'))
            json.dump(d, open(os.path.join(raw, 'advisor_details.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('restored', len(d.get('details', {})), 'requests'); return
        except Exception:
            continue
    sys.exit('state not found in ' + src)
if __name__ == '__main__':
    {'pack': pack, 'unpack': unpack}[sys.argv[1]](sys.argv[2], sys.argv[3])
