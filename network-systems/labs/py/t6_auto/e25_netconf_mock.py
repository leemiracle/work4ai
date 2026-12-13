"""E25 · NETCONF 会话 mock:Hello / get / edit-config / rpc-error(RFC6241)
书锚: knowledge/books/13-net-automation-2nd.md(NETCONF/YANG 域;SSH 子系统 + XML RPC)
知识点: T6 自动化;RFC: 6241(NETCONF 协议), 4741(前代)

机制:NETCONF = SSH 之上的 XML RPC:连接先交换 <hello>(带能力集,含
urn:ietf:params:netconf:base:1.0),之后每个 <rpc message-id> 换一个 <rpc-reply>。
<edit-config> 的 operation 属性决定语义:merge(并)/replace(换)/delete(删)。
错误用结构化 <rpc-error>(error-tag 如 data-missing、operation-not-supported)——
比 SNMP 的整数错误码可检索得多,这是"机器可读错误"的范本。

用法: python e25_netconf_mock.py --demo | --verify
"""
import sys
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_CAP = "urn:ietf:params:netconf:base:1.0"


def hello(caps: list[str]) -> str:
    root = ET.Element("hello")
    cel = ET.SubElement(root, "capabilities")
    for c in caps:
        cap = ET.SubElement(cel, "capability")
        cap.text = c
    return _s(root)


def _s(el: ET.Element) -> str:
    return ET.tostring(el, encoding="unicode")


class NetconfServer:
    """内存版 NETCONF 服务器: datastore 是 dict, 回复是 XML 字符串。"""

    def __init__(self, datastore: dict | None = None):
        self.datastore = datastore or {}
        self.messages: list[tuple[str, str]] = []      # (方向, xml)

    def session_open(self, client_caps: list[str]) -> str:
        self.messages.append(("<-", hello(client_caps)))
        reply = hello([BASE_CAP])
        self.messages.append(("->", reply))
        return reply

    def handle(self, rpc_xml: str) -> str:
        self.messages.append(("<-", rpc_xml))
        rpc = ET.fromstring(rpc_xml)
        op_el = list(rpc)[0]
        op = op_el.tag.split("}")[-1]
        mid = rpc.get("message-id", "0")
        if op == "get":
            data = ET.Element("data")
            self._fill(data, self.datastore)
            reply = self._ok_reply(mid, data)
        elif op == "get-config":
            data = ET.Element("data")
            self._fill(data, self.datastore)
            reply = self._ok_reply(mid, data)
        elif op == "edit-config":
            reply = self._edit_config(mid, op_el)
        else:
            reply = self._error_reply(mid, "operation-not-supported",
                                      f"未知操作 {op}")
        self.messages.append(("->", reply))
        return reply

    def _ok_reply(self, mid: str, payload: ET.Element | None = None) -> str:
        r = ET.Element("rpc-reply", {"message-id": mid})
        if payload is not None:
            r.append(payload)
        else:
            ET.SubElement(r, "ok")
        return _s(r)

    def _error_reply(self, mid: str, tag: str, msg: str) -> str:
        r = ET.Element("rpc-reply", {"message-id": mid})
        err = ET.SubElement(r, "rpc-error")
        for k, v in (("error-type", "application"), ("error-tag", tag),
                     ("error-severity", "error"), ("error-message", msg)):
            e = ET.SubElement(err, k)
            e.text = v
        return _s(r)

    def _edit_config(self, mid: str, op_el: ET.Element) -> str:
        config = op_el.find("config")
        if config is None:
            return self._error_reply(mid, "missing-element", "无 <config>")
        for child in list(config):
            tag = child.tag.split("}")[-1]
            operation = child.get("operation", "merge")
            if operation == "delete":
                if tag not in self.datastore:
                    return self._error_reply(mid, "data-missing",
                                             f"删除不存在的节点: {tag}")
                del self.datastore[tag]
                continue
            if operation == "replace":
                self.datastore[tag] = {}
            sub = self.datastore.setdefault(tag, {})
            for leaf in list(child):
                lk = leaf.tag.split("}")[-1]
                operation2 = leaf.get("operation")
                if operation2 == "delete":
                    if lk not in sub:
                        return self._error_reply(mid, "data-missing",
                                                 f"删除不存在的叶子: {lk}")
                    del sub[lk]
                else:
                    sub[lk] = leaf.text or ""
        return self._ok_reply(mid)

    @staticmethod
    def _fill(parent: ET.Element, data: dict) -> None:
        for k, v in data.items():
            el = ET.SubElement(parent, k)
            if isinstance(v, dict):
                NetconfServer._fill(el, v)
            else:
                el.text = str(v)


def _checks() -> list[tuple[str, bool]]:
    c: list[tuple[str, bool]] = []

    def ck(name: str, cond: bool) -> None:
        c.append((name, bool(cond)))

    srv = NetconfServer({"interfaces": {"mtu": "1500", "name": "eth0"}})
    h = srv.session_open([BASE_CAP])
    ck("hello 交换: 双方能力集含 base:1.0(收到客户端 hello, 回了服务器 hello)",
       BASE_CAP in h
       and any(d == "<-" and "<hello" in x for d, x in srv.messages)
       and any(d == "->" and BASE_CAP in x for d, x in srv.messages))
    r1 = srv.handle('<rpc message-id="1"><get/></rpc>')
    ck("get: rpc-reply 带 <data> 且含 mtu=1500",
       'message-id="1"' in r1 and "<data>" in r1 and "1500" in r1)
    r2 = srv.handle('<rpc message-id="2"><edit-config><target><running/></target>'
                    '<config><interfaces operation="merge">'
                    '<mtu>9000</mtu></interfaces></config></edit-config></rpc>')
    ck("edit-config merge: mtu 1500→9000, 回 <ok>", "<ok" in r2
       and srv.datastore["interfaces"]["mtu"] == "9000")
    before = repr(srv.datastore)
    r2b = srv.handle('<rpc message-id="3"><edit-config><target><running/></target>'
                     '<config><interfaces operation="merge">'
                     '<mtu>9000</mtu></interfaces></config></edit-config></rpc>')
    ck("幂等: 同一 merge 再发一遍 datastore 不变", repr(srv.datastore) == before)
    r3 = srv.handle('<rpc message-id="4"><edit-config><target><running/></target>'
                    '<config><vlans operation="delete"/></config></edit-config>'
                    '</rpc>')
    ck("delete 不存在节点 → rpc-error error-tag=data-missing",
       "<rpc-error" in r3 and "data-missing" in r3)
    r4 = srv.handle('<rpc message-id="5"><copy-config/></rpc>')
    ck("未知操作 → operation-not-supported",
       "operation-not-supported" in r4)
    r5 = srv.handle('<rpc message-id="6"><edit-config><target><running/></target>'
                    '<config><interfaces><name operation="delete"/></interfaces>'
                    '</config></edit-config></rpc>')
    ck("删除存在的叶子: 成功且 <ok>", "<ok" in r5
       and "name" not in srv.datastore["interfaces"])
    return c


def _demo() -> None:
    print("E25 · 一次 NETCONF 会话的完整报文流")
    srv = NetconfServer({"interfaces": {"mtu": "1500", "name": "eth0"}})
    srv.session_open([BASE_CAP])
    for rpc in ('<rpc message-id="1"><get/></rpc>',
                '<rpc message-id="2"><edit-config><target><running/></target>'
                '<config><interfaces operation="merge"><mtu>9000</mtu>'
                '</interfaces></config></edit-config></rpc>',
                '<rpc message-id="3"><kill-session/></rpc>'):
        reply = srv.handle(rpc)
        summary = ("ok" if "<ok" in reply else
                   reply.split("error-tag")[1].split("<")[0].strip(">/ ")
                   if "error-tag" in reply else "data")
        print(f"  rpc#{rpc.split('\"')[1]} → {summary}")
    print("  要点: message-id 串起请求/应答;错误是结构化 XML(可程序化分支),")
    print("        不是 SNMP 那样查表的整数。")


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
