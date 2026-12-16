# 05-context-compact：两层代码撑起的"三层"压缩叙事

主文件：`agents/s06_context_compact.py`（248 行）· 主题：让 agent 战略性遗忘、无限工作

## 角色定位

s01 的循环没有上限，长会话必然撑爆上下文窗口。s06 给出第一贴补丁：压缩。docstring 的纲领是"The agent can forget strategically and keep working forever"（:33）——遗忘不是缺陷而是能力，前提是丢得有策略：近期的留着、久远的占位化、整体超限就归档后摘要重来。

**重要勘误（须钉版）**：讲义口径称"三层压缩"——docstring 标题即"Three-layer compression pipeline"（:5），ASCII 图标注 Layer 1 micro_compact（:13）、Layer 2 auto_compact（:23）、Layer 3 compact tool（:29-31）；web 端 `web/src/lib/constants.ts` 的 VERSION_META.s06 也写着 coreAddition "micro-compact + auto-compact + archival"（:22）。但以源码为准：**全文件只有两个压缩函数**——micro_compact（:67）与 auto_compact（:97）。所谓"第三层 compact 工具"只是 agent_loop 里的一条手动触发路径：模型调 compact 时置 manual_compact 标志（:213-214），本轮工具结果追加完后再调一次同一个 auto_compact（:226-228），复用的正是 Layer 2 的函数，无独立实现；所谓"archival 归档"由 auto_compact 的第一步承担——先把完整 transcript 落盘 `.transcripts/`（:98-104），再执行摘要替换。三层是叙事上的分层（被动微压 / 阈值自动 / 主动手动），两层才是代码上的分层。

## 内部结构

配置三常量开门：THRESHOLD = 50000（:56）、TRANSCRIPT_DIR（:57）、KEEP_RECENT = 3（:58）。estimate_tokens（:61-63）用 `len(str(messages)) // 4` 粗估——把整个列表 str() 后按 4 字符一 token 折算。micro_compact（:67-93）四步：遍历收集全部 tool_result 的 (msg_idx, part_idx, part) 三元组（:69-74）；数量不超过 KEEP_RECENT 直接返回（:75-76）；在既有 assistant 消息里按 tool_use_id 反查工具名建 tool_name_map（:78-85）；对除最近 3 条之外的结果（`tool_results[:-KEEP_RECENT]`，:87），仅当 content 是字符串且超 100 字符（:89）才替换为占位符 `"[Previous: used {tool_name}]"`（:92）——形状保留（用过什么工具）、内容丢弃。auto_compact（:97-120）三步：mkdir `.transcripts/` 并以时间戳命名 `transcript_{int(time.time())}.jsonl` 逐条 json.dumps 落盘（:99-103）；把对话文本截 80000 字符（:106）发给 LLM，摘要 prompt 规定三要素——完成了什么/当前状态/关键决策（:109-112），max_tokens=2000（:113）；最后把整个 messages 替换为两条新消息（:117-120）：user 侧是"[Conversation compressed. Transcript: 路径]+摘要"，assistant 侧是一句固定的"Understood. I have the context from the summary. Continuing."（:119）——伪造应答以维持 user/assistant 交替的 API 合法性。工具区（:124-178）与 s02/s04 同构：safe_path（:124）、run_bash（:130）、run_read（:142）、run_write（:151）、run_edit（:160），外加 compact 的 handler 只回一句"Manual compression requested."（:177）；TOOLS schema 中 compact 带一个 focus 参数描述（:189-190）——注意 handler 根本不消费任何输入，模型以为能指定保留重点，实际不能，这是个诚实的坑。agent_loop（:194-228）是三层接线处，下面数据流细说。

## 外部连接

客户端与凭据切换手法照旧（:47-52）。新增的外部落点是 `.transcripts/` 目录：压缩不是纯内存操作，先归档再遗忘——被摘要丢掉的细节永远可以从盘上找回，这使 auto_compact 兼具"上下文重启"与"会话存证"双重身份。谱系上，s04 与 s06 是同一问题的两条路线：委派防污染（换新列表）、压缩防膨胀（修剪旧列表）；s07 起任务状态落盘文件，把"记忆"进一步外移出上下文，压缩压力随之再降一级。

## 数据流

每轮 LLM 调用前的固定三连（agent_loop :194-228）：先 micro_compact(messages) 原地修剪（:196-197）；再 estimate_tokens 超过 50000 则 `messages[:] = auto_compact(messages)`（:199-201）；然后才 create（:202-205）。注意两种修改方式的差别：micro_compact 原地改 part 内容、返回同一个列表；auto_compact 返回**全新**列表，调用方用切片赋值写回（:201 与 :228 两处）——切片赋值保住了外层 history 变量的同一性（交互壳 :240 传入的是引用，直接赋值形参会断链）。手动压缩路径的时序也讲究：模型调 compact 时 manual_compact=True（:213-214）、tool_result 只回"Compressing..."（:215、:223），必须先把这批工具结果完整 append（:224）、再触发压缩（:226-228）——保证被摘要的是一份消息序列自洽的对话。REPL 交互壳（:231-247）与 s04 同款。

## 设计决策

一、**两级触发加一个手动开关**：micro 每轮静默执行、零 API 成本；auto 花 一次 LLM 调用（截 2000 token）做摘要；compact 工具把触发权交给模型自己。二、**保最近 3 条原文**（:58）：模型最常回看的就是刚发生的操作结果，KEEP_RECENT 划出"工作集"边界。三、**100 字符门槛**（:89）：小结果本身比占位符还短，替换反而丢信息。四、**占位符带工具名**（:92）：留痕"做过什么"，丢的只是"结果是什么"。五、**摘要三要素模板**（:110-112）：结构化提问让摘要覆盖连续性所需的最小集合，而非自由发挥。六、**粗估优于精算**（:63）：str(messages) 含 SDK 对象 repr、偏差不小，但方向够用且零成本——阈值触发的工程哲学是"够准的廉价估计"。

## 新人提示

实测最直观：让 agent 连续 read 大文件，盯控制台的"[auto_compact triggered]"（:200）与 `.transcripts/` 落盘。压缩后 agent 会丢细节——重要状态让它写进文件而不是指望摘要保全。排查"agent 突然失忆"时先看最近一次 transcript 归档，对照摘要漏了什么。若把工具改成返回多块 content（非纯字符串），micro_compact 的 :89 类型检查会静默跳过不压——本仓工具全部返回 str 所以成立，扩展时记得同步。最后把勘误记牢：向别人转述本话时说"两级压缩函数 + 一条手动触发路径 + 归档内置于第二步"，比"三层"更贴近代码真相。
