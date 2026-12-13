"""E03 · IPv4 首部解析与分片/重组(RFC791/RFC815)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「IP:首部、分片、路由」域——分片三件套(标识/DF+MF/片偏移)、除末片外每片必为 8 字节倍数、重组按四元组在最终目的主机完成、重组定时器
知识点: T0 报文地基;RFC: 791(分片语义), 815(重组算法思想)

机制:数据报大于出口 MTU 时,路由器把载荷切成"每片 ≤ MTU-20 且为 8 的倍数"的片段,
每片带完整 IP 头:同一 id、片偏移以 8 字节为单位、MF 标记后续还有。重组端按
(源 IP, 目的 IP, 标识, 协议) 归组排序拼接。任一片丢失 → 整个数据报作废(分片低效的根源)。

用法: python e03_ip_fragment.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def parse_ipv4(b: bytes) -> dict:
    if len(b) < 20:
        raise ValueError(f"IP 头不足 20 字节: {len(b)}")
    ver_ihl = b[0]
    if ver_ihl >> 4 != 4:
        raise ValueError(f"版本非 4: {ver_ihl >> 4}")
    ihl = (ver_ihl & 0x0F) * 4
    return {
        "version": 4, "ihl": ihl,
        "total_len": int.from_bytes(b[2:4], "big"),
        "id": int.from_bytes(b[4:6], "big"),
        "df": bool(b[6] & 0x40), "mf": bool(b[6] & 0x20),
        "frag_off": int.from_bytes(b[6:8], "big") & 0x1FFF,
        "ttl": b[8], "proto": b[9],
        "checksum": int.from_bytes(b[10:12], "big"),
        "src": ".".join(str(x) for x in b[12:16]),
        "dst": ".".join(str(x) for x in b[16:20]),
    }


def _mk_header(id_: int, mf: bool, frag_off: int, total_len: int, ttl: int = 64,
               proto: int = 17) -> bytes:
    flags_off = (0x4000 if False else 0) | (0x2000 if mf else 0) | frag_off
    head = bytearray(20)
    head[0] = 0x45
    head[1] = 0
    head[2:4] = total_len.to_bytes(2, "big")
    head[4:6] = id_.to_bytes(2, "big")
    head[6:8] = flags_off.to_bytes(2, "big")
    head[8] = ttl
    head[9] = proto
    return bytes(head)


def fragment(data: bytes, mtu: int, ident: int, ttl: int = 64, proto: int = 17) -> list[bytes]:
    """把载荷按 MTU 分片,返回带 IP 头的片段列表。"""
    if mtu - 20 < 8:
        raise ValueError(f"MTU 太小,装不下最小分片: {mtu}")
    cap = (mtu - 20) // 8 * 8      # 每片载荷上限(8 的倍数)
    if cap <= 0 or len(data) == 0:
        return [_mk_header(ident, False, 0, 20 + len(data), ttl, proto) + data]
    frags = []
    for off in range(0, len(data), cap):
        chunk = data[off:off + cap]
        mf = off + cap < len(data)
        if mf and len(chunk) % 8 != 0:
            raise ValueError("内部错误: 非末片载荷不是 8 的倍数")
        hdr = _mk_header(ident, mf, off // 8, 20 + len(chunk), ttl, proto)
        frags.append(hdr + chunk)
    return frags


def reassemble(frags: list[bytes]) -> bytes:
    """RFC815 思想简化版:按 offset 排序、检查连续与末片标志后拼接载荷。"""
    parts = []
    for f in frags:
        h = parse_ipv4(f)
        parts.append((h["frag_off"] * 8, h["mf"], f[h["ihl"]:], h))
    parts.sort(key=lambda x: x[0])
    out = bytearray()
    expect = 0
    for off, mf, payload, _h in parts:
        if off != expect:
            raise ValueError(f"分片不连续: 期望偏移 {expect}, 实到 {off}")
        out += payload
        expect = off + len(payload)
    if parts and parts[-1][1]:
        raise ValueError("缺少末片(MF=1 却没有后续)")
    return bytes(out)


def _pseudo_data(n: int) -> bytes:
    x = 0xDEADBEEF
    out = bytearray()
    for _ in range(n // 8 + 1):
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        out += x.to_bytes(8, "big")
    return bytes(out[:n])


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    data = _pseudo_data(4000)
    frags = fragment(data, 1500, 777)
    lens = [parse_ipv4(f)["total_len"] for f in frags]
    ck("4000B/MTU1500 → 3 片, 总长 (1500, 1500, 1060)", lens == [1500, 1500, 1060])
    mfs = [parse_ipv4(f)["mf"] for f in frags]
    offs = [parse_ipv4(f)["frag_off"] for f in frags]
    ck("MF 标志 (1,1,0) / 片偏移单位 8B → (0, 185, 370)",
       mfs == [True, True, False] and offs == [0, 185, 370])
    ck("重组还原 4000 字节逐字节相等", reassemble(frags) == data)
    h0 = parse_ipv4(frags[0])
    ck("片 0 头字段: id=777 / ttl=64 / proto=17 / 版本 4 / IHL 20B",
       h0["id"] == 777 and h0["ttl"] == 64 and h0["proto"] == 17
       and h0["version"] == 4 and h0["ihl"] == 20)
    # 8 字节倍数约束:MTU=1499 → 每片容量 1472 而非 1479
    f2 = fragment(_pseudo_data(2000), 1499, 5)
    nonlast = [parse_ipv4(f) for f in f2[:-1]]
    caps = [h["total_len"] - 20 for h in nonlast]
    ck("MTU1499 → 非末片载荷 1472(1479 向下取 8 的倍数)",
       caps and all(x == 1472 for x in caps))
    # 小数据不分片
    one = fragment(b"hello", 1500, 9)
    ck("小载荷 → 单片不分片(MF=0)", len(one) == 1 and not parse_ipv4(one[0])["mf"])
    # 错误路径
    def _too_small():
        fragment(b"x" * 100, 24, 1)
    ck("MTU=24 抛 ValueError(装不下最小分片)", _raises(_too_small))
    ck("缺中间片重组抛 ValueError",
       _raises(lambda: reassemble([frags[0], frags[2]])))
    ck("只有非末片(MF=1 无后续)重组抛 ValueError",
       _raises(lambda: reassemble(frags[:1])))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E03 · 4000 字节数据报穿越 MTU=1500 以太网")
    data = _pseudo_data(4000)
    frags = fragment(data, 1500, 777)
    for i, f in enumerate(frags):
        h = parse_ipv4(f)
        print(f"  片{i}: total_len={h['total_len']:4d}  MF={int(h['mf'])}  "
              f"frag_off={h['frag_off']:3d}(={h['frag_off']*8}B)  id={h['id']}")
    back = reassemble(frags)
    print(f"  重组: {'完整还原' if back == data else '损坏!'}(任一片丢失则全丢——"
          "这就是 UDP 大包性能差的根源)")
    print("  识别同一数据报的四元组: (源IP, 目的IP, 标识, 协议);重组只在最终目的主机做。")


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
