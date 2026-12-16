# SWE-agent Onboarding（普林斯顿 SWE-bench 官方 agent 框架）

> 图谱基线 e72a7e46（538 节点/1030 边/11 层/14 步 tour）；本仓 DeepWiki 未收录，图谱是唯一结构化知识源。

## 一、定位与一句话

普林斯顿 NLP 组的 SWE-bench 官方配套 agent 框架：在 Docker 容器里给 LLM 一个受控 shell 自主修 bug。一句话——**Agent-Computer Interface（ACI）概念发源仓**：论文核心贡献不是模型，而是「为 LM 专门设计的工具接口」（窗口化编辑、lint 反馈、动作解析）显著优于裸 shell。入口 `sweagent=sweagent.run.run:main`（pyproject.toml:67），版本 1.1.0（sweagent/__init__.py:15）。双主线：SWE-bench 解题 + EnIGMA 攻防（CTF 渗透）。容器执行剥离给 SWE-ReX，本仓只管编排与 ACI。

## 二、顶层架构

`sweagent` 包五域：
1. **run 编排域**：run.py 子命令分发器，注册 run/run-batch/run-replay/traj-to-demo/inspect/inspector/compare-runs/shell（run.py:41-63），全部延迟导入压启动时间（:89）；merge_predictions/extract_pred/quick_stats/compare_runs 为跑后流水线。
2. **agent 引擎域**：agents.py 的 DefaultAgent（agents.py:443）与 RetryAgent（:257）；models.py 模型网关；history_processors.py 压缩；problem_statement.py 问题陈述；reviewer.py 评审环。
3. **environment 沙箱域**：SWEEnv（swe_env.py:51）封装容器与 shell 通信；repo.py 管目标仓克隆/checkout/diff。
4. **tools ACI 中枢域**：ToolConfig（tools.py:75）/ToolHandler（:227）装载命令束；commands.py 命令建模；parsing.py 动作解析。
5. **utils 域**：config.py 路径↔绝对路径互转（config.py:30）保配置跨机可移植；patch_formatter.py 补丁格式化。

`config/` 六变体族：default 基座 / sweagent_0_7 论文口径 / benchmarks 提交配置 / demo+exotic 消融 / human 真人接管。`tools/` 扩展单元自包含 bin/+config.yaml+install.sh，安装时上传容器 /root/tools/ 注入 PATH（tools.py:299-303）。

## 三、核心数据流

`sweagent run` 单实例链：
1. **装配**：RunSingleConfig（run_single.py:83）四元组 env/agent/problem_statement/output_dir，from_config（:164）组装 agent+SWEEnv，默认挂 SaveApplyPatchHook（:178）。
2. **环境启动**：env.start()（:191）→ 默认 Docker python:3.11（swe_env.py:28）→ bash 会话 → 仓重置到 base_commit（swe_env.py:149）。
3. **setup**：tools.install(env)（agents.py:593）上传命令束；系统消息/演示/instance 模板入史（agents.py:603-605）。
4. **主循环**：`while not step_output.done`（agents.py:1284）。每步 history 链式穿过全部 history_processors（:539-551）→ model.query（:1042）→ parse_actions 拆 thought/action（:1045）→ env.communicate 执行（:963；底层 BashAction，swe_env.py:221）→ 观察超 100k 截断（:733）→ 回写历史（:714）。嗅探 `<<SWE_AGENT_SUBMISSION>>` 判提交（tools.py:374），读 /root/model.patch（:887）。
5. **模型层**：LiteLLMModel（models.py:578）走 litellm 网关；查询前 token 预检超窗抛 ContextWindowExceededError（models.py:690-703）；成本记账超限即抛（:655-670）。
6. **落盘**：每步 save_trajectory 写 .traj（agents.py:1286），收尾 save_predictions。

批量 RunBatch（run_batch.py:137）从实例源展开（batch_instances.py:32 五实现：文件/HF/SWE-bench 官方/SWESmith/专家轨迹），多 worker+重试。

## 四、关键机制深潜（ACI 核心）

**11 种解析器**（parsing.py，全图度数第一枢纽）：AbstractParseFunction（:52）下派生 ActionParser:72/ActionOnlyParser:97/ThoughtActionParser:109（backtick 块+嵌套栈匹配，:149）/XMLThoughtActionParser:168/XMLFunctionCallingParser:225（兼容 SWE-gym 别名 execute_bash→bash、finish→submit，:264）/EditFormat:324/Identity:354/FunctionCallingParser:371（tool call→Command 校验，:397）/JsonParser:455/BashCodeBlockParser:541/SingleBashCodeBlockParser:572，判别联合注册（:607）。失败抛 FormatError 进 requery 环（agents.py:1107）——错误不进 history 只进 trajectory，自愈不留疤。

**commands 束**：Command（commands.py:79）=name+docstring+signature+end_name+arguments；invoke_format 把签名 `<arg>` 占位符编译成 format 串（:125）；get_function_calling_tool 一份声明同时产出 shell 文档与 function calling schema（:133）；内置 BASH_COMMAND（:206）。ToolHandler：blocklist 三层拦交互命令（tools.py:37-72）；guard_multiline_input 给多行命令包 heredoc（tools.py:382）；get_state 汇聚容器状态（:337）。

**编辑器族**：①edit_anthropic=str_replace_editor（edit_anthropic/config.yaml:2，view/create/str_replace/insert/undo_edit 五子命令）；②windowed 族=100 行窗口（windowed/config.yaml:2 五工具，state_command :38），WindowedFile 状态 CURRENT_FILE/FIRST_LINE/WINDOW 经 EnvRegistry 持久化（windowed_file.py:80）；③filemap 仓库结构地图（default.yaml:46）。

**RetryAgent 三臂**：按 `i_attempt%len(agent_configs)` 轮换子配置（agents.py:306）并把剩余预算改写进子 agent 成本上限（:307）；失败 hard_reset 整容器重来（:325）；评审环 ChooserRetryLoop（reviewer.py:499）/ScoreRetryLoop（:559）。实例 250212_sweagent_heavy_sbl.yaml:7（type:retry，三子代理=filemap/变体/remove_regex+cache_control 臂）。

**config 覆盖链**：YAML 基座+CLI 键路径覆盖（parsing.py:27），变体只写差异键；Human 模型构造期强制覆写解析器（agents.py:467-470）。

## 五、工具扩展生态

- **web_browser**（最重）：Flask+Playwright 后端（run_web_browser_server:2,46），18 个 REST 端点（:97-370：goto/click/drag/type/scroll/keypress/screenshot 等），单线程（:386）；bin/ 18 个无扩展名 CLI 供 agent 以 shell 驱动浏览器，客户端自插 lib 路径（open_site:8-9），shebang 硬编码容器 python（open_site:1）；截图红色准星、坐标钳制在 browser_manager.py。
- **registry**：EnvRegistry（registry.py:8）JSON 状态写 /root/.swe-agent-env（:27），模块级单例（:59）；config.yaml 为 `tools:{}` 空声明——零命令纯状态通道，共享状态地基。
- **其他**：multilingual_setup 配多语言基准；search 三件；submit/forfeit 终止；review_on_submit_m 提交前评审（default.yaml:47-63 四步审查消息即其注入）。

## 六、测试体系

- **动态加载机关**：make_python_tool_importable（tests/utils.py:7）用 SourceFileLoader（:21）把 tools/*/lib 无包脚本注入 sys.modules——tools 生态是脚本非包，正常 import 全失败；scanner 对此通道全盲。
- **tests/tools/**：借此直测 windowed 语义（test_split_string/test_edit_replace）。
- **主链路**：test_agent（主循环+requery）/test_models/test_history_processors/test_env/test_run_batch/test_packaging。
- **CSAW2016 六题夹具**：ctf 六题型各一题（crypto/Katy RNG 破解含官方 solver、pwn/warmup 栈溢出、web/i_got_id_demo CGI 注入、rev/rock、forensics/flash、misc/networking_1），各带 challenge.json+docker-compose；demonstrations 存 ctf 九题轨迹与 marshmallow 七变体回放轨迹，兼回归基准。

## 七、上手路径（tour 14 步）

①总入口 run.py；②RunSingle→SWEEnv；③RunBatch 与跑后流水线；④agents.py 主循环；⑤模型层与问题陈述六实现；⑥history_processors 压缩管线（history_processors.py:390 联合注册）；⑦config 覆盖体系；⑧**ACI 工具设计（核心贡献，精读）**；⑨工具扩展生态；⑩测试体系与动态加载机关；⑪CSAW2016 真题；⑫retry 三臂与代际 diff；⑬demo/exotic 消融与轨迹回放；⑭轨迹资产+inspector。建议先跑通单实例，再按 ④→⑧ 精读，最后读 config/benchmarks。

## 八、坑与勘误（源码核实）

1. **config/README.md 滞后**：首行仍写「Default config: anthropic_filemap.yaml」（config/README.md:1），实际已改名 default.yaml（default.yaml:1 自注 Formerly called）——按 README 找配置会 404。
2. **benchmark 522→526 三差异**（diff 实证）：subset verified→lite（:9）；cost_limit 3→5 且 call_limit 150→0（:88-89，0=不限）；追加 anthropic-beta output-128k 头（:93）。
3. **inspector 不是 Flask**：基于标准库 http.server（inspector/server.py:2-4），Flask 只在 web_browser 与 sweagent/api/server。
4. **无扩展名 bin 依赖容器**：shebang 硬编码 /root/python3.11（open_site:1），宿主机跑必失败；lib 导入靠运行时 sys.path.insert（open_site:8-9），静态分析看不到这条边。
5. **PROGRESS.md 非上游**：本地 understand 流水线台账，勿当官方文档。
6. **Claude 3.7/4 默认 64k 输出**：models.py:610-620 特判，复现 128k 实验须显式加 completion_kwargs beta 头。
7. **Human 模型静默覆写解析器**（agents.py:467-470）：human 模式下 parse_function 配置无效，预期行为。
8. **LastNObservations 破坏 prompt caching**（history_processors.py:107-110）：需 polling 缓解；长上下文模型通常已不需要。
9. **registry 空声明非遗漏**：`tools:{}` 是故意的零命令纯状态束。
10. **错误处理不对称**：requery 类自愈不进 history（agents.py:818-821）；exit 类终结实例并 autosubmission（agents.py:823-868，从轨迹末步 diff 抢救补丁）。
