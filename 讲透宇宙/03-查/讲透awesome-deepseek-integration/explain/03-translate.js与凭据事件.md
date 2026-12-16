# 03 · docs/translate.js/——翻译插件专页与疑似凭据泄露事件

## 角色定位

`docs/translate.js/README.md`（89 行，en+cn+ja 三语言维护）是 translate.js——"Next.js 时代的 AI 网页翻译方案"——接入 DeepSeek 的企业部署手册。它在图谱 L05「RAG 与知识工程」层，但归层依据是 README 的名义分类：translate.js 被挂在 `README.md:625` 那个**裸标题孤儿段**的 RAG frameworks 下（该段混入的多个条目之一），而非 `README.md:678` 的真 RAG 段。它因此成为索引结构瑕疵最直接的关联证据。

## 内部结构

专页走的是"运维手册"深度而非模板页：`##### 1.x` 编号步骤覆盖下载 war 包→部署 Tomcat→`vi /mnt/tomcat8/webapps/ROOT/WEB-INF/classes/application.properties`（`docs/translate.js/README.md:28`）→追加四行配置→`pkill java` 重启（`:46`）→测试 API。核心配置四元组在 `:33-39`：`translate.service.deepSeek.url`（示例指向华为云 ModelArts 西南二的推理端点）、`.key`（Access token）、`.model`（默认 DeepSeek-V3）、`.max_tokens`（默认 3000）。

## 外部连接

被根索引孤儿段收录（documents 边）；外链 translate.js 官网与 GitHub。本仓最重的安全关联在这：**`:35` 的 `translate.service.deepSeek.key=QM8jrVl98lTluLhzCaO4i9PFv-caRk6U7kDL-...ywA` 是一个 80 字符的华为 ModelArts Access token，格式真实、非 `sk-xxx` 占位样式，疑似真实凭据硬编码**；且 `docs/translate.js/README_cn.md:35` 与 `README_ja.md:34` 把同一 token **原样复制了三份**。三个语言变体页在图谱中以 related/documents 边互连，正好构成泄露面的完整定位链。

## 数据流

部署后的运行流：浏览器请求网页→translate.js 服务端截获文案→按 `translate.service.deepSeek.*` 配置调用大模型接口（url+key+model+max_tokens 四元组）→译文回填页面。注意示例 url 是 ModelArts 端点而非 `api.deepseek.com`——文档作者用的是"华为云托管版 DeepSeek"路径，这解释了 key 为何是 ModelArts token 形态。

## 设计决策

为什么手册要贴完整可复制的真实格式 token？运维文档的"开箱即用"倾向压倒了脱敏纪律——`your-api-key` 占位符会让新手困惑 token 从哪来，于是作者贴了能跑通的样例。三语言同步复制则放大了暴露面：清理时必须三处同改，漏一处即残留。这是"文档即代码"缺位（无 CI 凭据扫描）的典型代价。

## 泄露面的技术画像

把 `docs/translate.js/README.md:33` 的端点拆开看：`infer-modelarts-cn-southwest-2.modelarts-infer.com`（华为云 ModelArts 华南-西南二）+ `/v1/infers/fd53915b-8935-48fe-be70-449d76c0fc87`（推理服务 UUID）——这不是 DeepSeek 官方 API（api.deepseek.com），而是文档作者自建的华为云托管 DeepSeek 服务。因此 `:35` 的 key 是 ModelArts Access token 格式（80 字符、含连字符分段、无 `sk-` 前缀），与 DeepSeek 平台 key 格式不同——**泄露的是文档作者自己的华为云资源**，受害面是其个人/团队的云账户。`:32` 的注释还顺带给出 GiteeAI 替代端点（`https://ai.gitee.com/v1/chat/completions`），可见作者在多个托管平台间迁移过。

三语言复制链的完整坐标：`README.md:35`（en）、`README_cn.md:35`（cn）、`README_ja.md:34`（ja）——en 与 cn 同行号纯因巧合，ja 差一行。任何脱敏 PR 必须三处同改，且 `:28` 的 application.properties 路径与 `:46` 的 pkill java 重启命令无敏感信息可保留。

## 新人提示

两个动作项：①任何环境下不要复用专页里的 token 样例——它已公开暴露，视同泄露处理；②fork 本仓或引用该专页前，先脱敏三份 README 的 `.key=` 行。研究层面，这条事件链（孤儿分类+真实格式凭据+三语言复制）是观察"官方 awesome 清单的内容治理成熟度"的最佳切片：连 DeepSeek 官方仓也会犯社区文档的典型错误。
