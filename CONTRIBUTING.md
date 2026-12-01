# 参与贡献

1. 先阅读 `SKILL.md`、`README.md`、`THIRD_PARTY_NOTICES.md`。
2. 不提交真实简历、个人身份信息、求职记录、API 密钥或其他隐私资料。
3. 新增第三方代码、模板、字体或素材前，必须确认许可证并补充来源、版权声明与许可证全文。
4. 修改解析、证据门禁或导出逻辑时，必须新增回归测试。
5. 提交前运行：

```bash
python -m compileall -q scripts tests
python tests/selftest.py
python scripts/resume_tool.py doctor
```

6. 不得伪造简历事实、成果指标、ATS 分数或招聘结果。