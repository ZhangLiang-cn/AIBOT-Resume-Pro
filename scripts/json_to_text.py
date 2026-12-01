#!/usr/bin/env python3
"""JSON → plain text; safe for copy/paste into ATS forms."""
import argparse
import json
import os

CONTACT_KEYS=("phone","email","wechat","city","github","portfolio","linkedin","website","whatsapp")


def build_lines(data):
    lines=[data.get("name","")]
    if data.get("positioning"): lines.append(data["positioning"])
    contact=data.get("contact",{})
    lines.append(" | ".join(str(contact.get(k,"")).strip() for k in CONTACT_KEYS if str(contact.get(k,"")).strip()))
    for section in data.get("sections",[]):
        lines.extend(["",section.get("title","")])
        for item in section.get("items",[]):
            if isinstance(item,str): lines.append(item); continue
            title=" | ".join(item.get(k,"") for k in ("title","subtitle","dates") if item.get(k))
            if title: lines.append(title)
            if item.get("note"): lines.append(item["note"])
            lines.extend("- "+b for b in item.get("bullets",[]) if b)
    return [line for line in lines if line is not None]


def main():
    p=argparse.ArgumentParser(description="JSON → plain text")
    p.add_argument("input"); p.add_argument("output"); a=p.parse_args()
    with open(a.input,encoding="utf-8") as f: data=json.load(f)
    out=os.path.abspath(a.output)
    if os.path.exists(out): p.error("输出文件已存在，不覆盖")
    os.makedirs(os.path.dirname(out),exist_ok=True)
    with open(out,"x",encoding="utf-8") as f: f.write("\n".join(build_lines(data)).strip()+"\n")
    print("已生成 "+out)

if __name__=="__main__": main()
