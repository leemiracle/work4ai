# labs — 按知识点设计的实验体系

> 实验是"读厚"的最后一环：每个考点不止要背下来，还要**亲手让它发生一次**。本目录与 `knowledge/topics/` 一一对应（T1–T8），实验的"覆盖知识点"节指回主题文件 B1 表。

## 分级

- **E · 动手实验**：完整 8 节（覆盖知识点/目的/原理预告/环境/步骤/预期观察/判读/优化与变体），可在 WSL2 复现；
- **V · 迷你验证**：一行命令级的观察点，穿插在步骤内；
- **Q · 思考题/变体**：改参数预测结果，验证理解的试金石。

## 环境总设置（WSL2 + Ubuntu，一次性）

```bash
# 1. 工具安装
sudo apt update && sudo apt install -y tcpdump netcat-openbsd iperf3 nmap strace python3 build-essential bsdextrautils

# 2. tcpdump 免 sudo（可选，或实验时直接 sudo）
sudo setcap cap_net_raw,cap_net_admin+eip $(which tcpdump)

# 3. 环境预检（逐项应输出 OK）
grep -qi microsoft /proc/version && echo "OK: WSL2" || echo "MISSING: 非WSL2（裸Linux亦可，标注差异即可)"
command -v tcpdump >/dev/null && echo "OK: tcpdump" || echo "MISSING: tcpdump"
command -v nc >/dev/null && echo "OK: netcat" || echo "MISSING: netcat"
command -v python3 >/dev/null && echo "OK: python3" || echo "MISSING: python3"
sudo modprobe sch_netem 2>/dev/null && echo "OK: netem(需root)" || echo "NOTE: netem 不可用（T2 受限，标〔需扩展环境〕）"
ss -V >/dev/null 2>&1 && echo "OK: ss" || echo "MISSING: iproute2"
```

## 纪律（全局规则 12 的实验版）

1. **本机（WSL2）实验结论止于"行为观察"级**：验证协议行为、机制存在性、相对差异。**不得**当作生产性能结论（虚拟化网络栈、共享内核、无真实线路）。
2. **需要多机/真实设备的实验标〔需扩展环境〕**，并给出 `ip netns`（单机多网络命名空间）或容器替代方案——绝大多数"多机"实验在 netns 下语义等价。
3. 每个实验的"判读"节明确**可证伪标准**：看到什么算成功、看不到先查什么。
4. 抓包输出会因内核版本/选项默认值而异——"预期观察"给的是形态而非逐字节。

## 目录

| 文件 | 主题 | E 级实验数 |
|---|---|---|
| [T1-tcp-labs.md](T1-tcp-labs.md) | TCP 连接管理与可靠性 | 6 |
| [T3-io-labs.md](T3-io-labs.md) | I/O 模型与高并发服务器 | 7 |
| [T6-automation-labs.md](T6-automation-labs.md) | 网络自动化与运维演进 | 3 |
| T2、T4、T5、T7、T8 | 与 knowledge/topics/ 对应 | 3–7 |

**Python 轨**：[py/](py/) —— 36 个 Windows 原生纯 stdlib 协议实验（报文构造/状态机/算法模拟，`python labs/py/run_all.py` 一键验证），与本目录 bash 实验（WSL2 观察内核行为）互补。
