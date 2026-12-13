"""E24 · YANG 模型 → 树图与 JSON 映射(RFC7950/RFC8340)
书锚: knowledge/books/13-net-automation-2nd.md(YANG 建模域)+ 04-tcpip-vol1(结构化配置演进)
知识点: T6 自动化;RFC: 7950(YANG 1.1), 8340(树图符号)

机制:YANG 是"数据的语法 + 约束":container(容器)/list(表,带 key)/leaf(叶子,
带 type 与 default)。两副皮:①RFC8340 树图给人看——`+--rw` 读写性、`name*` 列表、
`[key]` 主键、`?` 可选;②JSON 映射给机器看——container→对象、list→数组、叶子→标量。
同一模型两副皮,这就是"模型驱动"的含金量:设备厂商实现细节被抽象掉了。

用法: python e24_yang_tree.py --demo | --verify
"""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_TEXT = """
module example {
  container interfaces {
    list interface {
      key "name";
      leaf name { type string; }
      leaf mtu { type uint16; }
      leaf enabled { type boolean; default true; }
    }
  }
}
"""


def parse_yang(text: str) -> dict:
    """行级微型解析器: 只认 module/container/list/leaf/key/type/default 语句。
    预处理把花括号展开为独立行, 使「块头与语句同行」也能解析。"""
    root: dict = {"kind": "root", "name": "", "children": []}
    stack = [root]
    for raw in (text.replace("{", "\n{\n").replace("}", "\n}\n")
                      .replace(";", ";\n").splitlines()):
        line = raw.strip()
        if not line or line.startswith("//") or line == "{":
            continue
        m = re.match(r"(module|container|list|leaf)\s+(\S+)$", line)
        if m:
            node = {"kind": m.group(1), "name": m.group(2),
                    "type": None, "default": None, "key": None, "children": []}
            stack[-1]["children"].append(node)
            stack.append(node)
            continue
        m = re.match(r"(key|type|default)\s+(.+?);", line)
        if m:
            stack[-1][m.group(1)] = m.group(2).strip().strip('"')
            continue
        if line == "}":
            if len(stack) > 1:
                stack.pop()
    return root["children"][0]


def tree_lines(module: dict) -> list[str]:
    """RFC8340 树图(缩进 3 递进; ? = 可选叶子; * = 列表; [k] = 主键;
    兄弟叶子类型列对齐)。"""
    out = [f"module: {module['name']}"]

    def walk(node: dict, depth: int) -> None:
        ind = " " * (2 + 3 * depth)
        kids = node["children"]
        leafs = [k for k in kids if k["kind"] == "leaf"]
        width = max([len(k["name"]) for k in leafs], default=0)
        for ch in kids:
            if ch["kind"] == "list":
                out.append(f"{ind}+--rw {ch['name']}* [{ch['key']}]")
                walk(ch, depth + 1)
            elif ch["kind"] == "container":
                out.append(f"{ind}+--rw {ch['name']}")
                walk(ch, depth + 1)
            else:
                opt = "" if node.get("key") == ch["name"] else "?"
                pad = " " * max(width - len(ch["name"]) - len(opt) + 3, 1)
                out.append(f"{ind}+--rw {ch['name']}{opt}{pad}{ch['type']}")
    walk(module, 0)
    return out


def json_skeleton(module: dict) -> dict:
    """JSON 映射: container→对象, list→对象数组, leaf→类型示例。"""
    def j(node: dict):
        if node["kind"] in ("container", "module"):
            return {ch["name"]: j(ch) for ch in node["children"]}
        if node["kind"] == "list":
            return [{ch["name"]: j(ch) for ch in node["children"]}]
        return f"<{node['type']}>"
    return {module["name"]: {ch["name"]: j(ch) for ch in module["children"]}}


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    mod = parse_yang(MODULE_TEXT)
    ck("解析: module 名 example, 1 container, 1 list, 3 leaf",
       mod["name"] == "example" and mod["children"][0]["kind"] == "container"
       and mod["children"][0]["children"][0]["kind"] == "list"
       and len(mod["children"][0]["children"][0]["children"]) == 3)
    lst = mod["children"][0]["children"][0]
    ck("list 键 = name; enabled 默认 true; mtu 类型 uint16",
       lst["key"] == "name"
       and next(l for l in lst["children"] if l["name"] == "enabled")["default"] == "true"
       and next(l for l in lst["children"] if l["name"] == "mtu")["type"] == "uint16")
    lines = tree_lines(mod)
    ck("树图首行 module: example", lines[0] == "module: example")
    ck("树图: interfaces 容器 + interface* [name] 列表",
       lines[1] == "  +--rw interfaces" and lines[2] == "     +--rw interface* [name]")
    ck("树图: 主键 name 无 ?, mtu/enabled 带 ?",
       any(x.endswith("+--rw name      string") for x in lines)
       and any(x.endswith("+--rw mtu?      uint16") for x in lines)
       and any(x.endswith("+--rw enabled?  boolean") for x in lines))
    sk = json_skeleton(mod)
    ex = sk["example"]
    ck("JSON: container→对象, list→数组",
       isinstance(ex, dict) and isinstance(ex["interfaces"]["interface"], list))
    ck("JSON: 叶子留类型占位 <string>/<uint16>",
       ex["interfaces"]["interface"][0]["name"] == "<string>"
       and ex["interfaces"]["interface"][0]["mtu"] == "<uint16>")
    ck("JSON 序列化可往返(json.dumps 不抛错)",
       isinstance(json.dumps(sk), str))
    return c


def _demo() -> None:
    print("E24 · 同一模型, 两副皮")
    mod = parse_yang(MODULE_TEXT)
    print("  树图(RFC8340, 给人看):")
    for ln in tree_lines(mod):
        print(f"    {ln}")
    print("  JSON 骨架(给机器看):")
    print(f"    {json.dumps(json_skeleton(mod), ensure_ascii=False)[:120]}…")
    print("  要点: ? = 可选; * = 列表; [name] = 主键;")
    print("        树图对齐的是兄弟叶子的类型列——评审模型时一眼看出缺 default 的叶子。")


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
