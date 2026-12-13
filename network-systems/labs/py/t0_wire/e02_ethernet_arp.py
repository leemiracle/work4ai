"""E02 · 以太帧解析与 ARP 编解码(RFC826/RFC894)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「链路层与本地网络」域——以太帧 EtherType ≥1536(0x0600)判类型、ARP 帧格式与免费 ARP/ACD
知识点: T0 报文地基;RFC: 894(IP over Ethernet), 826(ARP)

机制:Ethernet II 帧 = 目的 MAC 6B + 源 MAC 6B + 类型 2B + 载荷 + FCS 4B(本实验不含 FCS)。
类型字段 ≥0x0600 是 EtherType(0x0800=IPv4、0x0806=ARP),≤1500 则是 IEEE 802.3 长度。
ARP 解决"直接交付时 IPv4 地址 → MAC 地址":28 字节定长报文,请求以广播发、应答单播回。

用法: python e02_ethernet_arp.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ETH_IPV4 = 0x0800
ETH_ARP = 0x0806


def mac_str(b: bytes) -> str:
    return ":".join(f"{x:02x}" for x in b)


def str_mac(s: str) -> bytes:
    return bytes(int(x, 16) for x in s.split(":"))


def str_ip(s: str) -> bytes:
    return bytes(int(x) for x in s.split("."))


def ip_str(b: bytes) -> str:
    return ".".join(str(x) for x in b)


def is_ethertype(value: int) -> bool:
    """≥0x0600(1536)判为 EtherType;≤1500 是 802.3 长度字段。"""
    return value >= 0x0600


def parse_ethernet(b: bytes) -> tuple[str, str, int]:
    """解析 Ethernet II 帧头(不含前导/SFD/FCS)。"""
    if len(b) < 14:
        raise ValueError(f"帧头不足 14 字节: {len(b)}")
    dst, src, etype = mac_str(b[0:6]), mac_str(b[6:12]), int.from_bytes(b[12:14], "big")
    return dst, src, etype


def encode_arp_request(sha: str, spa: str, tpa: str) -> bytes:
    """RFC826 ARP 请求(28B):htype=1 以太,ptype=0x0800,hlen=6,plen=4,oper=1,tha=0。"""
    return b"".join([
        (1).to_bytes(2, "big"),        # htype
        (0x0800).to_bytes(2, "big"),   # ptype
        (6).to_bytes(1, "big"),        # hlen
        (4).to_bytes(1, "big"),        # plen
        (1).to_bytes(2, "big"),        # oper: request
        str_mac(sha),
        str_ip(spa),
        b"\x00" * 6,                   # tha: 未知,置零
        str_ip(tpa),
    ])


def encode_arp_reply(sha: str, spa: str, tha: str, tpa: str) -> bytes:
    """ARP 应答:oper=2,单播回请求者。"""
    head = encode_arp_request(sha, spa, tpa)
    out = bytearray(head)
    out[6:8] = (2).to_bytes(2, "big")   # oper: reply
    out[18:24] = str_mac(tha)
    return bytes(out)


def parse_arp(b: bytes) -> dict:
    if len(b) < 28:
        raise ValueError(f"ARP 报文不足 28 字节: {len(b)}")
    return {
        "htype": int.from_bytes(b[0:2], "big"),
        "ptype": int.from_bytes(b[2:4], "big"),
        "hlen": b[4], "plen": b[5],
        "oper": int.from_bytes(b[6:8], "big"),
        "sha": mac_str(b[8:14]), "spa": ip_str(b[14:18]),
        "tha": mac_str(b[18:24]), "tpa": ip_str(b[24:28]),
    }


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    arp = encode_arp_request("aa:bb:cc:dd:ee:ff", "10.0.0.1", "10.0.0.2")
    frame = bytes.fromhex("ffffffffffff") + bytes.fromhex("aabbccddeeff") \
        + ETH_ARP.to_bytes(2, "big") + arp
    dst, src, etype = parse_ethernet(frame)
    ck("帧解析: 目的=广播 / 源=aa:bb:cc:dd:ee:ff / 类型=0x0806",
       dst == "ff:ff:ff:ff:ff:ff" and src == "aa:bb:cc:dd:ee:ff" and etype == 0x0806)
    ck("ARP 请求前 8 字节 = 0001 0800 06 04 0001",
       arp[:8].hex() == "000108000604" + "0001")
    p = parse_arp(arp)
    ck("ARP 字段: spa=10.0.0.1 / tpa=10.0.0.2 / tha 全零 / oper=1",
       p["spa"] == "10.0.0.1" and p["tpa"] == "10.0.0.2"
       and p["tha"] == "00:00:00:00:00:00" and p["oper"] == 1)
    reply = encode_arp_reply("aa:bb:cc:dd:ee:ff", "10.0.0.2", "11:22:33:44:55:66", "10.0.0.1")
    rp = parse_arp(reply)
    ck("ARP 应答: oper=2 / tha=请求方 MAC / 长度 28",
       rp["oper"] == 2 and rp["tha"] == "11:22:33:44:55:66" and len(reply) == 28)
    ck("EtherType 判定: 0x0800/0x0806/0x86DD 是类型,1500/0x05DC 是长度",
       is_ethertype(0x0800) and is_ethertype(0x0806) and is_ethertype(0x86DD)
       and not is_ethertype(1500))
    ck("帧头 <14 字节抛 ValueError", _raises(lambda: parse_ethernet(b"\x00" * 13)))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E02 · 免费 ARP(gratuitous ARP)——地址冲突检测(ACD)的基础")
    g = encode_arp_request("aa:bb:cc:dd:ee:ff", "10.0.0.1", "10.0.0.1")
    frame = b"\xff" * 6 + str_mac("aa:bb:cc:dd:ee:ff") + ETH_ARP.to_bytes(2, "big") + g
    dst, src, etype = parse_ethernet(frame)
    p = parse_arp(g)
    print(f"  帧: {dst} <- {src} ethertype 0x{etype:04X}")
    for k in ("htype", "ptype", "hlen", "plen", "oper", "sha", "spa", "tha", "tpa"):
        print(f"  ARP.{k:<6} = {p[k]}")
    print("  spa == tpa(问自己的 IP)= 免费 ARP;全网无人应答则地址可用,")
    print("  有应答说明 IP 已被占——这就是 ACD(地址冲突检测)的机制。\n")
    print("  要点: ARP 只用于直接交付(目的在本网段),否则 ARP 的是默认网关。")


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
