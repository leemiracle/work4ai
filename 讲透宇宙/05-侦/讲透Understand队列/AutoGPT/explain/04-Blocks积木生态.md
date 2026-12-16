# 04 · Blocks 积木生态：546 个类定义如何拼出整个平台的能力面

## 一、角色定位：平台的"能力原子层"

Block 是 AutoGPT 平台的原子能力单元：读一行 Google Sheets、调一次 LLM、发一条 Discord 消息，各是一个 Block；图（Graph）是 Block 的编排，执行引擎（篇 03）是图的运行时。图谱把 Blocks 拆成两层：L8 引擎核心（21 文件，`blocks/_base.py` 等基础设施）+ L9 第三方集成（288 文件，**全图最大层**）。生态广度现场可见：`blocks/` 下 **37 个服务商/类别子目录**（airtable/discord/elevenlabs/firecrawl/github/google/notion/telegram/twitter/wolfram……，`ls` 实测）+ 顶层核心 py 文件；类定义面 grep 实测非测试文件里 `class *Block(` 形态 **546 处**（含少量中间抽象基类；注册表收集口径 484）。**平台的心智重量在生态块，不在算法**——L9 一层就占全图文件近五分之一。

## 二、内部结构：基类、门面与注册表三部曲

**基类**在 `blocks/_base.py`（799 行）一字排开：`BlockSchema`（`:172`）及其输入/输出特化 `BlockSchemaInput`/`BlockSchemaOutput`（`:370/:379`）构成 Block 的 IO 契约；`class Block(ABC, Generic[BlockSchemaInputType, BlockSchemaOutputType])`（`:456`）是万物之根，抽象方法 `async def run`（`:561`）+ 便捷包装 `run_once`（`:584`）。799 行里还装着类别枚举、webhook 配置、成本模型——Block 的"身份证、合同、账本"全在一个文件。

**门面陷阱（高频误读）**：`blocks/block.py` **不是基类所在地**——它只有 95 行，装的是 `BlockInstallationBlock`（`block.py:19`）：接收**代码字符串**、动态写盘并注册为新 Block 的"造 Block 的 Block"。文件头三行警告（`block.py:1-3`，本地 WIP 中文版；上游为英文）明言"允许远程代码执行，仅用于开发目的，默认已禁用"。这是平台自举能力的极限形态，也是最大的安全面。

**注册表**在 `blocks/__init__.py`（236 行）：`load_all_blocks()`（`__init__.py:31`，`@cached(ttl_seconds=3600)` 一小时缓存）扫描目录逐个 `importlib.import_module(f".{module}", ...)`（`:79`）触发类定义，再 `_all_subclasses(Block)`（`:83`）收集——类名以 `Base` 结尾的抽象基类被跳过（`:87`）、必须以 `Block` 结尾（`:90`）、认证配置不完整的被过滤。所以"新增一个 Block"的成本低到惊人：在 `blocks/` 下写一个继承 `Block` 的类，import 副作用自动完成注册，零配置。

## 三、外部连接：生态三巨头与 sdk 门面

**最重的生态是 Google Sheets**：`blocks/google/sheets.py` 单文件 **6531 行、36 个 Block 子类**（grep 实测），从 `GoogleSheetsReadBlock`（`sheets.py:257`）到 `GoogleSheetsSetPublicAccessBlock`（`sheets.py:6398`）——一个 OAuth 凭据撑起读/写/格式/权限全家桶，单文件即中型应用。

**模型面**在 `blocks/llm.py`（2386 行）：`LlmModel(str, Enum, metaclass=LlmModelMeta)`（`:155`）用元类 `LlmModelMeta`（`:151`）实现按厂商分组与缺省行为；AST 现场计数枚举成员 **101 个**（OpenAI/Anthropic/Groq/Ollama/OpenRouter 多厂商；正则宽口径 108、图谱口径 105，含别名常量差异——引用前先声明口径）。

**生态尽头是 MCP**：`blocks/mcp/block.py`（259 行）把任意 MCP server 的工具动态生成为 Block，`_auto_lookup_credential`（`block.py:195`，消费于 `:239`）自动匹配已有凭据——第三方集成的终点是"不再为每家写 Block"。

**sdk 门面包**：`backend/sdk/`（5 文件 907 行）是 Block 开发的一站式门面——`sdk/__init__.py`（174 行）自称"Complete re-export of all dependencies needed for block development"（`sdk/__init__.py:1-14`），`from backend.sdk import *` 拿到基类/凭据/webhook/成本全家。其中 `sdk/cost_integration.py`（162 行）专管计费挂钩：`register_provider_costs_for_block()`（`:18`）在注册期为 Block 挂上按用量计费的 `BlockCost` 表，`sync_all_provider_costs()`（`:86`）批量同步（`data/block.py:23` 处被数据层引用），`get_block_costs()`（`:112`）供执行时查询，装饰器风格入口 `cost()`（`:129`）。配套 `sdk/registry.py` 的 `BlockConfiguration`（`:31`）与 `AutoRegistry`（`:49`）、`sdk/provider.py` 的 `Provider`（`:33`）+ `OAuthConfig`（`:24`）、`sdk/builder.py` 的 `ProviderBuilder`（`:27`）——新服务商接入被收敛成声明式配置。

**核心块谱系**：`basic.py:81` 的 `StoreValueBlock` 是"Hello World"级起点（247 行小文件）；`agent.py:33` 的 `AgentExecutorBlock`（251 行）把整个智能体封装成块，与篇 03 的 orchestrator 一起构成递归组合的极致——图里嵌 agent、agent 里再调工具。

## 四、数据流：一个 Block 的运行时剖面

以执行引擎视角：调度器取出 `NodeExecutionEntry` → 从注册表 `get_block`（`__init__.py` 导出，缓存于 `load_all_blocks`）按 `block.id` 拿类 → 实例化 → `execute_node` 验证输入（BlockSchemaInput 校验）→ 解密凭据（integrations 层）→ `await block.run(input_data)` 产出 `BlockOutput` 异步流 → 引擎逐条消费、按 Link 解析下游（篇 03）。计费在调度时发生：`get_block_costs` 查到该 Block 的成本表 → `data/credit.py` 的 `spend_credits` 扣费（篇 06 展开）。dry-run 时这条链的 `run` 被替换为 `simulate_block`——生态块的执行语义完全被引擎接管，Block 自身只见输入输出。

## 五、设计决策：为什么生态长成这样

**import 副作用注册**是双刃剑：零配置接入换来了"import 顺序即注册顺序"的隐式依赖，测试隔离要靠 `enable_example_blocks` 配置开关（`__init__.py:51`）与目录扫描白名单。**_base.py 巨石（799 行）** 而非拆包，保证 Block 作者单一 import 源；代价是任何基类改动波及 546 个类定义。**sdk 门面**是新近演进：把"开发一个 Block 需要的 20 个 import"收敛成 `from backend.sdk import *`，还内嵌 cost_integration 把计费从手工声明变成注册期自动挂钩——生态工程化的方向是"写 Block 的人不需要懂引擎"。**Sheets 6531 行单文件**则是反面教材级的存在：同类合并降低了文件数但形成审查噩梦，36 个类共享凭据逻辑的好处是否抵得过单文件膨胀，是真实工程权衡。

## 六、新人提示

- 找 Block 基类去 `_base.py:456`，别进 `block.py`（那是 RCE 自举块，头注即警告）。
- 数 Block 数量先声明口径：类定义 grep 546 / 注册表收集 484 / 图谱口径又不同——引用必须附方法。
- 写新 Block 的推荐姿势是 `from backend.sdk import *` 起手（`sdk/__init__.py:4` 的官方用法），别直接攒 `blocks._base` 的散装 import。
- 看某服务商有什么能力，直接 `grep -n "^class .*Block(" blocks/<厂商>/` 列类名，比读文档快。
- `blocks/test/` 与 `helpers/` 是测试与公共工具目录，评估生态规模时剔除；twitter 的 DM 两文件整体被注释禁用（需 Pro/Enterprise 计划），别当活实现（`blocks/twitter/direct_message/direct_message_lookup.py:1` 起）。

---
*锚点基线：commit ef477ae4 + 161 本地未提交修改；行号锚全部 grep -n/cat -n/AST 现场核实于 2026-11-21（工作树口径）。*
