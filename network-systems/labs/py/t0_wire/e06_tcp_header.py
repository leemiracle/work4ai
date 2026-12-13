"""E06 · TCP 首部构造/解析与选项(RFC793)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(传输层 TCP 首部字段域;选项 MSS/WS/TS/SACK 在协议演进与长肥管道主题)
知识点: T0 报文地基;RFC: 793(基础头), 879(MSS), 7323(WS/TS), 2018(SACK)

机制:TCP 固定头 20 字节 + 最多 40 字节选项。数据偏移(data offset)以 4 字节为单位,
既是"头长"也隐含"载荷从哪开始"。选项是 TLV(类型 1B + 长度 1B + 值),不足 4 的倍数用
NOP(0x01)填充,EOL(0x00)终结。SYN 段协商 MSS/WS/SACK-permitted;数据段才带 TS 与 SACK。

用法: python e06_tcp_header.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FIN, SYN, RST, PSH, ACK, URG = 0x01, 0x02, 0x04, 0x08, 0x10, 0x20
FLAG_NAMES = [(FIN, "FIN"), (SYN, "SYN"), (RST, "RST"), (PSH, "PSH"),
              (ACK, "ACK"), (URG, "URG")]


def flags_str(flags: int) -> str:
    return "+".join(n for bit, n in FLAG_NAMES if flags & bit) or "(none)"


def _enc_opt(opt: tuple) -> bytes:
    kind = opt[0]
    if kind == "nop":
        return b"\x01"
    if kind == "eol":
        return b"\x00"
    if kind == "mss":
        return b"\x02\x04" + opt[1].to_bytes(2, "big")
    if kind == "ws":
        return b"\x03\x03" + bytes([opt[1]])
    if kind == "sackok":
        return b"\x04\x02"
    if kind == "ts":
        return b"\x08\x0a" + opt[1][0].to_bytes(4, "big") + opt[1][1].to_bytes(4, "big")
    if kind == "sack":
        blocks = b"".join(l.to_bytes(4, "big") + r.to_bytes(4, "big") for l, r in opt[1])
        return bytes([5, 2 + len(blocks)]) + blocks
    raise ValueError(f"未知选项: {kind}")


def encode_tcp_header(sport: int, dport: int, seq: int, ack_num: int, flags: int,
                      window: int, options: list[tuple] | None = None,
                      urgent: int = 0) -> bytes:
    opts = b"".join(_enc_opt(o) for o in (options or []))
    pad = (-len(opts)) % 4
    opts += b"\x01" * pad                      # NOP 填充
    if len(opts) > 40:
        raise ValueError(f"选项超长: {len(opts)} > 40")
    doff = 5 + len(opts) // 4
    head = bytearray(20)
    head[0:2] = sport.to_bytes(2, "big")
    head[2:4] = dport.to_bytes(2, "big")
    head[4:8] = seq.to_bytes(4, "big")
    head[8:12] = ack_num.to_bytes(4, "big")
    head[12] = doff << 4
    head[13] = flags
    head[14:16] = window.to_bytes(2, "big")
    head[18:20] = urgent.to_bytes(2, "big")
    return bytes(head) + opts


def _dec_opt(b: bytes, i: int) -> tuple[tuple, int]:
    kind = b[i]
    if kind == 0:
        return ("eol",), i + 1
    if kind == 1:
        return ("nop",), i + 1
    ln = b[i + 1]
    if kind == 2:
        return ("mss", int.from_bytes(b[i + 2:i + 4], "big")), i + ln
    if kind == 3:
        return ("ws", b[i + 2]), i + ln
    if kind == 4:
        return ("sackok",), i + ln
    if kind == 8:
        return ("ts", (int.from_bytes(b[i + 2:i + 6], "big"),
                       int.from_bytes(b[i + 6:i + 10], "big"))), i + ln
    if kind == 5:
        blocks = []
        for j in range(i + 2, i + ln, 8):
            blocks.append((int.from_bytes(b[j:j + 4], "big"),
                           int.from_bytes(b[j + 4:j + 8], "big")))
        return ("sack", tuple(blocks)), i + ln
    return ("raw", kind, b[i + 2:i + ln].hex()), i + ln


def parse_tcp_header(b: bytes) -> dict:
    if len(b) < 20:
        raise ValueError(f"TCP 头不足 20 字节: {len(b)}")
    doff = b[12] >> 4
    hlen = doff * 4
    d = {
        "sport": int.from_bytes(b[0:2], "big"),
        "dport": int.from_bytes(b[2:4], "big"),
        "seq": int.from_bytes(b[4:8], "big"),
        "ack": int.from_bytes(b[8:12], "big"),
        "data_offset": doff, "header_len": hlen,
        "flags": b[13],
        "window": int.from_bytes(b[14:16], "big"),
        "urgent": int.from_bytes(b[18:20], "big"),
        "options": [],
    }
    i = 20
    while i < hlen:
        opt, i = _dec_opt(b, i)
        if opt[0] == "eol":
            break
        d["options"].append(opt)
    return d


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    syn = encode_tcp_header(50000, 80, 0x1C46F511, 0, SYN, 64240,
                            [("mss", 1460), ("ws", 7)])
    ck("SYN 段: 选项字节 = 02 04 05 B4 03 03 07 01(MSS+WS+NOP)",
       syn[20:].hex() == "020405b4" + "0303" + "07" + "01")
    ck("data offset = 7(头 28 字节 = 20 固定 + 8 选项)", syn[12] >> 4 == 7 and len(syn) == 28)
    ck("固定头前 12 字节: sport/dport/seq/ack 编码正确",
       syn[0:12].hex() == "c350" + "0050" + "1c46f511" + "00000000")
    ck("旗标字节 = 0x02(SYN)", syn[13] == 0x02)
    p = parse_tcp_header(syn)
    ck("解析回读: 端口/序号/窗口全等 + 选项 [(mss,1460),(ws,7),(nop)]",
       (p["sport"], p["dport"], p["seq"], p["window"]) == (50000, 80, 0x1C46F511, 64240)
       and ("mss", 1460) in p["options"] and ("ws", 7) in p["options"])
    ck("flags_str(0x12) == 'SYN+ACK'", flags_str(SYN | ACK) == "SYN+ACK")
    ts = encode_tcp_header(1, 2, 0, 0, ACK, 100, [("ts", (1234567, 7654321))])
    ck("TS 选项字节 = 08 0A 0012D687 0074CBB1",
       ts[20:30].hex() == "080a" + "0012d687" + "0074cbb1")
    ck("TS 段解析回读值相等",
       ("ts", (1234567, 7654321)) in parse_tcp_header(ts)["options"])
    sk = encode_tcp_header(1, 2, 0, 0, ACK, 100, [("sack", ((100, 200), (300, 400)))])
    ck("SACK 两块: kind5 len18(2+8×2) 编码/回读相等",
       sk[20] == 5 and sk[21] == 18
       and ("sack", ((100, 200), (300, 400))) in parse_tcp_header(sk)["options"])
    m = encode_tcp_header(1, 2, 0, 0, SYN, 100, [("mss", 1460), ("sackok",)])
    ck("MSS+SACKOK(6B)自动补 2 个 NOP → 选项区 8 字节",
       m[20:].hex() == "020405b4" + "0402" + "0101" and len(m) == 28)
    def _too_long():
        encode_tcp_header(1, 2, 0, 0, ACK, 1,
                          [("sack", tuple((i, i + 1) for i in range(5)))])
    ck("选项 >40 字节抛 ValueError", _raises(_too_long))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E06 · 解码一个 SYN 段(像 Wireshark 那样读)")
    syn = encode_tcp_header(50000, 80, 0x1C46F511, 0, SYN, 64240,
                            [("mss", 1460), ("ws", 7), ("sackok",)])
    p = parse_tcp_header(syn)
    print(f"  源端口 {p['sport']} → 目的端口 {p['dport']}")
    print(f"  序号 0x{p['seq']:08X}  确认号 0x{p['ack']:08X}(SYN 段无效)")
    print(f"  旗标 {flags_str(p['flags'])}  窗口 {p['window']}")
    for o in p["options"]:
        print(f"    选项 {o}")
    print(f"  data offset={p['data_offset']} → 头长 {p['header_len']}B,"
          f" 载荷从第 {p['header_len']} 字节起")
    print("  要点: 窗口字段只有 16 位(≤64K),WS 选项在 SYN 协商移位数,")
    print("        真实窗口 = window << ws(7 → ×128,即 64240×128≈8.2MB)。")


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
