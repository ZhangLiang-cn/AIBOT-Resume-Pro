#!/usr/bin/env python3
"""JSON → searchable PDF using PyMuPDF and a built-in CJK font."""
import argparse
import json
import os
import re
import pymupdf

SIZE_NAME, SIZE_POSITIONING, SIZE_CONTACT, SIZE_SECTION = 20, 10.5, 9, 14
SIZE_ENTRY, SIZE_BULLET, SIZE_NOTE = 11.5, 10, 9
SPACE_SECTION, SPACE_ENTRY, SPACE_ENTRY_HEADER = 6.5, 2.5, 2.0
SPACE_BULLET, SPACE_NOTE, LEADING = 1.0, 1.5, 1.32
GRAY, DARK = (0.35,0.35,0.35), (0.13,0.13,0.13)
PW, PH, MARGIN = 595, 842, 57
AVAIL = PW - 2*MARGIN
_ATOM=re.compile(r"[一-鿿　-〿＀-￯—‘’“”…]|[A-Za-z0-9][A-Za-z0-9.\-_]*[）)」』】〕]?|[^\s一-鿿　-〿＀-￯]+|\s+")


def wrap_text(text,font,size,maxwidth):
    lines,cur=[], ""
    for unit in _ATOM.findall(text):
        if unit.isspace():
            if cur and not cur.endswith(" "): cur+=" "
            continue
        trial=cur+unit
        if font.text_length(trial,fontsize=size)<=maxwidth: cur=trial
        else:
            if cur.strip(): lines.append(cur.strip())
            cur=""
            for char in unit:
                if cur and font.text_length(cur+char,fontsize=size)>maxwidth: lines.append(cur); cur=""
                cur+=char
    if cur.strip(): lines.append(cur.strip())
    return lines


class PageCanvas:
    def __init__(self,doc,fontpath):
        self.doc=doc; self.font=pymupdf.Font(fontfile=fontpath) if fontpath else pymupdf.Font("cjk")
        self.fontpath=fontpath; self.page=self._new_page(); self.y=MARGIN
    def _new_page(self):
        page=self.doc.new_page(width=PW,height=PH)
        if self.fontpath: page.insert_font(fontname="f0",fontfile=self.fontpath)
        else: page.insert_font(fontname="f0",fontbuffer=self.font.buffer)
        return page
    def ensure(self,height):
        if self.y+height>PH-MARGIN: self.page=self._new_page(); self.y=MARGIN
    def line_height(self,size): return size*LEADING
    def text_width(self,text,size): return self.font.text_length(text,fontsize=size)
    def draw(self,text,size,x,color=DARK):
        self.page.insert_text((x,self.y),text,fontname="f0",fontsize=size,color=color)
    def para(self,text,size,color=DARK,indent=0,space_after=0,space_before=0,maxwidth=None,right_anchor=None):
        self.y+=space_before; width=maxwidth or (AVAIL-indent)
        right_text,right_size,right_color=(right_anchor or (None,None,None))
        if right_text is not None: width=max(width-self.text_width(right_text,right_size)-6,60)
        lines=wrap_text(text,self.font,size,width); first=True
        for ln in lines:
            self.ensure(self.line_height(size)); self.draw(ln,size,MARGIN+indent,color=color)
            if first and right_text is not None:
                rw=self.text_width(right_text,right_size); self.draw(right_text,right_size,PW-MARGIN-rw,color=right_color); first=False
            self.y+=self.line_height(size)
        self.y+=space_after
    def rule(self):
        self.ensure(6); self.page.draw_line((MARGIN,self.y-11),(PW-MARGIN,self.y-11),color=(0.6,0.6,0.6),width=0.7); self.y+=3


def build(data,doc,canvas):
    canvas.para(data.get("name",""),SIZE_NAME,DARK,space_after=4)
    if data.get("positioning"): canvas.para(data["positioning"],SIZE_POSITIONING,DARK,space_after=4)
    contact=data.get("contact",{})
    parts=[str(contact[k]).strip() for k in ("phone","email","wechat","city","github","portfolio","linkedin","website","whatsapp") if str(contact.get(k,"")).strip()]
    if parts: canvas.para("  |  ".join(parts),SIZE_CONTACT,GRAY,space_after=2)
    for i,section in enumerate(data.get("sections",[])):
        canvas.ensure(45); canvas.para(section.get("title",""),SIZE_SECTION,DARK,space_before=SPACE_SECTION if i>0 else 4,space_after=2.5); canvas.rule()
        for item in section.get("items",[]):
            if isinstance(item,str): canvas.para(item,SIZE_BULLET,DARK,space_after=SPACE_ENTRY)
            else:
                header=item.get("title","")
                if item.get("subtitle"): header+="　"+item["subtitle"]
                canvas.para(header+("  |  "+item["dates"] if item.get("dates") else ""),SIZE_ENTRY,DARK,space_before=SPACE_ENTRY,space_after=SPACE_ENTRY_HEADER)
                if item.get("note"): canvas.para(item["note"],SIZE_NOTE,GRAY,indent=10,space_after=SPACE_NOTE)
                for bullet in item.get("bullets",[]): canvas.para("• "+bullet,SIZE_BULLET,DARK,indent=10,space_after=SPACE_BULLET)


def main():
    parser=argparse.ArgumentParser(description="JSON → PDF renderer")
    parser.add_argument("input"); parser.add_argument("output"); parser.add_argument("--font",default=None)
    args=parser.parse_args(); script_dir=os.path.dirname(os.path.abspath(__file__)); assets_dir=os.path.join(script_dir,"..","assets")
    font_path=args.font
    if not font_path:
        for cand in ("NotoSansCJKsc-Regular.otf","NotoSansCJK-Regular.ttc"):
            p=os.path.join(assets_dir,cand)
            if os.path.exists(p): font_path=p; break
    if font_path and not os.path.exists(font_path): raise SystemExit("错误：指定字体不存在")
    with open(args.input,"r",encoding="utf-8") as f: data=json.load(f)
    doc=pymupdf.open(); canvas=PageCanvas(doc,font_path); build(data,doc,canvas)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)),exist_ok=True); doc.subset_fonts(); doc.save(args.output,garbage=4,deflate=True)
    print(f"已生成 {args.output}（{len(doc)} 页）")

if __name__=="__main__": main()
