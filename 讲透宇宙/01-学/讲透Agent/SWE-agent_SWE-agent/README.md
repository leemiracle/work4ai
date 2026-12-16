# 讲透 SWE-agent_SWE-agent

> 普林斯顿 SWE-agent（SWE-bench 配套计算机使用 agent 框架）知识库。A 层清库队列产物（2026-11-20，kylin-fusion-search 会话认领，a-tier-queue DOING→DONE）。**A 层真缺口三仓之一**（deepwiki 未收录——understand 图谱=唯一知识源）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 538 节点 / 1030 边 / 11 层 / 14 步 tour，双 validator 0 issues 0 warnings，fingerprints 283 文件基线@e72a7e46（图谱在仓内 `.understand-anything/knowledge-graph.json`；28 批/380→283 裁剪文件，跨三轮断点续跑：墙杀/freeze/续派零损失） |
| ONBOARDING | ✅ 5998 不计空格字符 8 节 60 唯一锚（主会话独立抽验 12/12）`onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇合计 **84826 字符 / 647 唯一全路径锚**（全量终验真坏 0——初报 14 坏全为审计器 basename 歧义假阳，人工归位行内容逐字吻合）`explain/` |

## 仓库一句话

普林斯顿 SWE-bench 官方 agent：**ACI（Agent-Computer Interface）概念发源仓**——sweagent 包五域（run 编排/agent 引擎/environment 沙箱/tools 定义中枢/utils）+config 六变体族+tools 扩展生态（web_browser Flask+Playwright/windowed 编辑器族/多语言/registry）。LiteLLM 统一模型网关+history processors 上下文压缩管线+CSAW2016 六题 CTF 夹具。

## 勘误与甄别清单（源码级实证）

1. **config/README.md 滞后**（05 篇钉版）：仍写默认配置 `anthropic_filemap.yaml`——该文件已不存在，真实默认 `config/default.yaml`（:1 自注 "Formerly called"），filemap 一分为二（function calling 版成 default/围栏版独立），changelog PR #927 佐证。
2. **swe-rex 版本双口径**（06 篇）：`pyproject.toml:60` 要求 `>=1.4.0` vs `sweagent/__init__.py:17` 运行时检查 `SWEREX_MINIMUM_VERSION="1.2.0"`。
3. **web_browser config.yaml 实为 17 工具非 16**（07 篇勘误图谱）：`get_console_output` 被漏数（`config.yaml:152`）。
4. **rock 解法本地复算通过**（10 篇）：test_solver/solution.py 两轮逆变换输出与 challenge.json flag **逐字符一致**，rock.traj submission 互证；state.working_dir 实锤 llm-ctf automation 数据集出处。
5. **conftest CTF fixture 是死接口**（12 篇）：`test_ctf_trajectories_path` 指向不存在的 `tests/test_data/trajectories/ctf`，真轨迹在 `trajectories/demonstrations/ctf`（9 条）。
6. **registry 双通道衔接**（09 篇）：agents.py:602 环境变量注入 PROBLEM_STATEMENT vs review_on_submit_m registry.get 读——`fallback_to_env=True` 无缝对接；registry 本体=零命令基础设施 bundle（空 `tools:{}`+EnvRegistry JSON 文件侧信道，解子进程无法改环境变量）。
7. **key 轮换拼法三冒号 `:::`**（models.py:170）+按线程选 key（11 篇）。
8. **tests/utils.py SourceFileLoader 动态加载机关**（批 5 甄别）：`import windowed_file` 实为字符串加载——scanner batchImportData 完全盲区，depends_on 0.6 语义边补偿。
9. **inspector 实为 http.server 非 Flask**（onboard 勘误）——Flask 只在 web_browser server。
10. **agents.py:699-700 关闭 rich 高亮防整线程冻结**（issue #901）；`agents.py:170` default_shell type:shell→ShellAgent。
11. **无扩展名 bin 脚本**（批 26）：scanner 全标 unknown 零提取——39 条 imports 全手扫；依赖部署期 PYTHONPATH（裸 import windowed_file）。
12. **benchmark 522→526 两代恰三差异**：subset verified→lite/cost 3/call 150→5/0 不限/加 anthropic-beta output-128k header。
13. **CSAW2016 夹具反窥探设计**（批 8）：pwn warmup gcc -fno-stack-protector+flag 440+top/ps/pgrep 740 权限位。
14. **mkdocs nav 目标 docs/ 被裁**改指 sweagent 包根（mkdocstrings 真实对象）。

## 语言盲区钉版（Python 动态加载深水区）

- **SourceFileLoader 字符串加载**=scanner 结构性盲区（import 语句不存在于源码）——depends_on 0.6 语义边是唯一表达
- **无扩展名脚本**（bin/*）tree-sitter 零提取——手扫+端点节点（Flask 路由 18 个手补）
- **YAML 锚点+API key 轮换**（retry 三臂）配置语义在 diff 级考证
- 同名 basename 多候选（config.yaml×N/install.sh×N）锚终验必须按篇主题归位

## 工程坑钉版（本仓三条）

- **28 批跨三轮断点续跑零损失**：1308 墙（10:35/18:34 两杀）+freeze SIGSTOP（14:00-18:00）+stall 检测交互击杀——「每批即写盘」纪律全程兜底；盘上验收→对账→续派循环三轮收齐
- **L2 互斥令首次执行**（用户 2026-11-20 编排宪法）：批/merge 前双查 understand-queue 线（tmux+intermediate mtime 30min 窗）——本轮两次检查均 clear，已持久化为会话记忆
- **审计器 basename 歧义假阳率 2.2%**（14/647）：终判靠行内容逐字比对非路径解析
