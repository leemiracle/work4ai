"""E01 · Internet 校验和(RFC1071)
书锚: knowledge/books/04-tcpip-vol1-protocols.md「网络层核心」域——IP 首部校验和仅校验首部、逐 16 位反码求和、每跳重算;UDP 伪首部见「传输层与名字系统」域
知识点: T0 报文地基;RFC: 1071, 791(IPv4 头), 768(UDP 伪首部), 793(TCP 伪首部同构)

机制:发送端把数据按 16 位字求和、超出 16 位的进位折叠回低位、最后取反码得到校验和;
接收端对"含校验和"的数据再算一次,和的折叠应为 0xFFFF,取反码必为 0。
校验和是"和的补码"而非 CRC——它只能检错,无纠错与抗重排能力,但实现只要加法器。

用法: python e01_checksum.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def checksum(data: bytes) -> int:
    """RFC1071:16 位字反码求和 + 折叠 + 取反;奇长度补零字节。"""
    if len(data) % 2:
        data += b"\x00"
    total = 0
    for i in range(0, len(data), 2):
        total += (data[i] << 8) | data[i + 1]
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


def checksum_ok(data_with_sum: bytes) -> bool:
    """对已嵌入校验和的数据重算,结果应为 0。"""
    return checksum(data_with_sum) == 0


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    # ---- golden 区(向量全部独立手算于计划阶段,与实现分离)----
    # RFC1071 经典例:8 字节 → 0x220D
    ck("RFC1071 经典例 0001f203f4f5f6f7 → 0x220D",
       checksum(b"\x00\x01\xf2\x03\xf4\xf5\xf6\xf7") == 0x220D)
    ck("该例嵌入校验和后自校验为 0(checksum_ok)",
       checksum_ok(b"\x00\x01\xf2\x03\xf4\xf5\xf6\xf7\x22\x0D"))
    # 奇数长度:补一个零字节
    ck("奇长 010203 → 0xFBFD", checksum(b"\x01\x02\x03") == 0xFBFD)
    # IPv4 头经典例(校验字段置零计算):45 00 00 73 ... → 0xB861
    ck("IPv4 头例(cksum=0) → 0xB861",
       checksum(bytes.fromhex("45000073000040004011" + "0000" + "c0a80001c0a800c7")) == 0xB861)
    ck("IPv4 头嵌入 0xB861 后 checksum_ok 为真",
       checksum_ok(bytes.fromhex("45000073000040004011" + "b861" + "c0a80001c0a800c7")))
    # UDP 伪首部例:10.0.0.1→10.0.0.2 proto17 len12 端口 0x3039→0x3039 payload b"abcd"
    pseudo = bytes.fromhex("0a000001" + "0a000002" + "0011" + "000c")
    udp_zero = bytes.fromhex("30393039" + "000c" + "0000")
    ck("UDP 伪首部例 → 0xC69A", checksum(pseudo + udp_zero + b"abcd") == 0xC69A)
    ck("空数据 → 0xFFFF(和为 0,取反全 1)", checksum(b"") == 0xFFFF)
    # 往返性质:任意数据 → 嵌入后自校验必过(固定伪随机样本)
    ok_rt = True
    x = 0x1234ABCDBEEF
    for i in range(64):
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        blob = x.to_bytes(8, "big") + i.to_bytes(2, "big")
        ok_rt = ok_rt and checksum_ok(blob + checksum(blob).to_bytes(2, "big"))
    ck("64 组伪随机样本:嵌入校验和后自校验全过", ok_rt)
    return c


def _demo() -> None:
    print(__doc__.splitlines()[0])
    data = b"\x00\x01\xf2\x03\xf4\xf5\xf6\xf7"
    print(f"数据: {data.hex(' ', 2)}")
    total = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) | data[i + 1]
        total += word
        print(f"  +0x{word:04X}  → 累计 0x{total:05X}")
    while total >> 16:
        folded = (total & 0xFFFF) + (total >> 16)
        print(f"  折叠: 0x{total:05X} → 0x{folded:04X}")
        total = folded
    print(f"取反: ~0x{total:04X} = 0x{(~total) & 0xFFFF:04X}  ← 校验和")
    print(f"接收端重算含校验和的数据: 0x{checksum(data + b'\x22\x0D'):04X}(应为 0)\n")
    print("要点: 校验和=「和的反码」;只检错不纠错;路由器每跳因 TTL 变化必须重算 IP 头校验和。")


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
