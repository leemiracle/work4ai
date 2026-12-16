# ECC 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列。
> 底账见 CAPABILITY.md（25 条）；本篇只列值得变成 skill/武器库卡的 6 条 9/10 与 5 条 8/10 观察。

## 9/10 直列

### 1. `claude -p` LLM 判卷最小骨架（源自 c1+d3）
- **完整配方**：四步管线——①提示词模板字符串替换（占位符 {steps_description}/{tool_calls}，模板放技能根 prompts/ 用 `Path(__file__).parent.parent` 锚定与 cwd 无关）；②`subprocess.run(["claude","-p",prompt,"--model","haiku","--output-format","text"], timeout=60)`；③剥 markdown 围栏；④json.loads+逐值 int()+仅留 list，异常一律告警+空 dict 降级。配责任分界：语义匹配（模糊层）外包 LLM 且模板明令 "Do NOT use regex"；时序（确定层）用时间戳代码判。容错分级：必需品（spec）重试救、证据品（分类结果）容错降级。输入截断硬预算 input[:500]/output[:200]。测试 patch 掉 classify_events 零 API 成本。
- **为什么 9/10**：85 行 classifier.py + 122 行 grader.py 全链实证（skill-comply 技能可跑 `--dry-run` 零成本）；"LLM 当阅卷员"是评测/合规/轨迹分类/守门的通用需求；模糊层/确定层分界与容错分级两条原则有清晰正误对照（regex 反例明写进模板）。
- **落点**：新武器库卡 `llm-judge-minimal`；与 ml-experiment/eval 工作流、cs-ai-agent antihalluc 三真验证器互引（那边是"验证事实"，这边是"判定归属"——互补面）。

### 2. stream-json 双流配对解析器（源自 c2）
- **完整配方**：解析 `claude -p --output-format stream-json`：assistant 消息的 tool_use 事件按 tool_use_id 挂 pending 表 → user 消息的 tool_result 配对 pop → **未配对的 pending 也补空 output 事件**（中断的调用同样算证据）；input/output 各截 5000 控存储；配 `re.sub(r'[^a-zA-Z0-9\-_]', '_', id)` + `resolve().relative_to(base)` 防路径穿越；沙箱跑法 `--max-turns 30 --add-dir sandbox --allowedTools Read,Write,Edit,Bash,Glob,Grep`。
- **为什么 9/10**：解析 Claude Code 会话流是一切遥测/评测/复盘工具的地基；"未配对补空"这个细节决定了中断轨迹不丢证据（多数自研解析器会静默丢）；runner.py:93-161 现成可搬。
- **落点**：武器库卡（Claude Code 轨迹解析标准件）；直接服务用户侧 mini_claude.py 遥测线与讲透ClaudeCode-REA 逆向线（09 子代理/10 上下文持久化两册的配套工具）。

### 3. 宣称 vs 实现差集审计法（源自 d2）
- **完整配方**：对目标仓的文档宣称逐条 grep 实现，固定三源清单——①帮助文本/参数枚举（宣称值 vs 实现分支是否覆盖）；②技能/指南的步骤流宣称（每步找对应代码，"计数+log+exit 0"是典型假实现）；③config/清单键（声明键 vs 实际读取键的差集）；附极端形态检查：核心卖点是否默认关闭。产出=差集清单（宣称/实现/证据锚三列）。
- **为什么 9/10**：本仓 8+ 处实证（codex/custom bail、evaluate-session 零提取、八键消费两键、observer enabled:false、29 rules 实为 28）；与 UCCL e11（注释-代码漂移家族）、openclaw e4（计数口径差一家族）互证成 fleet 级跨仓家族——三轮连续命中说明这是读任何 agent 工具仓的标配动作而非个例。
- **落点**：understand 流水线 DISPATCH/EXPLAIN 派发模板标准条款（与"行号锚从源码核实禁止凭记忆"并列的文档面姊妹条款）；进 pipeline-bin 模板即全 fleet 受益。

### 4. hooks 门禁失败即透传三原则（源自 a2）
- **完整配方**：旁路检查点包装层三件——①stdin 透传契约（读原始输入记 truncated，上限 1MB）；②声明式门控（每条 hook 自带 profiles 参数+ECC_DISABLED_HOOKS 精确逃生舱，未声明默认 standard+strict 启用）；③铁律=包装层任何异常路径（门控未启用/脚本缺失/run 抛错）都原样写回 raw 并 exit 0；退出码契约 0 放行/2 阻断；性能件=惰性 require（读源码正则探测 module.exports+run 才进程内调，明示 legacy 模块作用域副作用风险，无导出走 spawnSync 30s 超时）。
- **为什么 9/10**：run-with-flags.js 182 行全链实证（31 条注册中 24 条经它）；"门禁挂了不能搞挂用户会话"是一切旁路检查点的第一设计律；用户自己写 Claude Code hook（freeze-window/update-config 场景）时是直接模板。
- **落点**：武器库卡（Claude Code hook 开发配方）；与 update-config skill、讲透ClaudeCode-REA 07 册（hooks 33 事件逆向）互引。

### 5. 提示独立性三档测量（源自 d4）
- **完整配方**：测"指导是否真改变行为"——同一任务自动生成三档递减严格度场景：supportive（提示词点名支持技能）/neutral（不提技能）/competing（指令与技能对着干），各跑真实 claude -p 抓工具轨迹，按 spec 步骤配对计遵守率横向对比；低于阈值即建议升格为 hook。三档定义现成于 scenario_generator.md:41-45。
- **为什么 9/10**：比"跑一遍看输出"高一个方法论档次——一次同时测出 independence（用户没提它时是否仍生效）与 robustness（顶不顶得住对抗指令）；用户 fleet 的人格卡/分支卡/skill 评测（cs-ai-agent 55 卡体系）是直接消费者。
- **落点**：prompt-engineering/eval 类 skill 增强节（三档场景生成器模板+遵守率对比口径）。

### 6. 镜像树 md5 治理配方（源自 c3+e3）
- **完整配方**：审计复制粘贴镜像树三步——①逐目录 md5/diff 对比正典 vs 镜像；②结构差异维度分离（镜像侧多出的接口元数据如 openai.yaml 是良性结构差，必须从内容漂移里滤掉，否则告警噪声淹没真漂移）；③漂移方向判定（正典新、镜像旧是常态方向）+缺失文件清单；注意自指目录（镜像独有非正典投影）。前提结论写进报告头：没有 CI diff 门禁就没有同步。
- **为什么 9/10**：本仓 34=33+1 自指、10 漂移+2 缺失、fal 参数两代命名同行并存的完整现场；多编辑器/多仓/monorepo 复制件同步审计通用；"良性结构差过滤"是从噪声里救信号的关键步，多数人 diff 全树直接被 28 处不一致劝退。
- **落点**：武器库卡（多树同步审计）；understand 流水线镜像审计条款；给 ECC 类配置仓提 PR 前的自检动作。

## 8/10 观察（未达直列，留档）

- **三态标记段托管注入**（a5）：BEGIN/END 标记三态机+CRLF 兼容是教科书级配方，但消费场景窄（写"往用户配置注入托管段"类工具才用）；等真实需求出现再升卡。
- **唯一活口径文件模式**（d1）：Current Truth 节一句话纪律，进 harness-engineering 的指令文件规范或 README 状态表惯例即可，单独成卡密度不足。
- **日历 round-trip 校验**（a6）：防御模式本身是一条好武器（getMonth 回读比对），与 openclaw e2（Date.UTC 九月陷阱）互证成 Date 家族；作为武器库条目足够，无需 skill 化。
- **嵌套 claude 防自环双开关**（c4）：CLAUDECODE=''（宿主身份标记）与 ECC_SKIP_OBSERVE=1（观察者逃逸标记）两处实证、语义区分有价值，但配方本体太薄（一个 env 开关）；等 fleet 内第三个实例出现再考虑升格成"嵌套 agent 卫生"卡。
- **CJS tree-sitter 盲区**（e4）：流水线价值真实（scripts/ 函数级节点不可靠），但建议不单独成卡——与 openclaw c1/c2（TS Compiler API 重扫+NodeNext 后缀映射）、UCCL e1（C/C++ 七类盲区）合并成"多语言提取盲区总清单"一张卡时一并收录，单语种碎片化反而难查。

## 汇报线

六条 9/10 候选的落地动作已列（1/2/4/6 武器库卡、3 进 pipeline-bin 派发模板、5 进 prompt/eval skill 增强节）；CAPABILITY.md 是完整五类 25 条底账（a6/b5/c4/d5/e5）。
