"""E20 · 组合式管道:小工具正交组合,替换一级不动其余
书锚: knowledge/books/10-taoup.md(组合性/透明性两条 Unix 规则;管道与过滤器)
知识点: T4 组合性;RFC: —

机制:Unix 的力量在"每级只做一件事,级与级用统一接口拼接"。把"字节 → 结果"拆成四
级 Stage:分帧(字节→行)→ 词法(行→记号)→ 语法(记号→命令)→ 执行(命令→结果)。
每级是" iterable 进, iterable 出"的同一形状,compose 像接水管。换掉语法级(文本命令
→ JSON 风格命令)前两级原样复用;给任意一级套装饰器(如 hexdump 观测)不改变语义。
这就是 E19 讨论的"协议皮"与"业务骨"分离在代码里的形状。

用法: python e20_composable.py --demo | --verify
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ---------- 四级 Stage(统一形状: iterable → iterable)----------
def framer(chunks):
    """字节块 → 完整行(按 CRLF;简化: 不处理跨块半行, 输入为整块列表)。"""
    for ch in chunks:
        for line in ch.split(b"\r\n"):
            if line:
                yield line


def lexer(lines):
    """行 → 记号列表。"""
    for ln in lines:
        yield ln.split(b" ")


def cmd_parser(tok_lists):
    """记号 → (op, key, val) 命令元组(文本命令语法;不足 3 记号的命令补空串)。"""
    for toks in tok_lists:
        parts = [t.decode() for t in toks] + ["", ""]
        yield (parts[0], parts[1], parts[2])


def jsonish_parser(tok_lists):
    """同位置的另一套"语法级": 记号 → 命令 dict(JSON 风格皮;不足 3 记号补空串)。"""
    for toks in tok_lists:
        parts = [t.decode() for t in toks] + ["", ""]
        yield {"op": parts[0], "key": parts[1], "val": parts[2]}


def make_executor(store: dict):
    """命令 → 结果(执行级, 状态闭包在 store)。"""
    def executor(cmds):
        for op, key, val in ((c[0], c[1], c[2]) if isinstance(c, tuple)
                             else (c["op"], c["key"], c["val"]) for c in cmds):
            if op == "SET":
                store[key] = val
                yield "OK"
            elif op == "GET":
                yield store.get(key, "(nil)")
            else:
                yield f"ERR unknown {op}"
    return executor


def compose(*stages):
    def run(inp):
        cur = inp
        for s in stages:
            cur = s(cur)
        return list(cur)
    return run


def with_hexdump(stage, log: list):
    """装饰器: 观测一级的产出, 不改语义(透明性的代码形态)。"""
    def wrapped(items):
        for out in stage(items):
            log.append(out)
            yield out
    return wrapped


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    store = {}
    pipe1 = compose(framer, lexer, cmd_parser, make_executor(store))
    out1 = pipe1([b"SET a 1\r\nGET a\r\nSET b 2\r\nGET b\r\nGET zz\r\n"])
    ck("整链: 4 命令 + 1 未定义键 → [OK,1,OK,2,(nil)]",
       out1 == ["OK", "1", "OK", "2", "(nil)"])
    store2 = {}
    pipe2 = compose(framer, lexer, jsonish_parser, make_executor(store2))
    out2 = pipe2([b"SET a 7\r\nGET a\r\n"])
    ck("换语法级(jsonish): 前两级 framer/lexer 函数对象原样复用, 结果一致",
       out2 == ["OK", "7"] and store2 == {"a": "7"})
    # 装饰器不改语义
    log: list = []
    store3 = {}
    pipe3 = compose(with_hexdump(framer, log), lexer, cmd_parser,
                    make_executor(store3))
    out3 = pipe3([b"SET a 1\r\nGET a\r\n"])
    ck("hexdump 装饰器: 语义不变(out 与裸链相等)且留下了观测记录",
       out3 == ["OK", "1"] and len(log) == 2)
    ck("观测记录就是分帧产物(行字节)", log[0] == b"SET a 1")
    # 违反 Stage 契约会被下一级当场暴露(乱序拼接)
    def bad(a, b, c):
        return None
    try:
        compose(framer, bad, cmd_parser, make_executor({}))([b"SET a 1\r\n"])
        contract = False
    except (TypeError, AttributeError, ValueError):
        contract = True
    ck("乱序拼接(非 Stage 形状)立刻报错, 不静默", contract)
    first = pipe1([b"SET a 1\r\nGET a\r\n"])
    second = pipe1([b"SET a 1\r\nGET a\r\n"])
    ck("重放一致: 同输入同输出(执行状态在 store 闭包, 不在管道级)",
       first == second == ["OK", "1"])
    return c


def _demo() -> None:
    print("E20 · 字节到结果的水管")
    store = {}
    pipe = compose(framer, lexer, cmd_parser, make_executor(store))
    print("  输入:", [b"SET greet hello\r\nGET greet\r\n"])
    print("  分帧:", list(framer([b"SET greet hello\r\nGET greet\r\n"])))
    print("  词法:", list(lexer(framer([b"SET greet hello\r\nGET greet\r\n"]))))
    print("  语法:", list(cmd_parser(lexer(framer([b"SET greet hello\r\nGET greet\r\n"])))))
    print("  整链:", pipe([b"SET greet hello\r\nGET greet\r\n"]))
    print("  要点: 每级单一职责 + 统一接口 = 可替换、可观测、可测试;")
    print("        换协议皮(E19)只动语法级, 业务骨不动。")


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
