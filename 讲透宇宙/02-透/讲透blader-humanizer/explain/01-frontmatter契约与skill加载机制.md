# frontmatter 契约与 skill 加载机制

## 角色定位
SKILL.md:1-20 的 YAML frontmatter 是 skill 的"可执行头部"：agent 运行时（Claude Code / OpenCode）靠它识别 skill 元数据与能力面，而不用解析正文。它决定了这个 skill 如何被发现、何时被触发、能调用哪些工具。

## 内部结构
六项字段逐行解析（锚均为 SKILL.md）：
- **name: humanizer**（SKILL.md:2）：注册名，/humanizer 命令由此而来（README.md:46/54 两端用法示例都用这个名字）；
- **version: 2.7.0**（SKILL.md:3）：与 README.md:181-193 的 Version History 联动，AGENTS.md:19 要求双处同步 bump；
- **description**（SKILL.md:4-10）：十行触发描述——写明"何时用"（editing or reviewing text）与方法论出处（Wikipedia "Signs of AI writing"），并枚举九类可检模式。这段文字是 agent 判断"当前任务是否匹配本 skill"的依据，写得像搜索关键词表；
- **license: MIT**（SKILL.md:11）；
- **compatibility: claude-code opencode**（SKILL.md:12）：声明双端兼容，与 README.md:7-39 的双端安装指引呼应；
- **allowed-tools 六项**（SKILL.md:13-19）：Read/Write/Edit/Grep/Glob/AskUserQuestion——注意**没有 Bash**：一个纯文本加工 skill 的能力面就该这么窄。

## 外部连接
frontmatter 之下（SKILL.md:22 起）是 560 行提示词本体，AGENTS.md:25 钉版 "The prompt below the frontmatter is the product"——元数据管注册与发现，提示词管行为，两者职责分明。加载链：用户 /humanizer → agent 匹配 name → 注入 frontmatter+提示词 → 按 allowed-tools 沙箱执行。

## 数据流
安装侧：git clone 进 ~/.claude/skills/humanizer（README.md:12-14）或 ~/.config/opencode/skills/humanizer（README.md:28-30）；由于 OpenCode 兼容扫描 ~/.claude/skills（README.md:39），双端用户装一份即可。运行侧：命令触发 → frontmatter 鉴别 → 提示词注入 → 改写循环。

## 设计决策
description 写成"场景+模式枚举"而非营销语，是给检索匹配优化的（agent 靠语义匹配触发 skill）；allowed-tools 显式收窄是 skill 沙箱的安全设计——humanizer 不需要执行任意命令，声明面即攻击面。纯 Markdown 实现免构建免依赖，升级=改文本。

## 新人提示
改 frontmatter 保格式缩进（AGENTS.md:24 明确要求 Preserve valid YAML frontmatter）；bump 版本时记得 README.md:181 的 Version History 同步加行；给 skill 加 Bash 权限前先想清楚——本 skill 的所有用例都不需要它。
