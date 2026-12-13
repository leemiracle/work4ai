"""E19 · 文本协议 vs 二进制协议:同一语义的三种编码
书锚: knowledge/books/10-taoup.md(数据文件元格式:文本/二进制/透明性)+ 04-tcpip-vol1(HTTP/DNS 两类对照)
知识点: T4 组合性与透明性;RFC: —(用 netstring/TLV 两种经典自描述格式)

机制:同一条命令 SET foo bar,三种编码:①文本行(空格分隔+CRLF)——人眼可读、telnet
可调试、能 grep;②netstring(长度前缀+正文+逗号)——自描述但正文仍是文本;③TLV/长度
前缀二进制——最省字节、解析最快,但离开 hexdump 就是天书。透明性(可 inspect 性)是
文本协议的真正买点;带宽/解析成本是二进制的买点。工程答案常常是"线上二进制、日志文本"。

用法: python e19_text_vs_binary.py --demo | --verify
"""
import sys
import timeit

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TEXT = b"SET foo bar\r\n"


def enc_netstring(payload: bytes) -> bytes:
    return str(len(payload)).encode() + b":" + payload + b","


def dec_netstring(b: bytes) -> bytes:
    n, rest = b.split(b":", 1)
    body, comma = rest[:-1], rest[-1:]
    assert comma == b","
    assert int(n) == len(body)
    return body


def enc_tlv(op: int, key: bytes, val: bytes) -> bytes:
    return bytes([op, len(key)]) + key + bytes([len(val)]) + val


def dec_tlv(b: bytes) -> tuple:
    op, klen = b[0], b[1]
    key = b[2:2 + klen]
    vlen = b[2 + klen]
    val = b[3 + klen:3 + klen + vlen]
    return op, key, val


def parse_text(b: bytes) -> tuple:
    parts = b.strip().split(b" ")
    return parts[0].decode(), parts[1].decode(), parts[2].decode()


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    ns = enc_netstring(b"SET foo bar")
    tlv = enc_tlv(0x01, b"foo", b"bar")
    ck("netstring 编码 = '11:SET foo bar,'(正文 11 字节)", ns == b"11:SET foo bar,")
    ck("TLV 编码 = 01 03 'foo' 03 'bar'(9 字节)",
       tlv == b"\x01\x03foo\x03bar" and len(tlv) == 9)
    r1 = parse_text(TEXT)
    r2 = parse_text(dec_netstring(ns))
    r3 = (hex(dec_tlv(tlv)[0])[2:], dec_tlv(tlv)[1].decode(), dec_tlv(tlv)[2].decode())
    ck("三种编码解码出同一语义 ('SET','foo','bar')",
       r1 == r2 == ("SET", "foo", "bar") and r3 == ("1", "foo", "bar"))
    ck("字节长度: TLV(9) < 文本(13) < netstring(15)",
       len(tlv) < len(TEXT) < len(ns))
    ck("透明性: 文本和 netstring 里 grep 得到 'SET', TLV 里没有明文",
       b"SET" in TEXT and b"SET" in ns and b"SET" not in tlv)
    # 编码健壮性: 值里带空格/CRLF 时文本协议的分隔符语义被破坏, 长度前缀不会
    tricky = b"SET foo a b\r\nc d"
    ck("值含空格+CRLF: 文本切分会碎(3 段), netstring 完整承载",
       len(tricky.split(b"\r\n")[0].split(b" ")) == 4
       and dec_netstring(enc_netstring(tricky)) == tricky)
    ck("netstring 往返: 任意二进制安全(含 \\x00)",
       dec_netstring(enc_netstring(b"\x00\x01\xff")) == b"\x00\x01\xff")
    return c


def _demo() -> None:
    print("E19 · SET foo bar 的三种皮")
    print(f"  文本:    {TEXT!r}  [{len(TEXT)}B]  ← telnet 可手打, grep 可见")
    print(f"  netstring: {enc_netstring(b'SET foo bar')!r}  "
          f"[{len(enc_netstring(b'SET foo bar'))}B]  ← 自描述")
    print(f"  TLV:     {enc_tlv(1, b'foo', b'bar')!r}  [9B]  ← 最小最快, hexdump 才能读")
    n = 20000
    blob = TEXT * n
    t_text = timeit.timeit(lambda: [parse_text(x) for x in blob.split(b"\r\n")[:-1]],
                           number=3) / 3
    t_ns = timeit.timeit(lambda: [dec_netstring(enc_netstring(x))
                                  for x in blob.split(b"\r\n")[:-1]], number=3) / 3
    t_tlv = timeit.timeit(lambda: [dec_tlv(enc_tlv(1, b"foo", b"bar"))
                                   for _ in range(n)], number=3) / 3
    print(f"  解析 {n} 条耗时(观察级): 文本 {t_text*1000:.0f}ms / "
          f"netstring {t_ns*1000:.0f}ms / TLV {t_tlv*1000:.0f}ms")
    print("  要点: 文本买的是透明性与可调试性;二进制买的是字节与解析成本;")
    print("        长度前缀对任意二进制安全——文本的分隔符天然有歧义边界。")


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
