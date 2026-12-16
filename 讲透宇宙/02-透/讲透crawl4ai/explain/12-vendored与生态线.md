# 12 · vendored 与生态线 —— html2text 内嵌定制、CLI/云/插件、legacy 断链死代码全景

> 勘误注记（源码核实）：①任务书"legacy 三文件断链"实测**六文件断链**——AST 静态核验（解析各文件 import 并核对目标存在性）：web_crawler.py 缺 .models/.utils/.chunking_strategy/.extraction_strategy/.config 五模块、crawler_strategy.py 缺 .config/.utils、cli.py 缺 .async_logger、docs_manager.py 的绝对导入 crawl4ai.llmtxt 不存在（llmtxt.py 自己住在 legacy/ 里）、llmtxt.py 缺 .async_logger、version_manager.py 的 `from . import __version__` 落空（legacy/__init__.py 是 0 字节空文件）；仅 database.py（自含 sqlite3）可独立导入；②任务书"amazon crawler json bug"核实：crawlers/amazon_product/crawler.py 全文件只 import BaseCrawler（L1），except 分支 L11 调 `json.dumps` 必 NameError，且成功路径 L8 返回硬编码测试数据；③全仓零处引用 legacy（grep 无任何 `from .legacy`/`from crawl4ai.legacy`）——整包是保留在树上的人类化石。

## 1. 角色定位

本篇横跨图谱三层收尾"生态线"：**L08 内置 html2text 转换器**（7 节点，2039 行 vendored 代码）是 markdown 生产地基；**L13 CLI、云服务与插件生态**（12 节点：cli.py/cloud//hub.py/crawlers/）是用户与扩展界面；**L14 遗留实现**（8 节点）是 0.4.x 同步爬虫时代遗骸。三段共同主题是"边界"：vendored 划与上游 html2text 的修改边界，hub/crawlers 划插件扩展边界，legacy 划弃用保留边界。

## 2. 内部结构

**html2text vendored（crawl4ai/html2text/，五文件）**：从上游 html2text 2024.2.26 整包内嵌（`__version__ = (2024, 2, 26)`，__init__.py:30），**pyproject.toml dependencies 无 html2text 条目**——彻底脱离 pip 供应链。结构：`__init__.py` 1215 行（HTML2Text 核心+CustomHTML2Text 定制层）、`utils.py` 304、`cli.py` 330（约 30 个 argparse 选项）、`config.py` 172、`elements.py` 18。**CustomHTML2Text（__init__.py:1070）是定制层核心**：构造器加 `handle_code_in_pre` 形参并预置覆盖配置（body_width=0、ignore_mailto_links=True 等，L1071-1094）；三段扩展——①`preserve_tags` 白名单：命中标签不走 markdown 转换，原始 HTML 连属性缓存进 `preserved_content` 原样吐回（`preserve_depth` 计数器处理嵌套，L1115-1135）；②`<base>` 标签：抓 href 更新 `self.baseurl` 使相对链接正确解析（L1107-1112）；③`update_params`（L1092-1101）运行时批量改参数，是 markdown 生成器传 `**default_options` 的入口。

**CLI 主线（cli.py，1667 行）**：click+rich。命令面：browser 组（L638-938 托管浏览器与 CDP）、cdp（L939）、crawl（L1014，270 行主命令，五路配置合并：CLI 参数+browser.yml+crawler.yml+filter/extraction 配置；`--deep-crawl bfs|dfs|best-first` 选项 L1030）、examples（L1305）、config 组（读写 ~/.crawl4ai/global.yml，L1310-1423）、profiles 组（L1424）、shrink（L1524）、默认命令 `@cli.command(name="")`（L1578——裸 `crawl4ai [url]` 兼容老用法）。自带 `setup_llm_config`（L62）与 `stream_llm_response`（L87，litellm 流式问答）。

**云线（cloud/cli.py，473 行）**：`cloud` 组四命令——auth（L94，API key 写 global.yml cloud 小节）、profiles/upload/list/delete（L201-400；upload：本地 profile 定位→可选 shrink→tar→HTTP 上传）。它自带一份 `get_global_config/save_global_config`（L34/L43），与根 cli.py 同名函数（L46/L57）**双份维护同一 global.yml**——漂移风险源。

**插件中枢（hub.py，68 行）**：`BaseCrawler` ABC 用 `__init_subclass__` 在**子类定义时**强制 run 签名与 async 性（L21-31）；`CrawlerHub._discover_crawlers` 扫 crawlers/*/ 动态 importlib 加载（L47-49），注册时把模块级 `__meta__` 挂成类属性 `obj.meta`（L58-59）；`get` 惰性发现（L63-68）。现有插件两只：amazon_product 与 google_search（后者带 script.js）。

**legacy（8 文件）**：0.4.x 同步爬虫全家福——web_crawler（Selenium 门面）、crawler_strategy（本地 Selenium+云端 POST）、database（SQLite 缓存）、docs_manager/llmtxt、cli（docs 子命令组）、version_manager。断链详情见篇首勘误；crazy.py 甄别见第 09 篇。

## 3. 外部连接（图谱边）

- **html2text 消费者**：markdown_generation_strategy.py:4/180/200（构造 CustomHTML2Text + `update_params(**default_options)`）；utils.py:13/1160/1519 两处兜底转换。
- **CLI 装配**：cli.py 顶部从 crawl4ai 根包 import 全家（AsyncWebCrawler/三深爬策略/两 Pruning 过滤器等，L8-34）+ `from crawl4ai.cloud import cloud_cmd`（L36）挂子组；`main` 入口带 cloud_notice 一次性提示。
- **hub 生态**：amazon_product/crawler.py:1 `from crawl4ai.hub import BaseCrawler`；错误分支引用 `self.meta`（L13）合法——meta 已被 CrawlerHub 挂成类属性。
- **legacy 的零入边**：图谱把 8 文件整层放 L14，全仓无 import 指向它们——"孤立层"是其存在形态。

## 4. 数据流

vendored 线：cleaned_html → CustomHTML2Text.handle（继承 HTMLParser 的事件驱动解析）→ preserve_tags 命中段走原始 HTML 直通、其余走标签规则转 markdown → markdown_generation_strategy 拿到 raw_markdown。CLI 线：用户命令 → 五路配置合并实例化 BrowserConfig/CrawlerRunConfig → run_crawler（L153）→ AsyncWebcrawler → rich 表格/JSON 输出。云线：本地 profile 目录 → shrink（可选）→ tar → POST 云 API。插件线：`CrawlerHub.get("amazon_product")` → importlib 加载 → 类属性 meta（版本/限速/schema）→ 实例化 run(url) 返回 JSON 字符串。

## 5. 设计决策

1. **vendored 而非 fork 而非依赖**：上游 html2text 迭代慢、crawl4ai 需要 preserve_tags 这类侵入式扩展——整包内嵌换修改自由，代价是与上游 bug 修复脱钩（版本钉在 2024.2.26）。定制以**子类**形式追加（CustomHTML2Text 而非原地改 HTML2Text），上游代码尽量保持 diff 干净。
2. **插件用约定优于配置**：目录名即注册名、`__meta__` 模块级字典即元数据、`__init_subclass__` 即接口校验——hub.py 68 行做出一个微型插件系统，无注册表文件无装饰器。
3. **默认命令兜底老用户**：`@cli.command(name="")`（L1578）让 `crawl4ai https://…` 不带子命令也能跑，CLI 演进不破参数习惯。
4. **legacy 不删只断**：六文件 import 断链说明它已不可运行，但 git 历史保留成本为零、删除反而破坏潜在考古——"留在树上的死代码"是隐性弃用策略（对比 crazy.py 的显式玩笑弃用）。
5. **双 CLI 配置函数并存**：根 cli 与 cloud/cli 各自读写 global.yml，短期是复制粘贴债，长期得靠一方 import 另一方收敛。

## 6. 新人提示

- 改 html2text 行为先看 CustomHTML2Text（__init__.py:1070 起）能不能覆盖；直接改 HTML2Text 基类会让与上游的 diff 恶化，未来同步更难。
- `crawl4ai.crawlers` 下的 amazon_product 是**脚手架样本**不是可用实现：成功路径返回硬编码 `{"product": {"name": "Test Amazon Product"}}`（L8），失败路径撞 NameError（json 未导入，L11）——以它为模板写新爬虫时把这两处都改掉。
- legacy 整包不可 import（六文件断链），任何 `from crawl4ai.legacy import …` 都会在运行时炸；需要 SQLite 缓存参考请直接读 database.py 源文。
- cloud 凭据落在 ~/.crawl4ai/global.yml 的 cloud 小节（明文 API key），共享机器上注意文件权限。
- `crawl4ai docs` 相关命令在根 cli 已无对应（docs 子命令只存在于断链的 legacy/cli.py）——别按老教程找它。
- pyproject 钉的是 `unclecode-litellm==1.81.13`（上游 litellm 的作者 fork），报 issue 时注意区分上游与本 fork 的行为差异。
