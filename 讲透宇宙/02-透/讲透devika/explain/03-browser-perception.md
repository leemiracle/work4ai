# 03 · src/browser/ — 感知与操纵 Web 的四肢

## 角色定位
browser 包四文件给 agent 装上眼睛和手：search.py 是三引擎适配层，browser.py 是 Playwright 无头 Chromium 封装（被动浏览：导航/截图/抽正文），interaction.py 是 natbot 衍生的 LLM 驱动交互 agent（主动操纵：点/输/滚）。被动线服务 Researcher 的研究流程，主动线服务 Decision 的 browser_interaction 路由——前者每天在跑，后者从未跑通。

## 内部结构
search.py 三类：BingSearch（search.py:10，官方 API）、GoogleSearch（search.py:33，Custom Search JSON API）、DuckDuckGoSearch（search.py:86，无 key 兜底）——注意 search.py:65 还有一份被注释的旧 DuckDuckGo 实现，新旧双版本并存。browser.py 的 Browser 类异步生命周期（start/go_to/screenshot/extract_text/close），screenshot 双写：PNG 落盘 screenshots 目录 + base64 返回。interaction.py 是全仓最复杂单文件：Crawler 类用 CDP DOMSnapshot 协议把视口元素压成编号列表（可点元素标 id），LLM 按目标输出 click(id)/type(id,text)/scroll(direction)/go_to(url)/done 命令，run_cmd 执行后进入下一轮。

## 外部连接
被动线被 agent.py 的 search_queries/open_page 调用，截图经 emit_agent("screenshot") 直达前端 BrowserWidget；主动线入口 `start_interaction(model_id, objective, project_name)`（interaction.py:485）被 agent.py:160 的 make_decision 分支引用（该分支因 self.base_model 未赋值先炸）。搜索结果正文交给 Formatter 清洗后进 Coder 上下文。

## 数据流
被动线：Researcher 出 query → 引擎 search() 存结果 → get_first_link() 取首条 → Browser.go_to → screenshot 双写 → extract_text → Formatter → search_results 字典 → Coder prompt。主动线的 DOM 压缩是精华：crawl()（interaction.py:231）用 CDP DOMSnapshot 遍历节点，convert_name（interaction.py:295）把元素转可读名（可点标 [id]），find_attributes（interaction.py:306）抓 href/aria 元数据，add_to_hash_tree（interaction.py:320）递归建父链哈希树——把任意页面压成 LLM 一眼可读的编号列表。然后 get_gpt_command（interaction.py:494）拿 objective+url+previous_command+browser_content 渲染提示词（interaction.py:151 的 PREVIOUS COMMAND 占位符，interaction.py:498 逐个 replace），LLM 出命令 → run_cmd 执行 → crawl() 重取 DOM → 循环至 done 或步数上限。

## 设计决策
(1) 只取首条搜索结果（agent.py:106）——搜索排序即研究上限，无多源交叉，是全系统最大的质量瓶颈之一；(2) natbot 的"DOM 压缩成编号列表"方案用极低成本把任意网页变成 LLM 可操作的状态空间，2023 年的它和 2024 的 computer-use 是同一条路的两代；(3) 截图落盘 + base64 双通道让浏览器面板既能回看历史又实时刷新。

## 新人提示
别指望主动线跑通：interaction.py:500 的 `LLM(model_id=model_id).inference(prompt)` 单参调用对上 llm.py:92 双参签名，TypeError 必炸——叠加 agent.py:160 的属性未赋值，双重断线；要修就是两行（补 project_name 参数 + self.base_model = base_model 赋值）。被动线要换引擎去 config.toml 的 SEARCH_ENGINE 段；Bing/Google 都要 key，DuckDuckGo 是唯一零配置可跑的。读 interaction.py 重点看 crawl() 的 DOM 树压缩逻辑（interaction.py:231 起），那是 natbot 精髓。
