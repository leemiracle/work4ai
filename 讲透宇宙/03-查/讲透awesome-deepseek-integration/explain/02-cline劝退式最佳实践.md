# 02 · docs/cline/README.md——官方清单里的"劝退式"最佳实践

## 角色定位

`docs/cline/README.md`（49 行，en+cn 双语维护，对照版 `docs/cline/README_cn.md`）是 Cline（VS Code 自主编码 agent 插件）接入 DeepSeek 的官方指引页。它在图谱 L02「IDE 编码工具」层，也是全仓措辞最特殊的专页：四条"最佳实践"里三条是负面清单——DeepSeek 官方在自家集成清单里，劝退自家模型在 agentic 场景的使用。

## 内部结构

模板化专页结构：标题+定位、Cline 安装指引（VS Code 市场链接）、DeepSeek API 配置（Base URL 指向 `https://api.deepseek.com`、填 API Key、模型选 `deepseek-chat`/`deepseek-reasoner`），然后是 `docs/cline/README.md:37` 起的灵魂段落 Best Practices，尾段（`:47` 起 Roo Cline）附修改版截图。`docs/cline/README.md:39` 第 1 条建议**禁用 Cline 的 Auto Approve**——并发多请求会放大资源消耗与卡顿风险；`:41` 第 2 条建议**改用 Cline 修改版**（Roo-Cline、ALine）——上下文更短、请求更流畅、缓存命中率更高省 API 成本；`:43` 第 3 条明说**大型代码项目不推荐 DeepSeek + Cline**，大上下文会显著拖慢 API 请求处理；`:45` 第 4 条最直白："switch to other LLM providers when using Cline for a smoother experience"——建议追求流畅就换别家。四条劝退层层递进：从改配置、到换分支版本、到限场景、最后换模型。

## 外部连接

专页外链 Cline 插件市场与 DeepSeek 开放平台；被 `README.md:937` 起的 VS Code Extensions 分类表格收录（documents 边）。与 `docs/continue/README.md`、`docs/cursor/README.md` 同层同分类，构成"同一 IDE 生态三种 DeepSeek 接入姿势"的对照组——continue 走补全、cursor 走配置表、cline 走自主 agent。

## 数据流

用户侧数据流：Cline 把编辑器上下文（文件树/选中代码/终端输出）打包成大 prompt → DeepSeek API → 流式返回工具调用决定。专页的劝退逻辑正落在这条流的瓶颈上：Cline 的 Auto Approve 允许模型连续自动执行工具调用，形成**并发+长上下文双重放大**，而 DeepSeek API 当时（R1 时代）的速率限制与上下文吞吐在这两点上最吃紧。

## 设计决策

为什么官方清单要自我限制？三条劝退对应三个真实短板：并发限流（第 1 条）、长上下文处理时延（第 3 条）、整体吞吐（第 4 条）。把它们写成 Best Practices 而非已知问题，是一种"预期管理"决策——让用户带着正确预期配置，减少差评与工单。中文版 `docs/cline/README_cn.md` 同步翻译了全部四条，没有软化措辞。

## 为什么劝退句式值得逐字读

四条 Best Practices 的排序本身就是一份诊断书：第 1 条（`docs/cline/README.md:39`）针对**客户端行为**（Auto Approve 的并发放大），第 2 条（`:41`）针对**客户端实现**（上下文长度与缓存命中率——Roo-Cline/ALine 这些 fork 的卖点恰是短上下文），第 3 条（`:43`）针对**任务规模**（大项目=大上下文=慢），第 4 条（`:45`）针对**模型选择**（终极建议：换别家）。从改配置到换模型，责任主体逐步从用户滑向 DeepSeek 自身——第 4 条出现意味着官方承认前三种缓解都不彻底。`:47` 起的 Roo Cline 段附 roocline-00.png 截图，等于官方清单亲自给社区 fork 导流，这在各家 awesome list 里都属罕见操作。

对照中文版 `docs/cline/README_cn.md`：四条劝退全部翻译到位，没有软化——说明这不是英文小编的措辞失误，而是官方立场。对比同层邻居：`docs/continue/README.md` 只讲怎么配、`docs/cursor/README.md` 给模型映射表，只有 cline 页花一半篇幅讲"什么时候不该用"。

## 新人提示

读这个专页要带着双重视角：作为 Cline 用户，这四条是真实的调优清单（关 Auto Approve、控并发、小项目用）；作为生态观察者，这是 DeepSeek 官方对自己 API 在 agentic coding 场景边界的一手承认——对照后来 V3/V3.2 的上下文与吞吐演进，能看出这段劝退的时效性。第 2 条的 Roo-Cline/ALine 线索值得顺藤摸瓜：fork 版「短上下文+高缓存命中」的卖点，反推出 DeepSeek API 按前缀缓存计费的设计在当时已经生效。
