# explain 04 · hooks.json + session-start.sh——元技能注入链

## 角色定位
hooks/hooks.json（13 行）与 hooks/session-start.sh（28 行）构成本库的启动引导装置：在每个新会话第一刻，把 using-agent-skills 元技能全文强制注入上下文。这是"23 个技能如何被发现"问题的答案——不靠用户记得技能名，而是每次会话自动把路由器塞给 agent。整条链是 hooks.json→session-start.sh→using-agent-skills/SKILL.md 的三跳 depends_on 边（hooks/hooks.json:3-13 注册事件，hooks/session-start.sh:4 自注释 "Injects the using-agent-skills meta-skill into every new session"），图谱中最完整的因果链之一。

## 内部结构
hooks.json 只有一件事：注册 SessionStart 事件执行 `bash ${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh`（hooks/hooks.json:3-13）。session-start.sh 逻辑四步：①定位自身目录推出 SKILLS_DIR（hooks/session-start.sh:5-7，三行定位 SCRIPT_DIR/SKILLS_DIR/META_SKILL）；②jq 依赖检查（hooks/session-start.sh:9-12）——缺失时输出 INFO 级提示并 `exit 0`（提示文案自带安装指引 "brew install jq / apt-get install jq"，且明言 "Skills remain available individually"，技能仍可单独使用只是没了自动路由）；③确认元技能文件存在后 cat 全文（hooks/session-start.sh:14-15）；④`jq -cn --arg message "agent-skills loaded. Use the skill discovery flowchart to find the right skill for your task.\n\n$CONTENT"` 构造 `{"priority":"IMPORTANT","message":...}` 输出（hooks/session-start.sh:17-21）——消息头是给 agent 的行动指令，正文是 186 行路由器全文。else 分支处理元技能文件缺失（hooks/session-start.sh:22-23，同样 INFO 降级）。配套 hooks/session-start-test.sh 提供脱离 Claude Code 的独立断言（CONTRIBUTING.md related 引用它作为开发验证通道）。

## 外部连接
下游唯一消费目标是 skills/using-agent-skills/SKILL.md（186 行，被 depends_on）；同级还有两组独立脚本对（sdd-cache 缓存对+simplify-ignore 遮蔽器，各带 md 文档与测试脚本），功能互不相干只在目录上同居——注意 hooks.json 里**只注册了 SessionStart 这一种事件**：另外两组脚本服务于 PreToolUse/PostToolUse/Stop 事件，但在本仓 hooks.json 中未注册，它们是随 source-driven-development / code-simplification 技能在用户项目里按需安装的（各自 md 文档 SDD-CACHE.md/SIMPLIFY-IGNORE.md 说明用法）。

## 数据流
会话启动 → Claude Code 触发 SessionStart → 按 hooks/hooks.json 找到脚本（`$CLAUDE_PLUGIN_ROOT` 解析为插件安装根）→ 脚本读元技能文件 → jq 把"引导语+186 行全文"打包成 IMPORTANT 级 JSON 消息（jq 承担全部转义——SKILL.md 含反引号、$ 变量、反斜杠，手工拼 JSON 必炸，注释明言 "Use jq to properly escape and construct valid JSON"）→ Claude Code 把该消息注入会话上下文 → agent 从此带着完整发现流程图与六条操作行为工作。用户全程零操作。

## 设计决策
①**priority 分级语义**——正常注入用 IMPORTANT（确保 agent 注意到），两级降级（缺 jq hooks/session-start.sh:10/缺文件 :23）都用 INFO（告知但不打扰）；**hook 失败绝不搞挂会话**——牺牲自动路由换可用性，这是基础设施脚本的责任边界；②**注入全文而非摘要**——元技能就是路由表本身，摘要版会让分流依据失真；这与 docs/skill-anatomy.md "description 别含流程步骤"的告诫形成对照：那里防摘要被当成流程，这里要全文在场；③**消息头预置行动指令**（"Use the skill discovery flowchart..."）——注入不等于会被使用，第一句话就把用法说破；④脚本自定位用 `dirname $0` 而非依赖 `${CLAUDE_PLUGIN_ROOT}`——手动测试与插件环境两条路径解耦。

## 新人提示
调试注入效果最直接的办法是本地跑 `bash hooks/session-start.sh` 看 stdout 的 JSON（缺 jq 时会看到 INFO 降级消息——Linux 服务器最小安装常见，apt 装上即恢复）。想换路由内容只改 skills/using-agent-skills/SKILL.md 一处，注入链零改动。给用户项目装 SDD 缓存或 simplify-ignore 时记得：它们的事件注册要写进用户项目的 hooks.json，本仓 hooks.json 不代劳——三组 hook 是三个独立产品，不是一个捆绑包。
