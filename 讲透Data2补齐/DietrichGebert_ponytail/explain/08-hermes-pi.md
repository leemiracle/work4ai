# 08 · Hermes Python 入口与 pi 扩展：两个非 Claude 宿主的程序化落点

> 锚定范围：`__init__.py`（仓根，229 行）、`plugin.yaml`、`pi-extension/`（index.js 254 行、package.json、test/ 两测试件）、`tests/hermes-plugin.test.js`、`.github/copilot-instructions.md`

## 一、角色定位

ponytail 的大多数宿主只吃「规则文本」（07 篇拷贝族）或 manifest（plugin.json 们），但 Hermes 与 pi 两个宿主提供程序化插件 API，于是仓库有两处真正的代码级入口。

**`__init__.py` 是全仓最有迷惑性的文件**：躺在仓根、名字是 Python 包标记——按惯例这该是个空壳。实际它是 229 行的完整 Hermes 插件，被 `plugin.yaml`（L4 version 5.3.3）声明为宿主入口：注册六个技能、挂两个生命周期钩子、实现六条 slash 命令。`tests/hermes-plugin.test.js` L2-4 注释钉死："Hermes support is a real plugin, not just copied rules"——仓根必须能被 `hermes plugins install owner/repo` 直接安装。图谱将其判为 file 节点并提取 10 个函数节点，实际共 14 个 def——最小的 4 个工具函数（`_normalize_runtime_mode` L28、`_config_dir` L35、`_strip_frontmatter` L57、`_skill_prompt` L138）折叠进文件级语义。「非包空壳」是读懂本仓的第一个反直觉点。

**`pi-extension/` 是 pi 宿主（及兼容其协议的 OMP）的扩展子包**，四文件：index.js（254 行本体）、package.json（8 行 dev 清单，唯一 script 是 `node --test`）、test/extension.test.js（367 行 18 用例集成测试）、test/helpers.test.js（179 行 12 用例单测）。它走「转发共享内核」路线——不复制逻辑，只把 `hooks/` 共享模块桥接给 pi 扩展 API。

## 二、内部结构

**`__init__.py` 三层结构**：

- *模式层*（L11-54）：`RUNTIME_MODES={"off","lite","full","ultra"}` 四档（L11-12）；`_default_mode()`（L43-54）三级解析链——`PONYTAIL_DEFAULT_MODE` 环境变量 > 配置文件 `defaultMode`（三平台路径由 `_config_dir()` L35-40 决定，`utf-8-sig` 容错 BOM）> 兜底 full；非法值静默回退。
- *注入层*（L57-135）：`_filter_skill_body_for_mode()`（L61-86）按档位过滤 SKILL.md 正文——剥 frontmatter 后逐行匹配表格 `**lite/full**` 标签与带引值的 `- lite: "…"` 示例标签，丢弃非当前档的行；L74-78 注释解释引值要求（不带引号的普通 bullet 会被误删，#571 修复与 JS 侧镜像），L64-66 钉死 `re.split` 而非 `splitlines`（保留尾换行对齐 JS）。`_fallback_instructions()`（L89-99）在读取失败时给内嵌浓缩守则。核心出口 `build_injected_context()`（L102-111）：off 返回空串，正常返回 `PONYTAIL MODE ACTIVE — level: {mode}` 加过滤正文。`_pre_llm_call()`（L114-135）是缓存稳定重放关键：倒扫历史 `api_content` 找最近一次 `PONYTAIL MODE` 标记（L130 正则同时匹配 ACTIVE 与 OFF），仅当档位变化或被压缩移除时重注入——L118-120 注释说明 off 也要注入：早前回合的规则集每轮回放，`/ponytail off` 回复只给用户不给模型。
- *命令层*（L138-229）：`rewrite_gateway_command()`（L160-171）挂 `pre_gateway_dispatch`，把网关 slash 命令改写为「加载并遵循 Hermes 技能 `ponytail:<command>`」的普通提示词；`_slash_access_denied()`（L147-157）探测鉴权钩子，checker 抛异常按拒绝处理（fail-closed）。`_handle_mode_command()`（L174-188）实现模式切换——裸命令在已开时报档位、关时开到默认档（#639）。`register()`（L206-229）是注册入口：扫 `skills/` 逐个注册技能、挂两钩子、注册 `/ponytail` 与五个技能命令（`_make_skill_command_handler` L191-203 生成闭包，优先 `inject_message`、失败降级返回文本）。

**`pi-extension/index.js` 的同构结构**：L1-15 用 `createRequire` 把 ESM 入口桥接回 CJS 共享模块——ESM/CJS 双栖；L17-19 re-export 别名（`readDefaultMode = getDefaultMode`）让 pi 生态命名与内部模块解耦。三个纯函数导出：`completePonytailArgs()`（L26-30，补全项必须是完整命令，pi 按 Enter 即提交）、`resolveSessionMode()`（L32-45，倒序找 `customType==="ponytail-mode"` 的最近持久化档位）、`parsePonytailCommand()`（L47-69，命令解析）。默认导出 `ponytailExtension()`（L73-254）是扩展工厂：状态栏（L81-99，档位图标 🌿⚡🔥，#324 隐藏指示器但保持规则激活）、`setMode`（L101-109，`pi.appendEntry` 持久化）、六命令注册（L127-186）、输入去激活（L188-195）、会话恢复三事件（L203-218，L212-213 钉死 Pi 与 OMP 事件名差异）、`before_agent_start` 注入（L230-253，结构化 sections 优先 #953 → OMP 数组 parts #776 → 兜底拼接，L249-251 防 "undefined" 前缀 #439/#440）。

## 三、外部连接

图谱边把两个入口的依赖关系画得很干净：

- `file:__init__.py` → `document:skills/ponytail/SKILL.md`（depends_on）：Python 侧唯一仓内数据依赖；全 stdlib 无项目内 import，batchImportData 为空属正确。
- `file:pi-extension/index.js` → `hooks/ponytail-config.js` + `hooks/ponytail-instructions.js`（imports 双边）：跨目录 CJS 桥接；`ponytailExtension` 向 `getDefaultMode`/`writeDefaultMode` 发 calls 边。
- 两个测试件 → index.js（tested_by 双边），四函数被 contains+exports 双标记；`docs/agent-portability.md` → `__init__.py`（documents 边）记为 Hermes 适配事实。
- `.github/copilot-instructions.md` 是 AGENTS.md 的逐字规则副本（md5 `a7bdf895` 与其余四份裸拷贝一致，07 篇已证）——它虽在 `.github/` 下，本质属于规则拷贝族而非程序化入口，恰好构成「Copilot 走文本、Hermes/pi 走代码」的对照。
- `tests/hermes-plugin.test.js`（14 用例）从 Node 端 `spawnSync` 拉起 Python 实测 `__init__.py`：L23-30 探测 Windows Store 假 python3 后回落 `python`；L34-42 夹具用 mkdtemp 隔离开发者自己的配置与 `PONYTAIL_DEFAULT_MODE` 污染。

## 四、数据流

Hermes 一次会话的规则数据流：启动 → `register()` 注册技能/钩子/命令 → 每轮 LLM 调用前触发 `_pre_llm_call` → 倒扫 `api_content` 找最近模式标记 → 档位未变且未丢则返回 None（不注入，保缓存稳定）→ 否则 `build_injected_context` 读 SKILL.md 过滤注入。用户敲 `/ponytail ultra` → `_handle_mode_command` 写 `_current_mode` → 下一轮检测到档位变化重注入。

pi 侧数据流多一条持久化支线：`/ponytail lite` → `setMode` → `pi.appendEntry("ponytail-mode")` 写会话树；会话 fork/resume/switch 时 `restoreSessionMode`（L197-201）倒序解析回档位；`/ponytail default full` 走 `writeDefaultMode` 写配置，L143-145 处理 env 覆盖优先于文件保存的提示语义。

## 五、设计决策

**#377：review 是会话级，不可设默认。** `parsePonytailCommand` L62 注释钉死："a default must be a runtime level; review is session-only (#377)"——`/ponytail default` 只接受 `RUNTIME_MODES` 内的值，review 档被拒。设计逻辑：review 是高强度审查模式，做成默认会让每个会话背上审查成本；会话内显式开启、结束自然失效才是安全语义。helpers.test.js 含 #377 回归用例。

**Python/JS 双实现的对账。** 同一套档位过滤逻辑在 `__init__.py` 与 `hooks/ponytail-instructions.js` 各一份（#571 两侧同步），刻意不 DRY：Hermes 是 Python 宿主无法 require JS。两份实现靠测试锚定——hermes-plugin.test.js L16 直接 import JS 侧 `filterSkillBodyForMode` 交叉验证。

**状态栏的防御深度。** `syncStatus` 对 theme 代理抛异常（L87-89）、`before_agent_start` 对 null systemPrompt（#439/#440）、OMP 数组 parts（#776）各设防护——扩展跑在别人的 UI/生命周期里，宿主碎片化只能逐 issue 打补丁，行号即补丁账本。

**pi-extension 不自带逻辑。** 四文件没有一行独立实现，全部转发 `hooks/` 共享内核——与 `.opencode/plugins/ponytail.mjs` 同属「一包多宿主」：规则单源，适配层只做 API 翻译。

## 六、新人提示

1. 看到 `__init__.py` 别按 Python 包本能跳过——它是 Hermes 入口正本；改档位体系时三处同步：`__init__.py` L12、`hooks/ponytail-config.js`、SKILL.md 档位表格。
2. 调 pi 扩展用 `cd pi-extension && npm test`，18+12 用例覆盖 #324/#377/#639/#439/#776/#953 全部行为锚；`createPiHarness` 可脱离真实 pi 复现注入链。
3. `_pre_llm_call` 的缓存语义极易改坏：多注入一次破坏 prompt 前缀稳定，改 L122-132 倒扫逻辑前先读 L118-124 注释。
4. Windows 跑 hermes 测试若 python3 是 Store 假桩，测试已做回落（L23-30），但本地复现要确认 `python` 在 PATH。
5. `.github/copilot-instructions.md` 改一字必须同步其余六份拷贝与 AGENTS.md（07 篇守卫把关），它常被误认成「GitHub 专属配置」。
