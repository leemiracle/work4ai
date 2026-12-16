# 04 · doctor.py — 渠道体检

## 角色定位

doctor.py（全文件 108 行）是 Agent-Reach 的"仪表盘引擎"：逐渠道探测可用性并产出人类可读的红绿报告。在"门面极小化"的架构里（core.py:23 只提供 doctor），它几乎是库形态下唯一的运行时能力，也是用户排障的第一站与 `agent-reach doctor`/`agent-reach watch` 两个命令的直接后端。

## 内部结构

仅两个函数。`check_all(config)`（doctor.py:12）：遍历 `get_all_channels()`，对每个渠道调 `ch.check(config)`，聚合为 `{渠道名: {status, name, message, tier, backends}}` 字典——**status 四态** ok/warn/off/error（base.py:34 docstring 明文，tests/test_channel_contracts.py:29 断言），message 携带修复指引文案。`format_report(results)`（doctor.py:27）：把状态字典渲染为终端报告。真正的检查逻辑不在这里，而是分散在每个渠道类的 `check()` 方法里（base.py:18 的 Channel ABC 契约；base.py:31 给了零配置渠道的默认 ok 实现），doctor 只做编排与聚合。

## 外部连接

上游三个消费点：core.py:32-37 的 `AgentReach.doctor()/doctor_report()`（延迟 import check_all）、cli.py:1419 的 `_cmd_doctor`、cli.py:114 的 `watch` 子命令（体检+更新检查，供定时任务）。MCP 侧，integrations/mcp_server.py 把 `get_status` 作为唯一 Tool 暴露（:39 定义、:47 分发，内部同样调 check_all）——外部 agent 生态经由 MCP 拿到的也是这份体检数据。测试锚在 tests/test_doctor.py 与 test_channel_contracts.py:21 的"依赖全缺"模拟环境。

## 数据流

`agent-reach doctor` → cli.py:1419 延迟加载 Config 与 doctor → `check_all(config)` → 16 个渠道各自探测：CLI 编排型渠道用 `shutil.which` 找外部命令再试跑（如 xiaohongshu.py:129 的 `xhs status` 检 `"ok: true"`）；有**多后端择优**的（twitter.py:20-27 先探 `twitter` 再回落 `bird`/`birdx`，backends 标注 `["twitter-cli", "bird CLI (legacy)"]`）；探容器型依赖的（weibo.py:20-21 只探 `mcporter` 是否安装）；直连型渠道探测配置键与网络（如 xueqiu.py:149 标注"需要登录 Cookie"）→ 聚合字典 → `format_report` 按 tier/backends 元数据渲染分级报告 → 用户按 message 里的修复指引行动（安装命令、登录指引、docker run 提示等）。

## 设计决策

**检查权下放给渠道、聚合权收拢到 doctor** 是教科书式的职责分离：每个渠道最清楚自己的依赖形态（CLI？API key？容器？），doctor 不需要知道细节就能给出全量视图；status 四态 + 修复文案内嵌，让报告自带"下一步动作"而非只报错误。tier/backends 元数据随结果透出（doctor.py:12 聚合时搬运），为上层（如 watch 定时巡检告警）保留分级依据——tier 0（零配置，base.py:24 注释）的渠道掉线优先怀疑运行环境，tier 1/2 掉线先查凭据与外部安装。代价是 check() 里塞了不少面向用户的中文文案，测试需要 mock 外部命令（tests/test_doctor.py 与 test_channel_contracts.py:24 的 monkeypatch which→None 做法，把"依赖探测"变成确定性断言，CI 四版本矩阵下稳定复现）。

## 新人提示

看体检结果先认 status 四态：off=依赖缺失（按 message 装依赖）、warn=装了但未登录或异常、ok=完整可用、error=探测过程本身出错。给新渠道写 check 时照抄 xiaohongshu.py:129-160 的三段式：which 探测→试跑探针→按输出分支返回状态+指引；零配置渠道则什么都不写（继承 base.py:31 默认 ok）。多后端渠道参考 twitter.py:20-27 的择优回落写法。想扩展报告维度改 doctor.py:12 的聚合字典与 :27 的渲染，渠道侧完全不用动。
