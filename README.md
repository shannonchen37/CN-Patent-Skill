# CN-Patent-Skill

主对话协调选题、撰写和审查三个 Agent。选题未经你确认时，流程停在第一阶段。方向确定后，撰写 Agent 可就具体权项请选题 Agent 补查，审查 Agent 可将问题退回撰写 Agent 并复验最终 Word。只支持单对话的客户端按相同顺序执行，并说明实际审查方式。

| 阶段 | 你会得到什么 |
|---|---|
| 1．发明点评估与检索 | 最接近的公开方案、关键差异、证据和选题建议。列出主选和有依据的备选，等你决定。 |
| 2．正式撰写 | 围绕确认的方向完成权利要求、说明书、摘要及适用附图，撰写 Agent 将整套待审 Word 和依据交给审查 Agent。 |
| 3．代理师视角审查 | 审查 Agent 独立读稿，有问题退给撰写 Agent，复验通过后由主对话交付。 |

默认交付《说明书》《说明书附图》《权利要求书》三份 Word。新建律师审阅包将摘要和选定图号放在《说明书》末尾的独立页。已有模板单列摘要时沿用该文件。

## 安装与使用

在支持 Agent Skills 的客户端，将本仓库放到客户端识别的技能目录下，文件夹命名为 `cn-patent-skill`。例如在使用个人技能目录的 Codex 环境中运行：

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/shannonchen37/CN-Patent-Skill.git ~/.agents/skills/cn-patent-skill
```

在新会话中用 `$cn-patent-skill` 指定任务。撰写指南本身无需安装 Python 包。使用其他客户端时，也可以直接读取 [SKILL.md](SKILL.md) 和对应参考文件。

新项目可以这样开始：

> 用 $cn-patent-skill，先判断这个项目值得保护什么。请检索并比较相关工作，把推荐方向和理由给我选择。

确认后回复“按这个方向写到终稿”。已有明确方向可从撰写开始，已有完整稿可直接要求审查。处理律师返稿时，可指定只读提取或带修订交付。[律师返稿](references/attorney-review.md) · [终稿检查与打包](references/finalization.md)

采用 [MIT 许可证](LICENSE)。
