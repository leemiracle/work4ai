# 11 · ralph-wiggum 循环：Stop 钩子造出的自指会话，与状态文件路径两说

> 定位：ralph-wiggum 把"让 Claude 反复做同一件事直到做完"做成了一条产品化的反馈回路：一个 slash 命令写状态文件，一个 Stop 钩子在每次想收笔时拦截、递增计数、把原始 prompt 原样回灌。本篇拆这条回路的三个部件（setup 脚本 / stop 钩子 / cancel 命令），重点讲 completion promise 的防撒谎设计与一处文档级路径勘误——`.claude/ralph-loop.local.md` 与 `.claude/.ralph-loop.local.md` 之辨。

## 一、角色定位：把 bash while-true 搬进会话内部

`plugins/ralph-wiggum/README.md:7` 引用 Geoffrey Huntley 原话："**Ralph is a Bash loop**"——外部 `while true` 每轮把同一 prompt 文件喂给 agent 直到完成；名字取自《辛普森》Ralph Wiggum（`:9`）。原生做法要在 Claude Code 外套进程，目录/会话/终端全要重新接线。

本插件把循环搬进**会话内部**：Stop 钩子（`hooks/hooks.json` 注册 `Stop → hooks/stop-hook.sh`）在 Claude 每次试图结束回合时被调，读状态文件决定放行与否——不放行就返回 `{"decision": "block", "reason": <原始 prompt>}`，宿主把 reason 喂回作下一轮输入。README 示意（`:15-25`）五步：干活 → 想退出 → 拦下 → 同一 prompt 回灌 → 重复直到完成。与第 09 篇 hookify 的 Stop 用法对照：hookify 做单次完成检查，ralph 做无限循环引擎——同一协议端点的两种极端用法。

## 二、内部结构：三部件与一个状态文件

**部件一：`/ralph-loop` 命令**（`commands/ralph-loop.md`，19 行）。frontmatter：`allowed-tools` 只放行 setup 脚本（`:4`）、`hide-from-slash-command-tool: "true"` 防模型自己发现并乱起循环（`:5`）。正文一个 ```! 块同步执行 setup（`:12-14`）+ 给 Claude 的说明（`:16`）+ 全插件最重要一句 CRITICAL RULE：completion promise 只能在陈述**完全且无歧义为真**时输出，"Do not output false promises to escape the loop, even if you think you're stuck"（`:18`）。

**部件二：setup 脚本**（`scripts/setup-ralph-loop.sh`，204 行）。`--max-iterations` 带正整数校验（`:73`）、`--completion-promise`（`:87-102`）。核弹级提示出现两次："This loop cannot be stopped manually! It will run infinitely unless you set --max-iterations or --completion-promise"（`:166-167`）。落盘在 `:140-150`：`cat > .claude/ralph-loop.local.md` 写 frontmatter + prompt——五字段 active/iteration/max_iterations/completion_promise（引号转义 `:134-138`）/started_at。

**部件三：stop 钩子**（`hooks/stop-hook.sh`，178 行 bash），技术密度所在：读 stdin（`:10`）→ 状态文件不存在放行（`:15-18`）→ sed 抽 frontmatter 逐字段取值（`:21-25`）→ 数值字段正则校验，损坏即删文件安全退出（`:28-48`）→ 达上限删文件放行（`:51-55`）→ jq 取 `transcript_path`（`:58`）→ `grep '"role":"assistant"' | tail -1` 找最后助手消息（`:81`）→ jq 抽 text 块拼接（`:90-95`）→ 设了 promise 则 `perl -0777 -pe` 非贪婪提取 `<promise>...</promise>` 并空白归一（`:119`）→ 字面比对命中删文件放行（`:123-127`）→ 否则 iteration+1，awk 取 frontmatter 后的 prompt（`i>=2` 防御 prompt 含 `---`，`:136`）→ sed+mv 原子更新计数（`:154-156`）→ 输出 `{"decision": "block", "reason": $prompt}`（`:167-174`）。

**部件四：`/cancel-ralph`**（`commands/cancel-ralph.md`，19 行）：`test -f` 探存在 → Read 取 iteration → `rm` → 报告（`:11-18`）；allowed-tools 精确到三条命令（`:3`）——无限循环唯一的用户侧逃生门。

## 三、外部连接：路径两说勘误

状态文件路径在本插件文档里**两说并存**，真值在代码：

- **真值侧**：setup 写 `.claude/ralph-loop.local.md`（`setup-ralph-loop.sh:140`），stop 钩子读同名（`stop-hook.sh:13`），cancel 用同名（`cancel-ralph.md:3,11,17`），setup 的监控提示同指（`:54,57,164`）——四处一致。
- **错说侧**：`commands/help.md:49` 写 "Creates `.claude/.ralph-loop.local.md` state file"，`:69` 同错——文件名前多一个点。

照 help.md 手动找/删状态文件会一无所获，循环照跑。典型"文档与代码分头演化"事故，印证读仓铁律：**运行时事实以脚本为准**。help.md 126 行长文档易引入拼写级漂移；两份 19 行命令文件反而与代码一致。

外部依赖：stop-hook.sh 硬依赖 `jq`（`:58,90,167`）与 `perl`（`:119`）；直接消费会话 JSONL 内部格式（`"role":"assistant"` 行结构、`.message.content[].type=="text"` 形状，`:81-95`）——Claude Code 改 transcript 格式它就碎，好在每次失败都防御性退出（找不到消息、jq 失败、空文本全走"删状态+停止"，`:71-112`）。

## 四、数据流：一轮迭代的完整闭环

从 `/ralph-loop "Build a REST API" --completion-promise 'DONE' --max-iterations 20` 起步：```! 块执行 setup（缺 `.claude` 则 `mkdir -p`，`:131`）→ 状态文件落盘 iteration=1 → 干活 → 试图收笔 → stop 钩子读 transcript 最后一条助手消息 → 无 `<promise>DONE</promise>` → 计数改 2（原子写）→ block+原始 prompt → 宿主喂回同一会话 → Claude 看到上一轮文件产物（README:30-33："prompt 永不变、工作留在文件里、每轮读到修改后的文件与 git 历史"）→ 直到 promise 字面匹配或迭代到 20。防撒谎机制双向：命令的 CRITICAL RULE（`ralph-loop.md:18`）启动前注入，setup 的 "STRICT REQUIREMENTS"（`:186-198`）与每轮 systemMessage（`:160`）反复强化。一个 shell 细节：`==` 在 `[[ ]]` 里是 glob 匹配，promise 含 `*`、`?`、`[` 会错——作者换 `=` 字面比较并留注释（`:121-123`），老手防御功。

## 五、设计决策与批判

四个亮点。其一，**状态外置于 markdown**：状态文件同时是 prompt 存储、计数器、监控面板（`grep '^iteration:'` 查进度，`:54`），`.local.md` 后缀贴合"本地态不入库"约定。其二，**fail-open 全套防御**：transcript 缺失、格式异变、数值损坏一律删状态放行——故障语义是"停下"而非"卡死"。其三，**promise 诚实约束**：把"何时完成"从模型自评改成显式合同文本，三处位置反复强化。其四，**原子计数**（`:154-156`）防并发丢失。

批判三点。默认无限循环是危险默认——不给 `--max-iterations` 就永不停，"危险默认+文字警告"不如"安全默认+显式解锁"；frontmatter 行式 grep 解析，promise 值含冒号或引号只被部分处理（`:25` 的 sed 只剥整层双引号）；cancel 依赖 slash 命令可用，会话失控时用户还得靠 Ctrl-C——"cannot be stopped manually" 反过来也是产品坦白。

## 六、新人提示

首次试跑永远带 `--max-iterations 3`，小任务体验三轮再上真实任务；另开终端 `grep '^iteration:' .claude/ralph-loop.local.md` 盯进度，别在原会话里问模型（污染 transcript 干扰 promise 提取）。promise 选**外部可验证**短语（"all tests pass"）而非模糊的 "done"——诚实约束只对可证伪陈述有意义。排查"循环不停"按序查：promise 是否逐字输出（归一后大小写仍敏感）、`max_iterations` 是否 0（unlimited）、是否在 help.md 指引下找错路径——真值永远是 `.claude/ralph-loop.local.md`，没有第二个点。

📌 下一篇（12）是组 2 收官：两套 hooks.json schema、OIDC 无密钥 CI、注入防护与 NodeNext 双盲区——工程与 CI 层的最后一块拼图。

✍️ 练习：带 `--max-iterations 3` 跑一次循环，中途在另一终端 `cat .claude/ralph-loop.local.md` 观察 iteration 字段递增；再故意在回复里输出 `<promise>错误短语</promise>`，验证字面不匹配时循环继续——亲身理解 promise 是精确合同而非语义判断。
