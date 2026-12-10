# browser-use/browser-harness（仓一页）

> ★ 19052 · 深度 B · 图谱 275 节点／480 边 · 知识层 30 页 · 克隆 symlink
> **一句话定位**：面向 LLM agent 的极简浏览器 harness——让编码 agent 通过 CDP 直接驱动**用户真实、已登录的 Chrome**；两个支点是「可整读」（核心 13 个 Python 文件约 6600 行）与「可自愈」（agent_helpers 存根动态注入）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **成本效益的硬数据样本**：BU Bench V2.1 得分与 Playwright MCP 无显著差异，但 2.1M token/$0.042 成本七工具最低（README.md:67/72 口径）（onboarding/ONBOARDING.md L7）
- **「两个进程、一根 socket」的极简架构**：agent 进程永不直连 Chrome，指令全发给常驻 daemon——jev-ultrafast 以 `browser-harness==0.1.13` 为 pip 依赖的下游实证（onboarding/ONBOARDING.md L9、L19）
- **可自愈机制独创**：`agent-workspace/agent_helpers.py` 是仅含 docstring 的存根，agent 追加原语后被动态注入 helpers 命名空间，下次调用即可直接用（onboarding/ONBOARDING.md L7）
- **安全注释范本仓**：_ipc.py 201 行里近一半是注释，每条防御性代码背后都写清威胁模型（explain/_ipc.md L9）

## 2 · 关键机制
- **IPC 基石按 BU_NAME 派生 sock/pid/log**：共享目录用 `bu-<NAME>` 词干实现多 daemon 隔离；POSIX 走 AF_UNIX，`serve()` bind 前 `os.umask(0o077)`——socket 即 0600、无 TOCTOU 窗口；Windows 走 TCP 回环+端口文件带 token（onboarding/ONBOARDING.md L21）
- **导入期副作用换免传参**：_ipc.py 加载即建 0700 目录（「目录不存在」竞态从根源消失）、daemon.py 模块级 `_load_env()` 在 import 时读 .env——牺牲 import 洁癖换 spawn 简洁（explain/_ipc.md L14；onboarding/ONBOARDING.md L47）
- **daemon 引导决策链是全仓最重要的安全逻辑**（run.py:384-403）：显式 CDP 端点保护>云端认证（需 BU_AUTOSPAWN）>本地探测>ensure_daemon——显式指定 BU_CDP_URL 时绝不云自启，否则静默向用户计费（onboarding/ONBOARDING.md L25）
- **identify 防 bool-PID**：用 `type(pid) is int` 而非 isinstance——`isinstance(True,int)` 为 True，`{"pid":True}` 会被当 PID 1；PID 启动时间指纹防复用误杀（onboarding/ONBOARDING.md L49、L51）
- **video 线防篡改链**：SENSITIVE/ROUTE_UNSAFE 隐私正则+严格 schema；write_source_manifest 落源帧 sha256 清单、导出前 verify 比对（onboarding/ONBOARDING.md L35）
- **录制脱敏强制**：recorder 定义 10 类凭据参数正则洗每条写盘 URL、密码框打码、失败一律吞掉（onboarding/ONBOARDING.md L41）
- **mcp_server 薄包装三件事**：先 ensure_daemon()、执行期 stdout 重定向到 stderr（MCP 中线即 stdout）、异常转 ToolError——L139-289 共 23 个工具每个 3-8 行签名翻译（onboarding/ONBOARDING.md L37）

## 3 · 已知问题与边界
- **interaction-skills 18 篇中 10 篇是占位**（各仅 1-2 非空行），实体只有 connection/tabs/screenshots/scrolling/dialogs/viewport/make-video/profile-sync（onboarding/ONBOARDING.md L68）
- **截图是设备像素**：2× 屏产 4592×2286 PNG，点击坐标是 CSS 像素须除以 devicePixelRatio；常规传 max_dim=1800 规避 LLM 拒收 >2000px（onboarding/ONBOARDING.md L69）
- **计数勘误两处**：遥测黑名单 18 个词非 16；MCP 工具 23 个非图谱「约 20」亦非 docs 的 17（onboarding/ONBOARDING.md L74-75）
- **test_mcp_server.py:7 引用不存在的模块** mcp_types——全仓无此文件且 git 历史从未提交，pytest 收集即 ImportError（onboarding/ONBOARDING.md L76）
- **skill 身份表述不一致**：AGENTS.md 称 "Skill identity = browser-use (do not rename)"，但三份 SKILL.md frontmatter `name:` 实为 browser-harness；改文档必须三份同步（md5 相同+test_skill.py 校验 frontmatter）（onboarding/ONBOARDING.md L77、L53）
- **activate_tab 是用户可见操作**：自动 activate_tab 抢前台被禁，switch_tab 只在 CDP 层切换（onboarding/ONBOARDING.md L70）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（13 层四圈+核心链路） | onboarding/ONBOARDING.md |
| IPC 基石与安全注释范本 | explain/_ipc.md |
| daemon 长驻中间人 | explain/daemon.md |
| 生命周期与自更新 | explain/admin.md |
| 录像→证据视频链 | explain/video.md＋explain/video-render.md |
| MCP 薄包装（23 工具） | explain/mcp-server.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/_ipc.md`；图谱元信息 `/usr-data/data2/repos/browser-use/browser-harness/.understand-anything/meta.json`（74 文件@4ced8e0）。本仓深资产目录无 README.md。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
