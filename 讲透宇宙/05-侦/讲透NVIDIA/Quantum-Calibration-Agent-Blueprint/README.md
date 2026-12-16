# 讲透 Quantum-Calibration-Agent-Blueprint（NVIDIA）

> NVIDIA QCAB——**量子设备校准 agent 蓝图（非框架）**：Next.js Chat 前端（WebSocket 双通道）+Python 核心三段流水线（discovery→runner→storage）+HITL server（interrupt_on/pending_interrupts/ResumeRequest 中断-恢复）+deepagents+五手工具面+VLM+proxy 网关（SSRF 三段防线）+cli.py 2134 行（Typer+四 patch monkey-branding）+六技能知识库+Dockerfile 双进程（Next 3099+网关 3000）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**472n/686e/13 层/14 步 tour**，双 validate 0/0，fingerprints 277@d8d37bc4 |
| onboarding | ✅ 2026-11-17 | `onboarding/ONBOARDING.md`（8 节 6498 字不计空格，110 锚） |
| explain 6 篇 | ✅ 2026-11-17 | `explain/01-06` 合计 **21611 字符**，257 锚（10 处高风险锚抽验全命中） |

## 战况（20 批，跨 1308 一次+1302 多次零损失）

merge 2 条 fern 前缀错位悬空改写回补；layers 勘误"六非七 SKILL.md+无 .claude 目录"。

## 甄别精选（源码级实证）

1. **"NaN 取反 bug"实为防御式设计**（写手推翻任务书前提）：runner.py:81-83 注释自述——直接比较会让 NaN 静默通过，取反写法使其必失败暴露
2. **HITL 三件套**：interrupt_on（server.py:141-146 默认空）+pending_interrupts（:168 内存表）+ResumeRequest（:212-216）
3. **cli.py 四 patch monkey-branding**（banner/colors/welcome/project_paths，:120/:132/:361/:383+:698-701 启动序列）
4. `_get_qubit_params` 下划线私有避开 discovery 公共函数发现，被五实验 import 复用；resolve_params 只注入可校验默认
5. **六技能知识库恰六个 SKILL.md**（1289 行；system-prompt.md 计入凑七是口径错误）；docs/latest 扁平 .md 布局落后磁盘一代际
6. proxy SSRF 三段防线；Dockerfile:96-98 npx concurrently 双进程
7. config.yaml 三处行号偏差修正（port=20/workers=21/model=34）；mock 实验脚本 qubit_params 种子 RNG

## 分层速览（13 层，277 文件节点）

治理 CI(12) → 核心引擎+mock(15) → 服务工具 VLM(10) → CLI+技能(12) → Python 测试(21) → 网关 SSRF(9) → 前端骨架(25) → 类型工具(24) → Chat 核心(35) → 视图群(18) → 渲染器组件(18) → 前端测试(35) → 文档构建容器(49)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 三连 VII 终局）*
