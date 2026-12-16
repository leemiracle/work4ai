# 03 · uipro-cli 安装器全链（cli/src TypeScript 工具链）

## 1. 角色定位
`cli/` 是这个 skill 仓的**发行渠道**：skill 本体（CSV 数据+BM25 检索脚本+SKILL.md 模板）住在 `src/ui-ux-pro-max/`，cli 把它打包成 npm 包 `uipro-cli`，一条 `uipro init` 把 skill 装进 18 个 AI 编码助手的约定目录（`.claude/skills/`、`.github/prompts/` 等）。README.md:269 与 cli/README.md:8 推荐的安装路径是 `npm install -g uipro-cli` 后执行 `uipro init`（非 npx 一次性调用）。整链 TypeScript+ESM，commander 提供骨架，构建用 Bun（package.json:14），发布物只含 `dist` 与 `assets`（package.json:9-12）。

## 2. 内部结构

入口 `cli/src/index.ts`（83 行）是纯装配层：L3 `import { Command } from 'commander'`，L18 `new Command()`，L20-23 设 name/description/version（版本从 L16 动态读 package.json）。四命令注册：init（L25-44）、versions（L46-49）、update（L51-64）、uninstall（L66-81），L83 `parse()` 收尾。init 选项 L28-31：`--ai`（18 平台枚举+all）、`--force`、`--offline`、`--global`（装到 `~/`）。

核心逻辑在 `cli/src/commands/init.ts`（216 行），L22 锚定 `ASSETS_DIR = join(__dirname, '..', 'assets')`。安装两条互斥路径由 L160 `options.legacy` 分岔：**legacy 路径**（L36-95 `tryGitHubInstall`：L45 `getLatestRelease()` → L46 `getAssetUrl()` 找 zip 资产 → L56 下载 → L59 解压落位；L75/L80 限流/下载错误 return null，L174-177 回退 `copyFolders(ASSETS_DIR, cwd, aiType)` 即 bundled 模式）；**默认路径**是 L100-115 `templateInstall` → L181 模板生成。

`cli/src/utils/template.ts`（243 行）是平台模板引擎：L30-49 `AI_TO_PLATFORM` 维护 18 个 AIType→平台配置名映射；L63-72 `loadPlatformConfig` 读 `assets/templates/platforms/<name>.json`（L10-27 `PlatformConfig` 定义 root/skillPath/filename/frontmatter）；L123-157 `renderSkillFile` 做 L141-145 五个占位符替换（TITLE/DESCRIPTION/SCRIPT_PATH 等），L148-154 全局模式把 `python3 skills/` 重写为 `~/root/skills/` 绝对路径；L187-218 `generatePlatformFiles` 建目录、写 SKILL.md、L215 把 data+scripts 整体拷进 skill 目录（自包含安装）。

支撑件：`github.ts` L22-32 `checkRateLimit` 用 `x-ratelimit-remaining` 头识别 403 限流并报出重置时刻，L90-104 `getAssetUrl` 无 zip 资产时回退自动归档 URL；`detect.ts` L10-77 `detectAIType` 探测 `.claude`/`.cursor` 等 18 个标记目录（L70-74：检出 1 个→它，多个→all）；`types/index.ts` 被 7 个文件引用（L1 `AIType`、L44 `AI_TYPES`、L49-68 `AI_FOLDERS`）；`extract.ts` L35-88 `copyFolders` 按 `AI_FOLDERS` 拷贝并过滤 `settings.local.json`（L11）。

## 3. 外部连接

cli/src 对仓内唯一的静态依赖是 **cli/assets**（54 文件镜像层，另篇详述）：template.ts L8 与 init.ts L22 各自计算 `ASSETS_DIR` 而非共享常量。init 消费 assets 三个面：模板引擎读 `templates/platforms/*.json`+`templates/base/*.md`（template.ts:69/96）、自包含安装拷 `data/`+`scripts/`（template.ts:163-164）、legacy 回退整目录拷贝（init.ts:176）。仓外依赖：github.ts L4-5 硬编码 `nextlevelbuilder/ui-ux-pro-max-skill` 打 api.github.com；update.ts L25-28 复用 `initCommand({force:true})`。

## 4. 数据流

输入：用户 CWD+命令行选项。`init` 无 `--ai` 时先走 detect.ts 探测（init.ts:124），再 prompts 交互选择（L130-139）。输出：assets 的 base 模板+平台 JSON 渲染成 SKILL.md，连同 data/scripts 整目录写入 `<cwd 或 ~>/<root>/<skillPath>/`（template.ts:199-211），终端打安装摘要（init.ts:185-198）。versions（versions.ts:10）只读不写；uninstall 按 `AI_FOLDERS` 反删 `<folder>/skills/ui-ux-pro-max`（uninstall.ts:25）。

## 5. 设计决策

三层降级设计（GitHub release → bundled assets → 模板生成）本意是网络无关的高可用分发，但**当前 CLI 里前两层实际不可达**：`legacy` 只存在于 `InitOptions`（init.ts:28），index.ts 的 option 注册（L28-31）没暴露 `--legacy`，L160 分支从命令行永远为 false——GitHub 下载与 bundled 拷贝成了仅供编程调用的死路径，连带 `--offline`（仅在 L165 legacy 分支内检查）在默认路径下是 no-op。其余批判点：versions.ts:34 提示 `uipro init --version <tag>`，但 init 没注册该选项（死提示）；update.ts:18 查最新 release 仅为打印版本号，实际装的是 CLI 打包时点的内置模板；detect.ts:25 把 `.github` 当 Copilot 标记，误报率天然高；限流时 L75-77 静默降级只 spinner.warn 一行。正面决策：模板生成摆脱 zip（每平台一个声明式 JSON，新增平台零代码）、`AI_FOLDERS` 单表驱动安装卸载对称。

## 6. 新人提示

- 读代码从 index.ts L25 的 init action 进 init.ts:117 `initCommand`，别被 L36 `tryGitHubInstall` 误导——默认安装不走它。
- 改平台安装行为改 `assets/templates/platforms/*.json` 而非 TS 代码（占位符清单 template.ts:141-145）；调试用 `bun run src/index.ts`（package.json:15）免构建。
- `AI_TYPES`（types/index.ts:44）与 `AI_TO_PLATFORM`（template.ts:30）是两份 18 平台清单，新增 AI 助手还要加 detect.ts 探测与描述函数——共四处清单，漏一处就「校验通过但加载抛 Unknown AI type」。
- uninstall 只删 `<folder>/skills/ui-ux-pro-max` 子目录（uninstall.ts:25）；Copilot 的文件在 `.github/prompts/` 而非 skills/ 下，动手前先核对 folderStructure。
