# 11 · cli / cloud / hub —— 入口与生态

> 勘误注记：①任务书"amazon crawler json 未 import bug"核实无误：crawlers/amazon_product/crawler.py 全文件仅 import BaseCrawler（L1），except 分支 L17 调 `json.dumps` 必 NameError；且成功路径 L14 返回硬编码测试数据——该 crawler 整体是脚手架样本而非可用实现；②任务书"CrawlerHub importlib 动态发现 L47/61"核实：import_module 在 L47-48（`crawl4ai.crawlers.{dir}.crawler`），注册判定的 importlib 复用在 L61（拉取 `__meta__` 所在模块）；③根 cli 与 cloud/cli **各自维护一份** get_global_config/save_global_config（cli.py:46/57 与 cloud/cli.py:34/43），读写同一 ~/.crawl4ai/global.yml，存在双份漂移风险。

## 1. 角色定位

一句话：三个"门面"撑起库的可触达面——pyproject 五个 CLI 入口（本地工具链）、CrawlerHub（爬虫插件注册表）、docker_client+cloud（远程执行与云端生态）。

14 层图谱中位于**最外层**：cli.py 是用户交互壳（编排 browser/profile/crawl 全部子系统）；hub.py 是生态扩展点（crawlers/ 目录即插件槽）；docker_client 是"本地 API 换远程执行"的替身客户端。

## 2. 内部结构

**pyproject.toml 五 CLI 入口（L78-83）**：`crwl = crawl4ai.cli:main`（主命令）、crawl4ai-setup（install:post_install）、crawl4ai-doctor（install:doctor）、crawl4ai-download-models（model_loader:main）、crawl4ai-migrate（migrations:main）。[project.scripts] 是包命令行面唯一权威定义（NOTES-DIGEST batch-8）；package-data 声明 js_snippet/*.js 与 crawlers/google_search/*.js——hub 动态发现依赖目录随包分发。

**hub.py（68 行，两个类）**：

- **BaseCrawler（ABC，L12-35）**：契约极简——抽象 `async def run(self, url, **kwargs) -> str`（L16-22）。杀手锏 `__init_subclass__`（L24-35）：**类定义期**校验 run 的 co_argcount≥2（L30）+ iscoroutinefunction（L34），不合规当场 TypeError——插件写错 import 时就炸。
- **CrawlerHub（L37-69）**：类变量注册表 `_crawlers`（L38，全进程单例）。`_discover_crawlers`（L40-55）扫 crawlers/ 子目录，`importlib.import_module(f"crawl4ai.crawlers.{name}.crawler")`（L47-48）后遍历模块属性；单目录失败只 warning（L54-55）。`_maybe_register_crawler`（L57-63）三连判（type+子类+非基类，L60），通过则反查 `__module__` 取 `__meta__` 挂 `obj.meta`（L61-62）。`get(name)`（L65-69）懒触发发现。

**cli.py（1667 行，click 体系）**：`cli` 组（L630）挂 browser/cdp/crawl/examples/config/profiles 六命令族，L635 并入 cloud 子组；`main`（L1655-1666）——无参数自动插 "crawl"（L1658-1659，`crwl example.com` 直达）、try/except 延迟 import cloud_notice 横幅（L1660-1664）。配置三件套经 `parse_key_values`（L111）+ load_config_file/load_schema_file（L136/L148）解析。crawl_cmd（L1014-1304）编排主力；profiles 线（L445-628）交互管理 BrowserProfiler。

**cloud/cli.py（473 行）**：`@click.group("cloud")`（L72）三命令——auth（L94，API key 隐藏 prompt L159）、profiles upload（L223，`tarfile.open("w:gz")` L273 打包+shrink_profile 四档压缩）、list/delete（L334/L398）。require_auth（L60）统一鉴权门。

**docker_client.py（219 行）**：Crawl4aiDockerClient 是远程 Docker 服务的 httpx 异步客户端。**JWT 链**（L49-63）：POST /token 带 {"email"} 换 access_token 写 Bearer 头（L57-58）——与 cloud CLI 的 API key 是两套凭证。**流式**（crawl L126-190）：stream 时返回 stream_results 生成器（L167-181）——`httpx stream("POST", /crawl/stream)` + aiter_lines 逐行 NDJSON，error 行跳过（L173-175）、completed 心跳行跳过（L177-178），其余 `CrawlResult(**result)` yield。**hooks 黑科技**（L93-105）：`hooks_to_string` 把函数对象序列化成源码随请求发送（L97），服务端 exec——代码即数据。异常三层（L13-25），**ConnectionError 遮蔽内建同名类**（L18）。异步上下文管理器（L202-206）。

## 3. 外部连接（图谱边对照）

- cli.py 入边=pyproject [project.scripts]；出边连全仓：async_configs/models/BrowserProfiler/install/cloud_notice（延迟）/cloud.cli（L38，L635 挂组）。
- cloud/cli 与根 cli 双份 get_global_config/save_global_config 是图谱可见重复节点对；tarfile 手工打包边；BrowserProfiler/shrink_profile 与 browser_profiler.py 共享。
- hub.py imports 仅四个标准库——零项目内依赖，被 __init__.py:56 导出（L155 __all__）；crawlers/ 两实现经 importlib 动态边接入。
- docker_client imports async_configs/models/async_logger/utils（hooks_to_string）；deploy/docker/server.py 是对端但不在扫描范围。
- crawlers/google_search/script.js 是打包数据（pyproject L87），依赖 Google 内部全局 W_jd（batch-9：非公开 API 易碎）。

## 4. 数据流（一次典型调用）

本地 CLI：`crwl example.com -b headless=true --json-extract schema.json` → main 插默认子命令 → parse_key_values 解析 `-b/-c` 与 yml 三层合并（显式>文件>默认）→ run_crawler 起 AsyncWebCrawler 全管线 → 结果落盘。

生态扩展：`CrawlerHub.get("amazon_product")` → 首查触发扫描 → importlib 载模块 → 三连判注册 → `await cls().run(url)`。

远程执行：`async with Crawl4aiDockerClient() as c: await c.authenticate(email); c.crawl(urls, ...)` → /token 换 JWT → /crawl POST（configs dump() 序列化、hooks 转源码）→ NDJSON 逐行还原 CrawlResult。

## 5. 设计决策

- **hub 目录扫描 vs 显式注册**：`crawlers/{dir}/crawler.py` 约定式插件（如 pytest conftest）——新增爬虫零中心改动；__meta__ 让元数据与代码同文件。代价：名字冲突静默后者覆盖（L63 直接赋值）。
- **__init_subclass__ vs 运行时校验**：错误左移到 import 时刻；运行时报错会被误归因调用方，定义期 TypeError 直指插件代码。
- **CLI 默认插 crawl**：`crwl URL` 省一级高频路径；sys.argv 级改写（L1658）粗暴但可靠。
- **hooks 序列化成源码**：远程进程收不了函数对象（pickle 绑定本地闭包），源码+exec 是唯一轻量通道；server 侧配 egress_policy 白名单兜底。
- **双份配置读写**：cloud/cli 是可独立分发子包雏形未抽公共模块——改全局配置键名两处都要动。
- **vs entry_points 注册**：那要求插件是独立发行包；目录约定支持随主包内置爬虫的轻量场景。

## 6. 新人提示

- 写自定义 crawler 三步：crawlers/my_site/crawler.py → `class MyCrawler(BaseCrawler)` 实现 async run 返回 JSON 串 → 模块级 `__meta__`。run 不 async或缺 url 参数 import 即 TypeError（hub.py:30-35）。
- **amazon_product 是反面教材**：错误路径 json 未 import（L17 必 NameError）+成功路径硬编码（L14）——复制模板先补 import json 和真实逻辑。
- `crwl examples` 看全量示例（show_examples L166 起）。
- docker_client 的 ConnectionError 是自定义类（L18）——抓内建请用 builtins.ConnectionError 全限定。
- cloud 上传 shrink 的 aggressive 档可能剪掉登录态文件，重要 profile 先备份。
- hub 注册表无失效机制——热替换 crawler 手动清 `CrawlerHub._crawlers.clear()`。
- google_search/script.js 依赖页面内部全局，Google 改版即碎，生产要有降级路径。
