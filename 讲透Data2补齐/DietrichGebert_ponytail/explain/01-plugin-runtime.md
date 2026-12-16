# 01 OpenCode 插件运行时：ponytail.mjs + config.js + index.js

> 锚说明：本文短名锚 `ponytail.mjs` = `.opencode/plugins/ponytail.mjs`（206 行），`index.js` = `.opencode/plugins/index.js`（4 行，勿与 `pi-extension/index.js` 混淆），`config.js` = `hooks/ponytail-config.js`（175 行），`frontmatter.cjs` = `.opencode/plugins/ponytail-frontmatter.cjs`（63 行）。全部行号源码核实。

## 角色定位

这三个文件构成 ponytail 在 **OpenCode 宿主**上的运行时入口。ponytail 是一个多宿主 CLI 插件（npm 包 `@dietrichgebert/ponytail`，193k★），同一套规则集要跑在 Claude Code、Codex、Copilot、Cursor、Qoder、pi、OpenCode 等十几个宿主上；OpenCode 这条线的设计命题是：**用一个插件文件同时服务 OpenCode V1 与 V2 两代插件 API**，且不复制任何规则文本。

ponytail.mjs 是唯一的插件定义模块——文件头注释（ponytail.mjs:2-7）明说它的三个职责：把 ponytail 规则集按当前强度注入每个会话的系统提示、持久化 `/ponytail` 模式切换、注册命令与技能。关键一句是 "Reuses the shared instruction builder so Claude Code, Codex, pi, and OpenCode all read one source of truth"——OpenCode 插件本体不含规则，规则正本在 `skills/ponytail/SKILL.md`，由共享内核 `hooks/ponytail-instructions.js` 过滤生成。

config.js 则是全仓共用的配置解析器（见 03 篇），被本入口以 CJS 方式跨模块系统调用。index.js 只有 4 行，是 OpenCode 2 的自动加载垫片。

## 内部结构

**ESM/CJS 双栖桥接**是第一个结构要点。ponytail.mjs 是 ESM（顶部 `import` node:module/fs/os/path/url，ponytail.mjs:15-19），但它依赖的三个模块全是 CommonJS。桥梁在 ponytail.mjs:24：`const require = createRequire(import.meta.url)`，随后 ponytail.mjs:25-27 用这个 `require` 加载 instructions、config、frontmatter 三个 CJS 包。`__dirname` 的等价物用 `path.dirname(fileURLToPath(import.meta.url))` 手工重建（ponytail.mjs:21）。这是"外壳新语法、内核旧生态"的典型兼容姿势——npm 发布物里 hooks/ 目录整体保持 CJS，供 Claude hook 子进程直接 `node` 执行；OpenCode 插件只需一层桥。

**状态文件**是第二个要点。OpenCode 没有 Claude Code 那样的 `CLAUDE_CONFIG_DIR` flag 约定，于是插件把活动模式写到 `$XDG_CONFIG_HOME/opencode/.ponytail-active`（ponytail.mjs:31-35）。注释强调 "Shared with the V1 path, so a level set under either API is read by both"——V2 的 `setup` 和 V1 的 `server` 读写同一个文件，用户在任一 API 下切的档位两边都认。

围绕它有三个小函数：

- `readMode()`（ponytail.mjs:37-44）：读标志文件并 `normalizeMode`，注释点名 review 是一次性命令永不当档位（#736），旧的持久化 review 值在这里被吞掉回退默认。
- `writeMode()`（ponytail.mjs:46-49）：mkdir + 写文件。
- `persistMode(args)`（ponytail.mjs:55-70）：解析 `/ponytail` 参数串。三条分支：`default <level>` 走 config.js 的 `writeDefaultMode`（持久进 config.json）；裸 `/ponytail` 在已开启时保持档位仅回显（#639），关闭态则按默认档开启；未知档位不动作。ponytail.mjs:52-54 的注释坦承写入时机是"下一轮注入前生效，不是本轮"——够用，若将来需要同轮切换再换同步存储。

**V2 setup 流程**（ponytail.mjs:123-164）分三步：

1. `readSkills()`（ponytail.mjs:90-110）扫 `skills/` 目录，每个子目录的 SKILL.md 经 `parseSkillFile` 解析出 name/description/body，`id` 取目录名。
2. `readCommands()`（ponytail.mjs:75-88）扫 `.opencode/command/*.md`，frontmatter 取 description、正文即模板。
3. 注册：`ctx.skill.transform` 逐个 `editor.add(skill)`（ponytail.mjs:127-129）；`ctx.command.transform` 为每条命令包装 `execute`（ponytail.mjs:131-151）——`ponytail` 命令先 `persistMode(prompt.text)`，再用 `withArguments` 把用户输入拼进模板后经 `ctx.session.prompt` 重发。两个 reader 都以 `.filter(Boolean)` 收尾（ponytail.mjs:84、ponytail.mjs:106），把解析失败（无 frontmatter、无目录）的平凡失败项静默滤掉——命令目录缺一个文件不会炸插件加载。

注入本体在 `addRuleset`（ponytail.mjs:157-161）：读档位，`off` 直接返回，否则 `event.system.push` 一段 text。它被挂到两个钩子上（ponytail.mjs:162-163）：`context` 与 `compaction`——注释（ponytail.mjs:154-156）解释了为何缺一不可：摘要压缩走自己的事件，不挂 `compaction` 的话压缩请求会丢规则集并击穿 provider prompt cache。

**V1 server 流程**（ponytail.mjs:167-205）返回一个钩子对象，覆盖同样三件事：`config` 钩子（ponytail.mjs:174-186）把命令模板塞进 `config.command` 并把 `skills/` 绝对路径追加进 `config.skills.paths`；`experimental.chat.system.transform`（ponytail.mjs:188-197）把规则集追加到 system 数组末元素；`command.execute.before`（ponytail.mjs:199-203）拦截 `/ponytail` 调 persistMode。V1 还带一个 best-effort 日志通道 `client.app.log`（ponytail.mjs:168-170），全 try/catch 包裹。

**frontmatter.cjs 的存在理由**写在它自己的头注释（frontmatter.cjs:5-11）：OpenCode 的 legacy 插件加载器把插件模块导出的**每一个函数**都当插件调用，解析器作为导出暴露时被塞了插件上下文对象当参数，抛 "path must be a string or a file descriptor"。把解析器抽到独立模块，让 ponytail.mjs 顶层只剩一个插件形状的导出。解析器本身只支持平铺 frontmatter（frontmatter.cjs:26-45），`>` 折叠块与 `|` 保留块手工处理，CRLF 容错在正则里（frontmatter.cjs:17）。

**config.js 的 16 符号**（config.js:158-175）分三组：三个常量 `DEFAULT_MODE`/`VALID_MODES`/`RUNTIME_MODES`（config.js:16-18，'full' 默认，review 只在 VALID 不在 RUNTIME）；模式判定 `normalizeMode`/`normalizeConfigMode`/`normalizePersistedMode`/`isDeactivationCommand`/`isShellSafe`；配置读写 `getDefaultMode`/`getConfigDir`/`getConfigPath`/`getClaudeDir`/`getQoderDir`/`getHideStatus`/`getQuietStartup`/`writeDefaultMode`。默认档解析三级瀑布：env `PONYTAIL_DEFAULT_MODE` → config.json `defaultMode` → 'full'（config.js:80-105），三处读文件都剥 UTF-8 BOM（config.js:94）。

**index.js**（4 行）解决 OpenCode 2 的加载怪癖：它自动加载 `.opencode/plugins/index.js` 却不读旁边的 ponytail.mjs，于是 `export { default } from './ponytail.mjs'`（index.js:4）做一行转发；注释（index.js:1-3）说明 npm 消费者永远看不到这个文件——package.json 的 main/exports 双出口都指向 ponytail.mjs（见 02 篇）。

## 外部连接

- **上游依赖**：`hooks/ponytail-instructions.js`（规则生成）、`hooks/ponytail-config.js`（配置）、`frontmatter.cjs`（解析）——前两者同时被 Claude/Codex hooks 复用，是共享内核成员。
- **数据依赖**：读 `.opencode/command/*.md`（6 个命令载体，见 06 篇）与 `skills/*/SKILL.md`（6 技能正本）。
- **状态外露**：`.ponytail-active` 标志文件位于 OpenCode 配置目录，与 statusline 无关（OpenCode 无 statusline 契约）。
- **宿主接口**：OpenCode V2 的 `ctx.skill/command.transform`、`ctx.session.hook/prompt`；V1 的 `config`、`experimental.chat.system.transform`、`command.execute.before`。
- **安装接线**：opencode.json 里 `{"plugins": ["@dietrichgebert/ponytail"]}`（ponytail.mjs:9-10 注释给出用法）。

## 数据流

一次 OpenCode 会话的完整生命周期：

1. **加载**：OpenCode 2 读 index.js 转发到 default export；V2 宿主调 `setup(ctx)`，V1 宿主调 `server({client})`。
2. **注册**：两代 API 各自把 6 命令 + 6 技能挂进宿主（V1 的技能注册是路径登记，宿主自己扫 SKILL.md）。
3. **每轮注入**：`context` 事件触发 `addRuleset` → `readMode()` 读标志文件 → `getPonytailInstructions(mode)` 经共享内核从 SKILL.md 过滤出该档规则 → push 进 system。`compaction` 事件走同一函数保压缩不丢规则。
4. **模式切换**：用户敲 `/ponytail ultra` → V2 在 `execute` 里 `persistMode`（ponytail.mjs:137）/ V1 在 `command.execute.before` 里（ponytail.mjs:201）→ `writeMode` 落盘 → 下一轮 `addRuleset` 读到新档。
5. **默认档持久化**：`/ponytail default lite` → `writeDefaultMode`（config.js:141-156）写 `~/.config/ponytail/config.json`，跨会话生效。

## 设计决策

- **单导出双 API**：不做两个入口文件，靠 JS 对象同时带 `id`+`setup` 与 `server` 方法让两代宿主各取所需（ponytail.mjs:12-13 注释），维护面减半。
- **规则零拷贝**：插件内不存任何规则文本，注入永远现场从 SKILL.md 过滤——六技能/多宿主只有一份正本（这是全仓铁律，check-rule-copies.js 在 CI 里守护）。
- **状态写盘而非内存**：模式经文件持久化，进程重启、双会话并发都自然工作；代价是同轮切换不生效，作者明确标注了这个取舍（ponytail.mjs:52-54）。
- **push 而非改写**：V2 注释（ponytail.mjs:153-155）点明 V2 的 system 是"域所有者共管"的数组，追加自己的段而不是改写别家尾巴——V1 反而是改写末元素拼接（ponytail.mjs:193），两代语义不同所以写法不同。
- **解析器隔离**：frontmatter.cjs 的抽离是对宿主缺陷的精准绕行，而不是架构洁癖（frontmatter.cjs:5-11）。
- **不引 YAML 依赖**：frontmatter 平铺够用，嵌套 key 不解释，注释留了升级路径"真需要时换真 YAML 解析器"（frontmatter.cjs:23-25）。

## 新人提示

- 改规则文本**永远改 SKILL.md**，不要碰 ponytail.mjs；改完跑 `node scripts/check-rule-copies.js` 确认 AGENTS.md 等拷贝没漂移。
- `$ARGUMENTS` 是 OpenCode 命令模板的占位符；`withArguments`（ponytail.mjs:114-118）还兜底"模板没写占位符就追加"，两条路径都要测。
- V2 加了新命令文件后记得 `.opencode/command/` 放的是 md、`commands/` 放的是 toml，二者正文必须逐字同源（tests/commands.test.js 守护）。
- 调 V1/V2 差异问题时先确认宿主版本：`config` 钩子只在 V1 存在，V2 注释（ponytail.mjs:72-74）解释了为什么命令改由 transform 注册。
- `normalizeMode` 只认 off/lite/full/ultra 四个运行档；review 走 INDEPENDENT_MODES 独立分支（instructions.js:8），想加新档位要同时动 config.js 的两个常量数组和 instructions 的过滤逻辑。
