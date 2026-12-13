"""E05 · UDP 首部、伪首部校验和与多路分解(RFC768)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「传输层与名字系统」域——UDP 首部仅 8 字节;校验和覆盖伪首部;全 0=未算;结果为 0 时发送 0xFFFF;UDP 服务器设计
知识点: T0 报文地基;RFC: 768, 1122(§4.2.3 延迟 ACK 之外的主机要求域)

机制:UDP 头 8 字节(源端口/目的端口/长度/校验和)。校验和除头+数据外还要覆盖"伪首部"
(源 IP、目的 IP、全零、协议、UDP 长度)——若校验和只覆盖 UDP 自身,IP 层投递错了端口
对也发现不了。IPv4 里校验和可选(0=未算);算出来恰为 0x0000 时必须发 0xFFFF,
因为 0x0000 被保留表示"未算"。多路分解按(目的 IP, 目的端口)定位套接字,无绑定则回
ICMP 端口不可达。

用法: python e05_udp.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _checksum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) | data[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def _ip(s: str) -> bytes:
    return bytes(int(x) for x in s.split("."))


def pseudo_header(src: str, dst: str, proto: int = 17, udp_len: int = 0) -> bytes:
    return _ip(src) + _ip(dst) + b"\x00" + bytes([proto]) + udp_len.to_bytes(2, "big")


def encode_udp(sport: int, dport: int, payload: bytes, src_ip: str, dst_ip: str,
               compute: bool = True) -> bytes:
    """编码 UDP 报文;compute=False 时校验和置 0(IPv4 合法:未算)。"""
    length = 8 + len(payload)
    head = bytearray(sport.to_bytes(2, "big") + dport.to_bytes(2, "big")
                     + length.to_bytes(2, "big") + b"\x00\x00")
    if compute:
        pseudo = pseudo_header(src_ip, dst_ip, 17, length)
        cks = _checksum(pseudo + bytes(head) + payload)
        head[6:8] = (0xFFFF if cks == 0 else cks).to_bytes(2, "big")  # 0 → 0xFFFF 规则
    return bytes(head) + payload


def parse_udp(b: bytes, src_ip: str | None = None, dst_ip: str | None = None) -> dict:
    if len(b) < 8:
        raise ValueError(f"UDP 头不足 8 字节: {len(b)}")
    d = {
        "sport": int.from_bytes(b[0:2], "big"),
        "dport": int.from_bytes(b[2:4], "big"),
        "length": int.from_bytes(b[4:6], "big"),
        "checksum": int.from_bytes(b[6:8], "big"),
        "payload": b[8:],
    }
    if src_ip and dst_ip and d["checksum"] != 0:
        pseudo = pseudo_header(src_ip, dst_ip, 17, d["length"])
        d["checksum_ok"] = _checksum(pseudo + b) == 0
    return d


def demux(port_table: dict[int, list], pkt: bytes, src_ip: str, dst_ip: str):
    """按目的端口分发;无绑定返回 ICMP 端口不可达事件元组。"""
    d = parse_udp(pkt, src_ip, dst_ip)
    q = port_table.get(d["dport"])
    if q is None:
        return ("icmp_port_unreachable", d["dport"])
    q.append(pkt)
    return ("delivered", d["dport"])


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    pkt = encode_udp(0x3039, 0x3039, b"abcd", "10.0.0.1", "10.0.0.2")
    ck("E01 同源向量: 端口 0x3039→0x3039 payload=abcd 校验和=0xC69A",
       pkt.hex() == "30393039000c" + "c69a" + "61626364")
    p = parse_udp(pkt, "10.0.0.1", "10.0.0.2")
    ck("接收端校验和验证通过(伪首部参与)", p.get("checksum_ok") is True)
    pkt0 = encode_udp(0x3039, 0x3039, b"abcd", "10.0.0.1", "10.0.0.2", compute=False)
    ck("compute=False → 校验和字段 0x0000(IPv4 合法语义)",
       pkt0[6:8] == b"\x00\x00")
    # 校验和算出 0 时发 0xFFFF:构造使总和恰为 0xFFFF 的载荷
    # (伪首部 0x141E + 头 0x607C = 0x749A;0xFFFF − 0x749A = 0x8B65 → b"\x8b\x65")
    z = encode_udp(0x3039, 0x3039, b"\x8b\x65", "10.0.0.1", "10.0.0.2")
    ck("计算结果为 0 → 发送 0xFFFF(0x0000 保留为「未算」)", z[6:8] == b"\xff\xff")
    ck("该报文接收端仍验证通过", parse_udp(z, "10.0.0.1", "10.0.0.2")["checksum_ok"])
    dns_q: list[bytes] = []
    tftp_q: list[bytes] = []
    table = {53: dns_q, 69: tftp_q}
    r1 = demux(table, encode_udp(40000, 53, b"\x13\x14", "10.0.0.1", "10.0.0.2"),
               "10.0.0.1", "10.0.0.2")
    r2 = demux(table, encode_udp(40000, 9999, b"x", "10.0.0.1", "10.0.0.2"),
               "10.0.0.1", "10.0.0.2")
    ck("多路分解: :53 → DNS 队列收到 1 包", r1 == ("delivered", 53) and len(dns_q) == 1)
    ck("无绑定端口 → ICMP 端口不可达事件", r2 == ("icmp_port_unreachable", 9999))
    ck("长度字段 = 8+载荷长", parse_udp(pkt)["length"] == 12)
    return c


def _demo() -> None:
    print("E05 · 伪首部为什么存在")
    pkt = encode_udp(0x3039, 0x3039, b"abcd", "10.0.0.1", "10.0.0.2")
    print(f"  UDP 报文: {pkt.hex(' ', 2)}")
    print(f"  伪首部:   {pseudo_header('10.0.0.1', '10.0.0.2', 17, 12).hex(' ', 2)}"
          "  = src + dst + 0 + proto(17) + len")
    ok1 = parse_udp(pkt, "10.0.0.1", "10.0.0.2")["checksum_ok"]
    bad = parse_udp(pkt, "10.0.0.1", "10.0.0.9")   # 目的 IP 被改
    ok2 = bad.get("checksum_ok")
    print(f"  正确目的 IP 10.0.0.2 → 校验 {'PASS' if ok1 else 'FAIL'}")
    print(f"  目的 IP 换 10.0.0.9  → 校验 {'PASS' if ok2 else 'FAIL'}"
          "(伪首部不一致,当场发现错投)")
    print("  要点: 没有伪首部,IP 层把包投错主机/错地址时 UDP 毫无感知。")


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
