# Leonxlnx/taste-skill（仓一页）

> ★ 105603 · 深度 B · 图谱 37 节点／81 边 · 知识层 37 页 · 克隆 shallow
> **一句话定位**：反 slop 前端品味升级的纯提示词资产库（"The Anti-Slop Frontend Framework for AI Agents"）——13 个 SKILL.md 即被安装物，全仓唯一可执行代码是 26 行 skill.sh；理解钥匙是提示词工程而非代码逻辑。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **把「AI 生成的前端都长同一张脸」当对抗目标**：用规则体系强制 agent 走出默认分布，§0.D Anti-Default 点名六大 LLM 默认（AI 紫渐变/暗色 mesh 居中 hero/三等宽卡/全局玻璃拟态/到处无限微动画/Inter+slate-900）（explain/01-核心宪法-taste-skill-v2.md L7、L13）
- **禁令二值化哲学的原型**：em-dash 从「少用」升为措辞 "binary: zero"——旧版 "use sparingly" 被历史性忽视，v2 全线改可数谓词（onboarding/ONBOARDING.md L34；explain/01-核心宪法-taste-skill-v2.md L17）
- **懒惰研究三件套自证架构**：research/ 12 篇分根因/补救/发现——根因四篇（RLHF 算力经济学每 token 约 $0.0001 逼出简洁偏好/训练数据占位符偏差/认知捷径/输出上限不对称）；SKILL.md 懒加载「frontmatter ~100 token 发现钩子+正文按需加载，35% 上下文节省」是本仓 skills/ 架构的理论自证（onboarding/ONBOARDING.md L30）
- **v1/v2 双版并存的演进实证**：v1 完整保留（无读题/无映射/无 Pre-Flight），CHANGELOG 论证「为何把实验版设为默认」——v1 易被略读、Tells 反复复发，v2 用硬规则+强制检查表补缺（onboarding/ONBOARDING.md L15）
- **随机化对抗路径依赖三梯度**：gpt 伪随机（prompt 字符数为种子打破「永远选第一项」）、soft 掷骰、image-to-code 组合引擎——承认统计默认，用显式随机源打破（onboarding/ONBOARDING.md L36）

## 2 · 关键机制
- **核心宪法 v2 按生成时序组织**：1206 行 14 节+3 附录——§0 读题（一行 Design Read 宣告页种/受众/语言/设计系统，歧义只问一个问题）→§1 三刻度盘基线 8/6/4→§2 设计系统映射→…→§14 Pre-Flight 六十余项检查；规则按「读题→定参→选型→写码→验收」排列，agent 顺读即执行序（explain/01-核心宪法-taste-skill-v2.md L3、L11、L13、L29；onboarding/ONBOARDING.md L15）
- **§2 诚实规则**：12 个官方系统（Fluent/Material/Carbon/Polaris/Atlaskit/Primer/GOV.UK/USWDS/Bootstrap/Radix/shadcn/Tailwind）必须装官方包，三铁律「不复刻官方 CSS/不 import 后 override 90%/一项目一系统」；反向 8 个美学族明说没有官方库用 web 标准手写并诚实标注（explain/01-核心宪法-taste-skill-v2.md L15）
- **可机械执行的检查表收尾**：把品味翻成可数谓词——eyebrow 计数 ≤ ceil(节数/3)、"ZERO em-dashes" 单项；收尾钉版「单个方框不能诚实打勾=页面没完成」（onboarding/ONBOARDING.md L35；explain/01-核心宪法-taste-skill-v2.md L25）
- **变体矩阵（平台×工作流×风格）**：平台支 gpt-tasteskill 用 Python 伪随机；工作流支 image-to-code 强制三步「生成图→分析→写码」（"image is the design source"）；风格三支 soft/minimalist/brutalist 各带禁令表（onboarding/ONBOARDING.md L19-21）
- **图像生成线三支只产图不写码**：imagegen-frontend-web 硬规则「每节一张独立横图，8 节页=8 图绝不合并」；imagegen-frontend-mobile 19 刻度盘六盘满值 10；brandkit 九类「类别→符号」映射表（onboarding/ONBOARDING.md L26）
- **两级索引分发**：skills/llms.txt 每 skill 一行供 LLM 枚举，本地 skill.sh 查路径；install name ≠ 目录名——`--skill` 取 frontmatter name，目录 taste-skill 的 install name 是 design-taste-frontend（onboarding/ONBOARDING.md L7）
- **正负约束配对**：几乎每条禁令有 override 路径（Inter 禁令配 public-sector 出口、米色调色板配「品牌明说则可用」）——禁令是默认值修正而非审美洁癖（explain/01-核心宪法-taste-skill-v2.md L30）

## 3 · 已知问题与边界
- **跨 skill serif 矛盾**：stitch-skill 与其 DESIGN.md 把 Fraunces/Instrument Serif 列推荐，宪法 :180 明令封禁——引用前先对宪法（onboarding/ONBOARDING.md L48）
- **skill.sh 键命名两套并存**：唯 [gpt-taste] 取 install name，其余 12 键取目录名——照抄去 npx 会失败（onboarding/ONBOARDING.md L49）
- **图谱摘要勘误族**：soft 检查矩阵实际 11 项非图谱所称 8 项；imagegen-mobile 刻度盘名实为 MIN_TEXT_SIZE_DISCIPLINE 非「DISCIPLITY」；imagegen-web 主节实测 21 个非 84（onboarding/ONBOARDING.md L45-50）
- **brutalist 状态标注不一致**：llms.txt:12 标 (Beta)，README.md:96 未标（onboarding/ONBOARDING.md L52）
- **em-dash 封禁射程**：只约束产出页面（"anywhere visible to the user"），本仓自己的文档大量用 em-dash 不算违规但易误读（explain/01-核心宪法-taste-skill-v2.md L40）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（宪法解剖+变体矩阵+懒惰研究） | onboarding/ONBOARDING.md |
| 核心宪法 v2 逐节精读 | explain/01-核心宪法-taste-skill-v2.md |
| 变体矩阵（平台×工作流×风格） | explain/02-变体矩阵-平台工作流风格.md |
| 懒惰研究线（根因/补救/发现） | explain/03-懒惰研究线-根因补救发现.md |
| 图像生成线与 Stitch 注册表 | explain/04-图像生成线-输出强制与Stitch-skill注册表.md |
| 状态表与勘误精选 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/01-核心宪法-taste-skill-v2.md`；图谱元信息 `/usr-data/data2/repos/ai-trending/taste-skill/.understand-anything/meta.json`（37 文件@1a6dc0a5）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
