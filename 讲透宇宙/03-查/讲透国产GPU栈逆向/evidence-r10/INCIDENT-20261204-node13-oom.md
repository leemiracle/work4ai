# 事故记录：2026-12-04 12:10 节点 13 全局 OOM（由本会话脚本引发）

## 事实（来源：节点 13 `dmesg -T`，2026-12-04 12:47 只读查询；`free -g`；`nvidia-smi --query-compute-apps`）

```
[五 12月  4 12:10:13 2026] VLLM::Worker invoked oom-killer: gfp_mask=0x6200ca(GFP_HIGHUSER_MOVABLE), order=0, oom_score_adj=0
[五 12月  4 12:10:13 2026] oom-kill:constraint=CONSTRAINT_NONE,...,global_oom,task_memcg=/user.slice/user-0.slice/session-16090.scope,task=python3,pid=2811401,uid=0
[五 12月  4 12:10:13 2026] Out of memory: Killed process 2811401 (python3) total-vm:661670000kB, anon-rss:660935832kB, file-rss:0kB, shmem-rss:0kB
[五 12月  4 12:10:19 2026] oom_reaper: reaped process 2811401 (python3), now anon-rss:0kB
OOM 相关行计数: 3（整个 ring buffer 仅此一次事件）
进程表快照（OOM 时刻）：2811401 python3 rss 165,233,958 页(≈627GiB)；2812740 python3 rss 86,724,289 页(≈331GiB)；10440 VLLM::Worker_TP0_EP0；10513 VLLM::Worker_TP1_EP1
```

- 12:47 复查：`free -g` used 36G / avail 961G；`nvidia-smi` 在产进程 PID 6905/6906/8525/9462(VLLM::EngineCore)/9633/10440(VLLM::Worker_TP0_EP0, 18914MiB)/10513(VLLM::Worker_TP1_EP1, 18914MiB) **全部仍在**；load 0.06；本会话遗留进程 0。

## 根因

本会话在节点 13 运行的沐曦 `.mc_fatbin` 解析脚本 `/tmp/mcbundle_ro.py`（两次迭代）：
1. 第一版把 24 字节魔数 `__CLANG_OFFLOAD_BUNDLE__` 当成 16 字节 → 在 `o+16` 读 `(version, count)` 得到 `count = 0x5F5F454C`（"LE__"，≈15 亿）→ `for j in range(n)` 无上界地向列表追加条目 → 内存爆炸。该次 ssh 调用超时被杀，但 python 子进程存活继续吃内存。
2. 第二版（加 `n > 64` 上界，仍读错偏移）启动时与第一版并存 → 两进程合计占用约 940GiB，触发主机全局 OOM。
3. 12:11 本会话按 PID `kill -9` 清掉第二版与 bash 包装；第一版已于 12:10:13 被 OOM killer 杀掉。

## 影响

- **被杀进程 = 本会话脚本**（OOM killer 按 score 选最大 RSS），不是业务进程。
- **但在产业务在 12:10:13 前后经历了主机级内存耗尽**：OOM 由 `VLLM::Worker` 的内存分配触发，说明该 Worker 当时已拿不到内存；其是否出现请求超时/卡顿/重试**未知**（本会话无法核实，需业务侧回看 12:09–12:11 的服务日志）。
- 节点 13 的 GPU 显存未被本事故触及（脚本只用主机内存）。

## 纠正措施（已生效）

- 远程一次性解析脚本：①先对**单个**样本打印逐字段诊断再跑全量；②所有来自文件的头字段做上界/区间校验（`n <= 64`、`ln <= 256`、`o+eo+es <= end`）；③`ulimit -v 8388608`（8GB）兜底；④ssh 超时后立即 `ps` 查遗留并按 PID 清理；⑤大文件能本地解析就不上生产节点（本例 896MB 完全可以 scp 到本机跑）。
