# CN-Patent-Skill

从研发材料或已有稿件一次生成中国发明专利技术终稿。Skill 在一次任务中完成检索、起草、绘图、核对、修正和 Word 交付。常规技术判断和排版问题在内部解决；只有关键事实存在无法消除的冲突时，才集中询问发明人。

## 安装与使用

在支持 Agent Skills 的客户端，将本仓库放到客户端识别的技能目录下，文件夹命名为 `cn-patent-skill`。例如在使用个人技能目录的 Codex 环境中运行：

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/shannonchen37/CN-Patent-Skill.git ~/.agents/skills/cn-patent-skill
```

在新会话中用 `$cn-patent-skill` 指定任务。撰写指南本身无需安装 Python 包。使用其他客户端时，也可以直接读取 [SKILL.md](SKILL.md) 和对应参考文件。

最简用法：

> 用 $cn-patent-skill，根据这个项目完成中国发明专利终稿，交付可编辑 Word 文件和适用的附图。

默认交付权利要求书、说明书、说明书摘要，以及适用的说明书附图和摘要附图。给定律师稿时从该版本续作；仅需交底或只读审核时，在请求中写明即可。[终稿复核与交付条件](references/finalization.md)

| 手上的材料 | 可以这样提问 |
|---|---|
| 项目代码、实验记录或技术说明 | 帮我判断这项改动是否值得申请。请找到最接近的公开方案，解释剩余差异，再决定要不要起草。 |
| 已经确认的发明点 | 请写给代理师的技术交底。用一个实施例讲清关键步骤、可替换做法及效果依据。 |
| 律师返还的 Word | 只读列出律师已经直接修改的内容和仍需我回答的问题，给出原文和位置。 |
| 已决定如何回应的批注稿 | 按我的决定修订这份底稿，保留修订署名，检查接受修订后的正文和附图。 |
| 接近定稿的申请文件 | 分别走一个正常输入和一个边界输入，检查权利要求、实施例、公式和图中的结果是否一致。 |

## 清洁稿打包

用客户端的文档工具生成并复核各份 Word 后，可用 Python 3.9 或以上版本将选定文件打成 ZIP。以下是含附图、单列摘要附图案件的示例。脚本会复读包内文件，拒绝常见残留修订和批注，并保护已有同名交付包。

```sh
python3 scripts/package_final.py 申请文件终稿.zip 权利要求书.docx 说明书.docx 说明书摘要.docx 说明书附图.docx 摘要附图.docx
```

## Word 审阅辅助工具

可用 Python 3 的标准库读取本地 DOCX。命令把批注、段落位置、高亮和文字修订输出为 JSON，便于回到 Word 核实。返回的段落号指主文档 XML 遍历顺序，包含表格段落。普通括号批示、图中标记和格式修订仍需人工或文档工具复核。工具不修改文件。

```sh
python3 scripts/review_docx.py "说明书.docx" "权利要求书.docx"
python3 -m unittest discover -s tests
```

## 从旧版迁移

新版直接读取研发资料或最新律师稿，无需初始化案件工作区。旧 `patent-skill case` 命令和 JSON 工作区工具保存在[改版前的 Git 版本](https://github.com/shannonchen37/CN-Patent-Skill/tree/520ce5ecadd2a4aa9fb2e1a588362dfe6e8786f3)。仍需运行旧案件工具时使用该版本。新旧技能调用名不同，已安装旧版的用户可以单独安装新版，按任务选择。

采用 [MIT 许可证](LICENSE)。
