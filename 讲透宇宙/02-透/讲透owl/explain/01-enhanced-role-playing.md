# 01 · enhanced_role_playing.py — OWL 双智能体社会的引擎心脏

## 一、角色定位

`owl/utils/enhanced_role_playing.py`（610 行）是 OWL 的核心引擎，对外只有三样东西：`OwlRolePlaying`（enhanced_role_playing.py:31）、`OwlGAIARolePlaying`（:394）、一对驱动函数 `run_society`（:481）/`arun_society`（:546）。前两者定义"社会长什么样"——在 CAMEL `RolePlaying` 基类之上注入 GAIA 风格协作协议（user 拆解下达指令，assistant 调工具干活）；后两者定义"社会怎么跑"——循环 step 直到任务完成或轮次耗尽。

定位勘误：examples/ 六入口已全迁 Workforce 构型（examples/run.py:32、:173 `construct_workforce`），不再实例化 OwlRolePlaying。真实消费方两条线：gaia.py 评测线（owl/utils/gaia.py:32）+ community_usecase 15 用例（stock-analysis/run.py:30、excel_analyzer/data_analyzer_en.py:44 `ExcelRolePalying(OwlRolePlaying)` 子类化，拼写系上游原样）。

## 二、内部结构

**`__init__`（:32-66）+`_init_agents`（:68-160）**：构造抠出角色名与 agent_kwargs（:33-39），`super().__init__(**kwargs)`（:43）让 CAMEL 解析 task_prompt 与 model，`_construct_gaia_sys_msgs()`（:45）生成提示、`_init_agents` 落两个 ChatAgent；`self.model` 非空塞进两个 kwargs（:94-102），另支持注入现成 ChatAgent（:110-160），system_message 全空 raise（:126/:154）。output_language :36/:41 赋值两次，无害冗余。

**`_construct_gaia_sys_msgs`（:182-253）**：全文件含金量最高——手写双系统提示。user 侧（:183-211）规定一次一条指令（:188）、`Instruction: [...]` 格式（:187）、完成只许回 `<TASK_DONE>`（:209-210）；assistant 侧（:213-243）规定以 `Solution:` 开头、必须用工具、写完代码必须跑。两侧嵌 `<tips>`（:194-203、:229-241）是 GAIA 刷题经验结晶（搜索只找源、YouTube 题先处理视频、excel 题写代码）。

**`step`（:255-323）**：单轮协议。user_agent 先走（:258）→ 判 `"TASK_DONE" not in user_msg.content`（:272）分叉——未完成追加 `<auxiliary_information>` 重贴任务（:273-279）；已完成索要最终答案（:283-285）。assistant 后走（:288），消息追加"下一条指令+验算提醒+跑代码提醒"（:304-309）。每步 `deepcopy`（:270、:302）后才改写。

**`astep`（:325-391）**：async 镜像，但有实质偏差——返回**未经修改**的 `assistant_msg`/`user_msg`（:380-391），而 step 返回 modified 版（:312-323），两条路径语义不一致。

**`OwlGAIARolePlaying`（:394-478）**：整个子类只为覆写 `step`（:398）里一段：任务完成时，最终答案指令升级为严格格式规约（:428-439）——`<analysis>` 包推理、`<final_answer>` 包答案、数字不加单位、列表逗号分隔，与 gaia.py 的 `extract_pattern(raw_answer, "final_answer")`（gaia.py:251）精确咬合。

**`run_society`（:481-543）**：`init_chat`（:492）→ 循环 `round_limit=15`（:483）→ 累计 token（:496-502）、tool_calls 转 dict（:505-508）、组装进 chat_history（:510-520）→ 任一 terminated 或含 TASK_DONE（:528-533）终止 → `answer = chat_history[-1]["assistant"]`（:537）。

**`arun_society`（:546-610）**：①token 记账走样：:562-564 把 assistant 的 `completion_tokens` 累进 `overall_prompt_token_count`，`overall_completion_token_count` 全程从未累加（同步版 :497-502 才正确）；②终止多认中文哨兵 `"任务已完成"`（:598），同步版 :531 只认 TASK_DONE。

## 三、外部连接

上游 import 全指向 CAMEL：`ChatAgent`/`ChatAgentResponse`/`BaseMessage`/`RolePlaying`/logger（:19-23）——OWL 对 CAMEL 的依赖面在此文件即全部。下游：`owl/utils/__init__.py:16-22` 导出四个符号为包级 API；gaia.py:32 消费评测钩子；community_usecase 15 文件消费；三份 webapp 经 `from utils import run_society`（owl/webapp.py:15，不是 owl.utils，详见 03 篇）消费驱动器。

## 四、数据流

输入：task_prompt 一句话 + 两个 agent_kwargs（模型与工具表从这里塞）。输出三元组 `(answer, chat_history, token_info)`。每轮 step 产出一对 ChatAgentResponse，run_society 压平成含 tool_calls 明细的 dict 列表——chat_history 正是 gaia.py:271 存进结果 JSON 的 `history` 字段。token_info 消费方是 webapp 用量显示（webapp.py:418-420）。

## 五、设计决策

**提示工程藏在消息改写而非系统消息**：每轮动态追加 auxiliary_information（:273-279）与验算提醒（:304-309）不写进系统提示，因为要随轮次语境变化、对抗长对话目标漂移。代价是日志里每轮消息比模型真实产出"多一截"，做行为分析须意识到这层注入。

**TASK_DONE 字符串协议**：终止权完全交给 user agent 的一根字符串（:272、:531），无结构化信号，过早/过晚喊停的风险全靠 :192"不要单步解决"、:210"没解决不许喊"的提示词兜底。

**批判**：610 行单文件承载全部复杂度——step/astep/OwlGAIARolePlaying.step 三份 80 行级拷贝+两个驱动器，协议改动最多同步六处；被注释的 `_judge_if_reasoning_task`（:162-180）与 O3-MINI 分支（:52-57）是实验尸体。OwlGAIARolePlaying 整类只为改一段提示，本可用布尔参数解决。

## 六、新人提示

改终止逻辑前数清哨兵位置：:272（step 分叉）、:303、:528-533（run_society）、:594-599（arun_society 多中文哨兵）——漏一处就出"同步能停异步停不下"幽灵 bug。`round_limit=15`（:483）对 Level 3 偏紧。`answer` 取末轮 assistant（:537）；astep 返回未修改消息（:380-391）使 arun_society 语义不同，做成本核算前先修 :562 记账 bug。写子类优先只覆写 `_construct_gaia_sys_msgs`，不动 step——那是协议本体。
