# 04 · docs/model_context_protocol/README_cn.md——DeepSeek MCP 服务器的中文镜像页

## 角色定位

`docs/model_context_protocol/README_cn.md`（128 行，en+cn 双语）是第三方项目 deepseek-mcp-server（DMontgomery40/deepseek-mcp-server，npm 包）的**中文译介页**，归图谱 L04「Agent 框架与协议集成」层。它不是 DeepSeek 官方 MCP 实现，而是社区把 DeepSeek API 包装成 Model Context Protocol 服务器的方案——让 Claude Desktop 等任意 MCP 客户端把 DeepSeek 当工具用。页面标题即定位（`:1` "DeepSeek MCP 服务器"），`:5` 的特色小节标题直白点出卖点：*匿名*使用 DeepSeek API——"另一端只会看到代理"。

## 内部结构

全文按安装→配置→功能→测试展开：`:19` 通过 Smithery 安装（`:21` 的 `npx -y @smithery/cli install @dmontgomery40/deepseek-mcp-server --client claude`）、`:27` 手动安装（`:30` 的 `npm install -g deepseek-mcp-server`）、`:33` 起的 `claude_desktop_config.json` 配置片段（`:47` 的 `DEEPSEEK_API_KEY: "your-api-key"`——注意这里用的是规范占位符，与 translate.js 页形成对照）。功能段（`:54` 起）演示自然语言映射配置："有哪些可用的模型？"触发 models 资源、`:62` 查询当前温度设置。`:67` 起的 R1 故障自动回退（deepseek-reasoner 挂了自动切 deepseek-chat）与 `:75-80` 的六项采样参数（temperature 0.0-2.0、`:78` top_p、`:79` presence penalty ±2.0）是运维价值最高的两段。`:103` 起给 MCP Inspector 本地调试指引，`:128` MIT 许可收尾。

## 外部连接

页头（`:7-15`）挂五枚 badge：glama.ai/smithery.ai 的 MCP 目录收录、npm version/downloads、GitHub stars/issues/license——这是全仓唯一把第三方目录生态 badge 全家桶搬进专页的案例。图谱中与 `docs/ATTPs/README.md`（agent 可信通信协议）、`docs/fhe.mind-network/README.md`（全同态加密）同层并列，代表 DeepSeek 生态向"协议层接入"的三条不同路径。

## 数据流

运行流：MCP 客户端（Claude Desktop）经 stdio 拉起 `deepseek-mcp-server` 进程 → 服务器持有用户的 DEEPSEEK_API_KEY → 把 MCP 工具调用（对话补全/配置查询/模型列表）翻译成 DeepSeek API 请求 → 结果回传客户端。"匿名"卖点指 Claude Desktop 场景下 API 调用都经此代理中转，客户端侧不暴露密钥细节。

## 设计决策

选 R1（deepseek-reasoner）做默认模型（`:124` 注明）而非 deepseek-chat，理由是推理任务优先；回退机制用"对话中说一句'使用 deepseek-chat'"即可切换——把模型路由做成自然语言指令是 MCP 工具化的巧思，但也把路由决策交给了终端用户而非系统。中文页由上游 README 全译，保留了全部命令与参数域，属于高质量镜像而非摘译。

## 与同层协议页的生态对照

L04 层的三条协议路径形成对照：MCP 页（本页）是「DeepSeek 被协议消费」——第三方把 DeepSeek 包装成标准工具给任意客户端用；`docs/ATTPs/README.md` 是「DeepSeek agent 接入可信协议」——agent 注册/可验证数据收发（APRO-com 出品）；`docs/fhe.mind-network/README.md` 把 DeepSeek 推进全同态加密场景。三者方向各异，共同点是把「裸 API 调用」升级为有结构、有信任、有协议语义的集成——这正是 awesome 清单「集成」二字在 2025-2026 年的新含义：不再是「填个 API Key」，而是「接入一张协议网」。

MCP 页自身还展示了 MCP 生态的目录分发层：`:7-8` 的 glama.ai 与 smithery.ai badge 是 MCP 服务器界的「应用商店上架」标志，`:19-21` 的 Smithery 一键安装意味着用户连配置文件都不用手写。一个中文译介页能把 badge、npm、Smithery、Inspector 四层工具链全部保留，说明译者理解这条链路的完整性价值。

## 新人提示

想快速体验：Smithery 命令一行装好（`:21`），把 `:36-47` 的配置块粘进 claude_desktop_config.json 换成自己的 key 即可。研究生态位时注意区分：这个页展示的是"DeepSeek 作为 MCP 工具被消费"，而 DeepSeek 官方后来在模型侧的原生工具调用（FIM/function calling）是另一条线，别混为一谈。测试段（`:103` 起）的 MCP Inspector 是调试任何自建 MCP server 的通用利器。
