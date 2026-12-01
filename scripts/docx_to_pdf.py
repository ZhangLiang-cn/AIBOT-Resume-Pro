#!/usr/bin/env python3
import argparse, os, shutil, subprocess, tempfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser(); p.add_argument("input"); p.add_argument("output"); a=p.parse_args()
    src=Path(a.input).resolve(); dst=Path(a.output).resolve()
    if not src.is_file() or src.suffix.lower()!=".docx" or dst.suffix.lower()!=".pdf": p.error("需要有效 DOCX 和 PDF 输出路径")
    if dst.exists(): p.error("输出已存在")
    binary=shutil.which("soffice") or shutil.which("libreoffice")
    if not binary:
        for x in [Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),Path(os.environ.get("ProgramFiles","C:/Program Files"))/"LibreOffice/program/soffice.exe"]:
            if x.is_file(): binary=str(x); break
    if not binary: p.error("未找到 LibreOffice，需用户授权安装；或使用 JSON 独立 PDF 渲染（版式不同）")
    dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp); profile=(folder/"profile").as_uri()
        subprocess.run([binary,"-env:UserInstallation="+profile,"--headless","--convert-to","pdf","--outdir",str(folder),str(src)],check=True,timeout=120,capture_output=True)
        produced=folder/(src.stem+".pdf")
        if not produced.is_file() or not produced.stat().st_size: raise RuntimeError("LibreOffice 未生成 PDF")
        shutil.copyfile(produced,dst)
    print(dst)
if __name__=="__main__": main()
