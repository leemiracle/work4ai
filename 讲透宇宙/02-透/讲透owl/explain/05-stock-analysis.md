# stock-analysis：RolePlaying 双角色 + 工具化子代理的美股研报流水线

## ① 角色定位

`community_usecase/stock-analysis/`（14 个文件，Python 源码仅 625 行）是 owl 主线 OwlRolePlaying 在垂直领域的直接套用：输入一个公司名，产出一篇 markdown 投资分析报告。表面上它自称"双 agent 社会"——主分析助手（investment_advisor）加 SEC 数据源助手，但源码揭示的真实结构是三层：camel 的 `RolePlaying` 双角色对话（`run.py:26` 引入，`run.py:177-183` 以 `user_role_name="financial_analyst"` / `assistant_role_name="investment_advisor"` 装配）作为骨架，SEC 分析代理被降维成一个 FunctionTool 挂在助手身上（`run.py:133` 的 `get_sec_summary_for_company_tool`），真正的多 agent 协作只发生在角色扮演层。example/ 目录下 Alibaba、Apple、Google 三家各一份完整 `chat_history.json` + `investment_analysis.md`，是系统行为的实证样本而非空壳装饰。

## ② 内部结构

`run.py`（271 行）承担全部编排。`construct_stock_analysis_society()`（`run.py:108`）为 user/assistant 两侧各造一个 DEEPSEEK_CHAT 模型、temperature 0（`run.py:118-127`），助手侧工具三件套（`run.py:130-135`）：`FileWriteToolkit(output_dir=REPORT_DIR)` 落盘报告、`SearchToolkit().search_baidu` 搜新闻、SEC 工具取财报；Google 搜索只在两个环境变量齐备时追加（`run.py:137-138`）。任务提示在 `run.py:145-170` 动态拼装：基础系统提示之上叠公司名、五段式章节要求（概览/行业/财务/风险/建议）、"至少 2000 词"、必须用 write_to_file 存成 `{company}_investment_analysis.md`。`agent/sec_agent.py` 是独立 ChatAgent 装配间：`create_sec_agent()`（`sec_agent.py:13`）挂载 SECToolkit 全部工具（`sec_agent.py:27`），`get_sec_summary_for_company()`（`sec_agent.py:32`）发一条 10-K/10-Q 综合摘要请求后把回复正文直接返回，`sec_agent.py:73` 再包成 FunctionTool。`tools/sec_tools.py` 的 `SECToolkit`（`sec_tools.py:10`）只有两个方法：`fetch_10k_filing`（`sec_tools.py:29`）与 `fetch_10q_filing`（`sec_tools.py:104`），都走 sec_api 的 QueryApi 按 ticker+formType 查最新一份（size 1、filedAt 降序，`sec_tools.py:57-66`），取 `linkToFilingDetails`（`sec_tools.py:76`）下载后 html2text 转纯文本、正则剥掉除字母数字美元符外的所有字符（`sec_tools.py:89`）。

## ③ 外部连接

上游依赖三件：camel 的 RolePlaying 与工具箱、owl 主线的 `run_society`（`run.py:30` `from owl.utils import run_society`）、本目录自带的 prompts 与 sec 模块。`prompts.py` 的 `get_system_prompt()`（`prompts.py:5`）在 `prompts.py:8` 用 `datetime.now()` 注入当前日期、`prompts.py:15` 写进提示词——这是让模型知道"分析截至哪天"的最小方案。外部服务四个：DeepSeek API（双角色）、智谱 API（SEC 代理，`sec_agent.py:17-19` 用 `glm-4-flash` + `ZHIPUAI_API_KEY`——注意 `sec_agent.py:14` 注释还写着 "we use gpt-4o-mini"，注释与代码已脱节）、sec_api 的 EDGAR 查询、百度/谷歌搜索。可观测性两条线：AgentOps 遥测可选启用（`run.py:205-218`），chat_history 落盘复跑可查。

## ④ 数据流

命令行入口 `--company`（默认 Google，`run.py:200`）与 `--rounds`（默认 5，`run.py:202`）进入 `generate_stock_analysis_report()`（`run.py:220`），它在 `run.py:231` 调用的不是裸 `run_society` 而是 `run_society_with_strict_limit()`（定义在 `run.py:56`）——这是本目录最有 teaching 价值的一段防御性包装：先保存 `society.step`（`run.py:65`），用 `limited_step` 猴子补丁替换（`run.py:68-89`），计数达到上限时在最后一条回复消息末尾注入 `"\n\nTASK_DONE"` 并置 `terminated=True`（`run.py:81-83`），再调标准 `run_society(society, round_limit=round_limit)`（`run.py:93`），最后在 finally 里恢复原方法（`run.py:103-105`）。补丁的存在本身承认：标准的轮次限制可能被工具调用绕过，必须从 step 层面强制终止。对话终止后 `run.py:241` 扫 output/ 目录收集生成文件，`save_chat_history`（`run.py:187`）把全史写 JSON。Apple 样本显示实际对话仅 4 轮：搜集背景→取 SEC 数据→写报告→`<CAMEL_TASK_DONE>`。

## ⑤ 设计决策

把 SEC 代理做成工具而非对话成员，是"子代理降维"的典型取舍：主助手可以按需调用它、不占用对话轮次、接口退化成一个字符串——代价是它没有对话记忆（每次 `sec_agent.py:66` 现造一个新 ChatAgent，多轮上下文全部丢弃）。**职责切分是否需要两个 agent 值得质疑**：financial_analyst 侧的 user 角色实际只做"指令复读机"（chat_history 里它的消息全是 "Instruction: ... Input: None" 格式的任务转述），真正的分析、搜索、写文件全在 assistant 一侧完成——这是 RolePlaying 范式的固有形态而非本用例的设计失误，但意味着"双 agent"更多是协议结构而非能力分工。样本还暴露硬限的副作用：Apple 报告仅 4.5KB（约 700 英文词），远低于提示词里 "Minimum 2000 words" 的要求（`run.py:167`）——5 轮上限先于字数要求生效，质量让位于成本。另外 `sec_tools.py:79` 的请求头仍写着 `"User-Agent": "crewai.com bisan@crewai.com"`，暴露这套 SEC 工具的 crewAI 血统，属于移植未清理的痕迹。

## ⑥ 新人提示

复跑前备齐四个密钥（DeepSeek、智谱、SEC_API_API_KEY、可选 Google 两件套），缺哪个就降级哪条链路。想调报告质量，动两处：`run.py:202` 放宽 --rounds（字数不足的根因），或 `prompts.py` 收紧章节模板。改 SEC 工具时记得 `sec_tools.py:89` 的正则会把中文等非 ASCII 全部剥掉——它只服务英文财报，别拿去处理 A 股公告。读 chat_history 时注意最后一条 user 消息里的 `<CAMEL_TASK_DONE>` 就是猴子补丁注入的终止标记，不是模型自己写的。
