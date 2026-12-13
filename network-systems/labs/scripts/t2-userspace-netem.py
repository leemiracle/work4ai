#!/usr/bin/env python3
"""t2-userspace-netem.py — 用户态 netem 替代代理（WSL2 无 sch_netem 环境专用）。

内核版 netem 是 qdisc（sch_netem 模块），本机 WSL2 内核连 tbf/htb/fq 都未编译，只剩
pfifo——内核整形整体不可用（labs/RUN-LOG.md 平台结论）。本代理在用户态重建其中
**不破坏字节流语义**的三个要素：固定时延（--delay-ms）、令牌桶限速（--rate-mbps）、
有界 FIFO 队列（--queue-kb）。

建模约定（与内核版的差异，判读时须知）：
- 两方向共用同一条瓶颈（一个队列+一个令牌桶）——"单瓶颈链路"抽象；
- **队满=反压而非丢弃**：队列将满即停读源 socket，内核接收缓冲随后填满，对端 TCP
  发送窗口收缩到 0——用流控替代丢包。原因：TCP 透明代理的两条腿各自独立确认
  （leg1 的内核 TCP 一收到就 ACK），代理层丢弃的字节没有任何端到端重传兜底，
  会静默截断流（2026-09-26 实测教训：大文件下载挂在 Content-Length 尾巴上）；
- 因此**丢包注入不在本代理做**：需要丢包的实验（如 cc 对照）用 iptables
  -m statistic 在 IP 层丢段——丢在两个端点 TCP 之间，重传语义完整；
- **时延注入只对应用层往返可见**：TCP 代理分段终结，leg1 的 ACK 由本进程内核
  即时发出，--delay-ms 拉不长发送方 TCP 看到的 RTT（ss 实证 sender rtt 6ms ≠
  注入的 100ms；curl 应用层探针才见 108ms）——"TCP 可见 RTT×丢包"的拥塞控制
  对照实验不可在此构造，netem 是唯一正解（2026-09-26 三轮负结果，归因详见
  labs/T2-congestion-labs.md E2.2 判读）；
- 无内核 qdisc 的合包/整形精度，结论级别为**行为观察**（labs/README 验收纪律）。

用法：
  python3 t2-userspace-netem.py -l 127.0.0.1:8800 -t 127.0.0.1:8801 \
      --delay-ms 40 --rate-mbps 8 --queue-kb 512
Ctrl-C 退出（随实验脚本 nohup 后台化）。
"""
import argparse
import asyncio
import collections
import time


class Bottleneck:
    """单条共享瓶颈：eligible = max(到达+时延, 令牌可用)；入队受反压约束（见上）。"""

    def __init__(self, rate_mbps, delay_ms, queue_kb):
        self.rate = rate_mbps * 1e6 / 8          # bytes/s
        self.delay = delay_ms / 1000
        self.cap = queue_kb * 1024
        self.q = collections.deque()             # (eligible_at, data, writer)
        self.queued = 0
        self.tokens = self.tok_cap = max(65536, self.rate * 0.1)
        self.last = time.monotonic()

    def _refill(self):
        now = time.monotonic()
        self.tokens = min(self.tok_cap, self.tokens + (now - self.last) * self.rate)
        self.last = now

    async def pump(self):
        while True:
            if not self.q:
                await asyncio.sleep(0.005)
                continue
            eligible_at, data, writer = self.q[0]
            now = time.monotonic()
            if now < eligible_at:
                await asyncio.sleep(min(eligible_at - now, 0.01))
                continue
            self._refill()
            if self.tokens < len(data):
                await asyncio.sleep(max((len(data) - self.tokens) / self.rate, 0.001))
                continue
            self.q.popleft()
            self.queued -= len(data)
            self.tokens -= len(data)
            try:
                writer.write(data)
                await writer.drain()
            except (ConnectionError, RuntimeError):
                pass


ARGS = None
BN = None


async def handle(client_reader, client_writer):
    try:
        server_reader, server_writer = await asyncio.open_connection(*ARGS.target)
    except OSError:
        client_writer.close()
        return

    async def pump_side(rd, wr):
        try:
            while True:
                # 反压：队列将满即停读（软上限，超出 ≤1 个读取块）
                while BN.queued + ARGS.mtu_read > BN.cap:
                    await asyncio.sleep(0.01)
                data = await rd.read(ARGS.mtu_read)
                if not data:
                    break
                BN.q.append((time.monotonic() + BN.delay, data, wr))
                BN.queued += len(data)
        except (ConnectionError, RuntimeError):
            pass

    await asyncio.gather(pump_side(client_reader, server_writer),
                         pump_side(server_reader, client_writer))
    client_writer.close()
    server_writer.close()


async def main():
    global ARGS, BN
    p = argparse.ArgumentParser()
    p.add_argument("-l", "--listen", required=True)
    p.add_argument("-t", "--target", required=True)
    p.add_argument("--delay-ms", type=float, default=0)
    p.add_argument("--rate-mbps", type=float, default=1000)
    p.add_argument("--queue-kb", type=int, default=512)
    p.add_argument("--mtu-read", type=int, default=1448)
    ARGS = p.parse_args()
    host, port = ARGS.listen.rsplit(":", 1)
    thost, tport = ARGS.target.rsplit(":", 1)
    ARGS.target = (thost, int(tport))
    BN = Bottleneck(ARGS.rate_mbps, ARGS.delay_ms, ARGS.queue_kb)
    server = await asyncio.start_server(handle, host, int(port))
    asyncio.get_event_loop().create_task(BN.pump())
    print(f"[userspace-netem] {ARGS.listen} -> {ARGS.target} "
          f"delay={ARGS.delay_ms}ms rate={ARGS.rate_mbps}Mbps "
          f"queue={ARGS.queue_kb}KB(反压) mtu-read={ARGS.mtu_read}", flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
