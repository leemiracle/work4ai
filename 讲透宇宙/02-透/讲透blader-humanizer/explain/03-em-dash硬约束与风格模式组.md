# em dash 硬约束与风格模式组（#14-19）

## 角色定位
STYLE PATTERNS 组（SKILL.md:257-335）处理排版层 AI 指纹。组内明星是 #14 em/en dash——30 个模式中唯一被定为 hard cut 的规则（SKILL.md:261："treat this as a hard constraint, not a 'use sparingly' preference"），其余模式都是概率性信号。

## 内部结构
**#14（SKILL.md:259-275）的完整规则链**：为什么严——"The em dash is one of the most reliable AI tells"（261 行）；怎么替换——按优先级句号（新句）>逗号（紧凑插入）>冒号（引出解释）>括号（真离题）>重构句子（261 行）；覆盖变体——普通破折号、带空格的 ` — `、双连字符 ` -- `（261 行）；验收标准——终稿交付前扫描 `—` 与 `–`，"Any hit means the draft isn't done"（275 行）。两组 Before/After（263-273 行）示范嵌套与成对破折号的消解。

**其余五条排版模式**：#15 粗体滥用（278 行，**OKRs**/**KPIs** 式机械强调）、#16 行内标题列表（289 行，`- **Header:** content` 格式）、#17 Title Case 标题（302 行，And/Of 也大写）、#18 emoji 装饰（313 行，🚀💡✅ 开头）、#19 弯引号（326 行，ChatGPT 默认输出 curly quotes）。

## 外部连接
em dash 硬约束与误报豁免清单（SKILL.md:499）表面冲突实则互补：499 行说"em dash 单独出现不是证据"（记者编辑常用），但**本 skill 的输出端**仍零容忍——检测端宽容（不误判人类），输出端严格（绝不产出）。这条规则在 Version History 有据可查：2.7.0 把它从"overuse"升级为 hard cut（README.md:183）。

## 数据流
风格组模式全部可机械验证：em/en dash 用字符扫描（275 行）、emoji 用 Unicode 区间、Title Case 用大小写正则、弯引号用字符匹配——是 30 模式中最容易写 linter 的六条。人工写作时它们也最易自查。

## 设计决策
把可机械验证的信号定成硬约束、把语义级信号（如 #1 意义膨胀）留给判断——这个分层让改写循环有明确的"完成判据"（externalized completion criteria）：语义模式改完靠自审（SKILL.md:525），排版模式改完靠扫描（275 行）。#19 弯引号在 2.1.1 专门修过示例（README.md:190），说明这条规则的示范文本也需精校。

## 组内六条的实操速记
#15 粗体滥用的判据是"机械强调"：术语首次出现加粗是排版惯例，连 OKRs/KPIs/BMC 三个缩写全加粗（SKILL.md:283 的 Before）才是 AI 指纹；#16 行内标题列表（SKILL.md:293-299）把三个 `**Header:** 句子` 压成一句散文的 After 是最好的示范；#17 Title Case 的 After（SKILL.md:310）连 And 也降为小写——英文标题只有实词大写；#18 emoji 行（SKILL.md:318-323）的 After 示范把三个 emoji bullet 融成三句话；#19 弯引号在 macOS 上是系统默认（SKILL.md:498 豁免条款点名），所以单独出现永远不算证据。六条共同的 After 模式：信息零损失，只动呈现层。

## 新人提示
用本 skill 改写后的终稿自查顺序：先扫 `—`/`–`（275 行规则）→ 再扫 emoji 与 Title Case → 最后通读语义模式。给自己的编辑器配 straight quotes 输出（关闭 smart quotes）可防弯引号复发。中文写作者注意：本 skill 面向英文文本，中文全角破折号"——"不在规则射程内，套用时需自行类比。
