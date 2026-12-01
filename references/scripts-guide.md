# 脚本使用指南

所有脚本位于 `scripts/`，建议在技能根目录执行。Python 3.10+。

## 环境检查
```bash
python scripts/resume_tool.py doctor
```

## 解析
```bash
python scripts/ir_parse.py resume.docx
```
支持 PDF、DOCX、TXT、Markdown。扫描件需要 OCR 工具，解析失败时不得臆造内容。

## 校验与评估
```bash
python scripts/resume_tool.py validate examples/resume.json
python scripts/resume_tool.py audit examples/resume.json --jd examples/jd.json
python scripts/resume_tool.py gate examples/resume.json --ledger examples/ledger.csv --claims examples/claims.csv
```

## 导出
成品：
```bash
python scripts/resume_tool.py export resume.json --ledger ledger.csv --claims claims.csv --out output --formats docx,pdf,txt,html,md
```
草稿：
```bash
python scripts/resume_tool.py export resume.json --draft --out draft --formats docx,pdf
```

## 版本管理
```bash
python scripts/version_manager.py save --version-name V1 --resume-ir resume.json
python scripts/version_manager.py list
python scripts/version_manager.py compare --version1 V1 --version2 V2
python scripts/version_manager.py rollback --version-name V1 --output restored.json
```
版本文件存放于当前工作目录下的 `.resume-versions/`。