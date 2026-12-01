#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简历文件解析脚本（PDF / DOCX / TXT / MD）。

本文件基于 lonelydoctor/ats-resume-builder 的 MIT 许可实现并作本地增强。
来源与许可证见根目录 THIRD_PARTY_NOTICES.md。
"""
import sys
import json
import os
from pathlib import Path

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 50


def parse_pdf(file_path: str) -> dict:
    try:
        import pdfplumber
    except ImportError:
        return {"error": "缺少依赖: pdfplumber。请安装: pip install pdfplumber>=0.10.0", "exit_code": 2}
    text_parts = []
    page_count = 0
    truncated = False
    try:
        with pdfplumber.open(file_path) as pdf:
            page_count = len(pdf.pages)
            for i, page in enumerate(pdf.pages):
                if i >= MAX_PDF_PAGES:
                    truncated = True
                    break
                text = page.extract_text()
                if text:
                    text_parts.append(text)
    except Exception as e:
        return {"error": f"PDF解析失败: {str(e)}", "exit_code": 3}
    full_text = "\n".join(text_parts)
    if not full_text.strip():
        return {"error": "PDF内容为空或无法提取文本（可能是扫描件/图片PDF）", "exit_code": 4}
    result = {"text": full_text, "format": "pdf", "pages": page_count, "success": True}
    if truncated:
        result["truncated"] = True
        result["note"] = f"仅解析前 {MAX_PDF_PAGES} 页（共 {page_count} 页）"
    return result


def parse_docx(file_path: str) -> dict:
    try:
        from docx import Document
    except ImportError:
        return {"error": "缺少依赖: python-docx。请安装: pip install python-docx>=1.1.0", "exit_code": 2}
    try:
        from zipfile import ZipFile
        with ZipFile(file_path) as archive:
            if sum(x.file_size for x in archive.infolist()) > 100 * 1024 * 1024:
                raise ValueError("DOCX 解压体积超限")
        doc = Document(file_path)
        paragraphs = []
        from docx.text.paragraph import Paragraph
        from docx.table import Table
        for child in doc.element.body.iterchildren():
            if child.tag.endswith('}p'):
                para = Paragraph(child, doc)
                if para.text.strip():
                    paragraphs.append(para.text)
            elif child.tag.endswith('}tbl'):
                for row in Table(child, doc).rows:
                    vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if vals:
                        paragraphs.append(' | '.join(vals))
        full_text = "\n".join(paragraphs)
        if not full_text.strip():
            return {"error": "DOCX内容为空", "exit_code": 4}
        return {"text": full_text, "format": "docx", "paragraphs": len(doc.paragraphs), "success": True}
    except Exception as e:
        return {"error": f"DOCX解析失败: {str(e)}", "exit_code": 3}


def parse_txt(file_path: str) -> dict:
    if not os.path.isfile(file_path):
        return {"error": f"文件不存在或不是普通文件: {file_path}", "exit_code": 5}
    try:
        for encoding in ['utf-8-sig', 'utf-16', 'gb18030']:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return {"text": f.read(), "format": "txt", "encoding": encoding, "success": True}
            except UnicodeDecodeError:
                continue
        return {"error": "无法识别文件编码格式", "exit_code": 4}
    except Exception as e:
        return {"error": f"TXT读取失败: {str(e)}", "exit_code": 3}


def parse_file(file_path: str) -> dict:
    if not os.path.isfile(file_path):
        return {"error": f"文件不存在或不是普通文件: {file_path}", "exit_code": 5}
    size = os.path.getsize(file_path)
    if size > MAX_FILE_BYTES:
        return {"error": f"文件过大: {size} bytes，限制 10MB", "exit_code": 6}
    ext = Path(file_path).suffix.lower()
    if ext == '.pdf':
        return parse_pdf(file_path)
    if ext == '.docx':
        return parse_docx(file_path)
    if ext in ('.txt', '.md'):
        return parse_txt(file_path)
    return {"error": f"不支持的文件格式: {ext}，支持: .pdf, .docx, .txt, .md", "exit_code": 7}


def _parse_args(argv):
    args = argv[1:]
    i = 0
    while i < len(args):
        if args[i] in ('--input-file', '-i') and i + 1 < len(args):
            return args[i + 1]
        if not args[i].startswith('-'):
            return args[i]
        i += 1
    return None


def main():
    file_path = _parse_args(sys.argv)
    if not file_path:
        print(json.dumps({"error": "用法: python parse_resume.py <file_path>", "exit_code": 1}, ensure_ascii=False))
        sys.exit(1)
    result = parse_file(file_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result.get("success") else result.get("exit_code", 1))


if __name__ == "__main__":
    main()
