# 03 PageController — 动作执行与兼容层

## 一、角色定位

`packages/page-controller/src/PageController.ts`（425 行）是 page-agent 的手：向下管理 DOM 状态（可交互元素索引、simplifiedHTML），向上给 PageAgentCore 提供 observe（getBrowserState）与 act（五类动作：点击/输入/选择/滚动/执行 JS）。头注释（PageController.ts:5-7）申明意图："independent of LLM...All public methods are async for potential remote calling support"——全异步为远程调用预留（扩展形态兑现见第三节）。本文件与 actions.ts（483 行，八个 DOM 动作纯函数）、patches/、mask/SimulatorMask.ts 全屏遮罩构成执行层。

## 二、内部结构

核心状态四件套（与 browser-use 概念对应）：`flatTree`（:61，对应 eval_page）、`selectorMap`（:67，highlightIndex→节点含 DOM 引用）、`elementTextMap`（:70，索引→文本行，给回执）、`simplifiedHTML`（:76，给 LLM 的清单）。另有 lastTimeUpdate/isIndexed（:79/:82）与 mask 惰性实例（:85-86）。

- **getBrowserState()**（:128-164）：先 updateTree 刷新，再组装 header（页面尺寸、视口上下还有几页、滚动百分比 :141）+ content + footer；viewportExpansion=-1（全页模式）文案换 "full page" 且不给滚动提示（:143-161）。
- **updateTree()**（:173-214）：发 beforeUpdate→临时把遮罩 pointerEvents 置 none 让 DOM 提取不被拦（:179-181）→清旧高亮→配置黑名单与 `[data-page-agent-not-interactive]` 合并（:185-188，react.ts 的标记在此生效）→getFlatTree/flatTreeToString/getSelectorMap/getElementTextMap 四连重建→isIndexed=true（:204）→恢复遮罩→afterUpdate。
- **动作方法**全 try/catch 包成 `ActionResult {success, message}`：clickElement（:238-263，`<a target="_blank">` 附提示——系统提示明令不跳新页，给 LLM 纠偏信号）、inputText（:268-285）、selectOption（:290-307）、scroll 两向（:312-370）、executeJavascript（:375-390）。assertIndexed（:229-233）保证按 index 操作前树已建。

actions.ts 是动作的真身：`getElementByIndex`（actions.ts:28-47）从 selectorMap 拿 DOM 引用；`clickElement`（:64-90）先滚入视野、广播 `PageAgent::MovePointerTo`/`ClickPointer` 驱动虚拟光标（:70），再按 mouseenter→mouseover→mousedown→focus→mouseup→click 派发序列（:74-84）；`inputTextElement`（:104-193）对 input/textarea 用原型链原生 setter 赋值（:92-102、:180-183）再补发 input 事件——React 受控组件兼容的关键：React 重写 value setter，直接 `el.value = x` 不触发 onChange，必须原生 setter+合成 input 事件。**甄别**：任务书称此处为"逐字符输入"，源码实为一次性整段赋值（无逐字符循环）；contenteditable 分支（:116-171）同样是 beforeinput→innerText 整体替换→input 序列（Monaco/CodeMirror/Slate.js 等不支持，注释自记）。scrollVertically（:228-354）分两级：指定元素时逐级向上找可滚容器（最多 10 层）；页面级从 activeElement 向上找"够大"的可滚元素。

patches/react.ts（16 行）：给常见 React 根容器（#root、#app、[data-reactroot] 等）打 `data-page-agent-not-interactive`——React 把事件代理挂根上，dom_tree 监听探测会误判根容器可交互，标记后进黑名单。patches/antd.ts 的 fixAntdSelect（antd.ts:9-12）是空壳：查到 `input[role="combobox"]` 后处理循环被注释（:11）；注释（:6-8）说明动机——antd select 是 div 包 input、信息在不可见的 input 上，提树计划未实现。SimulatorMask 拦截七类用户事件（SimulatorMask.ts:40-67）、配 ai-motion 动效与 rAF 缓动光标（:108-133），自身带 ignore 属性防被序列化（:24-25）。

## 三、外部连接

import：actions.ts 六个函数、dom/* 门面、getPageInfo、patchReact；mask 走动态 import（:101-107，避免 Node 加载 CSS）。被消费：PageAgentCore type-only 只认其接口（PageAgentCore.ts:6）；PageAgent.ts 实例化；extension 的 RemotePageController.content.ts 复用同名方法跨 tab 转发——"全 async"承诺在此兑现。事件边：beforeUpdate/afterUpdate 供 patches 挂钩；`PageAgent::MovePointerTo`/`ClickPointer` 连 actions 与 SimulatorMask 光标。

## 四、数据流

LLM 输出 `click_element_by_index: {index: 7}`：宏工具调本类 clickElement（:238）→ getElementByIndex 从 selectorMap 拿当步快照 index=7 的 DOM 引用 → actions 的 clickElement 滚入视野、驱动虚拟光标、派发事件序列 → React onClick 经事件代理触发 → 返回 `{success: true, message: "✅ Clicked element ([7]<button>提交</button>)"}`——message 原样进 history 成为下一步 Action Results。输入类同理。

## 五、设计决策

**错误不抛而包装**：动作 catch 成 ActionResult，LLM 从 message 读"❌ Failed"自行恢复——执行层把"单步失败"与"任务失败"解耦。**index 即快照**：selectorMap 每次 updateTree 重建，index 仅当步有效，页面 mutation 后旧 index 可能指向已脱离文档的元素，靠 LLM 每步重新观察弥补。局限：patchReact 构造器只跑一次（:93），SPA 后挂载的新 React 根不会被标记；fixAntdSelect 空壳意味着 antd 下拉仍可能选不中；合成事件 isTrusted 为 false，依赖该检查的站点会无视。

## 六、新人提示

改动作先读 actions.ts 的 clickElement 事件顺序——focus 夹在 mousedown 与 mouseup 之间是刻意的（模拟真实浏览器行为）。加新动作：PageController 加 async 方法 + tools/index.ts 注册 + system_prompt 补规则，三处缺一 LLM 就不知道。坑：index 生命周期仅当步，跨步缓存必翻车；executeJavascript 的 eval 在 CSP 下可能被拦；mask 方法必须 await maskReady（:398-410）；patchReact 选择器枚举式，非典型 React 根需手动加。
