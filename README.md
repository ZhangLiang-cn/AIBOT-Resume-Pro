<div align="center">

<img src="assets/repository-cover.svg" width="100%" alt="AIBOT 简历优化专业版" />

# AIBOT Resume Pro

**简历优化专业版 · WorkBuddy Skill**

以真实经历为基础，完成简历诊断、岗位匹配、证据核验、内容优化与多格式交付。

[![WorkBuddy](https://img.shields.io/badge/适配-WorkBuddy-176A95?style=flat-square)](SKILL.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-176A95?style=flat-square)](requirements.txt)
[![Version](https://img.shields.io/badge/源码版本-v2.0.2-176A95?style=flat-square)](SKILL.md)
[![CI](https://img.shields.io/badge/CI-Passing-21835D?style=flat-square)](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro/actions)

[产品能力](#产品定位) · [源码结构](#源码结构) · [安装与运行](#安装与运行) · [测试](#测试与验收) · [许可](#许可与来源)

</div>

---

## 产品定位

面向校招、社招与职业转型的 AI 简历优化技能。通过岗位描述分析、真实经历挖掘、内容诊断、证据校验与统一排版，辅助构建针对不同岗位的简历版本。

语义分析由 WorkBuddy 宿主模型完成；本项目 Python 工具负责简历解析、结构校验、岗位关键词覆盖审计、证据门禁、版本管理和文件导出。它不是独立训练模型，也不承诺 ATS 通过率或招聘结果。

| 适用场景 | 产品形态 | 输入 / 输出 |
| :--- | :--- | :--- |
| 校招、社招、技术转岗 | WorkBuddy Skill | PDF / DOCX / TXT / Markdown 输入；DOCX / PDF / TXT / HTML / Markdown 输出 |

## 核心能力

| 模块 | 能力 |
| :--- | :--- |
| 简历解析 | PDF、DOCX、TXT、Markdown 文本提取 |
| 内容诊断 | 结构、重复内容、长条目、占位符与隐私风险检查 |
| 岗位匹配 | JD 关键词字面覆盖与硬性要求提示 |
| 事实门禁 | 事实账本、声明映射、证据状态和成品导出阻断 |
| 内容优化 | STAR / CAR、职责边界、项目经历和成果表达 |
| 文件交付 | Word、可搜索 PDF、TXT、HTML、Markdown |
| 版本管理 | 保存、列表、差异比较、回滚和删除 |

## 工作流程

```mermaid
flowchart LR
    A["简历 + 目标 JD"] --> B["解析与诊断"]
    B --> C["事实账本与岗位映射"]
    C --> D["内容改写与人工确认"]
    D --> E["证据门禁"]
    E --> F["Word / PDF / TXT / HTML / MD"]
```

## 源码结构

```text
AIBOT-Resume-Pro/
├── SKILL.md
├── scripts/
│   ├── resume_tool.py
│   ├── ir_parse.py
│   ├── check_claim_map.py
│   ├── json_to_docx.py
│   ├── json_to_pdf_pymupdf.py
│   ├── json_to_text.py
│   ├── version_manager.py
│   └── docx_to_pdf.py
├── assets/
│   ├── resume.schema.json
│   ├── manifest.json
│   └── *.html
├── references/
├── examples/
├── tests/
├── requirements.txt
├── LICENSE
└── THIRD_PARTY_NOTICES.md
```

## 安装与运行

### 1. 环境

- Python 3.10+
- WorkBuddy 技能宿主
- 依赖：jsonschema、python-docx、PyMuPDF、pdfplumber 等

### 2. 安装依赖

在仓库根目录创建独立虚拟环境：

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\python.exe -m pip install -r requirements.txt
# macOS / Linux / UOS
.venv/bin/python -m pip install -r requirements.txt
```

依赖不会被脚本静默安装。安装前应由用户确认，离线环境可自行准备 wheel。

### 3. 检查环境

```bash
python scripts/resume_tool.py doctor
```

### 4. 常用命令

```bash
python scripts/ir_parse.py "resume.docx"
python scripts/resume_tool.py validate examples/resume.json
python scripts/resume_tool.py audit examples/resume.json --jd examples/jd.json
python scripts/resume_tool.py gate examples/resume.json --ledger examples/ledger.csv --claims examples/claims.csv
```

成品导出必须通过证据账本和声明映射门禁：

```bash
python scripts/resume_tool.py export resume.json --ledger ledger.csv --claims claims.csv --out output --formats docx,pdf,txt,html,md
```

未完成核验时，只能明确标记为草稿：

```bash
python scripts/resume_tool.py export resume.json --draft --out draft --formats docx,pdf
```

### 5. WorkBuddy 导入

将仓库中的 Skill 文件、脚本、资源和图标按 WorkBuddy Skill 目录结构打包为 ZIP，ZIP 根目录需直接包含 `SKILL.md`。然后在 WorkBuddy 技能管理中导入。当前仓库是源码仓库，不要将 GitHub 的自动源码 ZIP 误认为已验收安装包。

## 测试与验收

本地已执行（Linux / Python 3.13.5）：

- `python tests/selftest.py`：8/8 通过。
- `python -m compileall -q scripts tests`：通过。
- `python scripts/resume_tool.py doctor`：核心依赖可用。

尚未完成：真实 WorkBuddy 客户端导入与商店审核、Windows/macOS/UOS 实机测试、复杂多页简历的全量视觉回归。详见 [开源整理审计](docs/OPEN_SOURCE_AUDIT.md)。

## 隐私与真实性边界

- 不自动投递，不管理招聘网站登录态。
- 不编造履历、职责、证书、项目规模或成果数字。
- 不默认向第三方上传原始简历。
- 不自动安装依赖，不覆盖原始文件。
- JD 关键词覆盖是字面检查，不代表真实能力或商业 ATS 分数。
- 示例目录只包含虚构数据，不要提交真实简历或个人信息。

## 许可与来源

原创部分采用 MIT。第三方衍生文件继续遵循各自上游许可证，文件映射及许可证全文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。根目录 MIT 不覆盖第三方代码。

## AIBOT 项目生态

| 产品系列 | 项目 |
| :--- | :--- |
| AI 基础设施 | [AIBOT Agent](https://github.com/ZhangLiang-cn/aibot-agent) · [ACX Platform](https://github.com/ZhangLiang-cn/acx-platform) · [ACX Skill](https://github.com/ZhangLiang-cn/ACX-Skill) |
| 办公与研究 | [公文助手](https://github.com/ZhangLiang-cn/AIBOT-Gongwen-Pro) · [文档中心](https://github.com/ZhangLiang-cn/AIBOT-Document-Center) · [论文助手](https://github.com/ZhangLiang-cn/AIBOT-Thesis-Pro) · [全球股票研究](https://github.com/ZhangLiang-cn/AIBOT-Global-Stock-Research) |
| 求职工具 | [岗位自动投递助手](https://github.com/ZhangLiang-cn/job-apply-assistant) |
| 传统文化 | [紫微斗数](https://github.com/ZhangLiang-cn/AIBOT-Ziwei-Doushu) · [四柱八字](https://github.com/ZhangLiang-cn/AIBOT-Bazi) |

## 联系作者

**张亮 · AIBOT 研发与探索**

- 技术交流： [578069230zl@gmail.com](mailto:578069230zl@gmail.com)
- 官网：[aibotcn.com](https://www.aibotcn.com) · [sosoos.com](https://www.sosoos.com) · [ailnc.com](https://www.ailnc.com)
- GitHub：[ZhangLiang-cn](https://github.com/ZhangLiang-cn)
- 问题反馈：[Issues](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro/issues)

---

<div align="center">

**AIBOT · 研发与探索**

[全部开源项目](https://github.com/ZhangLiang-cn?tab=repositories) · [关注本项目](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro)

</div>
