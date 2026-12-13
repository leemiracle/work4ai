"""E04 · ICMP 报文(RFC792)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「网络层核心」域——ICMPv4 报文类型、差错报告与 PMTUD 的联动
知识点: T0 报文地基;RFC: 792, 1191(Fragmentation Needed 携带下一跳 MTU)

机制:ICMP 走在 IP 之内(proto=1),自身头 4 字节(类型/代码/校验和)+ 随类型而变的 4 字节
+ 数据。echo 请求/应答配对(类型 8/0),标识与序号原样带回;差错类报文(类型 3 等)要
回嵌引发差错的原始 IP 头+前 8 字节载荷,以便源端定位连接。类型 3 代码 4「需要分片但
DF 置位」在 RFC1191 扩展下携带下一跳 MTU——这是 PMTUD(E23)的信号载体。

用法: python e04_icmp.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Windows ping 的经典 32 字节载荷 a-w + a-h
PING_PAYLOAD = b"abcdefghijklmnopqrstuvwabcdefghi"


def _checksum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) | data[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def _checksum_ok(data: bytes) -> bool:
    return _checksum(data) == 0


def encode_echo(ident: int, seq: int, payload: bytes = PING_PAYLOAD,
                reply: bool = False) -> bytes:
    """echo 请求(type 8)/ 应答(type 0):标识、序号、载荷原样回。"""
    typ = 0 if reply else 8
    head = bytes([typ, 0, 0, 0]) + ident.to_bytes(2, "big") + seq.to_bytes(2, "big")
    body = head + payload
    return body[:2] + _checksum(body).to_bytes(2, "big") + body[4:]


def encode_frag_needed(next_mtu: int, orig_ip_header: bytes, orig_payload8: bytes) -> bytes:
    """类型 3 代码 4:DF 置位却需分片。RFC1191: 差错头 4B 之后是 unused(2B)+下一跳 MTU(2B)。"""
    head = bytes([3, 4, 0, 0]) + b"\x00\x00" + (next_mtu & 0xFFFF).to_bytes(2, "big")
    body = head + orig_ip_header + orig_payload8
    return body[:2] + _checksum(body).to_bytes(2, "big") + body[4:]


def parse_icmp(b: bytes) -> dict:
    if len(b) < 8:
        raise ValueError(f"ICMP 报文不足 8 字节: {len(b)}")
    d = {
        "type": b[0], "code": b[1],
        "checksum": int.from_bytes(b[2:4], "big"),
        "bytes4": b[4:8].hex(),
    }
    if d["type"] in (8, 0):
        d["ident"] = int.from_bytes(b[4:6], "big")
        d["seq"] = int.from_bytes(b[6:8], "big")
        d["payload"] = b[8:]
    elif d["type"] == 3 and d["code"] == 4:
        d["next_mtu"] = int.from_bytes(b[6:8], "big")
        d["orig_ip_header"] = b[8:28]
    return d


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    req = encode_echo(1, 1)
    ck("echo 请求: type=8 code=0, 载荷为 Windows ping 经典 32 串",
       req[0] == 8 and req[1] == 0 and req[8:] == PING_PAYLOAD and len(PING_PAYLOAD) == 32)
    ck("请求校验和自校验通过", _checksum_ok(req))
    rep = encode_echo(1, 1, reply=True)
    ck("应答 type=0 且标识/序号原样回(ident=1 seq=1)",
       rep[0] == 0 and parse_icmp(rep)["ident"] == 1 and parse_icmp(rep)["seq"] == 1)
    ck("应答校验和自校验通过", _checksum_ok(rep))
    ck("请求与应答校验和不同(类型字节参与求和)",
       req[2:4] != rep[2:4])
    ip_hdr = bytes.fromhex("450000280000400040110000c0a80001c0a800c7")
    fn = encode_frag_needed(1240, ip_hdr, b"UDP-8byt")
    p = parse_icmp(fn)
    ck("frag needed: type=3 code=4 / next_mtu=1240 / 回嵌原 IP 头 20B",
       p["type"] == 3 and p["code"] == 4 and p["next_mtu"] == 1240
       and p["orig_ip_header"] == ip_hdr)
    ck("frag needed 校验和自校验通过", _checksum_ok(fn))
    ck("回嵌原头前 4 字节 = 45 00 00 28(E03 同源向量)",
       p["orig_ip_header"][:4] == bytes.fromhex("45000028"))
    ck("短报文(<8B)抛 ValueError", _raises(lambda: parse_icmp(b"\x00" * 7)))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E04 · 一次 ping 的报文往返")
    req = encode_echo(0x1C46, 1)
    p = parse_icmp(req)
    print(f"  请求: type={p['type']} code={p['code']} cksum=0x{p['checksum']:04X} "
          f"id=0x{p['ident']:04X} seq={p['seq']} payload[{len(p['payload'])}B]="
          f"{p['payload'][:11].decode()}...")
    rep = encode_echo(0x1C46, 1, reply=True)
    pr = parse_icmp(rep)
    print(f"  应答: type={pr['type']} cksum=0x{pr['checksum']:04X}(类型变了,校验和必变)")
    fn = encode_frag_needed(1240, bytes.fromhex("450000280000400040110000c0a80001c0a800c7"),
                            b"UDP-8byt")
    pf = parse_icmp(fn)
    print(f"  差错: type={pf['type']}/{pf['code']} next_mtu={pf['next_mtu']} "
          f"回嵌原头{len(pf['orig_ip_header'])}B")
    print("  要点: 差错报文回嵌原 IP 头+前 8B(恰含 TCP/UDP 端口),源端才能定位到连接;")
    print("        ping 的 id/seq 原样返回——测往返时延的配对依据。")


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
