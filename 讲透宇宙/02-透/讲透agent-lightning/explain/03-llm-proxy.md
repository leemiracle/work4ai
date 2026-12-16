# 03 精讲 LLM 代理与事件通道

锚约定：proxy.py=server/proxy.py；routes/proxy.py、events.py=server/routes/ 下同名文件。

## 一、角色定位

三个文件：`proxy.py`（255 行）是反向代理引擎——服务器选择、参数改写、上游重试、暂停阀、事件捕获；`routes/proxy.py`（137 行）暴露成 agent 转发与暂停管理两组 REST；`events.py`（214 行）一半是事件写入 API，另一半是 triplet 视图——把 model_request 裁成 RL 可用三元组。三者同属图谱「LLM 代理与事件通道」层。存在理由：核心洞察是「agent 的每次 LLM 调用都是训练数据」，需中间层截获全流量——既强制训练期参数（温度、token ids、logprobs），又把请求/响应存档成轨迹。

## 二、内部结构

**ProxyRouter**（proxy.py:39）。`select_server`（proxy.py:52）端点池按字典序排稳定，对 rollout_id 做 sha256 前 8 字节对池长取模（proxy.py:58-59）——同一 rollout 永远落同一端点，56 行注释明言动机是 prefix-cache 复用。`prepare_body`（proxy.py:62）改写参数：train 强制覆盖 model 与 train 温度、打 `return_token_ids: True`（proxy.py:68），include_log_probs 时再加 `logprobs: True`；val 同改温度与 token_ids 但不加 logprobs（proxy.py:73）。

**转发与重试**。`forward_request`（proxy.py:93）先过暂停阀：锁内查 paused，命中回 429 带 Retry-After 与 `X-Agl-Paused: true`（proxy.py:108-113），否则 inflight+1；流式 400 拒；调重试器，结束前 `_capture_event` 落档（proxy.py:130），finally 减 inflight。重试器（proxy.py:147）最多尝试 6 次（proxy.py:27，首试+至多 5 次重试）：超时末次抛 504（proxy.py:158）、传输错误末次抛 502（proxy.py:163）；可重试集合 {408,409,429}（proxy.py:28）叠加 >=500（proxy.py:194）；指数退避 0.5s 起翻倍封顶 8s、±25% 抖动（proxy.py:198-200）。

**暂停阀与管理**。`ProxyPauseState` dataclass（proxy.py:84-90）：paused/retry_after 默认 5/reason/inflight 加 asyncio.Lock。管理路由挂 `/proxy` 前缀（routes/proxy.py:20）：pause 置位（routes/proxy.py:96），resume/state 两端点（routes/proxy.py:112、127）。转发端点 `llm_proxy`（routes/proxy.py:30）路径嵌 rollout/attempt/mode/upstream_path 四段，mode 只认 train/val（routes/proxy.py:35）、upstream_path 只认两种 completions、rollout 须已存在。

**事件侧**。`record_event`（events.py:24）是唯一写入口，timestamp 由 server 赋值；查询默认看 last_attempt_id 回落 "0"（events.py:53）。triplet 三件套：`_to_triplet_format` 按类型分发（events.py:156）；`_trim_model_request`（events.py:100）提取 prompt_token_ids（顶层 events.py:114、choice 兜底 events.py:117）与 token_ids、logprobs，兼容历史 SSE 裸 chunk；`_extract_choice_log_probs`（events.py:62）认 chat 的 logprobs.content（events.py:75）与 completions 的 token_logprobs（events.py:82），任何缺失或非有限 float 一律返回 None、绝不抛异常（docstring events.py:66，校验 events.py:89-96）。去重（events.py:172）对同一 prompt 保留最后一次（events.py:188），无合法键跳过去重；入口 `format=triplet` 先裁剪后去重（events.py:211）。

## 三、外部连接

proxy.py 依赖链极短：schemas 只取 Model（proxy.py:21）、store 只取 `_models` 注册表（proxy.py:23）、events 路由只 import `record_event`（proxy.py:22），是事件落盘唯一通道。消费侧：verl 训练桥用 triplet 格式拉裁剪视图（agentlightning/verl/agl_rollout_manager.py:411），并在本地复刻同一套去重规则对齐图像 URL（161 行注释自认）。agent 侧由 reconciler 注入 base_url。

## 四、数据流

一次训练期调用：OpenAI client POST `/proxy/rollout/{rid}/attempt/{aid}/mode/train/openai/v1/chat/completions` → `llm_proxy` 校验前置 → `prepare_body` 注入 model/温度/token_ids/logprobs → `select_server` 哈希钉端点 → `forward_request` 过暂停阀、打上游、按需重试 → 无论成败 `_capture_event` 组装 model_request 事件（usage/finish_reason/retry_count/server 三元组，proxy.py:220-237）经 `record_event` 入库 → 响应原状态码回 agent。训练收尾 verl 拉 triplet：裁成 token ids+logprobs+server 版本、去重留最后，与 reward 配对。

## 五、设计决策

哈希钉服妙在：无需粘性表或均衡器，确定性哈希让同 rollout 多轮对话全命中同一 vLLM 实例，前缀缓存命中最大化；代价是端点池增删时全体 rollout 重新洗牌。train/val 差异：训练要 logprobs 算策略梯度，验证不要、省算力与传输。重试把 429 也算可重试——与暂停阀的 429 要区分：阀的是「网关整体停新」，上游的是「单请求可重试」。暂停阀是协作式排水：只拦新、放行在飞并计数，服务「先停流量、等在飞清零再 checkpoint」剧本。事件侧「永不 raise」值得抄：坏样本让 triplet 查询仍是 200，训练桥拿 None 自行丢样本——观测接口健壮性优先于数据洁癖。去重留最后一次=「同一 prompt 以最终成功响应为准」。批判性两条：`_capture_event` 字段比 ModelRequestData 契约多 server 三元组、少 adjusted_params（全仓无生产者）；错误响应照常落库（proxy.py:240 只标 status），长错误体撑肥内存事件存储。

## 六、新人提示

排障三看：`GET /proxy/state` 查暂停、事件 retry_count 看上游质量、响应头有无 `X-Agl-Paused` 判 429 归属。加可重试状态码要改 `_RETRY_STATUS_CODES`（proxy.py:28），勿在调用点散写。改 triplet 裁剪必须同步 verl 侧 `_aligned_image_urls` 复刻实现，规则漂移会让多模态样本错位。流式被 400 拒是设计而非缺陷——捕获需完整响应体。延伸阅读：agentlightning/server/app.py（lifespan 装配）、agentlightning/verl/agl_rollout_manager.py（triplet 消费与复刻）、agentlightning/schemas.py（model_request 契约）。
