# 08 .studio 场景 DSL 测试体系——脚本驱动无头客户端与一场景一 ctest

## 角色定位

`scivisStudioTestClient` 是"没有 UI 的完整 Studio 客户端"：GUI 客户端的连接核心（ServerConnection）原封不动，驱动源从界面换成脚本，使 `scivisStudioServer` 能在无显示器的 CI 机器或无人值守 agent 环境下被端到端验证（test_client/README.md:3-8）。`scenarios/` 下 25 个 `.studio` 脚本各自注册一个 ctest，覆盖会话、帧传输、场景编辑、工程操作、任务、渲染、断线恢复全表面。README 明说它"不是负载或模糊测试工具：一条连接、顺序命令、除截止期外不测时间"（README.md:32）——定位是协议与服务器的功能验收器。

## 内部结构

**核心库**：`vsr_scivis_studio_test_client_core` OBJECT 库收 13 个源文件（CMakeLists.txt:8-23），可执行文件再显式点名链接它与 client_core/protocol/model——"OBJECT libraries do not hand their object files on transitively"（:29-36）。分工：`Script.cpp` 负责解析（一命令一行、`#` 注释、`;` 分隔、双引号组词，Script.h:17-33；Command 结构体带行号与原文供 `OK <line>`/`FAIL <line>` 记录，Script.h:35-46）；`CommandRunner.cpp` 持命令表（如 copy-fixture :133、await-reply :95、await-snapshot :103、await-task :108）；`RequestCommands/SceneCommands/SessionCommands/WaitCommands` 按域分文件；`TestSession` 包住 ServerConnection 并加脚本专属的记录设施。

**TestSession 的双账本**：它在 GUI 客户端会话之上加"UI 不需要而脚本需要"的东西——事件流、计数器、按 requestId/taskId 存的回复与任务记录（TestSession.h:157-161）。记录挂在 `ServerConnection::onMessage` 上，该回调对 poll() 消费且已处理完的每条消息触发，"所以事件报告的就是这条消息留下的后果"（TestSession.h:161-163）。变量机制 `$name` 展开回复铸造的 id（如 `$dataRoot`、`var.lastTaskId`），未知变量直接 FAIL（README.md:88-90）。

**spawn-server 生命周期**：`--spawn-server SERVER` 把余下参数当服务器命令行，自动补 `--port 0 --data-root <work>/data`，在全新临时工作目录里启动、等 `Listening on port` 行出现、跑完脚本后停服（README.md:63-65）。配合 `--require-device`：服务器加载不出 ANARI 设备时退出码 77=ctest 的 SKIP 而非失败（CMakeLists.txt:53-56）。

## 外部连接

**ctest 接线**：`add_studio_scenario()` 函数给每个脚本注册一个测试，命令固定为 test client + `--script ... --require-device --spawn-server $<TARGET_FILE:scivisStudioServer> --library helide`，属性 `SKIP_RETURN_CODE 77`、`TIMEOUT 120`（CMakeLists.txt:64-75）。25 个调用按里程碑分组：基础组 session/frames_raw/scene_edits/errors（:86-92）、loss 杀重启（:93-95）、M5 工程表面 project_lifecycle/rigs/color_maps/datasets/mirror_parameters/tasks/browse/errors_project/all_m5（:96-108）、M6 playback/autostop/scrub/pick/viewport/histogram（:109-116）、M7 render_shot/render_cancel/task_replay/loss_during_task（:117-123）；frames_turbojpeg 仅在 `VSR_USE_TURBOJPEG` 时注册（:88-89）。另有 emptyScript 元测试：空脚本必须以 "no commands to run" 消息退出 2，不许"什么都没跑也算过"（:79-84）。

**copy-fixture 与夹具**：`copy-fixture` 是会话命令（SessionCommands.cpp:6-10），把 `scenarios/fixtures/` 下的文件拷进服务器的 data root，`$dataRoot` 变量随后可用（RequestCommands.cpp:371）。全部家当是一个 4 行的 triangle.obj——3 顶点 1 面片（fixtures/triangle.obj），M5/M6/M7 的导入类场景都靠它（CMakeLists.txt:96-97,109,118-119）。

**README 即活文档**：命令表由 `--markdown` 从 runner 命令表生成，且有一个单元测试断言 README 里的表与生成输出逐字一致（README.md:83-84；src/tests/test_StudioTestClientScript.cpp:464-482）——文档漂移在 CI 里直接红。

## 数据流

以 render_cancel.studio 为例走一遍 DSL 语义：`copy-fixture fixtures/triangle.obj` 备料 → `connect` 完成 Hello 交换与 bootstrap → `import-static-dataset $dataRoot/triangle.obj Tri OBJ` 触发任务 → `await-task`/`await-snapshot` 等任务结束与快照到账（每次 await 消耗一个快照，README:103-107）→ `update-shot active frameCount=400 ...` 把渲染调大到 helide 需要秒级 → `no-wait render-shot active` 发了不等（否则命令本身会阻塞到任务结束）→ `await-reply` 拿 TaskStartedResult，`assert var.lastTaskId == 3` → `await-task-progress` 后断言 `task.last.state == Running`、`task.last.total == 400` → 关键段：第二个 `no-wait render-shot` 与 `expect-fail create-shot Late` 都被锁存在运行体后面，`cancel-task 3` 立刻置旗标但等 body 返回后才应答 → 断言 `task.3.message == cancelled`、`1 <= framesCompleted < 400`（协作取消确实在帧边界停了）、`lastReplyError contains progress`（latched 的 create-shot 被 "render in progress" 拒绝）→ 取消第二个渲染后 `create-shot After` 恢复通过，证明拒绝状态正确解除（scenarios/render_cancel.studio:13-54）。这个脚本就是 06 篇"单车道+协作取消+pause-and-refuse"三机制的验收说明书。

## 设计决策

1. **复用 GUI 连接核心而非重写**：TestSession 包的是 scivisStudioClient 同一个 ServerConnection，"session code is shared with it rather than written twice"（CMakeLists.txt:4-7）。独立性放在别处：服务器单测用共享零会话代码的裸 TestClient（src/tests/test_StudioTestClientScript.cpp 所在套件），README 记录了曾经双份手写、"milestone 7 paid for it three times" 的教训（README.md:19-22）。
2. **脚本自己的镜像账本**：client 仍持有自己的 Structural Mirror 与 Project Replica，"scripts assert on what the server pushed, not just on which message types arrived"（README.md:26）——断言落在状态后果上，不是消息类型计数上。
3. **77=SKIP 的设备语义**：无 GPU/无 helide 的环境自动降级为跳过而非假失败，CI 矩阵不必为设备可用性做特判。
4. **每个场景独立进程独立端口**：OS 选端口（--port 0）+全新临时目录，场景间零共享零残留，flaky 定位天然隔离（CMakeLists.txt:53-55）。
5. **文档测试化**：命令表 verbatim 断言把 README 从"可能过时的说明"变成"被测试保护的规范"。

## 新人提示

- 本地跑单场景：`scivisStudioTestClient --script scenarios/render_cancel.studio --require-device --spawn-server <path-to-scivisStudioServer> --library helide`；输出流全在 stdout，传输/会话日志在 stderr（README.md:86-87），排查先分流转。
- 写新场景的模板：挑最接近的里程碑组脚本抄起手；断言习惯用 `task.<id>.*`、`var.lastXxx`、`project.*` 计数器三族；杀重启服务器用 `kill-server`/`await-server`（loss 系列范本，CMakeLists.txt:93-95）。
- `no-wait` 与 `await-*` 配对是 DSL 的核心节拍：request 类命令默认同步等回复，任务类必须 no-wait 发起再用 await-task-progress/await-task 收尾，顺序错了会死等到超时。
- ctest 名字带命名空间 `vsr::StudioScenario.<name>`，过滤跑一组用 `ctest -R StudioScenario`；turbojpeg 场景本地没开 `VSR_USE_TURBOJPEG` 时根本不存在，别在 CI 之外的机器上等它。
- 改命令表后必须同步两处：runner 表（代码）与 README 表——最省事的做法是跑 `scivisStudioTestClient --markdown` 把输出贴回 README，verbatim 测试会替你把关。
