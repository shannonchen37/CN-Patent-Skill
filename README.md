# CN-Patent-Skill

从研发材料到可编辑的中国发明专利申请文件。

| 阶段 | 你会得到什么 |
|---|---|
| 1．发明点评估与检索 | 最接近的公开方案、关键差异、证据和选题建议。你可以确认、调整、换方向或暂缓。 |
| 2．正式撰写 | 围绕确认的方向完成权利要求、说明书、摘要及适用附图，默认交付三份 Word：《说明书》《说明书附图》《权利要求书》。摘要文本与选定图号随交付消息给出；已有律师模板单列《说明书摘要》时按模板交付。 |
| 3．代理师视角审查 | 模型用文献、研发材料和实际文件检查保护范围、实施支持、效果及图文一致性，修正并回读后交付终稿。 |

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
