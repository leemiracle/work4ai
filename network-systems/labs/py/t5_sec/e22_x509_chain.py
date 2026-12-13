"""E22 · 证书链验证次序模拟(X.509 思想,RFC5280)
书锚: knowledge/books/12-zero-trust-2nd.md(身份与证书域)+ 04-tcpip-vol1(TLS 证书验证)
知识点: T5 安全;RFC: 5280(§6 证书与 CRL 处理路径)

机制:验证一张证书不是"看它真不真",而是按固定次序走检查链:①构建链(名字逐级链接到
信任锚)②有效期③签名(由签发者公钥验)④用途(EKU/密钥用法)。次序本身就是语义:先
链后签名(不知道谁签就无法验签),先期后签(过期比坏签常见且便宜)。任一步失败立即
短路返回,错误里带着**挂在哪一步**——排查 mTLS 故障时这就是分诊表。本实验用数据旗标
模拟签名验证(真密码学不在范围),次序与短路行为是教学点。

用法: python e22_x509_chain.py --demo | --verify
"""
import sys
from dataclasses import dataclass, field

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@dataclass
class Cert:
    subject: str
    issuer: str
    nb: int                        # notBefore (模拟时钟: 整数"日")
    na: int                        # notAfter
    eku: set = field(default_factory=set)
    broken_sig: bool = False       # 模拟"签名验证失败"


def verify_chain(leaf: Cert, inters: list[Cert], roots: list[Cert],
                 now: int, purpose: str = "serverAuth") -> dict:
    """按次序检查: 链接 → 有效期 → 签名 → EKU。返回 {ok, step, reason}。"""
    chain = [leaf]
    pool = list(inters)
    # ① 构建链: 从 leaf 沿 issuer 名字找到信任锚
    cur = leaf
    while cur.issuer not in {r.subject for r in roots}:
        nxt = next((x for x in pool if x.subject == cur.issuer), None)
        if nxt is None:
            return {"ok": False, "step": "chain_link",
                    "reason": f"找不到 {cur.issuer} 的签发者, 链断"}
        pool.remove(nxt)
        chain.append(nxt)
        cur = nxt
    chain.append(next(r for r in roots if r.subject == cur.issuer))
    # ② 有效期(逐张, 最先碰到的报)
    for c in chain:
        if now < c.nb:
            return {"ok": False, "step": "validity",
                    "reason": f"{c.subject} 尚未生效(notBefore={c.nb})"}
        if now > c.na:
            return {"ok": False, "step": "validity",
                    "reason": f"{c.subject} 已过期(notAfter={c.na})"}
    # ③ 签名
    for c in chain:
        if c.broken_sig:
            return {"ok": False, "step": "signature",
                    "reason": f"{c.subject} 签名验证失败"}
    # ④ 用途
    if purpose and purpose not in leaf.eku:
        return {"ok": False, "step": "eku",
                "reason": f"叶子证书 EKU {sorted(leaf.eku)} 不含 {purpose}"}
    return {"ok": True, "step": "done", "reason": f"链 {' → '.join(c.subject for c in chain)}"}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    root = Cert("Root CA", "Root CA", 0, 9999)
    inter = Cert("Inter CA", "Root CA", 0, 9999)
    leaf = Cert("web.example.com", "Inter CA", 0, 100, eku={"serverAuth"})

    ok = verify_chain(leaf, [inter], [root], now=50)
    ck("合法链: 通过, 路径 web → Inter → Root",
       ok["ok"] and ok["reason"] == "链 web.example.com → Inter CA → Root CA")

    expired = Cert("web.example.com", "Inter CA", 0, 40, eku={"serverAuth"})
    r = verify_chain(expired, [inter], [root], now=50)
    ck("过期叶子: 挂在 validity, 报 notAfter=40", not r["ok"]
       and r["step"] == "validity" and "40" in r["reason"])

    r2 = verify_chain(leaf, [], [root], now=50)          # 缺中间证书
    ck("缺中间证书: 挂在 chain_link", not r2["ok"] and r2["step"] == "chain_link")

    wrongroot = Cert("Root CA", "Root CA", 0, 9999)
    other_leaf = Cert("web.example.com", "Other CA", 0, 100, eku={"serverAuth"})
    r3 = verify_chain(other_leaf, [inter], [wrongroot], now=50)
    ck("签发者不在信任链: 挂在 chain_link", not r3["ok"] and r3["step"] == "chain_link")

    client_only = Cert("web.example.com", "Inter CA", 0, 100, eku={"clientAuth"})
    r4 = verify_chain(client_only, [inter], [root], now=50, purpose="serverAuth")
    ck("EKU 只有 clientAuth 却用作服务端: 挂在 eku",
       not r4["ok"] and r4["step"] == "eku")

    badsig = Cert("web.example.com", "Inter CA", 0, 100, eku={"serverAuth"},
                  broken_sig=True)
    r5 = verify_chain(badsig, [inter], [root], now=50)
    ck("坏签名: 挂在 signature", not r5["ok"] and r5["step"] == "signature")

    # 次序即分诊: 同时过期+坏签名 → 先报 validity
    both = Cert("web.example.com", "Inter CA", 0, 30, eku={"serverAuth"},
                broken_sig=True)
    r6 = verify_chain(both, [inter], [root], now=50)
    ck("多项缺陷并存: 按次序先报 validity(过期比坏签先查)",
       not r6["ok"] and r6["step"] == "validity")

    notyet = Cert("web.example.com", "Inter CA", nb=60, na=100, eku={"serverAuth"})
    r7 = verify_chain(notyet, [inter], [root], now=50)
    ck("尚未生效(notBefore=60): 同挂 validity 但原因不同",
       not r7["ok"] and r7["step"] == "validity" and "生效" in r7["reason"])
    return c


def _demo() -> None:
    print("E22 · 证书链验证分诊表")
    root = Cert("Root CA", "Root CA", 0, 9999)
    inter = Cert("Inter CA", "Root CA", 0, 9999)
    cases = [
        ("正常", Cert("a.com", "Inter CA", 0, 100, eku={"serverAuth"}), 50, {}),
        ("过期", Cert("a.com", "Inter CA", 0, 40, eku={"serverAuth"}), 50, {}),
        ("坏签名", Cert("a.com", "Inter CA", 0, 100, eku={"serverAuth"},
                        broken_sig=True), 50, {}),
        ("用途不符", Cert("a.com", "Inter CA", 0, 100, eku={"clientAuth"}), 50, {}),
    ]
    for name, lf, now, _ in cases:
        r = verify_chain(lf, [inter], [root], now=now)
        mark = "PASS" if r["ok"] else f"FAIL@{r['step']}"
        print(f"  {name:<4} → {mark:<14} {r['reason']}")
    print("  要点: 检查次序 = 链接 → 有效期 → 签名 → 用途;")
    print("        错误的 step 字段就是排障入口(先补链, 再看时间, 再谈密码学)。")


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
