# V2.0.2 源码验收记录

## 本地自测
环境：Linux / Python 3.13.5。

`python tests/selftest.py`：8/8 通过，覆盖：
- 简历结构与 Schema 校验；
- 正常证据门禁；
- 空账本声明拒绝；
- 未核验声明拒绝；
- 缺少账本拒绝；
- 草稿标记与输出文件覆盖保护；
- JD 字面关键词覆盖计算；
- DOCX、PDF、TXT、HTML、Markdown 五格式导出。

`python -m compileall -q scripts tests`：通过。

## 当前 GitHub 源码
已将技能入口、核心 Python 脚本、数据 Schema、虚构样例、HTML 版式模板、使用文档、测试和许可声明提交至 `main`。

GitHub Actions 最新运行（2026-12-01，run `46566173997`）通过：Python 3.11、Python 3.12 均完成依赖安装、编译检查、8 项自测和 doctor；WorkBuddy ZIP 打包与 Artifact 上传也成功。 [查看运行记录](https://github.com/ZhangLiang-cn/AIBOT-Resume-Pro/actions/runs/46566173997)。

## 尚未验收
- 真实 WorkBuddy 客户端导入、运行和商店审核；
- Windows、macOS、UOS 实机测试；
- 多页简历、复杂表格和扫描件 OCR 的全量视觉回归；
- 真实用户数据场景。

测试不证明简历事实真伪，不保证 ATS 通过率或招聘结果。