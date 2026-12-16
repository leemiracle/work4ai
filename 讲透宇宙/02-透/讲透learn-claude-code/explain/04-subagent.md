# 04-subagent：fresh messages=[]，一把换新列表的上下文隔离

主文件：`agents/s04_subagent.py`（184 行）· 谱系：s03 教规划，s04 教委派

## 角色定位

s04 解决的是 agent 的"注意力预算"问题：探索性子任务（读一堆文件、跑一堆命令）会往对话里灌大量工具结果，主对话很快被噪音淹没。解法是委派——父 agent 通过 task 工具把子任务丢给一个带着全新空上下文出场的子代理，docstring 一句话点题："Spawn a child agent with fresh messages=[]"（:5）。子代理在自己独立的 messages 里折腾，干完只把最终总结交回来，父上下文保持干净（"Parent context stays clean. Subagent context is discarded."，:19-20）。讲义的核心洞察引用的是"Process isolation gives context isolation for free"（:22）。

此处须做两处甄别修正（以源码为准）：其一，本话并非"递归"子代理——:101 注释明说"Child gets all base tools except task (no recursive spawning)"，CHILD_TOOLS（:102-111）只有 bash/read_file/write_file/edit_file 四件，不含 task，子代理无法再生孙代理，委派严格一层。其二，也非 OS"进程"级隔离——run_subagent 是同进程内的普通函数调用（:115），父子共享同一个 Python 进程、同一个 client；讲义说的 process isolation 是 Claude Code 真实实现的措辞，教学版用"换一个空列表"达成同等的上下文隔离效果。

## 内部结构

文件五块。docstring（:2-23）内嵌双栏 ASCII 图（:8-20），右栏起点即"messages=[]  <-- fresh"（:10），dispatch 向左、summary 向右，一图讲完全部协议。双系统提示词：SYSTEM 面向父代理、指示它"Use the task tool to delegate"（:41）；SUBAGENT_SYSTEM 面向子代理、"Complete the given task, then summarize your findings"（:42）——子代理的职责边界（干活并总结）就写在这句里。工具实现区与 s02 完全同构：safe_path 工作区围栏（:46-50）、run_bash 黑名单+120 秒超时（:52-62）、run_read/run_write/run_edit（:64-91），经 TOOL_HANDLERS 注册表分发（:94-99）。两份工具清单是本话灵魂：CHILD_TOOLS 四件（:102-111）给子代理；PARENT_TOOLS = CHILD_TOOLS + task（:137-140），task 的描述写明契约"It shares the filesystem but not conversation history"（:138）。最后是两个循环：run_subagent（:115-133）与父 agent_loop（:143-164），外加交互壳（:167-183）。

## 外部连接

环境驱动客户端沿用系列手法：ANTHROPIC_BASE_URL 存在时 pop 掉 AUTH_TOKEN（:34-35），MODEL_ID 决定模型（:39）。父子之间共享的东西值得数一遍：同一 client、同一 MODEL、同一 WORKDIR、同一套 TOOL_HANDLERS——唯一不共享的就是 messages。所以子代理可以 read/write/edit 父代理的任何文件（权限等同，隔离的只是上下文不是权限，这点常被误读），文件系统成为父子间除 summary 外的第二通信信道：子任务产出落盘、父代理稍后读盘。谱系上，s04 的一次性委派将在 s07 升级为带依赖的任务图、在 s09 升级为持久 teammates——但"干净上下文"的思路一脉相承。

## 数据流

 REPL 读入 query（:171）追加进 history（:176）后进入 agent_loop（:177）。父循环里 tool_use block 若名为 task（:155），打印一行摘要（description + prompt 前 80 字符，:157）即调 run_subagent（:158）。子代理内部：新建 sub_messages 只含一条 user 消息即任务本身（:116）；至多 30 轮 safety limit（:117）内反复 create（SUBAGENT_SYSTEM + CHILD_TOOLS + max_tokens=8000，:118-121）；stop_reason != "tool_use" 即跳出（:123）；工具结果逐个执行、截断 50000 后以 tool_result 回填（:125-131）。返回值只取最终 assistant 回复里的 text 块拼接（:133）——中间所有工具结果、推理全部不回传。回到父循环，控制台只预览 200 字符（:162），完整 summary 作为一条 tool_result 进父 messages（:163）。子代理的 sub_messages 在函数返回后被垃圾回收，:132 注释明说"child context is discarded"——父上下文的增量是 O(1) 的一条 summary，与子任务实际烧掉多少 token 无关。

## 设计决策

一、**隔离靠换新列表，不靠清洗**。对比 s06 在同一列表上做压缩，s04 直接开新列表，父上下文零污染、无残余风险；代价是父子无法共享对话细节，只能靠 prompt 带需求、靠文件系统带产物。二、**只回传最终文本**（:133）：这是"结论上浮、过程下沉"的经典切法，和 Claude Code 子代理回执的 final report 语义一致。三、**禁止递归**（:101）：若子代理还能再派子代理，扇出与上下文雪崩都不可控；一层委派是教学与工程共同的稳妥起点。四、**双保险限幅**：30 轮循环上限（:117）防死循环，单结果 50000 截断（:130）防单条爆量。五、**工具实现完全复用**：TOOL_HANDLERS 一份代码父子两用，差异只体现在工具清单的组合（CHILD_TOOLS vs PARENT_TOOLS）上——"能力由清单声明"正是 s02 建立的分发范式的延续。

## 新人提示

跑前 export MODEL_ID，REPL 输入 q/exit 退出。观察 `> task (desc): ...` 日志行（:157）就能看到每次委派。子代理的产出质量取决于 prompt 写得多自包含——它看不到父对话的任何上文。想亲手验证隔离效果：派一个"读十个大文件并总结"的子任务，父对话 token 几乎不涨。s04 与 s06 是同一问题的两条路线（委派防污染、压缩防膨胀），真实系统两者都要；读 s04 时不妨自问：如果子代理需要知道父对话里某个决定，该怎么传？（答案只有两个信道：写进 prompt，或写到文件。）
