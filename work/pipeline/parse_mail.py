"""네이버웍스 mail_read 결과(JSON)에서 자문위원 표와 회신 본문을 추출한다.
사용: python3 parse_mail.py <mail_read 결과 파일> → JSON 출력 (stdout)
"""
import json, re, sys, html
from html.parser import HTMLParser

class T(HTMLParser):
    def __init__(s):
        super().__init__(); s.tables=[]; s.stack=[]; s.cell=None; s.row=None
    def handle_starttag(s,t,a):
        if t=='table': s.stack.append([])
        elif t=='tr' and s.stack: s.row=[]
        elif t in('td','th') and s.row is not None: s.cell=''
        elif t=='br' and s.cell is not None: s.cell+=' '
    def handle_endtag(s,t):
        if t in('td','th') and s.cell is not None and s.row is not None: s.row.append(re.sub(r'\s+',' ',s.cell).strip()); s.cell=None
        elif t=='tr' and s.row is not None and s.stack: s.stack[-1].append(s.row); s.row=None
        elif t=='table' and s.stack: s.tables.append(s.stack.pop())
    def handle_data(s,d):
        if s.cell is not None: s.cell+=d

def text(h):
    h=re.sub(r'(?is)<(script|style).*?</\1>','',h)
    h=re.sub(r'(?i)<br\s*/?>|</(div|p|tr)>','\n',h)
    return html.unescape(re.sub(r'<[^>]+>','',h))

def load(path):
    raw=open(path,encoding='utf-8').read()
    try: j=json.loads(raw)
    except Exception: j=json.loads(raw[raw.index('{'):])
    if isinstance(j,list): j=json.loads(j[0]['text'])
    return j['mail']

def parse(m, quoted=False):
    body=m.get('body','')
    own=re.split(r'-----\s*Original Message\s*-----',body)[0]
    p=T(); p.feed(body if quoted else own)
    if not quoted and not any(any('성함' in c or '이름' in c for c in (tb[0] if tb else [])) for tb in p.tables):
        p=T(); p.feed(body)  # 본문에 표가 없으면 인용된 원문 표 사용
    rows=[]; seen=set()
    for tb in p.tables:
        if not tb: continue
        hdr=tb[0]
        if not any('성함' in c or '이름' in c for c in hdr): continue
        idx={k:i for i,c in enumerate(hdr) for k in [('hospital' if ('병원' in c or '근무' in c or '기관' in c) else 'name' if ('성함' in c or '이름' in c) else 'email' if ('아이디' in c or '메일' in c or 'ID' in c) else 'note' if '비고' in c else None)] if k}
        for r in tb[1:]:
            g=lambda k: r[idx[k]] if k in idx and idx[k]<len(r) else ''
            rec={'hospital':g('hospital'),'name':g('name'),'email':g('email').strip().lower(),'note':g('note')}
            if not rec['name']: continue
            key=(rec['name'],rec['email'])
            if key in seen: continue
            seen.add(key); rows.append(rec)
    t=text(body)
    own=re.split(r'-----\s*Original Message\s*-----',t)[0]
    cid=re.search(r'자문\s*ID\s*[:：]\s*(\d+)',t) or re.search(r'ID\s*[:：]\s*(\d+)',m.get('subject',''))
    title=re.search(r'자문\s*ID\s*[:：]\s*\d+\s*\n?\s*([^\n]{2,80})',t)
    return {'mailId':m['mailId'],'subject':m['subject'],'date':m['receivedTime'],'from':m['from'].get('email',''),
            'folderId':m.get('folderId'),'consultId':cid.group(1) if cid else '',
            'consultTitle':(title.group(1).strip() if title else ''),
            'ownText':re.sub(r'\n\s*\n+','\n',own).strip()[:1500],'rows':rows}

if __name__=='__main__':
    print(json.dumps(parse(load(sys.argv[1]), quoted='--quoted' in sys.argv),ensure_ascii=False,indent=1))
