# CN-Patent-Skill

主对话协调选题、撰写和审查三个 Agent。选题未经你确认时，流程停在第一阶段。方向确定后，撰写 Agent 可就具体权项请选题 Agent 补查，审查 Agent 可将问题退回撰写 Agent 并复验最终 Word。只支持单对话的客户端按相同顺序执行，并说明实际审查方式。

![三个 Agent 之间的交接、退修和终稿交付](assets/cn-patent-skill-workflow.svg)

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

确认后回复“按这个方向写到终稿”。已有明确方向可从撰写开始，已有完整稿可直接要求审查。这里的“律师返稿”指申请前外部审阅人的返稿。处理返稿时，可指定只读提取或带修订交付。[律师返稿](references/attorney-review.md) · [终稿检查与打包](references/finalization.md)

初稿及每个新代理师返稿分别最多进行 5 轮内部退修。主对话用案件台账记录稿次、收发文件、轮次和未决项，各 Agent 直接用消息交流。复验通过即可交付；第 5 轮复验后仍有问题，会交回待确认稿并列明未决事项、影响和可选处理。

律师发回修改稿后，可以这样接续：

> 这是上次发给律师的版本和今天的返稿。请保留律师已有修改，核实批注里的问题，在本轮返稿上修订，并给我一份可以转发的逐条答复。

撰写 Agent 对照两版及研发依据，把能回答的问题落实到相关文件。审查 Agent 对着原意见复验回改稿；你会收到对应文件、逐条答复，以及需要你决定或请律师澄清的事项。

仓库内有两个可选的 Python 脚本，分别用于只读提取 Word 审阅标记和检查、打包已审清洁稿。[review_docx.py](scripts/review_docx.py) · [package_final.py](scripts/package_final.py)

采用 [MIT 许可证](LICENSE)。
