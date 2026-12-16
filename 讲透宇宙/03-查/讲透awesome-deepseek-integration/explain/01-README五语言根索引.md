# 01 · README.md 五语言根索引——唯一权威源与它的四个影子

## 角色定位

`README.md`（1319 行）是整个仓库的唯一权威源：DeepSeek 官方集成案例精选的总目录。它以 HTML 三列表格（icon/链接/一句话描述）陈列 22 个分类下的全部工具，从 `README.md:45` 的 Applications 到 `README.md:1155` 的 Providers/Others，最后以 `README.md:1317` 的 Star History 收尾。仓库里所有其他 Markdown（93 个 `docs/<工具>/` 专页）都以被它收录为目标。四份译本——`README_cn.md`（简中 17 章）、`README_zh_tw.md`（繁中 21 章）、`README_es.md`（西语 19 章）、`README_ja.md`（日语 15 章）——是它的"影子"，全部滞后。

## 内部结构

骨架是 `README.md:16` 的 Table of Contents（24 个锚点链接，从 #applications 到 #star-history）加 `README.md:43` 起的 Project List 正文。22 个 H3 分类按"应用（Applications，`README.md:45`）→ 框架（AI Agent frameworks `:564`/Data AI `:663`/RAG `:678`/FHE `:710`/Solana `:722`/Synthetic data `:734`）→ 平台插件（IM `:756`/Office `:793`/Browser `:815`）→ 编辑器扩展（VS Code `:937`/Visual Studio `:989`/neovim `:1011`/JetBrains `:1038`/Discord `:1075`/Native AI Code Editor `:1087`/Emacs `:1109`）→ 安全（`:1126`）→ Providers（`:1143`）→ Others（`:1155`）"排列。

TOC 锚机制有个隐蔽的双轨：分类标题统一用 `<span id="...">` 包裹（如 `#rag`、`#vscode`），但 TOC 链接写的是 markdown 自动 slug（`#rag-frameworks` 这类）。按 GitHub 的 slug 生成规则，重复标题会依序加 `-1` 后缀——于是 TOC 的 RAG frameworks 链接应命中**第一个**同名标题即 L625 裸标题（孤儿段），而非 L678 的 span 段；span id 锚（#rag）则是另一条通道。这意味着双 RAG 标题不只是美观问题，还让 TOC 导航与分类本体错位（依 slug 规则推断，未逐渲染验证）。

最知名的结构瑕疵正是这对双 RAG 标题：`README.md:625` 是裸 `### RAG frameworks`，其下混着 ATTPs（agent 通信协议）、translate.js、agentUniverse、BotSharp、eino、腾讯优图——没有 RAG 引擎；`README.md:678` 才是带 `<span id="rag">` 锚的真 RAG 段（ragflow 领衔）。这是分类重建时旧段未清理的编辑事故化石。

## 外部连接

每个表格条目的第二列是工具链接：约六成直接外链 GitHub 上游，四成链到本仓 `docs/<工具>/README.md` 专页（图谱的 documents 边由此而来）。icon 列一半用 GitHub avatar 外链，一半用本地 `docs/<工具>/assets/` 图片。五份 README 之间无相互链接，靠仓库根目录并列维持"同源五译"关系。

## 数据流

上游更新流：新工具贡献者先建 `docs/<工具>/` 专页，再往对应**带 span 锚**的分类表格插一行；下游翻译流：各语言维护者从英文版拉取 diff 手工同步（最新提交 94a8348 修的正是译本表格格式）。章节计数的实测（`grep -c "^### "`）：en 22 / zh_tw 21 / es 19 / cn 17 / ja 15——滞后度与语言维护热度负相关，日语版缺 7 个分类整段。

## 设计决策

选 HTML 表格而非 markdown 列表，是为了 icon 定宽（`width="64"`）与三列对齐的视觉一致；代价是 diff 噪声大、译本同步成本高。分类标题统一 `<span id>` 模式保证 TOC 锚点稳定——新增分类不破外链。但 L625 证明这套机制在切换期没有迁移纪律，裸标题残留即孤儿段。

## 新人提示

任何"这个仓有几个分类/某工具属于哪类"的判断都以 `README.md` 为准，引用分类用 span id（如 `#rag`）不用行号——L625/L678 双标题就是行号漂移的活证。核对译本完整性直接数 H3。若要贡献新条目，先确认目标分类是带锚版本，避免重演错插事故。


## 附：五语言分类覆盖对照

日文版（`README_ja.md`，15 个 H3）缺失的六个分类：Office Addin、Visual Studio Extensions、Discord Bots、Security、Providers、Star History（另有英文版多出的裸 RAG 段，合计 22-15=7 差）。简中版（17 章）缺得少一些但同样落后两代。四个译本的 H3 标题也全部本地化（日文版 "RAG フレームワーク"、"AI エージェントフレームワーク"），只保留了 span id 不变——这是译本能与英文版锚点互通的唯一维系。
