# explain 01 · README.md——项目门面与分发设计

## 角色定位
README.md（301 行）是全库唯一对外叙事入口：三分钟内要讲清"这是什么、为什么值得装、怎么装、装完有哪些资产"。它同时承担目录职责——图谱中 42 条 documents 边从它指向 22 个技能+agents+docs+references，是全图出度最高的枢纽节点。在 Claude Code 插件生态里，它还是 marketplace 页面的展示正文，与 .claude-plugin/marketplace.json 的描述字段共同构成"商店详情页"。

## 内部结构
七个板块递进：①Commands 表（README.md:13-23，7 命令×"你在做什么"×关键原则，如 `/spec`=Spec before code、`/ship`=Faster is safer——"更快上线反而更安全"这句反直觉口号是全库风险观的浓缩）；②Quick Start 按工具折叠（README.md:33 起：Claude Code 市场安装两行命令→Cursor→Gemini CLI→其余）；③`/build auto` 说明（README.md:30-32，强调"移除的是任务间的人肉 stepping，不是验证：每个任务仍测试驱动、独立提交"）；④Commands 之外的自动激活说明（README.md:125 附近：设计 API 自动触发 api-and-interface-design、写 UI 自动触发 frontend-ui-engineering）；⑤Project Structure 目录树（README.md:247 "23 skills (22 lifecycle + 1 meta)"，含 agents/references/hooks/双 commands/docs 七目录注释）；⑥Why Agent Skills 设计动机节（README.md:271-277：agent 默认走最短路径，跳过 spec/测试/安全评审，本库把 senior 工程师的纪律结构化喂给 agent——"These aren't generic prompts"）；⑦Google 工程文化血统+Contributing+License。血统节（README.md:279）点名 Hyrum's Law 在 API 设计、Beyonce Rule 与测试金字塔在测试、Chesterton's Fence 在简化、trunk-based development 在 git 工作流、Shift Left 与特性开关在 CI/CD——每个原则都能落到具体技能文件里找到对应步骤。

## 外部连接
向下：42 条 documents 边覆盖几乎全部资产（hooks 脚本与 .gemini 镜像等基础设施不在其列）；向旁：CLAUDE.md 与它 related 互指（CLAUDE.md:1-6 "This is the agent-skills project"是它的 agent 视角压缩版，含同构的目录结构与分阶段技能清单）。安装指南分流到 docs/ 六份 per-tool 文档（cursor-setup/copilot-setup/gemini-cli-setup/opencode-setup/windsurf-setup/getting-started），这些文档又各自 related 到 agents 或技能（如 gemini-cli-setup.md → incremental-implementation、windsurf-setup.md → security-checklist），形成"总店→分店"的导流结构。

## 数据流
读者路径：README.md:13 命令表 → 选中命令名 → 对应 `.claude/commands/*.md` → 命令文件首行 "Invoke the agent-skills:X skill" → `skills/X/SKILL.md` 全文加载。安装路径：README.md:37-38 的 `/plugin marketplace add addyosmani/agent-skills` + `/plugin install agent-skills@addy-agent-skills` → 读 marketplace.json 注册表 → CI 第三 job（test-plugin-install.yml:41-56）已把这条完整路径实测回归。无 SSH key 的用户走 README.md:42-47 的 HTTPS 兜底块。

## 设计决策
①命令表用"What you're doing"而非功能命名——卖的是工作流位置不是工具；②SSH 报错专设提示块（README.md:42-47，市场克隆默认走 SSH，无 key 用户给 HTTPS 全 URL 强制切换）——真实用户反馈的沉淀，把最常见的安装失败前置解答；③"22+1"口径反复出现（README.md:125 正文+README.md:247 目录树），为 validator 的"23 skills checked"提供人类可读对照；④血统节不谈抽象原则而谈"嵌进步骤里的位置"（README.md:279 "They're embedded directly into the step-by-step workflows agents follow"），与全库"可执行优先于说教"的立场一致；⑤Quick Start 用折叠块按工具分层——Claude Code 是一等公民（recommended 标注），其余工具按生态热度排序。

## 新人提示
读 README.md 注意两个口径陷阱：其一，"23 skills"指 skills/ 下 23 个目录，但 idea-refine 目录含 5 个文件（SKILL.md+三个支撑 md+一个脚本），实际技能相关文件 26 个；其二，命令表只是入口，真正的流程强制力在技能本体与 SessionStart 注入链里——跳过 README 直接装也能用（hook 自动注入元技能路由器），但会错过"为什么"的设计语境。对比读 CLAUDE.md（43 行）可看到同一信息的 agent 指令压缩形态，其 Conventions 节（CLAUDE.md:25-37，"Supporting files only created when content exceeds 100 lines"、Never 条款三条）是贡献新技能时真正被执法的约定。
