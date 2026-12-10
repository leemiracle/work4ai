# agentsmd/agents.md（仓一页）

> ★ 25469 · 深度 B · 图谱 55 节点／81 边 · 知识层 26 页 · 克隆 symlink
> **一句话定位**：AGENTS.md 开放标准的官方网站仓（Next.js 16 单页展示站，线上 agents.md）——标准本体一句话可述：给 coding agent 的简单开放格式，「README for agents」，类比 robots.txt 之于爬虫；标准源自 OpenAI Codex/Amp/Jules/Cursor/Factory 生态协作，现由 AAIF（Linux Foundation 旗下）托管（onboarding/ONBOARDING.md L7、L15；README.md L8）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **agent 工程界事实标准的原点仓**：60k 采用数（GitHub code 搜索快照）、23 个兼容工具条目；站内 FAQ 覆盖标准关键语义——无必填字段、冲突时最近的 AGENTS.md 胜且用户聊天提示最高、旧文档迁移改名+symlink（onboarding/ONBOARDING.md L65）。
- **极简栈的完整样本**：4 个运行时依赖撑起整站；图标手写 SVG、markdown 渲染自写 60 行而非引入 react-markdown——「展示站不值得为此加包」的依赖面最小化哲学（onboarding/ONBOARDING.md L85）。
- **Tailwind v4 CSS-first 迁移实例**：无 tailwind.config.js，`@theme inline` 把 CSS 变量映射为设计令牌，亮暗主题靠 prefers-color-scheme 换 :root 变量、零 JS（onboarding/ONBOARDING.md L86）。
- **10 条源码级勘误钉版**：准死代码、死 import、未定义变量、双头维护陷阱全部行号实证（README.md L20-L31）。

## 2 · 关键机制
- **单页装配**：LandingPage 固定顺序渲染 8 区块 Hero→Why→Compatibility→Examples→HowToUse→About→FAQ→Footer（pages/index.tsx L21-L32）；Section.tsx 布局原语被 6 个区块复用（onboarding/ONBOARDING.md L13、L96）。
- **getStaticProps=全站唯一数据流**（构建期执行一次）：repoNames 四仓硬编码与组件内 REPOS 常量是两份独立维护的同源数据（注释明示同步契约）；12h 模块级内存缓存防 GitHub 匿名限额 60 req/h；GH_AUTH_TOKEN 存在才条件注入认证头；**贡献者总数用 Link header rel=last 页码技巧**——per_page=1 请求从响应头正则抽总数，不拉全量列表（onboarding/ONBOARDING.md L72-L78）。
- **monorepo 嵌套规则**：目录树中最近的 AGENTS.md 优先，OpenAI 主仓现有 88 个（HowToUseSection.tsx L38）（onboarding/ONBOARDING.md L62）。
- **跑马灯的工程质量**：挂载后 Fisher-Yates 洗牌避免固定排序偏袒某家；IntersectionObserver+getBoundingClientRect 双重判定离屏暂停；70s/80s 双行不同速制造交错；prefers-reduced-motion 整体关闭（onboarding/ONBOARDING.md L88）。
- **品牌 logo 双方案**：单色 logo 用 CSS mask-image 跟随主题；明暗敏感 logo（VS Code/Ona/Devin/Windsurf）双 SVG 按 dark:hidden/dark:block 切换（onboarding/ONBOARDING.md L87）。
- **开放格式哲学的代码自证**：23 条目里 Aider/Gemini CLI 等的 url 直链各家长文档 conventions/rules 页而非首页；切换按钮带 aria-controls/aria-expanded（onboarding/ONBOARDING.md L90）。

## 3 · 已知问题与边界
- **第一勘误：根 AGENTS.md 不是标准本体**：它是本仓自己的开发协作指南（吃自家狗粮）——规定 dev 期只跑 npm run dev 保 HMR、严禁 agent 会话内跑 npm run build（.next 切生产资产致 HMR 失效）；标准的定义与最小示例在 README.md（onboarding/ONBOARDING.md L17、L110）。
- **兼容工具是 23 条目非 24**：grep 逐一清点+27 个 logo 文件（19 单色+4 明暗对×2）严格对账吻合（onboarding/ONBOARDING.md L95）。
- **准死代码群**：ExampleListSection 的 h2「Who uses AGENTS.md?」唯一调用方恒传 standalone 永不渲染；hideOnSmall（key>3）在仅 4 仓时恒假；CodeExample 的 ClipboardIcon 死 import+href prop 声明但渲染体零引用（Hero 传入的链接被静默丢弃）（onboarding/ONBOARDING.md L97-L98、L103）。
- **--font-geist-mono 引用了全仓未定义变量**：font-mono 令牌实际解析为空（onboarding/ONBOARDING.md L99）。
- **README 示例与站内示例双头维护且无同步注释**：README.md L13-L32 与 CodeExample.tsx EXAMPLE_AGENTS_MD 逐字同源但改文案极易漏一边（onboarding/ONBOARDING.md L102）。
- **杂项**：@svgr/webpack 疑似遗留 devDep（全仓零 .svg import）；Section.tsx 的 prose 三类名因 @tailwindcss/typography 未安装零 CSS 产出；DeepWiki 页数两口径（README「25 页」vs REPOS.tsv 26，引言块采后者）（onboarding/ONBOARDING.md L105；README.md L15、L29-L30）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/01-学/讲透Agent/讲透agents.md/onboarding/ONBOARDING.md（8 节 48 锚+改哪看效表+无构建验证锚点） |
| 标准本体 | 仓内 README.md（标准定义+最小示例；另含 pnpm+turbo+vite 工作流说明） |
| 首页装配与数据流 | 同目录 explain/01-index-assembly.md |
| 准死代码实证 | 同目录 explain/04-examplelist-deadcode.md |
| 跑马灯/网格 | 同目录 explain/03-compatibility-marquee-grid.md |
| 样式壳 | 同目录 explain/06-tailwind4-styleshell.md |
| 章节全貌 | 同目录 deepwiki/INDEX.md（8 章，核心=7 Specification） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/01-学/讲透Agent/讲透agents.md/{README.md、onboarding/ONBOARDING.md}（全读；explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `pages/index.tsx L47`）系原写手对源码程序化验证（主会话独立抽验 6 锚全中），本页照抄未重验。转述声明：未重跑任何基准。
