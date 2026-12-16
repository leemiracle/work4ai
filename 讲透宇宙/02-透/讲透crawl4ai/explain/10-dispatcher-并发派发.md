# 10 · async_dispatcher —— 限速/内存自适应/信号量三件套派发层

> 勘误注记（源码核实）：①任务书"四件套"口径核实无误：文件实为 RateLimiter（L28）+ BaseDispatcher（L89）+ MemoryAdaptiveDispatcher（L148）+ SemaphoreDispatcher（L639）四类，Semaphore 只是后者的并发原语；②两实现 `run_urls` **参数序相反**——MemoryAdaptiveDispatcher 是 `(urls, crawler, config)`（L374-379），SemaphoreDispatcher 是 `(crawler, urls, config)`（L762-767），async_webcrawler.py:1125-1126/1136 全靠关键字调用调和，位置传参必炸；③MemoryAdaptive 的 `memory_usage = peak_memory = end - start`（L324）把峰值当差值记——RSS 差可为负且远小于真峰，监控数字只宜看趋势不宜当峰值。

## 1. 角色定位

图谱 L06「爬取编排核心」节点。dispatcher 是 `arun_many` 的并发引擎：async_webcrawler 拿到 URL 列表后把执行权交给 `dispatcher.run_urls`（async_webcrawler.py:1136），派发器负责"同时爬几个、对谁限速、内存不够了怎么办"。两条实现路线：MemoryAdaptiveDispatcher 用后台内存监控 + 优先级队列动态调节并发；SemaphoreDispatcher 用一把信号量硬顶并发上限。`arun_many` 不传 dispatcher 时的默认引擎就是 MemoryAdaptiveDispatcher + RateLimiter（async_webcrawler.py:1073-1079，base_delay 取 config 的 mean_delay/max_range）。

## 2. 内部结构

**RateLimiter（L28-85）**：按域限速。`domains: Dict[str, DomainState]` 每域记上次请求时间与当前延迟（L40）；`wait_if_needed`（L45-63）算 `current_delay - (now - last_request)` 的剩余等待，无历史延迟时在 base 区间随机取一档（L60-61）；`update_delay`（L65-85）按响应码反馈——命中 `rate_limit_codes`（默认 [429, 503]，L39）则 fail_count++、延迟 ×2 带随机抖动 0.75-1.25 封顶 max_delay（L75-77），超过 max_retries 返回 False 表示放弃（L71-72）；成功则延迟 ×0.75 衰减、下限为随机 base 档（L80-83）。

**BaseDispatcher（L89-145）**：抽象基类，持有可选 rate_limiter 与 CrawlerMonitor（L95-99）；`select_config`（L101-125）支持"配置列表按 URL 匹配"——单配置直通、列表用 `config.is_match(url)` 取首个命中、无命中返回 None（该 URL 产出 no_config_match 失败结果）；抽象方法 `crawl_url`/`run_urls`。

**MemoryAdaptiveDispatcher（L148-537）**：三档内存阈值——pressure 90%、critical 95%、recovery 85%（L151-153），check_interval 1s；`task_queue` 是 asyncio.PriorityQueue（L170）。`_memory_monitor_task`（L175-215）后台循环读 `get_true_memory_usage_percent()`（utils，psutil 口径），越 90% 进压力态，持续越 `memory_wait_timeout`（默认 600s）直接 raise MemoryError（L195-198）；回落 85% 以下才解除（L201-205）。`_get_priority_score`（L217-226）：等待超 `fairness_timeout`（600s）的 URL 得负分插队，否则按 retry_count 排（越重试越靠后）。`crawl_url`（L228-372）：psutil 记 RSS 起点（L271-272）→ 限速等待（L285-286）→ **critical 态自重排**：把自己塞回优先队列并返回 metadata 标 "requeued" 的占位结果（L289-317）→ 正常路径 `crawler.arun(url, config, session_id=task_id)`（L320）→ 按响应码反馈限速器（L327-331）。`run_urls`（L374-469）：播种 `(0, (url, task_id, 0, time))`（L397）→ 主循环：压力态停止取新任务，非压力态贪心填满 `max_session_permit - active` 个槽位（L411-437，get_nowait）→ `asyncio.wait(FIRST_COMPLETED, timeout=0.1)` 收割（L441-443）→ 每轮 `_update_queue_priorities` 重排。`_update_queue_priorities`（L471-528）：drain-and-refill 模式——整队列倒出来按新等待时间重算优先级再塞回，带 5 秒安全超时（L483）。`run_urls_stream`（L530-636）：同骨架逐条 yield，**"requeued" 结果不计完成也不吐出**（L602-605）；finally 里先取消所有在飞任务并 await（L620-624，防浏览器页句句柄泄漏）、排空队列（L627-631）、再收内存监控（L633-634）。

**SemaphoreDispatcher（L639-788）**：极简路线。`semaphore_count=5`（L642）；`crawl_url` 自带 semaphore 形参（L656），**限速等待在信号量外**（L698-699）、`arun` 在信号量内（L701-704）——排队时不占并发名额；限速超限走提前返回分支（L714-723）；`run_urls` 一次性 create_task 全量 + `asyncio.gather(return_exceptions=True)`（L780-785）。

## 3. 外部连接（图谱边）

- **上行**：`arun_many` 是唯一入口——stream 走 `run_urls_stream(crawler=self, urls=urls, config=config)`（async_webcrawler.py:1125-1126），批式走 `run_urls(crawler=self, urls=urls, config=config)`（L1136）；返回的 CrawlerTaskResult 经 `transform_result` 转挂 `.dispatch_result`（DispatchResult 带 memory/耗时/错误，L1082-1097）。
- **下行**：`crawler.arun(url, config, session_id=task_id)` 回调单页爬取（L320/L704）；session_id=task_id 使粘性会话与任务一一对应。
- **组件**：models 的 CrawlResult/CrawlerTaskResult/CrawlStatus/DomainState；components.crawler_monitor 的 CrawlerMonitor 仪表盘；utils 的 `get_true_memory_usage_percent`。
- **旁路**：深爬（deep_crawl_strategy）整体绕过 dispatcher（async_webcrawler.py:1040-1066）；批次结束的 proxy session 自动释放也挂在 arun_many 尾部（L1107-1140）。

## 4. 数据流

批模式全链：urls → run_urls 播种优先队列（初始优先级 0）→ 贪心取队头 N 个 → crawl_url：select_config → 限速 wait → critical 判定（重排/继续）→ arun（浏览器层）→ RSS 差记账 → 状态码反馈限速器 → monitor 更新 → CrawlerTaskResult → 主循环收割进 results → `_update_queue_priorities` 让久候 URL 浮上来 → 队列与在飞任务双空即止 → transform_result 挂 dispatch_result 返回。流模式差异在于结果不等齐、逐条外吐，且 requeued 占位结果被吞掉（等重排后的那次真跑）。

## 5. 设计决策

1. **内存优先于吞吐**：三档阈值 + 压力态停止取新 + critical 自重排，宁可排队也不用 swap；MemoryError 兜底保证"等不到恢复就快速失败"而非无限悬挂。
2. **公平性与优先级的折中**：优先级本体重试计数（防错误 URL 霸队），但等待超 10 分钟翻转为负分插队（L222-224）——饥饿防治。
3. **drain-and-refill 重排**：asyncio.PriorityQueue 不支持原地改键，整体倒出重算再回填，用 5 秒超时防止与并发消费者互卡（L483）。
4. **两实现一个契约两种哲学**：MemoryAdaptive 是"自适应调度器"（槽位弹性、可重排），Semaphore 是"闸门"（固定并发、无队列语义）——select_config 与限速逻辑在基类共享，避免两份漂移。
5. **流式收尾的防御性清理**：run_urls_stream 的 finally 三连（取消在飞/排空队列/收监控，L620-634）处理"消费者提前 break"场景，注释明言防浏览器后台残留。

## 6. 新人提示

- 两 `run_urls` 参数序相反（L374-379 vs L762-767）：自定义 dispatcher 请继承 BaseDispatcher 并保持**关键字调用**风格，别模仿任一位置序。
- MemoryAdaptive 的 memory_usage/peak_memory 都是"前后 RSS 差"（L322-324/L705-707），进程级 RSS 在多任务并发时互相污染——单任务数字不可信，仅统计口径下有趋势意义。
- "requeued" 结果在 stream 模式被静默吞掉（L602-605），批模式却会进 results 列表（占位假结果 success=False）——消费方要按 metadata["status"]=="requeued" 过滤。
- RateLimiter 的 fail_count 只在命中 429/503 时累加、成功即清零（L83），"max_retries=3"是连续失败口径不是累计口径。
- SemaphoreDispatcher 限速等待发生在信号量**之外**（L698-704），高延迟域会积压大量"等限速但不占并发"的协程；内存版相反，等待在 crawl_url 内、占槽。
- `task_id` 即 session_id（L320）：粘性会话场景下 dispatcher 失败重排会换 task_id 换会话，登录态可能丢。
