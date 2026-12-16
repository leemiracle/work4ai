# 讲透 page-agent（alibaba/page-agent）

> A 层仓（29.6k★）· npm workspaces 七包 monorepo ·「活在网页里的 GUI Agent」：文本 DOM（browser-use 0.5.9 移植血统）+ 自带 LLM + 内置 Panel，可选 Chrome 扩展跨标签页多页任务
> 本地仓：/usr-data/data2/repos/agent-repos/agent-projects/page-agent（commit e27d1fb5）

## 全链状态

| 产物 | 状态 | 位置 |
|---|---|---|
| understand 图谱 | ✅ 431n/695e/14 层/16 步 tour，validator 0 issues 0 warnings，fingerprints 212@e27d1fb5 | 仓内 `.understand-anything/knowledge-graph.json` |
| ONBOARDING | ✅ 5249 字符（不计空格）8 节，行号锚全口径 30+（13 处带路径） | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（01-06） | `explain/` |
| deepwiki | — 不在本轮范围（A 层队列 understand 线） | — |

## 图谱分层速览

L01 仓库根工程骨架(8) · L02 CI/CD 与社区治理(15) · L03 llms 供应商无关 LLM 客户端(10) · L04 page-controller·DOM 感知引擎 browser-use 移植(9) · L05 page-controller·动作执行与视觉反馈(8) · L06 core·ReAct 编排引擎(12) · L07 ui·Panel 悬浮面板(16) · L08 page-agent·三合一组装入口(8) · L09 extension·多页 agent 运行时(11) · L10 extension·入口三世界(12) · L11 extension·UI 组件与数据支撑(20) · L12 extension·构建配置与资源(10) · L13 website·页面与路由(24) · L14 website·组件库与工程(49)

## explain 索引

1. `explain/01-dom-tree-dom序列化引擎.md` — browser-use 0.5.9 d51b6e73 移植现场，30 处 @edit
2. `explain/02-PageAgentCore-ReAct编排引擎.md` — ReAct 循环/宏工具打包/双信息流
3. `explain/03-PageController-动作执行与兼容层.md` — 五类异步动作/React·antd 兼容/执行遮罩
4. `explain/04-MultiPageAgent-跨标签页编排.md` — TabsController+RemotePageController 三件套+心跳兜底
5. `explain/05-扩展入口三世界与sidepanel.md` — background/content/main-world 桥+React sidepanel
6. `explain/06-PageAgent与Panel-npm形态.md` — 三合一组装/IIFE 演示/vanilla Panel/官网 live demo

## 关键勘误（源码实证，写作时钉版）

- **website 路由库是 wouter 不是 react-router**（router.tsx:2 `import { Route, Switch, useLocation } from 'wouter'`；package.json 依赖 wouter ^3.9.0）——批分析摘要曾误记。
- **dom_tree/index.js 的 @edit 总计 30 处**：头部清单 13 条 + 正文标记 17 处（「16 处」说法按正文口径近似，准确数为 grep -c 30）。
- **fixAntdSelect 是空壳**：patches/antd.ts 遍历逻辑被注释，antd Select 类组件抓不准是已知现状非 bug。
- **Panel.ts 无 shadow DOM**：全文件无 attachShadow；隔离机制实为 CSS Modules 哈希类名+顶层 z-index+`data-browser-use-ignore`/`data-page-agent-ignore` 属性（Panel.ts:371-376，后者防 agent 自指操作自己的面板）——「shadow 隔离」说法（含批摘要）被源码实证推翻。
- **actions.ts 输入不是逐字符**：inputTextElement 用原型链原生 value setter 一次性整段赋值+合成 input 事件（actions.ts:92-102、:178-185），React 兼容实质是绕过 React 的 setter 劫持——「逐字符输入」说法（含批摘要）被源码实证推翻。
- **演示模型两端不同**：官网 flash（website/src/constants.ts DEMO_MODEL='qwen3.5-flash'）vs 扩展 plus（extension/src/agent/constants.ts）。
- 悬空边 2 条（PageAgentCore.ts→system_prompt.md、MultiPageAgent.ts→system_prompt.md）系 file:/document: 前缀错位，已改写端点回补，终态零悬空。

## 复跑

```bash
python3 /home/lwz/.agents/skills/understand/merge-batch-graphs.py <repo_root>
python3 ~/ai/pipeline-bin/understand/phase4_prep.py <repo_root>
# 手写 layers.json / tour.json（.understand-anything/intermediate/）
python3 ~/ai/pipeline-bin/understand/finalize_graph.py <repo_root>
```

2026-11-18 · understand A 层队列 #197 收官
