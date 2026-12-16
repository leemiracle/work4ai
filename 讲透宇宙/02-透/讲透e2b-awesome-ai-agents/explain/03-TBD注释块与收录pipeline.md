# TBD 注释块与收录 pipeline

## 角色定位
README.md:1-23 的 HTML 注释块是清单的"后备队列"：维护者的待收录候选池。它渲染不可见，却是理解这份清单如何生长、如何筛选的第一手材料——已收录名单是结果，TBD 是过程。

## 内部结构
注释块（`<!--` 在 README.md:1，`-->` 在 README.md:23）内分两组：
- **"Add to visual:"**：待加入 e2b Web UI 可视化版本的候选——LLM Stack、Promptly、Devon、vortic ai、UFO、GPT Swarm、Eidolon、NexusGPT、Brain Soup、L2MAC；
- **"Add to readme list:"**：待加入 GitHub README 的候选——Codeium、tinybio、Semantix AI Agents（备注 "add when they have english version"）。

两组的区别透露双通道维护：README 与 Web UI 不是同一份数据的镜像，而是各有队列。

## 外部连接
TBD 块之后紧接着的是正式收录规则（README.md:55-56）：PR 或 Google 表单提交、"keep the alphabetical order and in the correct category"；范围边界在 README.md:58——SDK/框架/工具类去姊妹清单 awesome-sdks-for-ai-agents，本清单 "is only for AI assistants and agents"。TBD 里的 UFO（微软 UI 自动 agent）、Eidolon 等与该边界互相印证。

## 数据流
完整收录链：外部候选进入 TBD 注释块（维护者手工记录）→ 部分转正为正式条目（多数 TBD 项在当前版本仍未见转正，说明队列消化速度慢或门槛在实际执行）→ PR 经 CODEOWNERS 守门（CODEOWNERS:3）→ 落地 README。表单提交（README.md:56）是绕过 GitHub 门槛的低摩擦入口。

## 设计决策
用 HTML 注释当任务清单是轻量而聪明的选择：与内容同文件、版本控制追踪变更历史（git blame 可查每条候选何时加入）、不污染渲染页面。代价是不可搜索（对读者不可见）且无状态字段（无法区分"待办/搁置/放弃"）。

## 队列的保质期证据
TBD 块的成员可做时间考古：Devon（一个 2023 年昙花一现的 agent）、GPT Swarm、L2MAC 都是 2023 下半年热词，至今仍在队列里——而同期同类的 AutoGPT（README.md:348）、BabyAGI（README.md:477）早已在列。这说明队列不是"待处理"而是"搁置区"：收录决定事实上发生在条目进入 TBD 之前或之外，注释块更像是"不好意思直接拒绝"的缓冲带。另一个证据是尾部还有第二组 HTML 注释（README.md:5572 起 "More agents to add in the future"，含 Autopilot 与 WinGPT 的 GitHub/HN 链接，另 5552/5561 有两个小注释）——队列散布在文件两端的注释里，本身也说明缺乏统一的后备机制。

## 新人提示
研究收录倾向：把 TBD 名单与 215 个已收录条目对照——若某 TBD 项长期未转正而同类项目已收录，可反推筛选偏好（如 tinybio 迟迟未收可能是商业化程度或资料不足）。git log -p 追 README.md 前 30 行的变更，能看到候选进出队列的全部历史；`git log --oneline -S "UFO" -- README.md` 可定位单个候选首次进队的时间点。
