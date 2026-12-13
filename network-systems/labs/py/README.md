# labs/py — Python 协议实验层(造协议本身)

> 与 `labs/`(bash,WSL2,观察内核行为)互补:本轨用纯 Python **造协议**——报文构造/解析、状态机、算法离散模拟。Windows 本机直跑,零 root/netem 依赖,仅标准库。设计文档:`docs/superpowers/specs/2026-10-11-py-labs-design.md`。

## 运行

```bash
python labs/py/run_all.py            # 全量验证(36/36 PASS, exit 0 = 验收通过)
python labs/py/run_all.py t0         # 只跑某域
python labs/py/t0_wire/e01_checksum.py --demo    # 单实验演示
python labs/py/t0_wire/e01_checksum.py --verify  # 单实验 golden 测试
```

## 目录与实验(状态:⏳待交付 / ✅已过验证)

| 域 | 实验 | 主题 | RFC 锚 |
|---|---|---|---|
| t0_wire | e01 | Internet 校验和+伪首部 | 1071/791/768/793 |
| t0_wire | e02 | 以太帧+ARP 编解码 | 894/826 |
| t0_wire | e03 | IPv4 分片/重组 | 791/815 |
| t0_wire | e04 | ICMP 报文 | 792 |
| t0_wire | e05 | UDP+多路分解 | 768/1122 |
| t0_wire | e06 | TCP 头部+选项 | 793/879/7323/2018 |
| t0_wire | e07 | DNS 编解码+压缩指针 | 1034/1035 |
| t0_wire | e08 | HTTP/1.1 流解析 | 9110/9112 |
| t1_tcp | e09 | 握手/挥手状态机 | 793 |
| t1_tcp | e10 | GBN vs SR 重传 | 793/5681/6675 |
| t1_tcp | e11 | TIME_WAIT 语义 | 793/1122 |
| t1_tcp | e12 | 零窗口+Nagle×延迟ACK | 896/1122 |
| t2_cc | e13 | Reno/NewReno 离散模拟 | 5681/6582 |
| t2_cc | e14 | RTO+Karn 退避 | 6298/1122 |
| t2_cc | e15 | bufferbloat 排队 | — |
| t2_cc | e32 | 契约误差放大(速率 vs 分数契约) | FRCC NSDI'26 |
| t2_cc | e33 | FRCC-lite jitter 吞吐比仿真 | FRCC NSDI'26 |
| t2_cc | e34 | 专家池倒 U 机制分解(含负结果) | Mutant NSDI'25 |
| t2_cc | e35 | Credence 缓冲共享竞争比仿真 | Credence NSDI'24 |
| t7_p2p | e36 | LEO STEP CLIMB 单调 DP vs Dijkstra | STEP CLIMB JSAC'24 |
| t3_io | e16 | 五种 I/O 模型 | — |
| t3_io | e17 | Reactor vs Proactor | — |
| t3_io | e18 | 多路复用扩展性 | — |
| t4_unix | e19 | 文本 vs 二进制协议 | — |
| t4_unix | e20 | 组合式 codec 管道 | — |
| t5_sec | e21 | TLS1.3 握手消息流 | 8446 |
| t5_sec | e22 | 证书链验证次序 | 5280 |
| t5_sec | e23 | PMTUD+PLPMTUD | 1191/8899/8201 |
| t6_auto | e24 | YANG→树图/JSON | 7950/8340 |
| t6_auto | e25 | NETCONF 会话 mock | 6241 |
| t6_auto | e26 | 意图→渲染→差分流水线 | — |
| t7_p2p | e27 | Kademlia DHT | (paper 2002) |
| t7_p2p | e28 | Lightning HTLC 路由 | BOLT#2/#7 |
| t7_p2p | e29 | gossip 扩散 | — |
| t8_hw | e30 | I/O 成本阶梯+NAPI | — |
| t8_hw | e31 | zero-copy 核算 | — |

**当前状态:36/36(全部通过)**

## 纪律(继承 spec §7/§8)

- 每实验 `--verify` exit 0 才算完成;`run_all.py` 全过 exit 0 是批次验收证据。
- 结论止于"机制理解与算法行为"级,非生产性能结论。
- 书锚从 knowledge/books/ 笔记查证回填;引 RFC 原文先核 data/rfc/。
- socket 实验(仅 t3)限 loopback+5s 超时。
