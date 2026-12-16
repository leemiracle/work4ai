# 讲透 devika（stitionai/devika）

> AI 软件工程师 agent（2024 初代"开源 Devin"）：Planner→Researcher→Coder→Runner 流水线 + SvelteKit 五面板 IDE 前端。
> 定位校准：**主线可用；扩展面（experts/RAG/沙箱/浏览器交互）全部占位或断线。**

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-13 | 仓内 `.understand-anything/knowledge-graph.json`（**238n/441e/14 层/14 步 tour**，validator 0 issues 0 warnings，fingerprints 153 文件基线 @80bb343c） |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（8 节，不计空格 5170 字符，29 行号锚全验 0 坏） |
| explain | ✅ 6 篇 | `explain/01-06`（每篇六节结构，不计空格 2005-2038 字符，合计 92 锚全验 0 坏） |

## explain 索引

1. `01-agent-orchestrator.md` — src/agents/agent.py：12 agent 编排核心、三条执行路径、忙等人机协作
2. `02-llm-layer.md` — src/llm/llm.py：七家厂商一个出口、token 计量、线程池伪流式
3. `03-browser-perception.md` — src/browser/：三引擎适配、Playwright 被动浏览、natbot 主动交互（双断线实录）
4. `04-server-entry-socket.md` — devika.py + socket_instance.py：REST/SocketIO 双通道、emit_agent 广播
5. `05-frontend-dataplane.md` — ui/src/lib/：数据平面三件 + 消息组件 + 三个真 bug（isSending/{@html}/契约漂移）
6. `06-state-and-memory.md` — state.py + project.py：状态栈与消息账本、闲置的 knowledge_base

## 源码级勘误精选（全量锚实证，详见 ONBOARDING 第七节）

- **浏览器交互双重断线**：`interaction.py:500` 单参调用 `LLM().inference(prompt)` vs `llm.py:92` 双参签名（TypeError）+ `agent.py:160` `self.base_model` 从未赋值（AttributeError）
- **前后端契约漂移**：`api.js:118` 调 `/api/browser-snapshot`，后端 `devika.py:123` 是 `/api/get-browser-snapshot`（快照按钮永远 404）
- **MessageInput isSending 恒真**：`MessageInput.svelte:54` 条件误写 store 对象（应为 `$isSending`）
- **渲染侧 XSS 面**：发送侧 DOMPurify 消毒、渲染侧 `MessageContainer.svelte:64` 与 `logs/+page.svelte:48/58` 的 `{@html}` 未消毒直插
- **L10 死代码层**：experts 七存根 + `__UNIMPLEMENTED__` 标记、rag.py docstring 存根、sandbox 两零字节文件——全仓零消费
- **搜索只取首条**：`agent.py:106` `get_first_link()`——搜索排序即研究深度上限；knowledge_base 缓存调用被注释停用
- **双拷贝与化石**：根与 docs/ 的 ARCHITECTURE.md 251 行同文；`search.py:65`（注释）与 `search.py:86` 双 DuckDuckGoSearch；`Seperator` 组件名/CSS 变量同拼错
- **安全面**：Runner 裸 subprocess 无白名单/超时（`runner.py:85`）、SocketIO CORS 全开（`socket_instance.py:7`）、settings GET 明文回读 API Keys

## 流水线备注

14/14 批产物（batch-1 双片）→ merge 238n/441e（2 条 docker-compose depends_on 前缀错位悬空边手工回补，修复脚本 `tmp/fix-drops.py`）→ phase4 → 手写 14 层/14 步（156 file 节点全集断言，生成器 `tmp/gen_layers_tour.py`/`tmp/gen_tour.py`）→ finalize 一次过（0 issues）→ ONBOARDING + explain 6 篇。
