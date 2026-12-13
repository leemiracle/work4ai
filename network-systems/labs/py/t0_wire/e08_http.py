"""E08 · HTTP/1.1 流式解析(RFC9110/9112)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(HTTP 域:TCP 之上的文本协议;keep-alive 与流水线)
知识点: T0 报文地基;RFC: 9110(语义), 9112(HTTP/1.1 语法: 起始行/头/Content-Length/chunked)

机制:HTTP/1.1 报文 = 起始行 + 头区(每行「名: 值」CRLF)+ 空行(CRLFCRLF)+ 可选体。
体的长度有三种定界:Content-Length 定长、Transfer-Encoding: chunked 逐块、连接关闭
(HTTP/1.0 式)。keep-alive 让多条报文共享一条 TCP 流——解析器必须是**流式**的:喂半条
报文不报错、不丢字节,喂齐了才吐出完整消息。E03 的分片重组 + 本实验 = "字节流 → 消息"
的两层拼装。

用法: python e08_http.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class Message:
    def __init__(self, kind: str, first_line: str, headers: list[tuple[str, str]]):
        self.kind = kind                # "req" | "resp"
        self.first_line = first_line
        self.headers = headers
        self.body = b""
        if kind == "req":
            self.method, self.path, self.version = first_line.split(" ", 2)
        else:
            self.version, status, self.reason = first_line.split(" ", 2)
            self.status = int(status)

    def header(self, name: str) -> str | None:
        for k, v in self.headers:
            if k.lower() == name.lower():
                return v
        return None

    def __repr__(self):
        return f"<{self.kind} {self.first_line!r} body={len(self.body)}B>"


class HttpParser:
    """流式解析器:feed() 返回已完整的 Message 列表,残段留在内部缓冲。"""

    def __init__(self):
        self.buf = b""

    def feed(self, data: bytes) -> list[Message]:
        self.buf += data
        msgs: list[Message] = []
        while True:
            m = self._try_one()
            if m is None:
                break
            msgs.append(m)
        return msgs

    def _try_one(self) -> Message | None:
        idx = self.buf.find(b"\r\n\r\n")
        if idx < 0:
            return None
        head = self.buf[:idx].decode("latin-1")
        lines = head.split("\r\n")
        msg = Message("req" if lines[0].split(" ")[0].isupper() and " HTTP/" in lines[0]
                      and not lines[0].startswith("HTTP/") else "resp", lines[0],
                      [])
        for ln in lines[1:]:
            if ":" in ln:
                k, v = ln.split(":", 1)
                msg.headers.append((k.strip(), v.strip()))
        body_start = idx + 4
        if (msg.header("transfer-encoding") or "").lower() == "chunked":
            body, rest = self._read_chunked(self.buf[body_start:])
            if body is None:
                return None
            msg.body = body
            self.buf = rest
            return msg
        cl = msg.header("content-length")
        if cl is not None:
            need = int(cl)
            if len(self.buf) < body_start + need:
                return None
            msg.body = self.buf[body_start:body_start + need]
            self.buf = self.buf[body_start + need:]
            return msg
        msg.body = b""
        self.buf = self.buf[body_start:]
        return msg

    @staticmethod
    def _read_chunked(data: bytes) -> tuple[bytes | None, bytes]:
        out = bytearray()
        pos = 0
        while True:
            eol = data.find(b"\r\n", pos)
            if eol < 0:
                return None, data
            size_str = data[pos:eol].split(b";")[0].strip()
            try:
                size = int(size_str, 16)
            except ValueError:
                raise ValueError(f"非法块大小: {size_str!r}")
            pos = eol + 2
            if size == 0:
                # 尾部:空行(或若干 trailer 行后空行)
                if data[pos:pos + 2] == b"\r\n":
                    return bytes(out), data[pos + 2:]
                if data.find(b"\r\n\r\n", pos) >= 0:      # 带 trailer
                    end = data.find(b"\r\n\r\n", pos)
                    return bytes(out), data[end + 4:]
                return None, data
            if len(data) < pos + size + 2:
                return None, data
            out += data[pos:pos + size]
            pos += size + 2                                # 跳过块尾 CRLF


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    p = HttpParser()
    m = p.feed(b"GET / HTTP/1.1\r\nHost: a\r\nUser-Agent: lab\r\n\r\n")
    ck("GET 解析: 方法/路径/头数",
       len(m) == 1 and m[0].method == "GET" and m[0].path == "/"
       and len(m[0].headers) == 2)
    ck("头查询大小写不敏感: header('HOST') == 'a'", m[0].header("HOST") == "a")
    p2 = HttpParser()
    m2 = p2.feed(b"HTTP/1.1 200 OK\r\nContent-Length: 4\r\n\r\nWikipedia"[:20])
    m2b = p2.feed(b"HTTP/1.1 200 OK\r\nContent-Length: 4\r\n\r\nWikipedia"[20:])
    ck("半包喂入: 头 20B + 余 13B → 1 条消息, 字节零丢失",
       m2 == [] and len(m2b) == 1 and m2b[0].body == b"Wiki"
       and m2b[0].status == 200 and m2b[0].reason == "OK")
    p3 = HttpParser()
    m3 = p3.feed(b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
                 b"4\r\nWiki\r\n5\r\npedia\r\n0\r\n\r\n")
    ck("chunked: 4+5 两块 → body=Wikipedia",
       len(m3) == 1 and m3[0].body == b"Wikipedia")
    p4 = HttpParser()
    raw4 = (b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
            b"3\r\nabc\r\n0\r\nX-Trail: 1\r\n\r\n")
    mid = len(raw4) // 2
    m4 = p4.feed(raw4[:mid])
    m4b = p4.feed(raw4[mid:])
    ck("chunked 带 trailer: 半包喂入后收口, body=abc",
       m4 == [] and len(m4b) == 1 and m4b[0].body == b"abc")
    p5 = HttpParser()
    m5 = p5.feed(b"POST /a HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\nhi"
                 b"GET /b HTTP/1.1\r\nHost: x\r\n\r\n")
    ck("keep-alive: 一条流两条消息按序拆出",
       len(m5) == 2 and m5[0].method == "POST" and m5[0].body == b"hi"
       and m5[1].method == "GET" and m5[1].path == "/b")
    ck("无体的 GET: body 为空且缓冲清空", m5[-1].body == b"" and p5.buf == b"")
    p6 = HttpParser()
    m6 = p6.feed(b"GET /c HTTP/1.1\r\nHost: y\r\n")       # 缺最末空行
    ck("残缺头(无空行)不产出消息、不丢字节",
       m6 == [] and p6.feed(b"\r\n")[0].method == "GET")
    return c


def _demo() -> None:
    print("E08 · 流式解析与半包重组")
    raw = (b"HTTP/1.1 200 OK\r\nContent-Length: 10\r\n\r\n0123456789")
    p = HttpParser()
    for i in range(0, len(raw), 7):                 # 7 字节一片,模拟 TCP 分段
        got = p.feed(raw[i:i + 7])
        for m in got:
            print(f"  喂到第 {i + 7}B 时消息完整: {m!r}")
    print("  要点: 解析器只做「字节流 → 消息」的切分,半包留缓冲;")
    print("        HTTP/1.1 的 keep-alive 复用连接,消息定界靠 CL/chunked 而非关连接。")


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
