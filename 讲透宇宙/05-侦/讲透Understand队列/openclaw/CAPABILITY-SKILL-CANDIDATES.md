# openclaw 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。CAPABILITY.md 是完整五类 25 条底账。

## 9/10 直列

### 1. fail-closed 能力树合同闸（源自 d1）
- **完整配方**：上游能力目录（`/v1/models`）→ 本地合同谓词表（每模型形态一条轴）→ 逐轴对账（`advertised !== undefined && advertised === check.matches(ref)`）→ 任一不一致或能力树不可读即隐藏该模型（不报错、只隐身）。禁用替代方案：模型家族 allowlist（会腐烂，上游发新模型就得改代码）。
- **为什么 9/10**：openclaw 用 64 行（live-model-contract-gate.ts 全文件）解决了所有 provider 接入方都会遇到的前向兼容难题——"上游目录变了，我这套塑形逻辑认不认"；动机链完整（不认识的模型→pre-4.6 塑形→每个请求 400→产品面上出现必死选项），fail-closed 语义明确（能力树不可读=拒绝，不是放行）。接任何模型 API/插件生态都能直接套。
- **落点**：agent-development skill 新增"provider 前向兼容"节，或 api skill 的模型接入检查单；与 deepseek-agent-design 的能力探测条目互引。

### 2. fd3 凭据传输配方（源自 a7）
- **完整配方**：密钥装 `secretInput: {fd: 3}` → env 只放描述符编号字符串（`CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR: "3"`）→ 子进程读 fd 拿明文 → 模块级 `randomBytes(32)` 对密钥做 HMAC 指纹防串换 → createData 惰性取数+destroyed 后拒绝复用 → cleanup `source.fill(0)` 销毁。明文全程不进 env、不进 argv。
- **为什么 9/10**：env 是全进程可读的公告板（/proc/PID/environ、子进程自动继承泄漏链），argv 直接入 ps；fd 传递是唯一让明文生命周期完全收敛在内存 Buffer 的姿势。HMAC 指纹防的是"传错了数据"这类静默错配，零填充销毁防内存驻留——三件套缺一不可，且有 288 行真实生产实证。
- **落点**：并入 mcp-builder/工具执行安全节，或 security-auditor 的工作检查单；agent 起子进程传凭据（MCP server、CLI wrapper）是直接消费场景。

### 3. 闭集词表+编译期穷尽治理（源自 a2）
- **完整配方**：跨传输动作词表核心独占闭集（数组常量+类型由数组推导）→ 头注释明写"runtime registration is intentionally unsupported"（新增走 core PR）→ 每动作的权限/属性声明用 `satisfies Record<ActionName, ...>` 强制穷尽 → 漏声明=编译失败（把运行时漏洞变编译错误）。取舍要显式：闭集的代价（PR 门槛）换全网一致渲染（任何传输渲染任何动作，零版本协商）。
- **为什么 9/10**：插件生态词表治理的完整决策框架——什么时候开放注册、什么时候闭集、闭集后怎么防"新增条目漏声明"；`satisfies Record` 这个编译期穷尽技巧单独就值回票价（TS 5+ 通用）。
- **落点**：agent-development（插件生态治理节）+ mcp-builder（工具名/权限名治理）双落点；写任何带插件系统的新仓时直接引用。

### 4. TS 仓 import 重扫配方：Compiler API AST+NodeNext 映射（源自 c1+c2）
- **完整配方**：① 不信 scanner——TS monorepo 的 importMap 会系统性全空（本仓 967 文件仅 1 边实证），改用 TypeScript Compiler API（ts.createSourceFile+遍历 ImportDeclaration/ExportDeclaration）做 AST 级提取；② 收尾必须做 NodeNext 后缀映射——import 语句写 `.js`、目标文件是 `.ts`，不映射则全量假 unresolved（本仓 238 条）；③ 巨型 `export const xxxHandlers` 分派表（fn=0）不拆函数节点，方法键 grep 锚定记 languageNotes。
- **为什么 9/10**：understand 流水线每个 TS 仓的吞吐质量决定性条款（与 C/C++ tree-sitter 盲区七类清单同位的 TS 特例）；不映射后缀的假 unresolved 会污染整张图谱的边可信度。
- **落点**：升级 pipeline-bin DISPATCH-TEMPLATE.md 的 TS 特例占位符（对齐 UCCL 轮 C/C++ 特例先例）。

## 8/10 观察（未达直列，留档）

- **代际排辈+IfCurrent 双门**（a4+a5）：配方完整、防 ABA 语义清晰，但属"通用并发工程常识的精装版"，单列 skill 增量有限；已在武器库，遇到第二个强实证仓再升格。
- **双计数器防并发超帽**（a9）：一句话可说清（预约槽位与物理 spawn 分开记账），放武器库够用，无需完整 skill 承载。
- **副作用重试语义组合**（d2+d3）："终末收据失败保留前置意图"+"投递前可见发送证据"合起来是 at-least-once 投递安全学，但两条都偏单点纪律；等消息基础设施类第二个仓实证后可合并升格"投递安全"skill。
- **dedupe 所有权语义**（b5）：一句话头注释纪律（"dedupe 只为幂等回放保留响应载荷"），武器库级，配 inflight 合并顺序（持久先于进程内）已够用。

## 汇报线

四条 9/10 候选的落地动作已列（两条仓内资产升格、两条流水线模板条款）；CAPABILITY.md 是完整五类 25 条底账。
