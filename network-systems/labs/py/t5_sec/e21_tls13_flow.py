"""E21 · TLS 1.3 握手消息流状态机(RFC8446)
书锚: knowledge/books/04-tcpip-vol1-protocols.md(TLS 1.3 域)+ 12-zero-trust-2nd.md(传输加密)
知识点: T5 安全;RFC: 8446(§4 握手协议/附录状态机)

机制:TLS 1.3 把握手压成"1-RTT":CH → SH,EE,Cert,CV,SF → CF,且 SH 之后全部密文
(消息名可见、内容不可见)。PSK 会话恢复砍掉 Cert/CV;0-RTT 在 CH 后直塞 early_data,
被拒则回退。消息顺序由状态机强制:每个状态只接受特定消息,乱序一律 unexpected_message
警报。本实验只模拟**消息流与状态**(不做密码学——那是另一个量级的工程)。

用法: python e21_tls13_flow.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

START, WAIT_SH, WAIT_EE = "START", "WAIT_SH", "WAIT_EE"
WAIT_CERT, WAIT_CV, WAIT_FINISHED = "WAIT_CERT", "WAIT_CV", "WAIT_FINISHED"
CONNECTED = "CONNECTED"

CH, SH, EE = "ClientHello", "ServerHello", "EncryptedExtensions"
CERT, CV = "Certificate", "CertificateVerify"
SF, CF = "ServerFinished", "ClientFinished"
HRR, EOED, ED = "HelloRetryRequest", "EndOfEarlyData", "early_data"

# 客户端状态机: (状态, 收到) → (新状态, [要发])   None = 非法(unexpected_message)
CLIENT: dict[tuple[str, str], tuple[str, list[str]]] = {
    (START, "send"):            (WAIT_SH, [CH]),
    (WAIT_SH, SH):              (WAIT_EE, []),
    (WAIT_SH, HRR):             (WAIT_SH, [CH]),          # 重发 CH(换密钥再试)
    (WAIT_EE, EE):              (WAIT_CERT, []),          # 全握手 → 要证书
    (WAIT_EE + "/psk", EE):     (WAIT_FINISHED, []),      # PSK: 无证书
    (WAIT_CERT, CERT):          (WAIT_CV, []),
    (WAIT_CV, CV):              (WAIT_FINISHED, []),
    (WAIT_FINISHED, SF):        (CONNECTED, [CF]),
    (CONNECTED, "app"):         (CONNECTED, []),
}


def client_run(events: list[str], psk: bool = False, early: bool = False) -> dict:
    """按事件序列走状态机, 记录 (方向, 消息) 日志; 非法消息报 unexpected_message。"""
    state = START
    log: list[tuple[str, str]] = []
    errors: list[str] = []
    ee_state = WAIT_EE + "/psk" if psk else WAIT_EE
    # START→WAIT_SH 由 send 驱动
    if not events or events[0] != "send":
        return {"states": [START], "log": [], "errors": ["no_start"]}
    state = WAIT_SH
    log.append(("->", CH))
    if early:
        log.append(("->", ED))
        ee_state = WAIT_EE          # early 场景仍按全状态走, EOED 在 SF 前插
    for ev in events[1:]:
        key = (ee_state if state == WAIT_EE else state, ev)
        if key not in CLIENT:
            errors.append(f"unexpected_message:{state}<-{ev}")
            continue                # 状态不变(RFC8446: 非法消息终止握手, 此处记录)
        state, sends = CLIENT[key]
        if ev not in ("send", "app"):
            log.append(("<-", ev))
        if early and ev == SF:
            log.append(("->", EOED))
        for s in sends:
            log.append(("->", s))
    return {"log": log, "errors": errors, "final": state}


def _seq(log: list[tuple[str, str]]) -> list[str]:
    return [m for _d, m in log]


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    full = client_run(["send", SH, EE, CERT, CV, SF])
    ck("完整 1-RTT 消息序列: CH → SH,EE,Cert,CV,SF → CF",
       _seq(full["log"]) == [CH, SH, EE, CERT, CV, SF, CF])
    ck("终态 CONNECTED 且零错误", full["final"] == CONNECTED and full["errors"] == [])
    bad = client_run(["send", CERT])
    ck("乱序: WAIT_SH 收 Certificate → unexpected_message, 状态不动",
       bad["errors"] == [f"unexpected_message:WAIT_SH<-{CERT}"]
       and bad["final"] == WAIT_SH)
    psk = client_run(["send", SH, EE, SF], psk=True)
    ck("PSK 恢复: 无 Cert/CV(序列 CH → SH,EE,SF → CF)",
       _seq(psk["log"]) == [CH, SH, EE, SF, CF] and psk["errors"] == [])
    z = client_run(["send", SH, EE, CERT, CV, SF], early=True)
    seqz = _seq(z["log"])
    ck("0-RTT: CH 后即发 early_data, 收 SF 后补 EOED 再发 CF",
       seqz[:2] == [CH, ED] and seqz.index(EOED) == seqz.index(SF) + 1
       and z["log"][-1] == ("->", CF))
    hrr = client_run(["send", HRR, SH, EE, CERT, CV, SF])
    ck("HelloRetryRequest: 回到 WAIT_SH 重发 CH 后握手照常完成",
       hrr["final"] == CONNECTED and hrr["log"].count(("->", CH)) == 2
       and hrr["errors"] == [])
    bad2 = client_run(["send", SH, EE, SF])
    ck("全握手中跳过证书: WAIT_CERT 收 SF → unexpected_message",
       bad2["errors"] == [f"unexpected_message:WAIT_CERT<-{SF}"])
    return c


def _demo() -> None:
    print("E21 · 三种握手的形状(-> 客户端发 / <- 客户端收)")
    for name, args in (("完整 1-RTT", (["send", SH, EE, CERT, CV, SF], False, False)),
                       ("PSK 恢复", (["send", SH, EE, SF], True, False)),
                       ("0-RTT", (["send", SH, EE, CERT, CV, SF], False, True))):
        r = client_run(*args)
        arrows = " ".join(f"{d}{m}" for d, m in r["log"])
        print(f"  {name}: {arrows}")
    print("  要点: SH 之后全部密文(只模拟消息流);乱序=unexpected_message;")
    print("        0-RTT 是「乐观提速」: 服务器可拒, 拒了就退回普通握手。")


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
