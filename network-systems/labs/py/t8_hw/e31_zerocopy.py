"""E31 · zero-copy:sendfile 为什么快——按字节记账
书锚: knowledge/books/11-linux-hp-server.md(zero-copy/sendfile 域)+ 15-computer-architecture(DMA 思想)
知识点: T8 硬件视角;RFC: —

机制:把 1MB 文件发到网卡,read+write 要 2 次 CPU 拷贝(页缓存→用户态,用户态→套接字
缓冲)加 4 次上下文切换;sendfile 让数据留在内核,页缓存直接挂进套接字描述符,DMA 自己
搬——CPU 拷贝 0 次、切换 2 次。mmap+write 折中:省掉一次拷贝但留一次。本实验不测速,
只按字节记账:CPU 每搬运 1 字节都是白花的主频,大流量下这笔账就是吞吐差距。
(与 labs/scripts/t8-zerocopy-strace.sh 互补:那边看系统调用序列,这边算拷贝量。)

用法: python e31_zerocopy.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MiB = 1024 * 1024


def accounting(n_bytes: int) -> dict:
    """三方案的 CPU 拷贝量 / 系统调用数 / 上下文切换数(每调用 2 次切换)。"""
    return {
        "read+write": {"cpu_bytes": 2 * n_bytes, "syscalls": 2},
        "mmap+write": {"cpu_bytes": n_bytes, "syscalls": 2},
        "sendfile":   {"cpu_bytes": 0, "syscalls": 1},
    }


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    acc = accounting(MiB)
    ck("N=1MiB: read+write CPU 拷贝 2MiB(页缓存→用户→套接字)",
       acc["read+write"]["cpu_bytes"] == 2 * MiB)
    ck("sendfile: CPU 拷贝 0 字节, 1 个系统调用",
       acc["sendfile"]["cpu_bytes"] == 0 and acc["sendfile"]["syscalls"] == 1)
    ck("mmap+write: 拷贝 1MiB(省一半), 调用 2 次",
       acc["mmap+write"]["cpu_bytes"] == MiB and acc["mmap+write"]["syscalls"] == 2)
    ck("上下文切换 = 2×系统调用数: rw=4, mmap=4, sendfile=2",
       2 * acc["read+write"]["syscalls"] == 4
       and 2 * acc["mmap+write"]["syscalls"] == 4
       and 2 * acc["sendfile"]["syscalls"] == 2)
    ck("线性性: 100MiB 时 rw 的 CPU 拷贝 200MiB(这笔账随流量线性涨)",
       accounting(100 * MiB)["read+write"]["cpu_bytes"] == 200 * MiB)
    ck("DMA 不记 CPU 账(记账口径只数 CPU 拷贝, DMA 搬运不算)",
       acc["sendfile"]["cpu_bytes"] == 0)
    ck("拷贝量排序: sendfile < mmap < rw",
       acc["sendfile"]["cpu_bytes"] < acc["mmap+write"]["cpu_bytes"]
       < acc["read+write"]["cpu_bytes"])
    return c


def _demo() -> None:
    print("E31 · 发送 1MiB 文件的三条路径(字节流图)")
    print("  read+write: 磁盘→DMA→[页缓存]→CPU→[用户缓冲]→CPU→[套接字]→DMA→网卡")
    print("              CPU 拷贝 2MiB, 系统调用 2(read/write), 上下文切换 4")
    print("  mmap+write: 磁盘→DMA→[页缓存, mmap 共享]→CPU→[套接字]→DMA→网卡")
    print("              CPU 拷贝 1MiB, 系统调用 2(mmap/write), 上下文切换 4")
    print("  sendfile:   磁盘→DMA→[页缓存]――――(内核内挂接)――→[套接字]→DMA→网卡")
    print("              CPU 拷贝 0, 系统调用 1(sendfile), 上下文切换 2")
    acc = accounting(MiB)
    for k, v in acc.items():
        print(f"    {k:<11} cpu拷贝 {v['cpu_bytes']/MiB:>5.1f}MiB  调用 {v['syscalls']}")
    print("  要点: 静态文件大流量发送(如下载/CDN)是 sendfile 的主场;")
    print("        需要在用户态改数据的场景 zero-copy 帮不上(那就 E20 的管道)。")


def _verify() -> int:
    fails = [n for n, ok in _checks() if not ok]
    for n, ok in _checks():
        print(f"  {'PASS' if ok else 'FAIL'}  {n}")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--verify" in sys.argv[1:]:
        sys.exit(_verify())
    if "--demo" in sys.argv[1:]:
        _demo()
    else:
        print(__doc__)
