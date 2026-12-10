# SWE-agent/SWE-agent（仓一页）

> ★ 20790 · 深度 B · 图谱 538 节点／1030 边 · 知识层 38 页 · 克隆 symlink
> **一句话定位**：普林斯顿 NLP 组的 SWE-bench 官方配套 agent 框架——在 Docker 容器里给 LLM 一个受控 shell 自主修 bug；**Agent-Computer Interface（ACI）概念发源仓**：论文核心贡献不是模型，而是「为 LM 专门设计的工具接口」（窗口化编辑、lint 反馈、动作解析）显著优于裸 shell。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **ACI 概念的原点**：sweagent 包五域（run 编排/agent 引擎/environment 沙箱/tools ACI 中枢/utils）+config 六变体族——理解「工具接口设计本身就是 agent 性能变量」的第一手材料（onboarding/ONBOARDING.md L7、L11-16）
- **双主线罕见**：SWE-bench 解题+EnIGMA 攻防（CTF 渗透）；容器执行剥离给 SWE-ReX，本仓只管编排与 ACI（onboarding/ONBOARDING.md L7）
- **11 种解析器的动作解析枢纽**（parsing.py 全图度数第一）：ThoughtActionParser backtick 块+嵌套栈匹配、XMLFunctionCallingParser 兼容 SWE-gym 别名、FunctionCallingParser tool call→Command 校验等（onboarding/ONBOARDING.md L34）
- **RetryAgent 三臂设计**：按 `i_attempt%len(agent_configs)` 轮换子配置并把剩余预算改写进子 agent 成本上限，失败 hard_reset 整容器重来（onboarding/ONBOARDING.md L40）

## 2 · 关键机制
- **主循环六拍**：`while not step_output.done`（agents.py:1284）——history 链式穿过全部 history_processors→model.query→parse_actions 拆 thought/action→env.communicate 执行→观察超 100k 截断→回写历史；嗅探 `<<SWE_AGENT_SUBMISSION>>` 判提交（onboarding/ONBOARDING.md L26）
- **编辑器族三层**：edit_anthropic=str_replace_editor 五子命令；windowed 族=100 行窗口（CURRENT_FILE/FIRST_LINE/WINDOW 经 EnvRegistry 持久化）；filemap 仓库结构地图（onboarding/ONBOARDING.md L38）
- **工具束自包含单元**：tools/ 扩展=bin/+config.yaml+install.sh，安装时上传容器 /root/tools/ 注入 PATH；ToolHandler blocklist 三层拦交互命令+guard_multiline_input 给多行命令包 heredoc（onboarding/ONBOARDING.md L18、L36）
- **requery 自愈不留疤**：解析失败抛 FormatError 进 requery 环——错误不进 history 只进 trajectory（onboarding/ONBOARDING.md L34）
- **token 预检+成本记账双闸**：查询前预检超窗抛 ContextWindowExceededError（models.py:690-703）、成本超限即抛（:655-670）（onboarding/ONBOARDING.md L27）
- **registry 空声明是地基**：`tools:{}` 零命令纯状态通道，EnvRegistry JSON 状态写 /root/.swe-agent-env——共享状态侧信道（onboarding/ONBOARDING.md L47）
- **web_browser 最重扩展**：Flask+Playwright 后端 18 个 REST 端点单线程；bin/ 18 个无扩展名 CLI 供 agent 以 shell 驱动浏览器（onboarding/ONBOARDING.md L46）

## 3 · 已知问题与边界
- **config/README.md 滞后**：首行仍写默认配置 anthropic_filemap.yaml，该文件已改名 default.yaml——按 README 找配置会 404（onboarding/ONBOARDING.md L63）
- **无扩展名 bin 依赖容器**：shebang 硬编码 /root/python3.11，宿主机跑必失败；lib 导入靠运行时 sys.path.insert，静态分析看不到这条边（onboarding/ONBOARDING.md L66）
- **SourceFileLoader 动态加载机关**：tools/*/lib 无包脚本以字符串加载进 sys.modules——正常 import 全失败，scanner 对此通道全盲（onboarding/ONBOARDING.md L52）
- **swe-rex 版本双口径**：pyproject 要求 >=1.4.0 vs 运行时检查 1.2.0（README.md L20）；web_browser config.yaml 实为 17 工具非 16（get_console_output 被漏数）（README.md L21）
- **Claude 3.7/4 默认 64k 输出**：models.py:610-620 特判，复现 128k 实验须显式加 completion_kwargs beta 头（onboarding/ONBOARDING.md L68）
- **LastNObservations 破坏 prompt caching**（history_processors.py:107-110）：需 polling 缓解；错误处理不对称——requery 自愈不进 history，exit 类终结实例并 autosubmission 从轨迹末步 diff 抢救补丁（onboarding/ONBOARDING.md L70、L72）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（五域+主循环+坑） | onboarding/ONBOARDING.md |
| run 入口与编排 | explain/01-run-入口与编排.md |
| agent 主循环与 requery | explain/02-agent-主循环.md |
| ACI 工具设计（核心贡献，精读） | explain/04-aci-工具设计.md |
| config 变体体系与勘误 | explain/05-config-变体体系.md |
| windowed 编辑器族 | explain/08-windowed-编辑器族.md |
| 勘误精选（14 条源码级实证） | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；本仓 REPOS.tsv 知识层列记 38 页）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/SWE-agent/SWE-agent/.understand-anything/meta.json`（283 文件@e72a7e46）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
