#!/usr/bin/env bash
# E6.2 脚本化：netns 内 NETCONF 会话模拟（纯本机 mock）。
# 用 paramiko 起一个只实现 hello/get/get-config/edit-config/close-session 的 SSH:netconf 子系统，
# 再用 ncclient 作为标准客户端连接——观察能力协商、get 与 get-config 的差异、edit-config 的 merge 语义。
# 用法：
#   bash labs/scripts/t6-netconf-mock.sh            # 环回 127.0.0.1:8300
#   sudo bash labs/scripts/t6-netconf-mock.sh netns  # netns 隔离：客户端在主机，mock 服务器在 t6srv 命名空间 10.6.0.2:830
set -euo pipefail
MODE="${1:-loopback}"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# ---- 0) 依赖：优先复用已装好依赖的解释器（含 ~/t6venv 惯例），最后才 pip 安装 ----
PY=""
for cand in python3 "$HOME/t6venv/bin/python3"; do
  if "$cand" -c "import paramiko, ncclient" 2>/dev/null; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "== 安装 paramiko + ncclient（用户目录）=="
  pip3 install --user -q paramiko ncclient && PY=python3 || {
    echo "== pip3 --user 失败（可能为 PEP 668 externally-managed，Ubuntu 23.04+），回退 venv: ~/t6venv =="
    python3 -m venv "$HOME/t6venv" && "$HOME/t6venv/bin/pip" install -q paramiko ncclient && PY="$HOME/t6venv/bin/python3" \
      || { echo "MISSING: pip3 --user 与 venv 回退均失败（sudo apt install -y python3-venv 后重试）"; exit 1; }
  }
fi
PY=$(command -v "$PY")     # 绝对路径：sudo / ip netns exec 会重置 PATH（readlink -f 不查 PATH，勿用）

# ---- 1) mock 服务器：SSH + netconf 子系统（NETCONF 1.0 分帧 ]]>]]>）----
cat > "$TMP/mock-server.py" <<'PYEOF'
"""最小 NETCONF 服务器（语义级 mock，非真实设备）。
- 只通告 base:1.0（双方都通告 1.1 才会切换 chunk 分帧，故保持 ]]>]]> 分帧最简单）
- datastore：内存里的 running（接口列表）；get 返回 running+伪状态，get-config 只返回 running
- edit-config：只实现 merge 语义（按 <name> 覆盖/新增）
"""
import re, sys, time, threading, socket
import paramiko

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8300
NC = "urn:ietf:params:xml:ns:netconf:base:1.0"
HELLO = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    f'<hello xmlns="{NC}"><capabilities>'
    '<capability>urn:ietf:params:netconf:base:1.0</capability>'
    '<capability>urn:ietf:params:netconf:capability:startup:1.0</capability>'
    '</capabilities></hello>]]>]]>\n'
).encode()

RUNNING = [
    {"name": "eth0", "mtu": "1500", "enabled": "true"},
    {"name": "eth1", "mtu": "1500", "enabled": "false"},
]
STATE = ("<interfaces-state><interface><name>eth0</name>"
         "<oper-status>up</oper-status><in-octets>123456</in-octets></interface>"
         "<interface><name>eth1</name><oper-status>down</oper-status>"
         "<in-octets>0</in-octets></interface></interfaces-state>")
LOCK = threading.Lock()

def if_xml(items):
    rows = "".join(
        f"<interface><name>{i['name']}</name><mtu>{i['mtu']}</mtu>"
        f"<enabled>{i['enabled']}</enabled></interface>" for i in items)
    return f"<interfaces>{rows}</interfaces>"

def handle(payload: str):
    # ncclient 的标签带命名空间前缀（<nc:hello>/<nc:get-config>），先剥前缀再匹配
    body = re.sub(r"</?[\w.-]+:", "<", payload)      # <nc:get-config> -> <get-config>
    if re.search(r"<hello[ />]", body):              # 对端 hello 无 message-id，不回 rpc-reply
        return None
    m = re.search(r'message-id="([^"]+)"', payload)
    mid = m.group(1) if m else "0"
    def reply(inner):
        return ('<?xml version="1.0" encoding="UTF-8"?>'
                f'<rpc-reply xmlns="{NC}" message-id="{mid}">{inner}'
                '</rpc-reply>]]>]]>\n').encode()
    if "<get-config" in body:
        with LOCK:
            return reply(f"<data>{if_xml(RUNNING)}</data>")
    if "<get" in body:                         # get-config 已在上面截获
        with LOCK:
            return reply(f"<data>{if_xml(RUNNING)}{STATE}</data>")
    if "<edit-config" in body:
        cfg = re.search(r"<config[^>]*>(.*?)</config>", body, re.S)
        n = 0
        if cfg:
            for blk in re.findall(r"<interface>(.*?)</interface>", cfg.group(1), re.S):
                nm = re.search(r"<name>\s*([^<]+?)\s*</name>", blk)
                if not nm:
                    continue
                ent = {"name": nm.group(1), "mtu": None, "enabled": None}
                for k in ("mtu", "enabled", "description"):
                    mm = re.search(rf"<{k}>\s*([^<]*?)\s*</{k}>", blk)
                    if mm:
                        ent[k] = mm.group(1)
                with LOCK:
                    for old in RUNNING:
                        if old["name"] == ent["name"]:
                            old.update({k: v for k, v in ent.items() if v is not None})
                            break
                    else:
                        RUNNING.append(ent)
                n += 1
        return reply(f"<ok/><!-- mock: merged {n} interface entry(ies), merge semantics only -->")
    if "<copy-config" in body:
        return reply("<ok/><!-- mock: running -> startup copy -->")
    if "<close-session" in body:
        return reply("<ok/>")
    return reply("<rpc-error><error-type>application</error-type>"
                 "<error-tag>operation-not-supported</error-tag>"
                 "<error-severity>error</error-severity>"
                 "<error-message>mock: unsupported rpc</error-message></rpc-error>")

def session(chan):
    chan.sendall(HELLO)
    buf = b""
    while True:
        try:
            d = chan.recv(4096)
        except Exception:
            break
        if not d:
            break
        buf += d
        while b"]]>]]>" in buf:
            msg, _, buf = buf.partition(b"]]>]]>")
            if not msg.strip():
                continue
            out = handle(msg.decode(errors="replace"))
            if out is None:
                continue
            chan.sendall(out)
            if b"close-session" in msg:
                time.sleep(0.3)          # Let the other side finish reading the ok before gracefully closing
                try:
                    chan.get_transport().close()
                except Exception:
                    pass
                return

class Srv(paramiko.ServerInterface):
    def check_auth_password(self, u, p):
        return paramiko.AUTH_SUCCESSFUL if (u, p) == ("admin", "admin") else paramiko.AUTH_FAILED
    def get_allowed_auths(self, u):
        return "password"
    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED
    def check_channel_subsystem_request(self, channel, name):
        if name == "netconf":
            threading.Thread(target=session, args=(channel,), daemon=True).start()
            return True
        return False

HOST_KEY = paramiko.RSAKey.generate(2048)
srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", PORT))
srv.listen(5)
print(f"[mock] NETCONF over SSH listening on :{PORT} (admin/admin, base:1.0)", flush=True)
while True:
    conn, _ = srv.accept()
    ts = paramiko.Transport(conn)
    ts.add_server_key(HOST_KEY)
    try:
        ts.start_server(server=Srv())
    except Exception as e:
        print("[mock] ssh handshake failed:", e, flush=True)
PYEOF

# ---- 2) 客户端：ncclient 标准流程 ----
cat > "$TMP/client.py" <<'PYEOF'
import sys
from ncclient import manager
host, port = sys.argv[1], int(sys.argv[2])
def show(r):                     # ncclient 各版本 .xml 类型不一（str/bytes）
    x = r.xml
    return x.decode() if isinstance(x, bytes) else x
m = manager.connect(host=host, port=port, username="admin", password="admin",
                    hostkey_verify=False, allow_agent=False, look_for_keys=False,
                    device_params={"name": "default"}, timeout=10)
print("== [1] hello 能力协商：服务器通告的 capabilities ==")
for c in m.server_capabilities:
    print("   ", c)
print("\n== [2] get-config(source=running)：只有意图配置 ==")
print(show(m.get_config(source="running")))
print("== [3] edit-config(merge)：eth0 改 MTU=9000、新增 eth2 ==")
cfg = ("<config><interfaces><interface><name>eth0</name><mtu>9000</mtu></interface>"
       "<interface><name>eth2</name><mtu>1500</mtu><enabled>true</enabled></interface>"
       "</interfaces></config>")
m.edit_config(target="running", config=cfg)
print("   edit-config -> ok")
print("\n== [4] 再取 get-config：观察 merge 结果（eth0 被改、eth2 新增） ==")
print(show(m.get_config(source="running")))
print("== [5] get()：配置 + 运行状态（注意 state 部分从不出现在 get-config 里） ==")
print(show(m.get()))
m.close_session()
print("== [6] close-session：会话正常关闭 ==")
PYEOF

# ---- 3) 运行 ----
SPID=""
cleanup() {
  # 先杀服务器进程树：sudo/ip netns exec 会派生 python 子进程，只杀包装进程会留下孤儿
  if [ -n "$SPID" ]; then
    pkill -f mock-server.py 2>/dev/null || true
    sudo pkill -f mock-server.py 2>/dev/null || true
    kill "$SPID" 2>/dev/null || true
    wait "$SPID" 2>/dev/null || true
  fi
  if [ "${1:-}" = "netns" ]; then
    sudo ip link del veth-host 2>/dev/null || true
    sudo ip netns del t6srv 2>/dev/null || true
  fi
  rm -rf "$TMP" 2>/dev/null || true
}

if [ "$MODE" = "netns" ]; then
  trap 'cleanup netns' EXIT INT TERM
  sudo ip netns del t6srv 2>/dev/null || true
  sudo ip netns add t6srv
  sudo ip link add veth-host type veth peer name veth-srv
  sudo ip link set veth-srv netns t6srv
  sudo ip addr add 10.6.0.1/24 dev veth-host
  sudo ip link set veth-host up
  sudo ip netns exec t6srv ip addr add 10.6.0.2/24 dev veth-srv
  sudo ip netns exec t6srv ip link set veth-srv up
  sudo ip netns exec t6srv ip link set lo up
  echo "== mock 服务器运行在 netns t6srv (10.6.0.2:830)，客户端在主机侧（跨 veth 的真实 TCP 会话）=="
  sudo ip netns exec t6srv "$PY" "$TMP/mock-server.py" 830 &
  SPID=$!
  sleep 2
  "$PY" "$TMP/client.py" 10.6.0.2 830 || true
  cleanup netns
  trap - EXIT INT TERM
else
  trap 'cleanup' EXIT INT TERM
  "$PY" "$TMP/mock-server.py" 8300 &
  SPID=$!
  sleep 2
  "$PY" "$TMP/client.py" 127.0.0.1 8300 || true
  cleanup
  trap - EXIT INT TERM
fi
