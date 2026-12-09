---
line: papers-campaign
line_root: /usr-data/data2/papers/_campaign
status: 进行中（常驻循环）
updated: 2026-12-09
sources: [RUNBOOK.md, DECISIONS.md, SPEC.md, PLAN.md, PROGRESS.md, PRACTICE-RECORD-20261123.md, PRACTICE-RECORD-20261124.md, PRACTICE-RECORD-20261204.md]
---
# 经验卡 · papers 论文战役常驻循环：零 token driver＋无头 worker＋七门收判＋综合波（papers-campaign，进行中）

> 读法：结论挂线内锚〔文件:L行〕（相对 line_root）；数字照台账原文，进度以盘上快照为准（RUNBOOK.md:L109）。glm-5.3 提炼，主会话逐锚抽验。

## 1. 目标与约束

- 目标＝14,603 篇唯一论文逐篇 PROTOCOL v3.1 深研（九节卡＋13 节点真跑复现＋独立抽审）〔RUNBOOK.md:L3〕；真问题＝数月长线在死机/限额/重启后不需人也能续上，且"完成"不由写作者说了算〔PRACTICE-RECORD-20261123.md:L4〕。
- 基线：18,175 PDF／14,603 唯一 slug（含 3,572 跨层重复），上线时达标仅 180（1.2%）；"168"系探索脚本尾读太窄的误报〔SPEC.md:L12, L20〕。
- 硬约束：本线 LLM 流 ≤2（含抽审与综合波）〔PLAN.md:L20〕；sda 机械盘全程 ionice -c3〔PRACTICE-RECORD-20261123.md:L22〕；本目录不进 git〔DECISIONS.md:L52〕；停止＝队列空收官／STOP／用户改 config.json〔SPEC.md:L28〕。

## 2. 模型与引擎（用了什么、为什么）

- 编排＝零 token Python driver（60s 一拍：收判→质量门→补位）＋`claude -p` 无头 worker〔RUNBOOK.md:L64, DECISIONS.md:L6〕；选它因编排不耗 token、生成/评估分离、断点全在盘上〔DECISIONS.md:L7〕；否决"TUI 主会话＋子代理波次"（自收判＝旧欠账来源）〔DECISIONS.md:L8〕。
- tmux 只是视图层：kick-all 踢不到、server 死 driver 不受影响〔DECISIONS.md:L42-43〕；自愈＝cron 每 10min ensure.sh（缺窗补窗、开机 15min 不动）〔RUNBOOK.md:L39〕。
- 单篇引擎：pdftotext 通读→4 skills→PREREG 预注册（复现 ≥2＋延伸 ≥1）→纯 numpy 脚本 `--smoke`→13 节点 luowz-dev 真跑→九节卡 ≥2000 字→RUNLOG `STATUS: OK(closed)`→回执；时间盒 45min、RESIDUE 续做〔RUNBOOK.md:L68〕；13 节点不通回退本机、如实标 `RUN_LANE=local`〔RUNBOOK.md:L90〕。

## 3. 关键决策

1. D1 脚本 driver＋无头 worker（2026-11-22 用户批准），否决 TUI 子代理波次〔DECISIONS.md:L5-8〕。
2. D4 slot 目录＝worker 身份（被 watchdog 复活按 cwd 认领）〔DECISIONS.md:L18〕；D7 只认台账不看盘上层级＋D8 新鲜度门 fresh_since〔DECISIONS.md:L29, L32〕。
3. D15 限额与质量分账：1305（HTTP 529 服务级过载）整线指数退避 5→60min、不计未过门；reclaim 脚本按事件流水纠偏〔DECISIONS.md:L55, L58〕。
4. D16 禁跑窗去除（2026-11-24 用户令，五处同改——只关 driver 门会换方式批量误停；还原须新裁决）〔DECISIONS.md:L61-63〕。
5. D18 重启直接收判"已收工但没人收判"的 worker（"处理过没有"只认 events.jsonl）〔DECISIONS.md:L72-75〕。
6. D20 纠回/放行件回队列排序位不插队——先只读算位次、再对队首〔DECISIONS.md:L89, L91〕。
7. D22 综合波（2026-12-04 用户令「开」）：每 200 条过门摘要一阶段；成员＝首次过门归阶段、内容取最新；六门独立判分、3 次不过跳阶段、同时至多一个综合员〔DECISIONS.md:L105, L107, RUNBOOK.md:L74〕。

## 4. 结果与证据

- 上线日 E2E：96 passed；首篇七门全过，独立核 12 个带页码数字 12/12 命中；worker 523 秒/38 轮〔PLAN.md:L3, PRACTICE-RECORD-20261123.md:L31-32〕。
- 1305 纠偏实证：11-24 落盘 45 篇回队（44 PARKED→PENDING＋1 在途），attempts 137→5，余 5 条全是真实未过门〔DECISIONS.md:L58〕。
- 综合波首跑：synth-001 8 分钟出 26,925 字、全文卡 15 张、引用 105 篇六门全过，回源抽核 7/7；002-004 全一次过门（8/23/20/17 分钟）〔PRACTICE-RECORD-20261204.md:L37, L43, L45〕。
- 测试全量 176 passed（基线 126＋看板 3＋A 波 37＋B 波 9＋B2 1），变异体各被预期用例杀掉〔PRACTICE-RECORD-20261204.md:L41〕。
- 当前进度（12-09 12:07 盘上快照）：达标 1,277/14,603（8.74%）＝旧口径 180＋本循环 1,097；尚欠 13,314（t0 已清零）；停车 60；综合波过门 5、关闭到 synth-005；速率 2.62 篇/小时、ETA 211.7 天〔PROGRESS.md:L5-9〕。
- 看板速率修复后与事件流实算一致（5.79 篇/小时）〔DECISIONS.md:L101〕。

## 5. 坑与教训

- 1305 误停＝最大损耗：11-23 夜 5 小时风暴被记成"论文没写好"，132 次空转≈9 小时 worker 时间——环境类与产物类失败必须分账〔PRACTICE-RECORD-20261124.md:L4, DECISIONS.md:L57〕。
- 重启丢成果：worker 收工比旧 driver 见 STOP 早 14 秒，已完成的深读被原样重派（≈31 分钟）——修重启类 bug 的重启本身要走新代码：先写完修复再一次重启〔DECISIONS.md:L73, PRACTICE-RECORD-20261124.md:L66〕。
- ensure.sh 子壳攥管道：异步子壳继承调用方 stdout，`bash ensure.sh | tail` 永不返回——子壳整体 `>/dev/null 2>&1 </dev/null`〔DECISIONS.md:L66-69〕。
- 看板速率错十天无人察觉（显示 39.0，实为 5.8）——比值类显示项要有「分子分母同窗口」用例〔PRACTICE-RECORD-20261204.md:L4, DECISIONS.md:L102〕。
- 契约文件必须真实数据渲染：A 波 31 例全绿，真实数据一渲染暴露 4 个问题（返工件多行致一篇进两阶段）；主会话的卡模板也有三处错〔DECISIONS.md:L114, PRACTICE-RECORD-20261204.md:L33〕。
- tmux 三坑：`=` 前缀只作用会话段、带窗口写法可用——验证后不改＋测试钉住〔DECISIONS.md:L81, L85-86〕；set-option 目标不能带 `=`〔DECISIONS.md:L123〕；cron 拉起的 server `SHELL=/bin/sh` 致 pane_current_command 报 sh，谓词放宽 sh/bash〔DECISIONS.md:L119-120〕。
- 记忆里的坑先复验再动手（tmux `=name` 边界比记忆窄）〔PRACTICE-RECORD-20261124.md:L56〕；变异体先过 `bash -n`〔DECISIONS.md:L87〕；核别人的数时自己的核算脚本也要自证对账（行和＝篇数）〔PRACTICE-RECORD-20261204.md:L58〕。

## 6. 可复用资产

- RUNBOOK §2 命令表：STOP/ensure/config 热改/--only/--dry-run/audit 重盘/synth 重做/reclaim/pytest〔RUNBOOK.md:L22-37〕。
- `cp/` 九模块＋pytest 176 例＋假 worker 桩〔PLAN.md:L32-47〕；三卡模板＋bin 三件（run_exp.sh 回退／reclaim／synth_selfcheck）〔PLAN.md:L42-45, DECISIONS.md:L58〕。
- 三篇 PRACTICE-RECORD＝完整踩坑史（上线／停车恢复／二期建成首跑）〔RUNBOOK.md:L5〕。
- 可迁移模式：slot 目录＝身份／台账优先于盘上层级／新鲜度门／限额与质量分账／收判只认事件流／契约真实数据渲染／比值同窗口用例〔PRACTICE-RECORD-20261123.md:L52, PRACTICE-RECORD-20261124.md:L70, PRACTICE-RECORD-20261204.md:L64〕。

## 7. 未决与边界

- 状态＝进行中：达标 8.74%、ETA 211.7 天——循环只保证"不断线、不自欺"不保证速度，勿为赶进度调高 slots〔PROGRESS.md:L5, L8, PRACTICE-RECORD-20261123.md:L54〕。
- 台账过期两处：RUNBOOK L108「二期（未做）」与 L18/D22 矛盾——采信后者（synth-001~005 已在盘）；PLAN L26「168 篇」为勘误前口径，以 SPEC L20/D3 的 180 为准。
- 接管纪律：slots 现 2、不要再派子代理"帮忙"；1305 静默期不要手工重派；改 crontab/加自愈须用户批准〔RUNBOOK.md:L102, L105, L110〕。
- 适用边界：D15 只认文本含 `[1305]`，服务端换错误码即退回误记；D18 只救"完整结果在盘"〔PRACTICE-RECORD-20261124.md:L72〕；阶段按 digest 行切、synth_every 上线后不可改；门是机械的，数字类错误靠人工抽核〔PRACTICE-RECORD-20261204.md:L66〕。
- 留给用户裁决：slots 是否降 1、_legacy 副本清理〔PRACTICE-RECORD-20261124.md:L71〕；E-090 定义补全、综合波独立抽审〔PRACTICE-RECORD-20261204.md:L65〕。
- 活台账提醒：`PROGRESS.md` 由 driver 每拍改写，§4 的进度数字是 2026-12-09 12:07 的快照——回源时以现值为准，行号不变、内容会变。
