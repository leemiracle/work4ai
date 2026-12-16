# 04 · cli/assets 镜像层与三处拷贝架构

## 1. 角色定位

`cli/assets/` 是 skill 本体的**发布快照**：54 个文件=「data 14 份 CSV+1 个 `_sync_all.py`」+「data/stacks/ 16 份栈 CSV」+「scripts 3 个 Python（core/search/design_system）」+「templates/base 2 份 md+platforms 18 份 json」。它通过 cli/package.json:9-12 的 files 白名单（`dist`+`assets`）进 npm 包，是 `uipro init` 模板生成（template.ts:163-164 拷 data+scripts、:69 读平台 json、:96 读 base 模板）与 legacy 回退（init.ts:176 整目录拷贝）的供料层。仓内维护文档 docs/三个 data-scripts-templates 的区别.md 把整个仓的知识资产划成三处拷贝：src/ui-ux-pro-max（L7「唯一真相来源」）、.claude/skills（L8，供 Cursor/Claude Code 本地读取）、cli/assets（L9，npm 打包用）。

## 2. 内部结构

镜像层的关键不是文件本身而是**两份 core.py 的代差**。`cli/assets/scripts/core.py` L75-77 的 `STACK_CONFIG` 只注册一个栈：L76 `"react-native": {"file": "stacks/react-native.csv"}`；L85 `AVAILABLE_STACKS = list(STACK_CONFIG.keys())` 因此只剩 `['react-native']`；L79-83 `_STACK_COLS` 定义栈检索的通用列。而数据目录 `cli/assets/data/stacks/` 实带 16 份栈 CSV（angular/astro/flutter/html-tailwind/nextjs/react/vue/svelte 等，ls 实证）——**15 份数据在包内但配置未注册，不可检索**。对照真相源 `src/ui-ux-pro-max/scripts/core.py` L75-92 的 `STACK_CONFIG` 是 16 栈全量（react/nextjs/vue/svelte/astro/swiftui/react-native/flutter/nuxtjs/nuxt-ui/html-tailwind/shadcn/jetpack-compose/threejs/angular/laravel），L100 同款 AVAILABLE_STACKS；两文件行数 262 vs 247。帮助文本是第三方口径：`cli/assets/scripts/search.py` L10 docstring 写「Stacks: html-tailwind, react, nextjs」，L60 `--stack` 的 help 同样硬编码这三个——而 argparse 的 choices 实际取 AVAILABLE_STACKS（仅 react-native），用户按帮助文本跑 `--stack react` 会直接 invalid choice 报错。src 侧 search.py 已是新版：L9-10 docstring 列 14 栈+新增 google-fonts 域，L60 改为 f-string 动态拼接。唯一完全同步的是 design_system.py——src 与 cli/assets 两份 1148 行 cmp 字节级相同。另外 `cli/assets/data/_sync_all.py` 名字易误读：它是数据集内部派生器（从 products.csv 的 161 条目重算 colors/ui-reasoning 的 1:1 对齐），不做三处拷贝同步。

## 3. 外部连接

三处拷贝的实态（ls -la 实证）：`.claude/skills/ui-ux-pro-max/` 下 `data -> ../../../src/ui-ux-pro-max/data`、`scripts -> ../../../src/ui-ux-pro-max/scripts` 是**活的符号链接**，仅 SKILL.md（44776B）为实体文件——docs L8「设计上应是符号链接」在本仓已落地，并非实体副本；真正的实体镜像只有 cli/assets 一处（symlink 进不了 npm tarball，这正是第三处必须物理存在的理由）。上游消费者是 cli/src：template.ts L8 定义自己的 ASSETS_DIR，init.ts:22 同款；update 流程（update.ts:25-28）装出的内容也全部来自这层快照。下游是 18 个平台的平台 json（platforms/*.json），被 template.ts:63-72 逐平台读取。docs L25-29 给出发布前同步三连：`cp -r src/ui-ux-pro-max/{data,scripts,templates}/* cli/assets/...`，纯手工、无 CI 校验。

## 4. 数据流

正向发布流：src/ui-ux-pro-max 改动 →（人工 cp 三连，docs L25-29）→ cli/assets 快照 → npm publish → 用户侧 `uipro init` → template.ts 渲染 SKILL.md+整拷 data/scripts 到项目目录 → AI 助手运行时调 `scripts/search.py "<query>" --stack <s>` → core.py 按 STACK_CONFIG（L75）映射到 stacks/*.csv 做 BM25 检索。开发自用流：.claude/skills 经 symlink 直读 src，改 src 即时生效、零同步。镜像层的滞后正是第一条流的人工环节漏拍所致。

## 5. 设计决策

三处拷贝不是冗余而是三种消费形态的最小妥协：src=可维护真相源、.claude=symlink 零成本开发自用、cli/assets=可进 tarball 的物理快照——docs L13-19 明说「不能只保留一个物理目录，但可以只维护一份内容」。批判性看三点：其一，**同步靠人肉 cp 且无一致性校验**，本次盘点即抓到现行漂移——scripts 三件里 design_system.py 字节级同步、core.py 与 search.py 落后一代，说明同步做了但做了一半，比完全不同步更难察觉；其二，**数据/配置/帮助三方口径漂移**（16 CSV:1 注册:3 声称）是典型的「数据先行、配置滞后、文档僵尸」——CSV 已同步到 16 栈，STACK_CONFIG 还停在 react-native 单栈时代，帮助文本更是上一代的硬编码；其三，docs L24 写「见下方『恢复符号链接』」但全文档并无该节，维护文档自身也是僵尸锚点。代价已经落在终端用户身上：装了 npm 包的用户 15 个栈检索不到，报错信息还会引导他们用三个不存在的栈名。

## 6. 新人提示

- 改任何数据/脚本/模板只改 `src/ui-ux-pro-max/`；直接改 cli/assets 会在下次发布 cp 时被静默覆盖。
- 判断镜像是否过期：`diff src/ui-ux-pro-max/scripts/core.py cli/assets/scripts/core.py` 看 STACK_CONFIG 段；发布前跑一次 docs L25-29 的 cp 三连。
- `--stack` 的真实可用值以 core.py:85 `AVAILABLE_STACKS` 为准，别信 search.py 帮助文本；装了 npm 包的检索缺栈时先想到这里。
- `.claude/skills/` 下还有 banner-design/brand/design/design-system/slides/ui-styling 六个兄弟 skill，ui-ux-pro-max 只是其中之一，uninstall/同步脚本别误伤邻居。
