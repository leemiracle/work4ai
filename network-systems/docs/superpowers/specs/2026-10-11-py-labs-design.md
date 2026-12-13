# Python 协议实验层(labs/py/)设计文档

- 日期:2026-10-11
- 状态:已获用户批准(三问:形态=纯 Python 造轮子;范围=全域铺量分批;环境=Windows 原生纯 stdlib)
- 上游工程:PROGRESS.md「三段式」之实验层延伸;与 labs/(bash,WSL2)互补——bash 实验**观察内核行为**,Python 实验**造协议本身**

## 1. 目标

为 15 本书(知识笔记 knowledge/books/)+ RFC 语料(data/rfc/,9840 篇;L1 解析 knowledge/rfc/analysis/)共建一条 **Windows 本机可直跑、零第三方依赖**的 Python 实验轨:报文构造/解析、协议状态机、算法离散模拟。每个实验双锚点:书知识点 + RFC 条目。

## 2. 用户决策记录

| 决策点 | 选择 |
|---|---|
| 实验形态 | 纯 Python 造协议轮子(不依赖 root/netem/抓包环境) |
| 范围 | 全域铺量:T 域 t0+T1–T8,约 31 个实验,分 3 批交付 |
| 环境 | Windows 原生 + 纯标准库;可选依赖(matplotlib)懒加载降级(CSV/ASCII) |

## 3. 组织结构(方案 A:域目录 + 自验证脚本 + 主跑批器)

```
labs/py/
  README.md        # 总索引:域表/实验表/锚点/运行方式/纪律
  run_all.py       # 全量验证器:逐实验跑 --verify,汇总,全过 exit 0
  t0_wire/         # 报文地基(核心协议栈公共主干)
  t1_tcp/ t2_cc/ t3_io/ t4_unix/ t5_sec/ t6_auto/ t7_p2p/ t8_hw/
```

命名:`labs/py/<域>/e<两位>_<主题>.py`(snake_case,可 import;区别于 labs/scripts/ 的 kebab-case bash)。

## 4. 实验清单(31 个,锚点以实施时回填为准)

**锚点纪律**:书章节锚在实施时从 knowledge/books/ 对应笔记查证回填,**禁止凭记忆写节号**(规则 15:推测必须可区分)。RFC 号按下表,实施中引用 RFC 原文必须先核(PROGRESS 写作校准条款)。

### 批 1(t0 + T1 + T2,15 个)

| # | 文件 | 主题 | RFC 锚 |
|---|---|---|---|
| e01 | t0_wire/e01_checksum.py | Internet 校验和 + IP/TCP/UDP 伪首部 | 1071, 791, 768, 793 |
| e02 | t0_wire/e02_ethernet_arp.py | 以太帧解析 + ARP 报文编解码(静态 hex) | 894, 826 |
| e03 | t0_wire/e03_ip_fragment.py | IPv4 头解析 + 分片/重组算法模拟 | 791, 815 |
| e04 | t0_wire/e04_icmp.py | ICMP 类型/代码表 + echo 报文 | 792, 4884(删源路由后) |
| e05 | t0_wire/e05_udp.py | UDP 头 + 伪首部校验和 + 多路分解 | 768, 1122 |
| e06 | t0_wire/e06_tcp_header.py | TCP 头构造/解析 + 选项(MSS/WS/TS/SACK) | 793, 879, 7323, 2018 |
| e07 | t0_wire/e07_dns.py | DNS 报文编解码(查询/应答/压缩指针) | 1034, 1035 |
| e08 | t0_wire/e08_http.py | HTTP/1.1 流解析(chunked/keep-alive) | 9110, 9112 |
| e09 | t1_tcp/e09_handshake_fsm.py | 三次握手/四次挥手状态机(含同时打开/关闭) | 793 |
| e10 | t1_tcp/e10_retransmit.py | 滑动窗口 + 超时/快速重传推演(可配丢包脚本) | 793, 5681, 6675(SACK) |
| e11 | t1_tcp/e11_timewait.py | TIME_WAIT/2MSL 语义 + 状态漫游穷举 | 793, 1122 |
| e12 | t1_tcp/e12_zwp_sws.py | 零窗口探测 + 糊涂窗口(Nagle×延迟 ACK) | 896, 1122 |
| e13 | t2_cc/e13_reno_sim.py | 慢启动/拥塞避免/快重传快恢复离散模拟,Reno vs NewReno | 5681, 6582 |
| e14 | t2_cc/e14_rto_karn.py | RTO 计算 + Karn 指数退避 | 6298, 1122 |
| e15 | t2_cc/e15_bufferbloat.py | 排队时延 vs 缓冲区大小(用户态,呼应 t2-userspace-netem.py) | (书:bufferbloat 主题) |

### 批 2(T3 + T4 + T5 + T6,11 个)

| # | 文件 | 主题 | RFC 锚 |
|---|---|---|---|
| e16 | t3_io/e16_io_models.py | 五种 I/O 模型:阻塞/非阻塞/多路复用 | (书:UNP vol1 ch6 域) |
| e17 | t3_io/e17_reactor_proactor.py | Reactor vs Proactor(asyncio 回显) | — |
| e18 | t3_io/e18_mux_bench.py | 多路复用随 fd 数扩展性 | — |
| e19 | t4_unix/e19_text_vs_binary.py | 文本 vs 二进制 TLV/netstring 解析对比 | — |
| e20 | t4_unix/e20_composable.py | 组合式 codec 管道(透明性) | — |
| e21 | t5_sec/e21_tls13_flow.py | TLS1.3 握手消息流状态机(0-RTT/会话恢复) | 8446 |
| e22 | t5_sec/e22_x509_chain.py | 证书链验证次序模拟(信任锚/过期/用途) | 5280 |
| e23 | t5_sec/e23_pmtud.py | PMTUD 黑洞 + PLPMTUD | 1191, 8899, 8201 |
| e24 | t6_auto/e24_yang_tree.py | YANG 模型→树图/JSON | 7950, 8340 |
| e25 | t6_auto/e25_netconf_mock.py | NETCONF Hello/get/edit-config 会话 mock | 6241, 4741 |
| e26 | t6_auto/e26_intent_pipeline.py | 声明式配置渲染→差分→校验流水线 | — |

### 批 3(T7 + T8 + 收尾,5 个)

| # | 文件 | 主题 | RFC 锚 |
|---|---|---|---|
| e27 | t7_p2p/e27_kademlia.py | Kademlia DHT(路由表/异或距离/迭代查找) | (paper, 2002) |
| e28 | t7_p2p/e28_htlc.py | Lightning HTLC 超时/费率路由 | BOLT#2/#7(非 RFC;锚 knowledge/books/14-lightning 笔记) |
| e29 | t7_p2p/e29_gossip.py | gossip 扩散(fanout/收敛轮次) | — |
| e30 | t8_hw/e30_io_cost_ladder.py | I/O 成本阶梯 + 中断/轮询/NAPI 策略 | (书:comp-arch/latency 数量级) |
| e31 | t8_hw/e31_zerocopy.py | copy vs zero-copy 路径内存拷贝量核算 | — |

注:e28 锚 BOLT 规范(非 RFC);knowledge/rfc/analysis 若无对应 BOLT 解析,则锚 knowledge/books/14-lightning 笔记。

## 5. 实验单件模板

```python
"""E<NN> · <标题>
书锚: <实施时回填,如 "TCP/IP vol1 笔记 §17 域">
知识点: <T 域 B1 表编号或主题文件节>
RFC: <编号列表>

<2-4 句机制说明:做什么、为什么值得亲手一次。>

用法:
  python e<nn>_xxx.py --demo    # 演示输出(讲故事的打印)
  python e<nn>_xxx.py --verify  # golden 测试,exit 0 = 通过
"""
```

- 单文件自包含;公共小工具(如 hexdump)允许极薄复制,不抽公共库(教学独立性优先)。
- 模拟类实验(e09–e15、e21、e23、e27–e31)为离散事件/纯计算;报文类(e01–e08)以静态 hex 向量驱动,不真发包。
- 需要 matplotlib 的(如 e13 cwnd 曲线):懒加载,缺省降级 CSV。

## 6. 验证体系(硬约束 2:完成判定外部化)

1. **Golden 向量来源**(全部硬编码,无外部文件依赖):
   - RFC 文内示例(RFC1071 算例、RFC1035 文内示例报文等——实施时核对节号);
   - Wireshark 样例抓包的已知字段值;
   - 代数性质(校验和自反、分片重组字节等、状态机可达性);
   - 与 stdlib 参照互证(如自造 DNS 编码后用 socket.inet / 简单参照交叉验证)。
2. **run_all.py 协议**:subprocess 逐实验 `--verify`,实时打印 PASS/FAIL,末尾汇总表;任一失败 exit 1,全过 exit 0。
3. 每批交付必须附 run_all 全量输出(exit 0)为证据,写入 PROGRESS.md。

## 7. 分批交付与接线纪律

- **WIP=1,小步提交**:每域或每 3–5 个实验一个限定路径 commit(`git add labs/py/... docs/... PROGRESS.md DECISIONS.md`),禁 `git add -A`。
- **禁触路径**:knowledge/rfc/analysis/(auto-loop c6780287 运行中)、research/sys1-decision-plane/(用户并行)、data/(不入库)。
- 批 1 开工前:跑 `python tools/rfc/verify_analysis.py` 确认基线(会话纪律),不干预其运行。
- 批 3 收尾:labs/README.md 加 Python 轨交叉引用;PROGRESS.md 增「Python 实验层」节;DECISIONS.md 增 D19(Python 实验层决策:形态/范围/环境三选)。
- 实跑环境:Windows 原生 Python 3.14(C:\Python314);结论止于"机制理解与算法行为"级,非生产性能结论(对齐 labs 纪律 1 的 Python 版)。

## 8. 非目标

- 不实现真实加密运算(e21/e22 模拟消息流与验证次序,不做密码学);
- 不做真实网络收发与抓包(那是 bash labs 的领地);
- 不覆盖 frontier 论文集(独立体系,不在本轮);
- 不改既有 bash 实验与其文档(除非 labs/README 加一行索引)。
