# 11 · candle-wasm-examples/quant-qwen3/src/m.rs —— 浏览器里的 GGUF 聊天引擎（615 行）

## ① 角色定位

candle "让 serverless/浏览器都能跑推理"卖点的直接兑现物：一个 wasm_bindgen 导出的 Model 结构，把 Qwen3 的 GGUF 量化权重 + tokenizer + 聊天模板 + KV 缓存增量管理整体搬进浏览器 JS 环境。用户在网页里 fetch 一个 .gguf 文件传给 `Model.load()`，之后 `chat()`/`next_token()` 流式对话，全程无服务器。它是 11 个 wasm 子仓中最完整的 LLM 引擎（对照 llama2-c 的 yew 版、bert 的单次推理版），也是 quantized_qwen3.rs 模型（568 行）的最佳实战样本。图谱 L10 层（wasm），tour 步 12；配套 profiler.rs（312 行）是浏览器内性能剖析器，tour 亦列入。

## ② 内部结构

1. **Model 状态机（:13-40）**：字段分三组——推理核心（model/tokenizer/logits_processor/eos_token）；**KV 记账**（kv_tokens: Vec<u32> :26，注释明示"source of truth for what's been processed"、current_gen_tokens :29 当前回合生成中 token）；**会话状态**（conversation: Option<Conversation> :33、current_response、is_first_turn）。这个三组划分是全文精髓：模型的 KV cache 里有什么，全靠 kv_tokens 这份 Rust 侧影子账本对齐。
2. **加载（:45-106）**：constructor `load(weights: Vec<u8>, tokenizer: Vec<u8>, _config)`——GGUF 字节经 `Cursor` 交给 `gguf_file::Content::read`（:78-80），再 `QuantizedQwen3::from_gguf`（:84）从 mmap 式游标直接建权；EOS token 三级回退（`<|endoftext|>`→`<|im_end|>`→0 :57-66）；LogitsProcessor 固定种子 299792458（:90，光速谐音梗）。
3. **会话管理五方法（:114-238）**：start_conversation（默认系统提示含 /think 或 /no_think 元数据 :128-141）/start_conversation_from_config（从 tokenizer_config.json 解析 ChatTemplate :171）/chat/end_turn/clear_conversation。切换会话一律 `model.clear_kv_cache()` + 影子账本清零（:121-123）。
4. **生成循环（:240-340）**：next_token（取 current_gen_tokens 末位尚未进 KV 的 token 处理）→is_eos→generate_tokens（批量 + EOS 短路）→reset。
5. **私有实现（:352-615）**：format_continuation（:454-482，ChatML 续写模板——只生成"闭合上轮+新用户+assistant 起始"增量）；process_prompt（:484，整段 prompt 前向+首 token 采样）；process_generation（:552，单 token 前向+采样+记账）。

## ③ 外部连接（图谱查证）

出边 17 条，把 wasm 子仓与主框架焊在一起：quantized_qwen3.rs（模型本体）、generation/mod.rs（LogitsProcessor）、quantized/gguf_file.rs（容器解析）、candle-core/lib.rs、同仓 profiler.rs；函数节点 load/chat/next_token/end_turn/process_prompt/process_generation 全在。前端侧经 index.html 的 JS 胶水调用（wasm-bindgen 生成绑定）；lib.rs（15 行）提供 console_log 宏桥接 JS console。跨仓还有 candle-wasm-chat-template（ChatTemplate/Conversation 的来源 crate，图谱以 use 语句体现）。

## ④ 数据流：多轮对话的 KV 增量复用（本文件最精彩处）

首轮：chat()（:195）→ Conversation::user_turn 产出完整 prompt（system+user+assistant 起始）→ 整段 tokenize（:250 encode true）→ process_prompt：`model.forward(&input, start_pos=0)`（:453）prefill，采样首 token；**kv_tokens 只加 prompt 部分**（:301-303），首生成 token 留在 current_gen_tokens 不进账——它还没被前向处理。

后续 token：JS 每帧调 next_token() → process_generation(token)：以 `pos = kv_tokens.len()`（:563）前向该 token（进 KV），**然后**才 push 进 kv_tokens（:572）——"先处理再记账"次序保证 pos 永不重复。采样新 token 入 current_gen_tokens 但不进 kv_tokens，等下一轮处理。

多轮续接：第二轮 chat 走 else 分支（:258-278）：只 tokenize format_continuation 的增量文本（encode false 不加 special token），start_pos 取账本长度（:280）——**旧对话的 KV 一字不重算**。end_turn（:314）把生成文本记入 Conversation 文本史（供导出），KV 保留到下一轮。

这套"影子账本 + 增量 tokenize + 延迟记账"三件套是浏览器小内存跑长对话的生存术，注释密度极高（:24-38/:299-304/:552-572 每处都有 why）。

## ⑤ 设计决策（Rust/wasm 惯用法权衡）

**wasm-bindgen 拉取式 API 而非回调流**：next_token 由 JS 主动轮询（配 requestAnimationFrame 由前端控节奏），不用闭包回调——wasm 里向 JS 传流回调生命周期地狱多，拉取式让 GC 压力与 UI 帧率都可控。

**Vec<u8> 直收权重**：load 参数是字节而非 URL/path——fetch/IndexedDB/文件拖拽由 JS 侧决定，Rust 不管 IO 策略；Cursor 包一层就能喂 GGUF reader（:78），复用桌面端同一解析器，零 wasm 特化。

**CPU 硬编码**（:49/:434/:492 `Device::Cpu`）：wasm 目标无 CUDA/Metal，Device 枚举退化为单臂——dummy 后端策略（explain 02）在 wasm 的体现。

**thinking 模式的模板级实现**：/no_think 不是模型开关而是 prompt 工程——format_continuation 预填空 `<think>\n\n</think>`（:466-473）跳过推理段；系统提示带 Reasoning Mode 元数据（:128-141）。Qwen3 混合思考的正统玩法在 60 行内示范完毕。

**ProfileGuard 全覆盖**：46 处 guard（每个方法入口），thread_local RefCell 收集（profiler.rs:13-15），serde::Serialize 导出 JSON——性能数据从浏览器实测回流，比桌面端猜测可靠。

## ⑥ 新人提示

- **坑：next_token 前必须 chat 或先有 token**——current_gen_tokens 为空时 :386-388 直接 JsError；JS 侧状态机要按 chat→(next_token→is_eos)*→end_turn 的节奏走。
- **坑：is_first_turn 判定依赖 end_turn 被调过没有**：漏调 end_turn 就 chat 下一轮，Conversation 文本史缺 assistant 消息（KV 不受影响，导出 JSON 缺轮次）。
- **坑：repeat_penalty 上下文含"已进 KV 的全部 token"**（:464-469 all_context=kv+new），而生成期只看 kv_tokens（:514-520）——两处口径不同是有意的，改动前先读注释。
- 版本口径：本例对应 quantized_qwen3.rs（Qwen3 系，含 thinking）；qwen2 量化版另有 quant-qwen2？——无此仓，wasm 清单 11 仓以 quant-qwen3 为最新 LLM 线；README/serve.py 是本地起服的辅助。
- 学习路线：本文件 → quantized_qwen3.rs（QMatMul 版 Qwen3 结构）→ candle-wasm-chat-template crate（模板抽象）→ index.html（JS 侧调用节奏）。性能调优先看 profiler.rs 的 JSON 输出再动手。
