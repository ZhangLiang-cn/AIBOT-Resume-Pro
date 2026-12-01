#!/usr/bin/env python3
"""Local, deterministic validation and export; semantic judgments belong to the agent."""
import argparse, csv, html, importlib.util, json, re, sys, tempfile, unicodedata
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, data):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def normalize(s):
    return ' '.join(unicodedata.normalize('NFKC',s).split()).casefold()


def validate(data):
    import jsonschema
    jsonschema.Draft202012Validator(read_json(ROOT/'assets/resume.schema.json')).validate(data)
    if not data['name'].strip(): raise ValueError('姓名不能为空')
    if not any(s['items'] for s in data['sections']): raise ValueError('简历无有效内容')
    for s in data['sections']:
        if not s['title'].strip(): raise ValueError('章节标题不能为空')
        for item in s['items']:
            vals=[item] if isinstance(item,str) else [item['title'],*item.get('bullets',[])]
            if any(not x.strip() for x in vals): raise ValueError('存在空白条目')
    return data


def statements(data):
    out=[]
    if data.get('positioning'): out.append(data['positioning'])
    for s in data['sections']:
        for x in s['items']:
            if isinstance(x,str): out.append(x); continue
            out.extend(x[k] for k in ('title','subtitle','dates','note') if x.get(k))
            out.extend(x.get('bullets',[]))
    return out


def csv_rows(path,required):
    with open(path,encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        if not r.fieldnames or not set(required)<=set(r.fieldnames) or len(set(r.fieldnames))!=len(r.fieldnames): raise ValueError(f'{path}: CSV 表头不正确')
        rows=list(r)
        if any(None in row or any(v is None for v in row.values()) for row in rows): raise ValueError(f'{path}: CSV 存在缺列或多列')
        return rows


def gate(data,ledger,claims):
    from check_claim_map import LEDGER_COLUMNS, CLAIM_COLUMNS, SUPPORTING_STATUSES, EVIDENCE_STATUSES, CLAIM_STATUSES
    ls=csv_rows(ledger,LEDGER_COLUMNS); cs=csv_rows(claims,CLAIM_COLUMNS)
    errors=[]; warnings=[]; evidence={}; ready=set()
    for r in ls:
        k=r['evidence_id'].strip(); status=r['status'].strip()
        if not k or k in evidence: errors.append('空白或重复证据 ID: '+k)
        if status not in EVIDENCE_STATUSES: errors.append('非法证据状态: '+status)
        if status in SUPPORTING_STATUSES and not all(r[x].strip() for x in ('claim','source_locator','source_path')): errors.append('可用证据缺原文/来源/定位: '+k)
        if status=='user-confirmed' and not r['confirmed_on'].strip(): errors.append('用户确认缺日期: '+k)
        evidence[k]=r
    for r in cs:
        status=r['claim_status'].strip(); claim=r['claim_text'].strip(); ids=[x.strip() for x in r['evidence_ids'].split(';') if x.strip()]
        if status not in CLAIM_STATUSES or not claim: errors.append('声明状态或正文无效'); continue
        if status!='ready': continue
        if not ids or any(i not in evidence or evidence[i]['status'].strip() not in SUPPORTING_STATUSES for i in ids): errors.append('声明无有效证据: '+claim); continue
        if any(evidence[i]['status'].strip()=='user-confirmed' for i in ids): warnings.append('仅用户确认或部分用户确认: '+claim)
        ready.add(normalize(claim))
    for s in statements(data):
        if normalize(s) not in ready: errors.append('未覆盖最终字段: '+s)
        if re.search(r'\[(?:需|待|TODO)|【(?:需|待|建议补充)|\bTBD\b',s,re.I): errors.append('成品含待补充占位符: '+s)
    return {'passed':not errors,'errors':errors,'warnings':warnings,'statement_count':len(statements(data)),'note':'结构与覆盖校验，不证明事实真伪；语义支持、贡献归属和数字口径仍须人工/Agent复核。'}


def audit(data,jd=None):
    from json_to_text import build_lines
    text='\n'.join(build_lines(data)); bullets=[b for s in data['sections'] for x in s['items'] if isinstance(x,dict) for b in x.get('bullets',[])]
    counts=Counter(normalize(b) for b in bullets)
    result={'sections':len(data['sections']),'bullet_count':len(bullets),'duplicate_bullets':[b for b,n in counts.items() if n>1],'long_bullets':[b for b in bullets if len(b)>120],'numeric_bullets':sum(bool(re.search(r'\d',b)) for b in bullets),'placeholder_fields':[s for s in statements(data) if re.search(r'\[(?:需|待|TODO)|【(?:需|待|建议补充)|\bTBD\b',s,re.I)],'warnings':[]}
    if re.search(r'(?<!\d)\d{17}[\dXx](?!\d)',text): result['warnings'].append('可能含身份证号，请检查隐私')
    if jd is not None:
        reqs=jd.get('requirements',[]); seen=set(); rows=[]
        for r in reqs:
            k=r['id']; terms=r['terms']; weight=r.get('weight',1)
            if k in seen or not isinstance(weight,(float,int)) or isinstance(weight,bool) or not 0<weight<=100 or not isinstance(terms,list) or not terms or any(not isinstance(t,str) or not t.strip() for t in terms): raise ValueError('JD 条目重复或权重/关键词无效')
            seen.add(k)
            def match(t):
                v=normalize(t); corpus=normalize(text)
                return bool(re.search(r'(?<![a-z0-9])'+re.escape(v)+r'(?![a-z0-9])',corpus)) if v.isascii() else v in corpus
            hits=[t for t in terms if match(t)]
            rows.append({'id':k,'requirement':r.get('requirement',k),'hard':bool(r.get('hard',False)),'weight':weight,'hits':hits,'lexical_status':'hit' if hits else 'not_found'})
        total=sum(r['weight'] for r in rows)
        result['jd']={'rows':rows,'weighted_keyword_coverage_pct':round(100*sum(r['weight'] for r in rows if r['hits'])/total,1) if total else None,'hard_requirements_to_review':[r['id'] for r in rows if r['hard']],'note':'字面命中不等于真实能力、硬门槛满足或ATS厂商分数。未命中不等于不符合。'}
    return result


def render_html(data,path):
    esc=lambda s:html.escape(s,quote=True)
    parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Resume</title><style>@page{size:A4;margin:17mm}*{box-sizing:border-box}body{font:10.5pt/1.42 "Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif;color:#202832;max-width:176mm;margin:18px auto;padding:0 10px;overflow-wrap:anywhere}h1{text-align:center;font-size:21pt;margin:0}header{text-align:center;margin-bottom:12pt}h2{font-size:13pt;border-bottom:1px solid #8294a6;padding-bottom:3pt;margin:11pt 0 5pt;break-after:avoid;color:#28445d}h3{font-size:11pt;margin:6pt 0 2pt;break-after:avoid}p{margin:2pt 0}li{margin:2pt 0;break-inside:avoid}ul{padding-left:16pt;margin:2pt 0}.date{color:#495969;font-weight:normal}small{font-size:9pt}@media print{body{margin:0;padding:0;max-width:none}}</style><body><header>', '<h1>'+esc(data['name'])+'</h1>']
    if data.get('positioning'): parts.append('<p>'+esc(data['positioning'])+'</p>')
    parts.append('<small>'+esc(' | '.join(v for v in data.get('contact',{}).values() if v))+'</small></header>')
    for sec in data['sections']:
        parts.append('<h2>'+esc(sec['title'])+'</h2>')
        for x in sec['items']:
            if isinstance(x,str): parts.append('<p>'+esc(x)+'</p>'); continue
            parts.append('<h3>'+esc(' · '.join(x[k] for k in ('title','subtitle') if x.get(k)))+' <span class="date">'+esc(x.get('dates',''))+'</span></h3>')
            if x.get('note'): parts.append('<p><small>'+esc(x['note'])+'</small></p>')
            if x.get('bullets'): parts.append('<ul>'+''.join('<li>'+esc(b)+'</li>' for b in x['bullets'])+'</ul>')
    Path(path).write_text('\n'.join(parts+['</body></html>']),encoding='utf-8')


def render(data,out,formats,draft=False):
    from copy import deepcopy
    from json_to_text import build_lines
    data=deepcopy(data); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    base='resume-draft' if draft else 'resume-final'
    if draft: data['positioning']='【草稿·未经完整核验】 '+data.get('positioning','')
    paths=[out/f'{base}.{fmt}' for fmt in formats]
    if any(p.exists() for p in paths): raise ValueError('输出文件已存在，请使用新目录，避免覆盖')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        for fmt in formats:
            p=Path(tmp)/f'{base}.{fmt}'
            if fmt=='txt': p.write_text('\n'.join(build_lines(data)).rstrip()+'\n',encoding='utf-8')
            elif fmt=='md':
                lines=['# '+data['name'],data.get('positioning',''),' | '.join(data.get('contact',{}).values())]
                for s in data['sections']:
                    lines+=['','## '+s['title']]
                    for x in s['items']:
                        if isinstance(x,str): lines.append('- '+x); continue
                        lines+=['','### '+' | '.join(x[k] for k in ('title','subtitle','dates') if x.get(k))]
                        if x.get('note'): lines.append(x['note'])
                        lines+=['- '+b for b in x.get('bullets',[])]
                p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
            elif fmt=='html': render_html(data,p)
            elif fmt=='docx':
                from docx import Document
                from json_to_docx import build
                doc=Document(); build(doc,data); doc.core_properties.title=data['name']; doc.save(p)
            elif fmt=='pdf':
                import pymupdf
                from json_to_pdf_pymupdf import PageCanvas,build
                with pymupdf.open() as doc:
                    build(data,doc,PageCanvas(doc,None)); doc.subset_fonts(); doc.save(p,garbage=4,deflate=True)
                with pymupdf.open(p) as doc:
                    text=''.join(page.get_text() for page in doc)
                    if not text.strip(): raise ValueError('PDF 无可搜索文本')
                    for page in doc:
                        for block in page.get_text('blocks'):
                            if block[0]<0 or block[1]<0 or block[2]>page.rect.width+1 or block[3]>page.rect.height+1: raise ValueError('PDF 文字越界')
            else: raise ValueError('不支持格式 '+fmt)
            if not p.is_file() or not p.stat().st_size: raise ValueError('导出失败 '+fmt)
        for p in paths: (Path(tmp)/p.name).replace(p)
    return [str(p) for p in paths]


def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    sub.add_parser('doctor')
    for cmd in ('validate','audit','gate','export'):
        p=sub.add_parser(cmd); p.add_argument('resume')
        if cmd=='audit': p.add_argument('--jd')
        if cmd in ('gate','export'): p.add_argument('--ledger'); p.add_argument('--claims')
        if cmd=='export': p.add_argument('--out',required=True); p.add_argument('--formats',default='docx,pdf,txt,html,md'); p.add_argument('--draft',action='store_true')
    args=ap.parse_args()
    try:
        if args.cmd=='doctor':
            result={'python':sys.version.split()[0],'modules':{m:bool(importlib.util.find_spec(m)) for m in ('jsonschema','docx','pymupdf','pdfplumber','fpdf')},'note':'不自动安装依赖。按 README 在虚拟环境安装。'}
        else:
            data=validate(read_json(args.resume))
            if args.cmd=='validate': result={'valid':True,'statements':len(statements(data))}
            elif args.cmd=='audit': result=audit(data,read_json(args.jd) if args.jd else None)
            elif args.cmd=='gate':
                if not args.ledger or not args.claims: raise ValueError('需要 --ledger 和 --claims')
                result=gate(data,args.ledger,args.claims)
            else:
                if not args.draft:
                    if not args.ledger or not args.claims: raise ValueError('成品必须提供 --ledger 和 --claims；草稿使用 --draft')
                    result=gate(data,args.ledger,args.claims)
                    if not result['passed']: print(json.dumps(result,ensure_ascii=False,indent=2)); return 2
                fmts=list(dict.fromkeys(x.strip().lower() for x in args.formats.split(',') if x.strip()))
                if not fmts or set(fmts)-{'docx','pdf','txt','html','md'}: raise ValueError('无效导出格式')
                result={'files':render(data,args.out,fmts,args.draft),'draft':args.draft,'note':'交付前仍需检查实际版面和事实语义。'}
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0 if result.get('passed',True) else 2
    except Exception as e: print(json.dumps({'error':str(e)},ensure_ascii=False),file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
