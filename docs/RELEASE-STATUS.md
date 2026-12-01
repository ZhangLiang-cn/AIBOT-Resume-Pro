# 发布与许可说明

## 当前状态

- 仓库：公开，默认分支 `main`。
- 源码：已提交核心 Skill 入口、解析、校验、证据门禁、版本管理、Word/PDF/TXT/HTML/Markdown 导出模块。
- 资源：包含 JSON Schema、五套独立编写的 HTML 模板、示例数据和 WorkBuddy 图标。
- 许可：原创部分采用 MIT；实际衍生文件按 `THIRD_PARTY_NOTICES.md` 保留上游 MIT 声明。
- 测试：本地自测 8/8 通过；GitHub Actions Python 3.11 / 3.12、编译检查、8 项自测和 WorkBuddy ZIP 打包均通过。 [查看 CI](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro/actions/runs/46566173997)。
- 构建产物：`AIBOT-Resume-Pro-WorkBuddy-v2.0.2`，GitHub Actions Artifact ID `15448500729`，保留 30 天。
- WorkBuddy 客户端实机导入：尚未验收。

## 发布边界

当前 `main` 是源码预览版本，不应描述为已通过 WorkBuddy 商店审核或跨平台验收的正式安装包。CI 将在测试通过后生成 30 天有效的 WorkBuddy ZIP 构建产物。

不包含 PolyForm Noncommercial 或无明确许可项目的代码、模板和素材。后续发现额外第三方来源时，须先补充来源映射和许可证，再继续分发。

项目不保证 ATS 评分、面试邀约或录用结果。