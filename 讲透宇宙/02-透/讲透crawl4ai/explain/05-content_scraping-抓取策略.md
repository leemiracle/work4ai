# 05 · content_scraping_strategy.py：LXML 抓取主力管线与 link_preview 延迟加载

> 源码：`crawl4ai/content_scraping_strategy.py`（1048 行）、`crawl4ai/link_preview.py`（410 行）。行号锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 **L07「内容抓取与多格式转换」** 核心，tour step-07「HTML 到 Markdown 的主力管线」主角。承上启下：上游 aprocess_html 把原始 HTML 与整个 CrawlerRunConfig 字段集摊给它，下游 markdown/过滤器/抽取策略都消费它的 cleaned_html/media/links/metadata。图谱边看点是**双向依赖**：utils.py 在函数体反向 import 它的 `unwrap_orphaned_noscript`（utils.py:3141）——循环靠延迟 import 解开。入边 5 条；async_configs 引它是因 CrawlerRunConfig 默认要实例化 LXMLWebScrapingStrategy。link_preview.py 虽在 L06 层却只被本文件与 __init__ 引用——策略的「外挂」。

## 二、内部结构

**基座三函数（47-119）**。`unwrap_orphaned_noscript`（47）：数 noscript 开闭标签，只在数量不平衡时剥开标签——防 lxml 把不成对 noscript 内容并进正文。`parse_srcset`（72）：srcset → `[{url,width}]` 变体表，兼容 1024w 与 1024h。`fetch_image_file_size`（105）：HEAD 请求读 Content-Length。

**ContentScrapingStrategy ABC（121-129）**：`scrap`/`ascrap` 两抽象方法；PDF 线的 PDFContentScrapingStrategy 是另一子类。

**LXMLWebScrapingStrategy（131-1046）**：`scrap`（152-215）是包装层——调 `_scrap` 拿 dict 再转 Media/Links/ScrapingResult 强类型。`ascrap`（217-230）就是 `asyncio.to_thread(self.scrap, ...)`——**整个管线是同步代码，异步仅线程池化**。

**_scrap 主流程（649-1046）**九段：

①解析与上下文：`document_fromstring(unwrap_orphaned_noscript(html))`（667）；score_links=True 时**先于一切删除动作**抽页面上下文（title/h1-h3/meta description → extract_page_context，672-693，失败置空）——先记上下文再动 DOM，因为后面会删掉这些元素。

②粗筛删：exclude_all_images 删 img（695-699）；remove_comments；excluded_tags 逐个删；excluded_selector 走 cssselect（异常只记日志不中断，716-722）。

③元数据（724-733）后内容定位：css_selector 选中则 **deepcopy 进新 div**（737-745——copy 而非移动，原始 body 继续用于链接收集）；target_elements 叠加（747-763，失败返回 None）。

④**mermaid SVG 转占位（766-822）**：`mermaid-` 开头 id 的 SVG，先从 `.nodeLabel/.edgeLabel span`（流程图系）抽标签，回退原生 `text/tspan`（序列图/甘特图）；祖先已有 `<pre>` 只换 span 防嵌套，否则构 `%% diagram` 头的 mermaid 代码块（789-808）——图表信息不丢，还能被 markdown 渲染器复活。

⑤script 清场（824-851）：删 script 时把 tail 缝合给前兄弟或父节点（837-849）——防截断正文句子。

⑥社交域排除（854-862）：exclude_social_media_links 并入内置 SOCIAL_MEDIA_DOMAINS。⑦`_process_element` 全树遍历（864-875）+ 表格抽取（878-887，策略在场且 table 不在 excluded_tags 才跑）。

⑧收尾：only_text 换纯文本 span（889-897）；**base64 图片剥离**（900-904）；空元素清理（906）；属性清洗（908-910）；tostring（913-919）。

⑨**link_preview 延迟加载（935-1001）**：link_preview_config 非 None 才触发，函数体 import LinkPreview；同步 scrap 里跑异步的双路径——`get_running_loop()` 试探，**已在异步上下文**（to_thread 调 scrap 时外层 loop 活着）就开线程池在新线程 `asyncio.run`，RuntimeError（无 loop）才直接 `asyncio.run`（978-986）——一线程一新事件循环，避免「loop 已运行」炸裂。

**_process_element（261-410）链接流水线**：先查 `<head><base href>` 覆写基准 URL（278-285）；每个 `<a href>` 过 `normalize_url` → score_links 开着算 `calculate_link_intrinsic_score`（314-322）→ `is_external_url` 分流内外域 → 外链遇 exclude_external_links 或命中 exclude_domains **连 DOM 节点一起删**（331-338）→ 以 normalized_href 去重。

**process_image（440-546）**：四道资格否决（display:none / 父是 button·input / 父 class 含 button·icon·logo / src 或 alt 含这些词，444-464），再打分：width>150、height>150、有 alt、位次前半、格式命中、有 srcset、在 picture 里各 +1（466-494），不过 image_score_threshold 弃收。变体收集 `add_variant` 闭包（512-520）：src、data-src、srcset/data-srcset 的每个 (url,width)、picture 内 source、任何值含 http 的 `data-*src*` 属性，全进去重——**一张逻辑图的所有分辨率形态收进同一 group_id**。

**remove_empty_elements_fast（547-610）**：自底向上单遍，bypass 13 类天然空标签，**爬祖先链检测 pre/code 跳过**（588-596）——代码块里语法高亮的纯空白 span 是语义不是垃圾。

**link_preview.py**：`extract_link_heads`（71-110）四步——start → `_filter_links` → `_extract_heads_parallel`（复用 AsyncUrlSeeder 并行与缓存）→ `_merge_head_data` 回填。`_filter_links`（112-175）：内外链开关收 URL，include/exclude_patterns 走 **fnmatch 通配非 regex**，max_links 截断，保序去重。`_merge_head_data`（276-330）：以 URL 为键且**登记 final 与 original 双键**（重定向页都命中，296-303），重建 Link 挂 head_data/contextual_score。

## 三、外部连接（图谱边）

本文件出边 4（config/models/utils/link_preview）入边 5。link_preview 出边 5（async_configs/async_logger/async_url_seeder/models/utils）入边 2（__init__/本文件）。**link_preview → async_url_seeder 是「借基础设施」边**：不自建并发池，复用播种器 HTTP 池与 head 缓存。

## 四、数据流

raw HTML → unwrap_orphaned_noscript → lxml document → 上下文抽取 → 粗筛删 → 元数据 → 内容定位（deepcopy div）→ mermaid 转换 → script 清场 → `_process_element` 全树遍历（links 分流去重评分、media 三桶、表格注入）→ only_text/base64/空元素/属性清洗 → cleaned_html →（可选）link_preview 抽 head 回填 → ScrapingResult 交棒 markdown。

## 五、设计决策

1. **同步内核+异步壳**：ascrap 一行 to_thread——lxml 不释放 GIL，但解析挪出事件循环已够并发。
2. **css_selector 用 deepcopy 而非移动**（740）——链接收集仍扫全 body，与 target_elements 语义差即在此。
3. **图片评分制而非规则制**：多信号加和过阈值，对「图标 vs 内容图」这类模糊判定比硬规则鲁棒。
4. **mermaid 保真链**：两级标签回退 + pre 检测——「细节即质量」样本。
5. **双 URL 键合并**（296-303）：重定向使「请求 URL」与「最终 URL」不一致，双键登记使命中率不因 301 漏。
6. **失败兜底产出错误页**（1024-1043）：整体异常时返回带 `crawl4ai_error_message` div 的降级结果与建议，批量任务不因单页崩盘。

## 六、新人提示

- **最大坑：link_preview 在同步管线里起独立事件循环**（975-986）。高并发 arun_many 下每线程都开 loop、逐链接发 HTTP——大批量任务慎配 link_preview_config 或压小 max_links。
- **fnmatch 不是 regex**（143-160）：`*/docs/*` 是通配语法，写 `.*` 正则不工作。
- **normalize_url 收集前就剥 utm/fbclid/ref**（291-297）：links 输出没有跟踪参数，拿 href 做指纹比对时注意。
- **exclude_external_links 物理删 DOM**（333-337）：cleaned_html 与 markdown 里外链一并消失——要「保留但标注」改用 exclude_domains 圈定。
- **remove_empty_elements_fast 阈值在 _scrap 里硬编码为 1**（906）而非 config 的 word_count_threshold——两处同名参数语义不同别混。
- **WebScrapingStrategy 只是别名**（1046）：拿到的就是 LXMLWebScrapingStrategy，不存在独立「BS4 策略」——BS4 路径只剩 utils 的元数据抽取。
- **图片变体收任意 data-*src* 属性**（537-544）：第三方懒加载框架（Next.js _next/image 等）会经此通道进结果。
