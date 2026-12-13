# T4 · Unix 设计哲学实验集

> 对应主题：[T4-unix-design-philosophy.md](../knowledge/topics/T4-unix-design-philosophy.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。本集实验的结论止于"行为观察"级：验证的是工程权衡的相对差异（代码量、可观察性、维护动作），不是生产性能结论。

## E4.1 · 管道组合 vs 单体程序：同一任务的三维对照

- **覆盖知识点**：B1#3（组合原则）、B1#6（节俭原则）、B1#9（经济原则）、B1#18（一句话总纲）、B1#27（文本惯例）。
- **目的**：同一个数据任务（从 10 万行合成访问日志统计 Top-10 客户端 IP），分别用 shell 管道与 C 单体程序实现，量化对照**代码量/耗时/可调试性**三个维度——把"小程序组合优于大单体"从口号变成自己测出的数字。
- **原理预告**：管道侧每个阶段都是即装即用的过滤器（grep/sort/uniq/head），数据以"一行一记录"文本流过、接口零协商；单侧体必须自行动手实现解析、哈希计数、排序、截断全部逻辑。三维对照：代码量（wc -l）、耗时（time 实测）、可调试性（中间产物能否被独立观察——管道可逐级截流，单体只能改代码或上调试器）。
- **环境**：WSL2 + gcc + awk/grep/sort/uniq/head（coreutils 默认自带；gcc 需 `sudo apt install build-essential`，见 README）。
- **步骤**：
  1. 生成 10 万行合成日志（IP 服从 Zipf 型分布——少数 IP 占大头，脚本内置固定种子可复现）；
  2. 管道版（五件套）：
     `grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -rn | head -10`
  3. C 单体版：脚本内嵌 heredoc 现场生成 `monolith.c`（哈希链表计数 + qsort + 输出 Top-10，约 40 行）并 `gcc -O2` 编译，处理同一输入；
  4. 两侧各跑 3 轮（合计耗时）；逐级截流演示：在管道第 1/2/3 级后各插 `| head -3` 查看中间产物；
  5. 一键复现：`bash labs/scripts/t4-pipeline-vs-monolith.sh`。
- **预期观察**：三维对照表——**代码量**：管道 1 行 vs C 约 40 行（一个数量级以上）；**耗时**：C 版显著更快（实测约 35 倍——管道付出 5 次进程创建与两次全量排序的文本往返；WSL2 上只看数量级）；**可调试性**：管道任意一级后接 `head -3` 即可检查该级输出（IP 提取对不对、计数准不准），C 版无中间产物可看，只能在代码里加 printf 或上 gdb。两版 Top-10 结果应逐行一致（对拍）。
- **判读与排错**：两版结果不一致 → 先查 grep 正则是否误吞（如日志首字段非 IP 的行）；管道排序出奇慢 → 检查 locale（`LC_ALL=C` 用字节序比较可显著加速 sort）；C 编译失败 → 确认 build-essential 已装；C 快 35 倍是否推翻组合原则？——把任务改成"Top-10 URL"再数两版改动行数（见 Q1），并问自己：省下的 35 倍机器时间，值不值多写的 40 行与失去的逐级可观察性（经济原则：程序员时间贵于机器时间）。**可证伪标准**：能现场给出三个维度的具体数字，并演示"管道逐级截流检查中间产物"这个单体没有的能力。**行为观察级提醒**：耗时的绝对值在 WSL2 无意义，只有相对数量级可谈。
- **优化与变体**：Q1：任务改成"Top-10 URL"时两版各要改几处？（管道改一个 grep 模式 vs C 改解析函数——组合原则的维护性收益）；Q2：把五件套换成 `awk '{c[$1]++} END{for(k in c) print c[k],k}' access.log | sort -rn | head`（单进程计数、免两次 sort），何时更快？（数据规模 vs 去重基数的权衡——多样原则：不迷信唯一管线）；V：`grep -oE ... access.log | wc -l` 与总行数对比，验证提取完备性。

## E4.2 · 透明性实证：strace 下两个程序的行为可预测性

- **覆盖知识点**：B1#7（缄默）、B1#8（补救）、B1#16（透明原则）、B1#22（透明≠可显）。
- **目的**：用 strace 对照观察两个完成同类任务的程序——A 行为可预测（成功静默、失败大声、syscall 与意图一一对应），B 行为不可预测（吞错、谎报成功、隐藏额外行为）——实证"可显性"的排错价值与"缄默+补救"这对原则为什么必须成对出现。
- **原理预告**：strace 把程序的系统调用面变成可观察文本（[11] 第 17 章的工具）。可预测程序的 syscall 序列可直接读出意图（open→read→write）；不可预测程序的序列包含意图之外的行为（隐藏的配置读取、向外的 connect 尝试），且输出与退出码不反映真实成败——放进管道后下游既被 banner 污染、又无法检测失败。
- **环境**：WSL2 + strace（`sudo apt install strace` 若缺）+ python3（两个标本程序由脚本内嵌生成）。
- **步骤**：
  1. 脚本生成两个标本：`clear.py`（成功=只输出变换后的数据、零 chatter；失败=stderr 一行错误+exit 1）与 `opaque.py`（打印 banner、读配置文件、多处 `except: pass` 吞错、隐藏一次 socket connect 尝试、无论如何 exit 0 并打印 Done）；
  2. 正常路径：`strace -f -e trace=file,network python3 clear.py in.txt` 与 opaque 版各跑一次，对比 syscall 序列；
  3. `strace -c` 统计两版 syscall 计数差异；
  4. 失败路径：输入不存在的文件，对比两版的 stdout/stderr 与 `echo $?`；
  5. 管道污染演示：`python3 opaque.py in.txt | wc -l` vs `python3 clear.py in.txt | wc -l`；
  6. 一键复现：`bash labs/scripts/t4-transparency.sh`。
- **预期观察**：opaque 的 strace 里可见**意图之外的** openat（配置文件）与 socket/connect（对外尝试）；失败时 opaque 静默且 `echo $?`=0（吞错+谎报成功），clear 版 stderr 一行错误、退出码 1；成功时 clear 零多余输出（缄默），opaque 的 banner/Done 混入 stdout（`wc -l` 计数被污染）。
- **判读与排错**：strace 里 python 解释器自身 syscall 噪声大 → 用 `-e trace=file,network` 只看文件与网络面；若 connect 看不到 → 确认 opaque 标本里 socket 调用未被更早的异常短路。**可证伪标准**：能指着 strace 输出说出"这个程序多做了什么、吞了什么"，并回答"opaque 放进管道，下游如何被坑"（banner 混入数据流、失败不可检测——这正是 B1#7 与 B1#8 必须成对的原因）。
- **优化与变体**：Q3：把 opaque.py 修成符合缄默+补救的最小改动清单？（吞错→冒泡；恒 exit 0→按真实结果；删 banner/Done）；V：`strace -c` 两版 syscall 总数对比并解释差异来源；Q4：为什么"无输出即成功 + 非零退出码"是进程级契约？（shell/CI/make 全靠退出码组合程序——对照 E4.3 的 make 判断目标是否需重建）。

## E4.3 · 微语言案例：make 声明式流水线 vs 命令式脚本

- **覆盖知识点**：B1#10（生成原则）、B1#15（表示原则）、B1#23（微语言四级阶梯）、B1#24（make=声明式祖师）、B1#25（微语言三检验）。
- **目的**：同一个多步骤数据流水线（过滤→聚合→报告，带步骤间依赖与增量重建），分别用 make（声明式微语言：规则即数据、make 是解释器）与 Python（通用语言手写控制流）实现——体会"把控制流知识折入数据、让通用引擎解释执行"的生成原则。
- **原理预告**：Makefile 里依赖关系是数据（规则行），执行顺序、增量重建、并行调度全部由 make 引擎统一处理，手写控制流为零；Python 版必须自己写"哪些步骤脏了要重跑"的 mtime 判断。改需求=改数据行；引擎赠品（-n dry-run、-j 并行、-B 强制全量）白拿。
- **环境**：WSL2 + make + python3 + awk。
- **步骤**：
  1. 脚本在 /tmp/t4-micro 准备原始数据 raw.txt（1000 行 name,value）与两版实现：`Makefile`（三条规则：filtered.txt←raw.txt 用 awk 过滤、agg.dat←filtered.txt 用 awk 聚合、report←agg.dat 排序取 Top-5；阈值做成变量）和 `pipeline.py`（等价三步 + 手写 mtime 增量判断）；
  2. 首次 `make report`：观察三步依序执行；
  3. 再次 `make report`：输出 `make: 'report' is up to date.`（零工作）；`python3 pipeline.py` 第二次也应零重跑——对照两版为此付出的代码量（wc -l）；
  4. 部分失效：`touch filtered.txt` 后 `make report`——只重跑下游两步（raw→filtered 不重跑）；
  5. 引擎赠品：`make -n report`（dry-run 预演，正是 -n 惯例的现场教学）、`make -j4 report`（免费并行）；
  6. 一键复现：`bash labs/scripts/t4-microlanguage.sh`。
- **预期观察**：**代码量**：Makefile 15 行 vs Python 35 行（其中 mtime 脏检查为纯手写）；**增量性**：`touch filtered.txt` 后 make 只输出聚合与报告两步命令；**并行**：`make -j4` 下无依赖的步骤交错执行（本流水线是线性依赖，可加一条旁路规则观察并行，见变体）；改过滤阈值 `make report FILTER=4000` 只需传变量，Python 版要改代码或加参数解析。
- **判读与排错**：第二次 make 仍重跑 → 检查规则目标文件名与实际产物是否一致、是否误标 `.PHONY`；make 说 nothing to be done → 目标名拼写；Python 版第二次也重跑 → mtime 比较符写反（dep < target 才算新）。**可证伪标准**：能演示"改一个中间输入→只重建其下游"与"`make -j` 免费并行"两个引擎赠品，并说出 Python 版要多少行手写代码才等价。
- **优化与变体**：Q5：按 B1#23 的判定标准，make 属于微语言哪一级、为什么？（命令语言：有动作语义、语法不递归、无一般控制流）；Q6：需求升级为"过滤条件含 if/else 逻辑"时，继续扩 Makefile 还是换通用语言？（PostScript 教训：微语言越级即失紧凑与透明）；V：`make -n report` 与 `make -B report` 对照 dry-run 与强制全量；Q7：用 B1#25 三检验给 make 打分（正确性可验证/错误消息可读/能否被工具生成——Makefile 本身可由 configure 生成，正是其生态位）。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E4.1 | #3 #6 #9 #18 #27 |
| E4.2 | #7 #8 #16 #22 |
| E4.3 | #10 #15 #23 #24 #25 |

未覆盖条目（#1–2 #4–5 #11–14 #17 #19–21 #26 #28–37）为纯记忆型原则陈述或属其他主题的运行域——SPOT/配置五层本质是设计评审判断（mini 验证见各工程日常）；IPC 阶梯与 SCM_RIGHTS 的运行验证属 T3/UNP2 域；[2003·Raymond] 批判视角（#36）无本机实验载体——均已在主题文件中标注衔接去向。
