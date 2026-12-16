# 12 · 构建部署与 spec：Docker 上下文、bunfig 守卫、nix 与 ACP

## 一、角色定位

本篇收拢 opencode 仓库的"工程外围"：容器发布（Dockerfile 与它的构建上下文）、依赖与测试守卫（bunfig.toml）、nix 可复现构建、turbo 任务图、ACP 适配器（对接 Zed 等编辑器的 1966 行协议桥），以及 `specs/` 目录里那批与实现脱节的规划文档。这些资产共同回答一个问题：**一个 Bun monorepo 形态的桌面/CLI 双栖 agent 产品，是如何被构建、发布和集成的**。

## 二、Docker：上下文实证

`packages/opencode/Dockerfile` 只有 18 行，但第一眼有个陷阱：`COPY dist/opencode-linux-x64-baseline-musl/bin/opencode /usr/local/bin/opencode`（10 行，arm64 分支在 13 行）——这个 `dist/` 是**哪个目录的 dist**？答案在调用方：`packages/opencode/script/publish.ts:7-8` 先 `process.chdir(dir)` 把工作目录钉死在 `packages/opencode`，然后 88 行执行 `docker buildx build --platform linux/amd64,linux/arm64 -t ghcr.io/anomalyco/opencode:... --push .`——**结尾的 `.` 即构建上下文 = packages/opencode**，不是仓库根。若在 repo 根直接 `docker build packages/opencode` 会因找不到 `dist/` 而失败，这是新手最易踩的"implied root"直觉坑。镜像本身极薄：alpine 基底 + libgcc/libstdc++/ripgrep（7 行，ripgrep 是 grep 工具的运行时依赖），`BUN_RUNTIME_TRANSPILER_CACHE_PATH=0` 关掉转译缓存（3-6 行注释：临时容器里缓存无用）。发布脚本还负责 npm 分发 `dist/*/package.json` 枚举的二进制包（`publish.ts:27-30`），Docker 与 npm 是同一份 dist 产物的两条出口（publish.ts:15-17 注释点明 Docker 直接用解包二进制而非 tarball）。

## 三、bunfig 与 turbo：两级守卫

`bunfig.toml` 两节都是防御工事：`[install]` 的 `minimumReleaseAge = 259200`（3-4 行）——**只安装发布满 3 天的包版本**，供应链投毒的经典缓解（新投毒版本活不过 72 小时观察期）；豁免名单 9 个包（5 行）：`@opentui/*` 八件套与 `gitlab-ai-provider`（自家或高频联调包等不起 3 天）。`[test]` 的 `root = "./do-not-run-tests-from-root"`（8 行）指向一个不存在的目录，故意让根目录 `bun test` 失败——与根 `package.json:22` 的 `"test": "echo 'do not run tests from root' && exit 1"` 组成**双保险**：测试必须在具体包内跑（根跑会错误地发现全部包的测试）。

turbo 侧（`turbo.json`，turbo 2.8.13 见根 package.json:105）：任务图很小——`typecheck` 空任务、`build` 产出 `dist/**`（7-10 行）、`test:ci` 产出 junit.xml（16-19 行），再叠加三组按包名覆写：`opencode#test`/`opencode#test:ci` 与 `@opencode-ai/app#...`、`@opencode-ai/ui#...` 均 `dependsOn: ["^build"]`（先构建依赖包）且 `passThroughEnv: ["*"]`（12-33 行，测试需要任意环境变量如 API key）。CI（`.github/workflows/test.yml:60-67`）按 `turbo.json + **/package.json` 哈希缓存 `node_modules/.cache/turbo`，跑 `bun turbo test:ci`。

## 四、nix：可复现性与"文件名不匹配"

flake 结构（`flake.nix`）：4 系统（aarch64/x86_64 × linux/darwin，11-14 行）× 双出口（devShells 21-30 行只装 bun/nodejs_20/pkg-config/openssl/git；overlays 与 packages 33-71 行构建 `opencode` → `opencode-desktop` 链）。node_modules 是独立 derivation（`nix/node_modules.nix`）：源文件集用 fileset 精确圈定 `packages/ + bun.lock + package.json + patches/ + install + .github/TEAM_MEMBERS`（26-38 行，注释解释 install 与 TEAM_MEMBERS 分别被 desktop 的 `cli.rs include_str!` 和 `@opencode-ai/script` 依赖——注意根目录的 `install` 是一个 13.7KB 的 bash 安装脚本**文件**而非目录，`file install` 实证）。哈希按平台四份存 `nix/hashes.json`，`node_modules_updater` derivation 故意用 `fakeHash` 构建失败以暴露正确哈希（flake.nix:66-69 行）。

两处"不匹配"勘误值得钉版：① **bun 的 .bin 链接名与 npm 约定不匹配**——bun 会给 scoped 包的 bin 带斜杠全名（如 `@scope/pkg/bin/x`）建链接，npm 世界只认 basename；`nix/scripts/normalize-bun-binaries.ts:124-130` 的 `normalizeBinName` 用 `lastIndexOf("/")` 切出 basename，`linkBinary`（86-107 行）删旧链重建相对符号链接，48 行打出 rebuilt 计数。`canonicalize-node-modules.ts` 再做一轮规范化保确定性。② **交叉编译哈希不可用**——`.github/workflows/nix-hashes.yml:27-29` 注释明说 bun install 的 `--os/--cpu` 交叉产物与原生安装**不 byte-identical**，所以四平台各配原生 runner（ubuntu×2、macos-intel、macos-latest）真机算哈希，`nix-hashes` workflow 监听 bun.lock/package.json 变更自动重算。

## 五、ACP 适配器：1966 行的编辑器桥

`packages/opencode/src/acp/agent.ts` 精确 **1966 行**（wc -l 实证），基于 `@agentclientprotocol/sdk` 的 `AgentSideConnection`/`ndJsonStream`（`cli/cmd/acp.ts:4,17`）实现 Agent Client Protocol——Zed 编辑器驱动的就是这套。要点：`newSession`（556 行）与 `prompt`（1318 行）是主入口，内部转调 SDK 的 `this.sdk.session.prompt(...)`（1434 行）——**ACP 进程旁起一个 opencode server，再以 v2 SDK 客户端自连**（`acp.ts:31-36` Server.listen 后 createOpencodeClient 指向本机端口）。权限桥接：监听 `permission.asked` 事件（192 行）转成 ACP 的 `requestPermission` 调用（203-209 行），`permissionQueues` Map（149 行）按 sessionID 串行化避免并发弹窗。附件处理里显式认 `zed://` URI（1767-1781 行）：解析 `?path=` 参数转 `pathToFileURL`——**为 Zed 的编辑器内部协议定制的分支**，是"这个适配器主要服务谁"的最直白证据。仓库同时孵化着第二代：`src/acp-next/` 12 个文件共 3178 行（agent/config-option/content/directory/error/event/permission/profile/service/session/tool/usage），`acp.ts` 里两者并存（ACP 与 ACPNext 双 import），与 SDK 篇的 v1/v2 双代同构——这个仓库的代际策略一以贯之。

## 六、specs 群：陈旧引用考古

`specs/` 是三份历史规划，与当前实现的偏差各有讲授价值：

1. **`specs/project.md`** 描绘多项目嵌套路由 `GET /project/:projectID/session`（7-11 行）——而当前 openapi.json（113 路径实测）里 project 线只有 `/project`、`/project/current`、`/project/git/init`、`/project/{projectID}` 四条，session 是**平级路由**（`/session`、`/session/{sessionID}/...`），嵌套方案从未落地或已被推翻。读 spec 时必须拿 openapi.json 对表。
2. **`specs/v2/session.md`** 开篇就是 "Remove Dedicated `session.init` Route"（3 行起）——但 `/session/{sessionID}/init` 至今仍在 113 路径清单里，spec 的"V2 plan"条目是**待办而非事实**。
3. **`specs/v2/todo.md`** 是最生猛的内部便签：带着署名的任务分派（"Rework agent loop - Kit?"、"Rework compaction - Aiden?"、"Plugin API design - James?"），"ok we need to work towards a launch of v2" 的口吻说明这是团队白板快照进错了版本库。Aiden 与第 11 篇 `/Users/aidencline` 路径互证。
4. 对照组是 `specs/v2/instructions.md`：它描述的 `packages/core` 服务形态（Catalog/AccountV2/AgentV2/PluginV2.HookSpec）**真实存在**（`packages/core/src/` 下 catalog.ts/account.ts/agent.ts/plugin.ts 俱在），`specs/storage/effect-sqlite-package.md` 规划的 `packages/effect-drizzle-sqlite` 也已建成（src 下 effect-sqlite/sqlite-core 目录齐备）——spec 群的正确用法是**逐条验证后当历史决策记录读**，而不是当现状文档读。

## 七、新人提示（含批判小结）

- 复现 Docker 镜像：先在 packages/opencode 里跑出 `dist/`，再在同目录 `docker buildx build .`；在仓库根跑必失败（上下文不含 dist）。
- 改依赖后 nix 构建报哈希不匹配是预期：跑 `nix-hashes` workflow 或本地按 `node_modules_updater` 的失败信息回填 `nix/hashes.json`。
- 查 CI 为什么测试被跳过：先看 turbo 缓存键（test.yml:61）是否命中，再看包内测试自身的 skip 逻辑（http-recorder 篇的磁带断代）。
- 读 specs/ 的纪律：任何条目先到 openapi.json / packages/core 找实证，找不到就是历史方案；todo.md 署名是活人，提交信息里还会遇到。
- 总评：构建外围"守卫过剩、文档欠账"——bunfig 双保险与 nix 四平台原生 runner 少见地严谨，而 specs/ 与死提示词同属无人回收的过期资产，反差正是快速迭代产品的典型截面。
