# 06 · docs/huixiangdou/ 与 docs/ragflow/——RAG 双旗舰的两种形态

## 角色定位

两页分别是图谱 L05「RAG 与知识工程」层的两极形态。`docs/huixiangdou/README.md`（52 行，en+cn）：茴香豆——InternLM 出品的**领域知识群聊助手**，走轻量管线（算法管线+LLM 而非训练），面向微信群/飞书场景；`docs/ragflow/README.md`（14 行，en+cn）：RAGFlow——infiniflow 出品的**全栈 RAG 引擎**，基于深度文档理解，面向企业级检索问答。一个是"社交群聊里的 RAG"，一个是"企业数据中台的 RAG"，恰好框出 DeepSeek 在 RAG 生态的两类接入位。

## 内部结构

ragflow 专页（14 行）是全仓最薄专页之一：`:1` GitHub avatar 图标、`:3` 标题+外链、`:5` 三行定位（深文档理解/任意规模业务的流式 RAG 工作流/有据可查的引用问答）、`:9` UI 截图（`:7` ## UI 段内）、`:14` Integrate with Deepseek API 截图（`:12` 段内）——**零文字配置说明，全靠两张截图说事**。huixiangdou 专页（52 行）则厚得多：`:4-7` 特性清单（群聊不刷屏/算法管线解技术题/低成本并引论文 arxiv2401.08772——注意该编号指向茴香豆自己的系统论文）、`:9-27` 三段演示截图（对幻觉说不知道/忽略闲聊只帮需要的人/半年被"调戏"两万次）、`:29` 起 DeepSeek 配置三步曲。

## 外部连接

两页都被根索引真 RAG 段收录（`README.md:678` 起的 `<span id="rag">` 表格，ragflow 是该表第一行）。huixiangdou 外链 InternLM 仓库与 arXiv 论文、ragflow 外链 infiniflow 仓。同层邻居 dbgpt/zenfeed/ChatDOC/DocKit 等十一个工具页共同构成本仓最大的功能层（25 节点）。

## 数据流

huixiangdou 的配置流是本仓少见的**ini 配置文件流**：`docs/huixiangdou/README.md:35-49` 给出 config.ini 模板——`enable_local = 0`/`enable_remote = 1` 关本地开远程、`remote_type = "deepseek"`、`remote_api_key = "YOUR-API-KEY"`（规范占位符）、`remote_llm_max_text_length = 16000`、`remote_llm_model = "deepseek-chat"`，最后 `python3 -m huixiangdou.main --standalone` 启动。运行流：群消息→意图识别管线过滤闲聊→检索知识库→DeepSeek 生成有据回答。ragflow 的接入流则完全在产品 UI 内完成（`:14` 截图即 API 配置界面），文档层面无一行配置文本。

## 设计决策

同为 RAG 接入 DeepSeek，两页的文档形态抉择截然不同：ragflow 赌"截图即文档"（产品成熟度高、UI 自解释），huixiangdou 赌"ini 模板即文档"（用户是自部署开发者、要的是可复制配置）。前者 14 行后者 52 行，信息密度策略完全对位各自受众。茴香豆把 arXiv 论文编号写进专页，也是全仓唯一把学术背书做成一级特性的案例。

## L05 层全景：25 节点的功能光谱

以这两极为锚，L05 层其余工具页可排成一条光谱：引擎侧（ragflow、dbgpt——面向企业数据，产品化 UI 配置）、助手侧（huixiangdou——面向群聊，配置文件自部署）、文档侧（ChatDOC、DocKit、refinereader、deepshare——文档问答/共享细分）、抓取侧（zenfeed、Ncurator、curator——信息源整理）、工作流侧（autoflow——知识图谱+RAG 组合成自动化管线）、特殊位（translate.js——名义 RAG 实为翻译，孤儿分类的住户）。DeepSeek 在这条光谱上始终扮演「生成后端」：每个工具页的核心配置段都是同一组三元组（API Key/base URL/模型名），差异全在前端形态。

这个 25 节点的大层是图谱 10 层中最大的一层（占 155 节点的 16%），与根索引 22 个分类中 RAG 相关条目占比最高的结构互为印证。

## 新人提示

选型速查：要"微信群机器人答领域问题"抄 huixiangdou 的 ini 模板（`:35-49` 可整段复制），要"企业文档库问答"进 ragflow 产品按 `:14` 截图配 API Key。对比阅读时留意两者对"幻觉"的不同处理——茴香豆显式宣传"对幻觉说不知道"（`:12`），ragflow 强调"有据可查的引用"（`:5`），同一问题的两种产品语言。L05 层其余工具页可按这两极定位横向归类。
