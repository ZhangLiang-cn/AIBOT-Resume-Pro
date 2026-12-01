#!/usr/bin/env python3
"""JSON → docx renderer. Uses python-docx; no resume content is invented."""
import argparse
import json
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

FONT_NAME = os.getenv("RESUME_CJK_FONT", "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC")
SIZE_NAME, SIZE_POSITIONING, SIZE_CONTACT, SIZE_SECTION = 20, 10.5, 9, 14
SIZE_ENTRY, SIZE_BULLET, SIZE_NOTE = 11.5, 10, 9
SPACE_SECTION, SPACE_ENTRY, SPACE_ENTRY_HEADER = Pt(6.5), Pt(2.5), Pt(2.0)
SPACE_BULLET, SPACE_NOTE = Pt(1.0), Pt(1.5)
GRAY, DARK = RGBColor(0x59,0x59,0x59), RGBColor(0x21,0x21,0x21)


def _apply_font(run, size=None, bold=None, color=None):
    run.font.name = FONT_NAME
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    if size is not None: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if color is not None: run.font.color.rgb = color


def _para(doc, text, size, bold=False, align=None, color=DARK, space_before=None, space_after=None, tab_stops=None):
    p=doc.add_paragraph()
    if align is not None: p.alignment=align
    if space_before is not None: p.paragraph_format.space_before=space_before
    if space_after is not None: p.paragraph_format.space_after=space_after
    for pos in (tab_stops or []): p.paragraph_format.tab_stops.add_tab_stop(pos[0],pos[1])
    r=p.add_run(text); _apply_font(r,size=size,bold=bold,color=color)
    return p


def _section_title(doc,text,tab_stops):
    p=_para(doc,text,SIZE_SECTION,bold=True,color=DARK,space_before=SPACE_SECTION,space_after=Pt(2.5),tab_stops=tab_stops)
    pPr=p._p.get_or_add_pPr(); pBdr=OxmlElement("w:pBdr"); bottom=OxmlElement("w:bottom")
    bottom.set(qn("w:val"),"single"); bottom.set(qn("w:sz"),"6"); bottom.set(qn("w:space"),"1"); bottom.set(qn("w:color"),"999999")
    pBdr.append(bottom); pPr.append(pBdr); p.paragraph_format.keep_with_next=True
    return p


def _entry_header(doc,title,subtitle,dates,right_tab,space_before):
    text=title + ("　"+subtitle if subtitle else "")
    p=_para(doc,"",SIZE_ENTRY,bold=True,space_before=space_before,space_after=SPACE_ENTRY_HEADER,tab_stops=[(right_tab,WD_TAB_ALIGNMENT.RIGHT)])
    p.paragraph_format.keep_with_next=True
    _apply_font(p.add_run(text),size=SIZE_ENTRY,bold=True,color=DARK)
    if dates: _apply_font(p.add_run("  |  "+dates),size=SIZE_ENTRY,bold=False,color=GRAY)
    return p


def _set_normal_style(doc):
    style=doc.styles["Normal"]; style.font.name=FONT_NAME; style.element.rPr.rFonts.set(qn("w:eastAsia"),FONT_NAME); style.font.size=Pt(SIZE_BULLET)


def _right_tab(doc):
    sec=doc.sections[0]
    return sec.page_width-sec.left_margin-sec.right_margin


def build(doc,data):
    from docx.shared import Mm
    for sec in doc.sections:
        sec.page_width=Mm(210); sec.page_height=Mm(297)
        sec.top_margin=sec.bottom_margin=Mm(17); sec.left_margin=sec.right_margin=Mm(19)
    _set_normal_style(doc); doc.styles["Normal"].paragraph_format.line_spacing=1.25; doc.styles["Normal"].paragraph_format.space_after=Pt(2)
    right_tab=_right_tab(doc)
    _para(doc,data.get("name",""),SIZE_NAME,bold=True,align=WD_ALIGN_PARAGRAPH.CENTER,space_after=Pt(4))
    if data.get("positioning"): _para(doc,data["positioning"],SIZE_POSITIONING,align=WD_ALIGN_PARAGRAPH.CENTER,color=DARK,space_after=Pt(4))
    contact=data.get("contact",{}); contact_parts=[str(contact.get(k,"")).strip() for k in ("phone","email","wechat","city","github","portfolio","linkedin","website","whatsapp") if str(contact.get(k,"")).strip()]
    if contact_parts: _para(doc,"  |  ".join(contact_parts),SIZE_CONTACT,align=WD_ALIGN_PARAGRAPH.CENTER,color=GRAY,space_after=Pt(2))
    for i,section in enumerate(data.get("sections",[])):
        _section_title(doc,section.get("title",""),tab_stops=[])
        if i==0: doc.paragraphs[-1].paragraph_format.space_before=Pt(4)
        for item in section.get("items",[]):
            if isinstance(item,str): _para(doc,item,SIZE_BULLET,space_after=SPACE_ENTRY); continue
            _entry_header(doc,item.get("title",""),item.get("subtitle",""),item.get("dates",""),right_tab,SPACE_ENTRY)
            if item.get("note"): _para(doc,item["note"],SIZE_NOTE,color=GRAY,space_after=SPACE_NOTE)
            for bullet in item.get("bullets",[]):
                bp=doc.add_paragraph(bullet,style="List Bullet"); bp.paragraph_format.space_after=SPACE_BULLET
                for run in bp.runs: _apply_font(run,size=SIZE_BULLET,color=DARK)


def main():
    parser=argparse.ArgumentParser(description="JSON → docx renderer")
    parser.add_argument("input"); parser.add_argument("output"); parser.add_argument("--template",default=None)
    args=parser.parse_args()
    with open(args.input,"r",encoding="utf-8") as f: data=json.load(f)
    doc=Document(args.template) if args.template and os.path.exists(args.template) else Document()
    build(doc,data); doc.core_properties.title=data.get("name","简历")
    os.makedirs(os.path.dirname(os.path.abspath(args.output)),exist_ok=True); doc.save(args.output)
    print(f"已生成 {args.output}")

if __name__=="__main__": main()
