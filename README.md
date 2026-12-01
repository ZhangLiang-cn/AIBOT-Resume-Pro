<div align="center">

<img src="assets/repository-cover.svg" width="100%" alt="AIBOT 简历优化专业版" />

# AIBOT Resume Pro

**以真实经历为基础，让简历更准确、更清晰、更匹配目标岗位。**

[![WorkBuddy](https://img.shields.io/badge/Platform-WorkBuddy-176A95?style=flat-square)](#安装与使用)
[![Python](https://img.shields.io/badge/Python-3.10%2B-176A95?style=flat-square)](#技术架构)
[![Version](https://img.shields.io/badge/Local%20package-v2.0.2-176A95?style=flat-square)](#发布状态)
[![Validation](https://img.shields.io/badge/Local%20tests-8%2F8-21835D?style=flat-square)](docs/VALIDATION.md)

[核心能力](#核心能力) · [使用指南](#安装与使用) · [技术架构](#技术架构) · [发布状态](#发布状态) · [项目生态](#aibot-项目生态)

</div>

---

## 产品定位

面向校招、社招与职业转型的 AI 简历优化技能。通过岗位描述分析、真实经历挖掘、内容诊断、证据校验与统一排版，辅助构建针对不同岗位的简历版本。

与单纯的文字润色不同，Resume Pro 以事实为边界，以目标岗位为方向，以可编辑、可核验的文件成果为交付目标。

| 适用场景 | 产品形态 | 交付格式 |
| :--- | :--- | :--- |
| 校招、社招、技术转岗 | WorkBuddy 技能 | Word / PDF / TXT / HTML / Markdown |

## 核心能力

<table>
<tr>
<td width="50%" valign="top">

**01 · 简历诊断**

审查内容结构、职责与成果表达、证据支撑及信息缺口。

</td>
<td width="50%" valign="top">

**02 · 岗位匹配**

根据目标 JD 分析关键词覆盖、已有优势与能力差距，不虚构匹配事实。

</td>
</tr>
<tr>
<td valign="top">

**03 · 项目经历优化**

利用 STAR / CAR 组织真实经历，区分个人贡献与团队成果。

</td>
<td valign="top">

**04 · 证据门禁**

使用事实账本与声明映射，避免未经确认的经历直接进入最终交付。

</td>
</tr>
<tr>
<td valign="top">

**05 · 专业视觉排版**

五套 HTML 模板，配合 DOCX 与 PDF 渲染，适配不同简历场景。

</td>
<td valign="top">

**06 · 版本管理**

保存、比较和回滚不同目标岗位的简历版本，保留原始材料。

</td>
</tr>
</table>

## 工作流程

```mermaid
flowchart LR
    A["原始简历 / 目标 JD"] --> B["诊断与信息核验"]
    B --> C["岗位匹配 / 内容优化"]
    C --> D["事实账本 / 声明校验"]
    D --> E["人工确认"]
    E --> F["专业排版 / 文件交付"]
```

| 使用方式 | 示例指令 |
| :--- | :--- |
| 全面诊断 | 检查简历，指出具体问题和需补充的信息，不修改事实。 |
| 岗位定制 | 根据目标岗位 JD 调整项目经历重点，并列出匹配依据。 |
| 经历优化 | 保持真实职责，按 STAR 组织项目成果；未确认数字不得填写。 |
| 文件输出 | 先展示修改预览，确认后生成 Word 与 PDF。 |

## 安装与使用

本地 V2.0.2 安装包采用 WorkBuddy Skill 结构。取得经授权的安装包后：

1. 打开 WorkBuddy 技能管理入口，添加技能并导入 ZIP。
2. 检查 Python 3.10+ 环境；按安装包说明授权安装必要依赖。
3. 上传需要优化的简历与目标岗位描述，指定本地工作区。
4. 核对事实并预览改写内容，确认后再导出目标格式。

原技能标识为 `professional-resume-optimizer`，用于保持升级识别。当前仓库暂不提供完整安装包下载；请勿将 GitHub 的源码 ZIP 当作可安装成品。

## 技术架构

```text
WorkBuddy Agent
    ├── 简历分析与岗位匹配
    ├── 访谈、改写与人工确认
    └── Python 工具链
          ├── JSON Schema / 简历中间表示
          ├── 事实账本与声明校验
          ├── 模板渲染与格式转换
          └── 版本记录与差异比较
```

语义分析由宿主模型完成；Python 脚本负责确定性校验、版本操作和文件导出。依赖包括 jsonschema、python-docx、PyMuPDF 等。精确保持 Word 版式的 PDF 转换可能需要 LibreOffice。

## 发布状态

| 项目 | 状态 |
| :--- | :--- |
| V2.0.2 本地安装包 | 已形成 |
| 本地脚本自测 | 8/8 通过 |
| 真实 WorkBuddy 客户端联调 | 尚未完成 |
| 完整源码与安装包公开分发 | 第三方许可审查中 |

[本地验收记录](docs/VALIDATION.md) · [发布与许可说明](docs/RELEASE-STATUS.md)

当前公开内容为产品介绍与发布文档，不是完整技能源码。项目不承诺招聘结果、ATS 通过率或任意模型的输出质量。

## 隐私与使用边界

不自动投递，不编造履历、项目指标或资质，不默认上传原始简历到第三方。使用云端宿主模型时仍应注意实际数据流向。请在获授权的工作区保存简历、事实账本与版本记录；提交反馈时使用虚构或脱敏样例。

## AIBOT 项目生态

| 产品系列 | 相关项目 |
| :--- | :--- |
| AI 基础设施 | [AIBOT Agent](https://github.com/ZhangLiang-cn/aibot-agent) · [ACX Platform](https://github.com/ZhangLiang-cn/acx-platform) · [ACX Skill](https://github.com/ZhangLiang-cn/ACX-Skill) |
| 办公与研究 | [公文助手](https://github.com/ZhangLiang-cn/AIBOT-Gongwen-Pro) · [文档中心](https://github.com/ZhangLiang-cn/AIBOT-Document-Center) · [论文助手](https://github.com/ZhangLiang-cn/AIBOT-Thesis-Pro) · [全球股票研究](https://github.com/ZhangLiang-cn/AIBOT-Global-Stock-Research) |
| 求职工具 | [岗位自动投递助手](https://github.com/ZhangLiang-cn/job-apply-assistant) |
| 传统文化 | [紫微斗数](https://github.com/ZhangLiang-cn/AIBOT-Ziwei-Doushu) · [四柱八字](https://github.com/ZhangLiang-cn/AIBOT-Bazi) |

## 联系作者

**张亮 · AIBOT 研发与探索**

| 渠道 | 链接 |
| :--- | :--- |
| 技术交流与合作 | [578069230zl@gmail.com](mailto:578069230zl@gmail.com) |
| 品牌网站 | [aibotcn.com](https://www.aibotcn.com) · [sosoos.com](https://www.sosoos.com) · [ailnc.com](https://www.ailnc.com) |
| 社区 | [GitHub](https://github.com/ZhangLiang-cn) · [X / AIBOT 研发与探索](https://x.com/search?q=AIBOT%7C%E7%A0%94%E5%8F%91%E4%B8%8E%E6%8E%A2%E7%B4%A2%20%40J4pFj) |
| 反馈 | [Issues](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro/issues) |

---

<div align="center">

**AIBOT · 研发与探索**

把 AI 能力做成真正可用的工具。

[全部开源项目](https://github.com/ZhangLiang-cn?tab=repositories) · [关注 Resume Pro](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro) · [项目官网](https://www.aibotcn.com)

</div>
