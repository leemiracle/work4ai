"""E07 · DNS 报文编解码与名字压缩(RFC1034/1035)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「传输层与名字系统」域——DNS 报文格式、资源记录、压缩
知识点: T0 报文地基;RFC: 1034(概念), 1035(实现, 文内示例报文)

机制:DNS 是"问题/应答"结构的二进制协议:12 字节头(ID/QR+OPCODE 等标志/QD/AN/NS/AR
计数)+ 问题区 + 记录区。名字编码为"长度前缀标签串"以 0 结尾;应答里的名字用 14 位
偏移指针(首字节高 2 位为 11,即 0xC0 前缀)指向报文中已出现的位置消重——这是第一个
大规模使用"指针回引"的协议。UDP 53 端口承载,>512 字节转 TCP(E05 的 demux 演示过 53 端口)。

用法: python e07_dns.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

QTYPE_A, QTYPE_AAAA, QTYPE_CNAME, QTYPE_MX = 1, 28, 5, 15


def encode_name(name: str) -> bytes:
    out = bytearray()
    for label in name.rstrip(".").split("."):
        raw = label.encode("ascii")
        if not 0 < len(raw) <= 63:
            raise ValueError(f"标签长度非法(1-63): {label!r}")
        out.append(len(raw))
        out += raw
    out.append(0)
    return bytes(out)


def decode_name(data: bytes, off: int) -> tuple[str, int]:
    """支持压缩指针;返回 (名字, 下一个应读位置——指针场景指向指针自身之后)。"""
    labels: list[str] = []
    next_off: int | None = None
    jumped = False
    seen = set()
    while True:
        if off >= len(data):
            raise ValueError("名字越界")
        b = data[off]
        if b == 0:
            off += 1
            break
        if b & 0xC0 == 0xC0:                       # 压缩指针
            if off + 1 >= len(data):
                raise ValueError("指针截断")
            ptr = ((b & 0x3F) << 8) | data[off + 1]
            if ptr in seen:
                raise ValueError("指针环路")
            seen.add(ptr)
            if not jumped:
                next_off = off + 2
            jumped = True
            off = ptr
            continue
        n = b
        if off + 1 + n > len(data):
            raise ValueError("标签截断")
        labels.append(data[off + 1:off + 1 + n].decode("ascii"))
        off += 1 + n
        if len(labels) > 128:
            raise ValueError("标签过多")
    return ".".join(labels), (next_off if next_off is not None else off)


def build_query(ident: int, name: str, qtype: int = QTYPE_A) -> bytes:
    head = ident.to_bytes(2, "big") + b"\x01\x00"      # RD=1
    head += (1).to_bytes(2, "big") + b"\x00\x00\x00\x00\x00\x00"
    q = encode_name(name) + qtype.to_bytes(2, "big") + (1).to_bytes(2, "big")
    return head + q


def build_response_a(ident: int, name: str, addr: str, ttl: int = 300) -> bytes:
    qname = encode_name(name)
    msg = bytearray(build_query(ident, name))
    msg[2] = 0x81                                      # QR=1 RD=1
    msg[3] = 0x80                                      # RA=1
    msg[6:8] = (1).to_bytes(2, "big")                  # ANCOUNT=1
    rdata = bytes(int(x) for x in addr.split("."))
    rr = b"\xc0\x0c" + QTYPE_A.to_bytes(2, "big") + (1).to_bytes(2, "big") \
        + ttl.to_bytes(4, "big") + (4).to_bytes(2, "big") + rdata
    return bytes(msg) + rr


def parse_message(b: bytes) -> dict:
    d = {
        "id": int.from_bytes(b[0:2], "big"),
        "qr": bool(b[2] & 0x80), "opcode": (b[2] >> 3) & 0x0F, "rd": bool(b[2] & 0x01),
        "ra": bool(b[3] & 0x80),
        "qd": int.from_bytes(b[4:6], "big"), "an": int.from_bytes(b[6:8], "big"),
        "questions": [], "answers": [],
    }
    off = 12
    for _ in range(d["qd"]):
        name, off = decode_name(b, off)
        qtype = int.from_bytes(b[off:off + 2], "big")
        off += 4                                        # type + class
        d["questions"].append({"name": name, "qtype": qtype})
    for _ in range(d["an"]):
        name, off = decode_name(b, off)
        rtype = int.from_bytes(b[off:off + 2], "big")
        ttl = int.from_bytes(b[off + 4:off + 8], "big")
        rdlen = int.from_bytes(b[off + 8:off + 10], "big")
        rdata = b[off + 10:off + 10 + rdlen]
        off += 10 + rdlen
        ans = {"name": name, "type": rtype, "ttl": ttl}
        if rtype == QTYPE_A and rdlen == 4:
            ans["addr"] = ".".join(str(x) for x in rdata)
        d["answers"].append(ans)
    return d


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ck("www.example.com → 03 777777 07 6578616D706C65 03 636F6D 00",
       encode_name("www.example.com").hex() == "03777777076578616d706c6503636f6d00")
    q = build_query(0x1314, "www.example.com")
    ck("查询报文 hex 固化对照(id=0x1314 RD=1 QD=1)",
       q.hex() == "131401000001000000000000" + "03777777076578616d706c6503636f6d00"
       + "00010001")
    pq = parse_message(q)
    ck("查询回读: id/QR=0/RD=1/问题名与类型",
       pq["id"] == 0x1314 and not pq["qr"] and pq["rd"]
       and pq["questions"][0] == {"name": "www.example.com", "qtype": QTYPE_A})
    r = build_response_a(0x1314, "www.example.com", "93.184.216.34")
    ck("应答含压缩指针 c0 0c(指向偏移 12 的问题名)", b"\xc0\x0c" in r)
    pr = parse_message(r)
    ck("压缩指针解码: 应答名还原 www.example.com",
       pr["answers"][0]["name"] == "www.example.com")
    ck("应答字段: QR=1 RA=1 AN=1 A=93.184.216.34 ttl=300",
       pr["qr"] and pr["ra"] and pr["an"] == 1
       and pr["answers"][0]["addr"] == "93.184.216.34"
       and pr["answers"][0]["ttl"] == 300)
    ck("标签 >63 字符抛 ValueError",
       _raises(lambda: encode_name("x" * 64 + ".com")))
    # 指针环路防护
    loop = bytearray(build_query(1, "www.example.com"))
    loop[13] = 0xC0
    loop[14] = 0x0C                                    # 指回偏移 12 → 环
    ck("指针环路抛 ValueError", _raises(lambda: parse_message(bytes(loop))))
    return c


def _raises(fn) -> bool:
    try:
        fn()
        return False
    except ValueError:
        return True


def _demo() -> None:
    print("E07 · 一次 A 查询的完整编码")
    q = build_query(0x1314, "www.example.com")
    print(f"  查询[{len(q)}B]: {q.hex(' ', 2)}")
    r = build_response_a(0x1314, "www.example.com", "93.184.216.34")
    print(f"  应答[{len(r)}B] 尾部: ...{r[-14:].hex(' ', 2)}")
    print("        c0 0c = 压缩指针 → 偏移 12(复用问题区名字,不重复编码)")
    print("  要点: 名字=长度前缀标签+0 终结;指针省下的字节在高频应答里非常可观;")
    print("        ID 配对请求与应答——UDP 无连接,靠它防串扰。")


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
