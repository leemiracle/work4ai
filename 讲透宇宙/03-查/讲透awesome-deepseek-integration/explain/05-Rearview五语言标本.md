# 05 · docs/Rearview/——五语言全套维护的活标本

## 角色定位

`docs/Rearview/README.md`（18 行）是 Rearview（"History Knowledge base"，浏览历史知识库——把你的数字过去变成可问答的知识库）的接入专页。它归 L10「多语言翻译变体群」，因为这个目录是**全仓 93 个工具专页里唯一做到五语言全套维护的**：README.md / README_cn.md / README_es.md / README_ja.md / README_zh_tw.md 齐备，外加 assets/ 下 4 个 webp（favicon、screenshot、screenshot_api、screenshot_api_cn）。它比根索引自己（英文 22 章对西语 19 章）的语言覆盖还完整——一个工具专页在多语言纪律上反超了主索引。

## 内部结构

极简三板斧：`:1` favicon 图标（`./assets/favicon.webp`，width=64）→ `:3` 标题行（外链 rearview-ai.vercel.app）+ `:5` 一句话定位（"Recall Your Browsing History Instantly…Interrogate Your Digital Past"）→ `:7` 📸 Screenshot 段（`:10` 全宽 `assets/screenshot.webp`，带 border-radius:10px 内联样式）→ `:13` 🐳 Integrate with **Deepseek** 段（`:16` 的 `assets/screenshot_api.webp` 展示 API 配置界面截图，标题里 "Deepseek" 的 d 未大写——而仓内规范写法是 "DeepSeek"，大小写纪律瑕疵）。en 版用的 `screenshot_api.webp`，cn 版（`README_cn.md:13` "集成Deepseek"）在 `:16` 换用 `screenshot_api_cn.webp` 中文界面版——这是四张截图里唯一做了语言适配的。

## 外部连接

外链产品官网（Vercel 托管）；被根索引 Applications 分类收录（`README.md:45` 起的表格，documents 边）；五份 README 间无互链，靠目录并列与文件名后缀 `_cn/_es/_ja/_zh_tw` 维系变体族关系（图谱 related 边把五页与四资产连成一个 12 节点的稠密小球）。

## 数据流

产品流：浏览器插件记录浏览历史 → Rearview 索引成个人知识库 → 用户提问时以 DeepSeek API 做检索问答（screenshot_api 截图展示的正是 API Key 填入界面）。专页本身的数据流是纯静态的：五份 md 共享一套 assets，按语言选择截图变体。

## 设计决策

为什么这个小工具反而五语言齐备？推测是工具方（而非 DeepSeek 官方）主动维护——专页内容由贡献者提交，语言覆盖度反映的是上游项目自己的国际化投入，而非本仓的翻译纪律。仓内语言变体命名三种制并存（主流 `_cn`、aingdesk 的 `.zh_cn`、eechat 的 `.zh-CN`），Rearview 用的是主流制，且 es/ja/zh_tw 三个长尾语种全给——这在 awesome 清单生态里属稀有物种。

## 五语言页的同步质量抽检

逐页对照可见翻译是全量搬运而非裁剪：es 版（`docs/Rearview/README_es.md`）与 ja 版（`docs/Rearview/README_ja.md`）同样保留 favicon、官网外链、截图段与集成段的完整 18 行结构——小体量让五份页逐行对齐成为可能（根索引 1319 行就做不到）。资产引用上五份页共享同一 assets/ 目录：favicon/screenshot 两张通用，screenshot_api（en 等）与 screenshot_api_cn（cn）按语言分化——cn 版在 `docs/Rearview/README_cn.md:16` 引用中文界面截图，说明维护者做了「截图也是翻译对象」的实用判断。

产品本身值得一句定位：Rearview 把浏览历史变成可问答知识库（「Interrogate Your Digital Past」），属于 Applications 分类里偏「个人记忆」赛道的小众工具，与 zenfeed（资讯流）、Ncurator（书签整理）构成本仓的「个人知识管理」暗线。

## 新人提示

把它当多语言维护的对照组样本：研究译本同步机制时，Rearview 是"全套齐备"的正面案例，根索引 ja 版（15/22 章）是反面案例，aingdesk/eechat 是命名混乱的中间案例。截图资产按语言分化（screenshot_api vs screenshot_api_cn）提示了一个实践：**截图也是翻译对象**——多数工具专页只有英文截图，本地化止步于文字。另注意 `:13` 的 "Deepseek" 拼写，引用时保持原文锚定即可，不必"顺手修正"——那是上游的原文。
