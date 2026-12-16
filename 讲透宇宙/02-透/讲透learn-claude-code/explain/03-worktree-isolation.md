# 03-worktree-isolation：任务是控制面，worktree 是执行面

主文件：`agents/s12_worktree_task_isolation.py`（全文 780 行，系列最长终局）· 三大件：EventBus（:82）/ TaskManager（:121）/ WorktreeManager（:224-225）

## 角色定位

s12 是 12 个 session 的收官之作，解决并行执行的最后一块拼图：多个 agent 同时改同一个仓怎么办？文档字符串第一句就给出架构宣言——"Tasks are the control plane and worktrees are the execution plane"（:6）：任务管"要做什么"，worktree 管"在哪做"，两者靠 task_id 铰接。README 的 s12 座右铭同义（:48）。文件头给出两份持久化契约样例——`.tasks/task_12.json` 单任务卡片（:8-14）与 `.worktrees/index.json` 全局注册表（:16-27）——与方法论口号"Isolate by directory, coordinate by task ID"（:29）。它是唯一引入三个协作类的 session，预演了多 agent 系统的控制面/执行面分离。

## 内部结构

启动链先于三大件：`detect_repo_root` 用 `git rev-parse --show-toplevel` 探测（:52-67），失败退回当前目录（:70），持久化状态因此锚定仓库根。三大件依次登场。

**EventBus**（:82-117）：append-only 事件流。`emit` 把 {event, ts, task, worktree, 可选 error} 一行 JSON append 到 `.worktrees/events.jsonl`（:104-105）；`list_recent` 取末 N 条 clamp 在 1-200（:108），坏行降级为 parse_error 而非崩溃（:113-116）。**TaskManager**（:121-216）：一任务一文件的持久任务板。启动时 glob `task_*.json` 扫最大 id 续号（:125、:127-134）；create 写九字段卡片（id/subject/status/owner/worktree/blockedBy/时间戳，:148-159）；update 校验状态白名单（:173）；bind_worktree 绑定即把 pending 推进 in_progress（:187-188）；list_all 渲染 `[ ]/[>]/[x]` 三态看板（:208-215）。**WorktreeManager**（:224-470）：执行面管家，构造时探测 git（`git_available` :234），非 git 仓把 worktree 工具判死刑（:250-251）；名称白名单正则 `[A-Za-z0-9._-]{1,40}`（:278）。

随后两个模块级实例缝合三件：TASKS 与 EVENTS（:219-220），WORKTREES（:473）——依赖注入方向：WorktreeManager 持有另两者引用，跨面联动全走构造参数。最后 TOOL_HANDLERS 16 条（:535-552）把它们暴露为 task_*/worktree_* 工具。

## 外部连接

与系列前作的连接：bash/read/write/edit 四件套原样保留（:477-532），s02 的 safe_path 逐字复刻（:477-481），agent_loop 骨架不变但补了关键一步——handler 调用包进 try/except（:745-748），因为 WorktreeManager 会主动 raise（重名 :286、非法名 :279-281），没有这层兜底一个坏参数就炸掉整个循环；s02 时代工具函数自吞异常所以裸调用（:126）无害。s_full 走另一条路：任务板换成带依赖图的 task_update（s_full :590），"文件任务板"思想同源。与 git 的连接是本文件的本质：`git worktree add -b wt/<name> <path> <base_ref>`（:298）创建同仓多工作目录，每个 worktree 挂独立分支 `wt/{name}`（:291）；remove 走 `git worktree remove` 可选 --force（:404-408）。

## 数据流

以一次"并行改认证模块"任务为轴。①模型调 `task_create`：TaskManager 写 `.tasks/task_13.json`（status=pending）。②调 `worktree_create(name="auth-refactor", task_id=13)`：先发 `worktree.create.before` 事件（:292-296）→ git 建 worktree 与分支 → 写 entry 进 index.json（:300-311）→ 反向调 `TASKS.bind_worktree` 推进 in_progress 并登记 worktree 名（:313-314）→ 发 `create.after`（:316-325）；任一步失败发 `create.failed` 带 error 并 re-raise（:327-334）。③此后改动全走 `worktree_run(name, command)`：命令在该 worktree 目录下执行（cwd=path，:383），黑名单复用（:368），超时放宽到 300 秒（:386）——与主工作区物理隔离。④收尾二选一：`worktree_keep` 标 kept 留档（:456-457）；或 `worktree_remove(complete_task=True)` 一键三连——git 删目录、任务置 completed、解绑（:410-423），索引条目转 removed 留痕（:425-430），前后发事件。⑤回读：`worktree_events` 拉最近事件（:551）。事件流是唯一时间线真相，可回放。

## 设计决策

一、**控制面/执行面分离，task_id 是唯一外键**。任务卡记 worktree 名（:13），worktree 条目记 `task_id: 12`（:24），双向可查；且两侧可独立存在（:287 的 task_id 可选）。二、**append-only 事件 + 状态机快照双轨**。events.jsonl 只增不改，index.json 与 task 卡是可变现状——回放看前者，决策看后者。三、**remove 不物理删除索引条目**，只置 `status: removed`（:428-429）：注册表本身就是历史。四、**三段式事件（before/after/failed）**：before 证明"打算做"，after 证明"做成"，failed 带 error 证明"怎么死的"。五、**优雅降级**：非 git 仓只打警告（:762-763）并把 worktree 工具留成运行时报错（:250-251）。局限明说：无锁并发（同名 create 查重 :285 非原子）；`blockedBy` 字段写了却无调度逻辑消费（读者作业）。

## 新人提示

读 780 行别顺序读，按"1+3+16"切块：先 :8-27 两份 JSON 样例（契约），再三个类各读构造器与一个代表方法（EventBus.emit / TaskManager.bind_worktree / WorktreeManager.create），最后扫 :535-552 的 16 条 handler 看全景。动手实验：①在测试仓依次 task_create → worktree_create → worktree_run("ls") → worktree_remove(complete_task=True)，cat events.jsonl 对照三段式事件；②故意同名 create 两次，验证 :286 报错如何经 :745-748 的 try/except 变成模型可读 Error 串。三个易错点：分支名是 `wt/<name>` 固定前缀（:291），删 worktree 不删分支；REPO_ROOT 与 WORKDIR 是两个目录（:47/:70），任务与事件落前者，bash/read/write 锚后者；`complete_task=True` 是不可逆联动（:410-413），只想删目录不结任务时留默认 False。系列坐标：s01 给循环、s02 给工具插座、s07 给任务板雏形，s12 把任务板与磁盘隔离焊在一起——"多 agent 并行互不踩脚"的最小完整系统至此成形。
