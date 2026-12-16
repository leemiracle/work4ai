# 04 · nvpair-tui 终端界面与 kaizen-ui 组件体系

## 角色定位

两个"界面层"共享一篇：`services/nvpair-tui/` 是 SSH/无桌面场景的等价操作面（纯 Go TUI，自己 spawn 并监督 broker，`services/nvpair-tui/supervisor.go:80` `Spawn`）；`.agents/skills/kaizen-ui/` 是渲染层的组件知识库（62 个组件参考 md，供人与 AI 代理检索）。它们共同回答"PAIR 的两个皮怎么长"。

## 内部结构

TUI 三件套：① `rpc/`——`codec.go` 的 `Message`（`services/nvpair-tui/rpc/codec.go:32`）/`RPCError`（`:44`）/`IsResponse`/`IsNotification`（`:59,63`）形状**刻意镜像** broker 的 `jsonrpc.go` 防协议漂移，`client.go` 做请求-响应 id 配对 + 通知缓冲（`services/nvpair-tui/rpc/client.go:20` `notifyBuffer=256`、`:27` `Client`、`:43` `NewClient`；`client_test.go` 用 `net.Pipe` 全双工验证配对/错误上抛/断连关闭）；② `supervisor.go`——`services/nvpair-tui/supervisor.go:43`（Supervisor） 持 broker 子进程，`services/nvpair-tui/supervisor.go:112`（Shutdown） 收尾；③ `ui/` 21 个 view 文件（`services/nvpair-tui/ui/ui.go:18` `Run` 驱动事件循环、`:43` `defaultViews` 组装）：nodes/engines/workloads/cluster/proxies/logs/settings/manualnodes/health/invite 等，`services/nvpair-tui/ui/view.go:16` `View` 接口统一键绑定与渲染。平台分叉只有两个文件：`subprocess_windows.go` / `subprocess_other.go`。

kaizen-ui 侧：`.agents/skills/kaizen-ui/SKILL.md:1-14` 的 frontmatter（`type: core` / `library_version: '1.0.0'`，面向 tanstack-intent 检索）+ 总则（组件优先于 div、设计令牌配色、**禁止 emoji**、Tailwind 只管布局）+ `references/components/` 62 个组件 md（Accordion 到 VerticalNav，每个含 props/API/示例，如 `Upload.md` 列 7 类上传用法）+ 三份指南（DESIGN_TOKENS/ICONS/CONFIGURATION）。令牌双通道：Tailwind 工具类（`bg-surface-sunken`）或 CSS 变量（`--background-color-surface-sunken`），自动亮暗主题。

## 外部连接

TUI 向下经 `rpc.Client` 连**自己拥有的** broker（stdio JSON-RPC），健康视图靠 broker 的 `ping`（`services/nvpair-tui/ui/health.go`，`health_test.go` 钉死 proxy 行身份键控与 broker 崩溃按 UUID 过滤的降级路径）。打包后 PATH 的 `nvpair` 命令指向它（`desktop/src/electron/nvpair-command.ts`：Windows `.cmd` 进 `<userData>\bin`，类 Unix 写 `~/.local/bin`；Debian 包装 `/usr/bin/nvpair`）。kaizen-ui 的消费方是渲染层 78 个 tsx（`desktop/src/ui/components/`）与 `.cursor/rules/` 27 条工程规则——尤其 `renderer-stores.mdc`、`type-discipline.mdc`。

## 数据流

TUI 交互流：键盘事件 → view 的 Update → `rpccmd.go` 封装 RPC 请求 → `rpc.Client` 帧化写 stdin → broker 转发 → 响应/通知回 `scanLines`（`ui.go:33`）泵进事件循环。两个值得抄的回归：`ui/engines_test.go` 钉死 pullParams 必须同时带 name（Ollama `/api/pull` 键）与 model（LM Studio `lms get` 占位符）——只发 name 曾致 `lms get ""` 静默失败；`ui/proxies.go:92,94` 的 enter/a 键位是**全系统唯一的节点 pin 入口**（桌面从不 pin）。UI 层数据流见 03 篇：store 消费归一状态树，`pending-actions.store.ts` 362 行做乐观禁用。

## 设计决策

- **TUI 自持 broker 而非连桌面的**：无头服务器不需要 Electron，但需要完整后端——代价是两棵树不能同机共跑（`desktop/docs/architecture.md` "Terminal use" 明令：争端口/引擎/持久设置）。
- **协议镜像而非抽公共模块**：TUI 与 broker 分属两个无域名 Go 模块（`module nvpair-tui`），共享代码要靠 replace 链，对薄薄的编解码层直接镜像 + 测试钉住更便宜——这是"防漂移"的低成本实现。
- **组件知识机器化**：62 个组件参考不是文档装饰，是 kaizen-ui 技能卡的检索语料（SKILL.md frontmatter `type: core` / `library_version: '1.0.0'`）——AI 写 UI 前先查卡，把设计一致性从评审前置到生成。
- **键位即 API**：proxies 视图的 enter/a 写进 `key.Binding`（`proxies.go:373` 帮助列表），键盘语义与帮助条一体维护。

## 新人提示

跑 TUI 前确认桌面应用没在跑（否则端口互踩）。加视图照 `view.go` 接口三件（Init/Update/View）+ `defaultViews` 注册 + `keys.go` 键位；RPC 方法名以 broker README:20-33 的命名空间表为准。渲染层开发动效前查对应组件 md（如 `Upload.md` 列 7 类上传示例）；图标只从 `icons.tsx:88` 的再导出取。图谱层 L10（TUI）+ L13（渲染层）分别覆盖两半；`inference-demo.store.ts` 与演示线（`desktop/src/electron/inference-demo.ts` + `scripts/inference-dispatcher/main.go`）是体验 PAIR 路由的最短路径。
