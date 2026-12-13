#!/usr/bin/env bash
# E6.3 脚本化：配置即代码小型流水线（纯 Python，无设备依赖）。
# 阶段：lint 意图文件 -> Jinja2 渲染 -> dry-run diff（对"设备当前配置"）-> 部署 -> 幂等复跑校验。
# 环境变量开关：
#   DRY_RUN=1  只看 diff 不落盘（默认 0 = 完整走完部署+验证）
#   DRIFT=1    先在"设备配置"里注入一条手工 stray 配置，模拟配置漂移，再跑流水线
#   STAMP=1    渲染时注入时间戳——演示非确定性模板如何破坏幂等
# 用法：bash labs/scripts/t6-config-pipeline.sh   （连续跑两次对比输出；先删 /tmp/t6-nac-state 可重置）
set -euo pipefail

# 依赖解释器：优先已能 import 的解释器（含 ~/t6venv 惯例）；pip3 --user 在 PEP 668
# （externally-managed，Ubuntu 23.04+）发行版会被拒——回退建 venv 安装。
PY=""
for cand in python3 "$HOME/t6venv/bin/python3"; do
  if "$cand" -c "import yaml, jinja2" 2>/dev/null; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  echo "== 安装 pyyaml + jinja2（用户目录）=="
  pip3 install --user -q pyyaml jinja2 && PY=python3 || {
    echo "== pip3 --user 失败（可能为 PEP 668 externally-managed），回退 venv: ~/t6venv =="
    python3 -m venv "$HOME/t6venv" && "$HOME/t6venv/bin/pip" install -q pyyaml jinja2 && PY="$HOME/t6venv/bin/python3" \
      || { echo "MISSING: pip3 --user 与 venv 回退均失败（sudo apt install -y python3-venv 后重试）"; exit 1; }
  }
fi

"$PY" - <<'PYEOF'
import os, re, sys, time, difflib, pathlib
import yaml
from jinja2 import Environment

DRY_RUN = os.environ.get("DRY_RUN", "0") == "1"
DRIFT   = os.environ.get("DRIFT", "0") == "1"
STAMP   = os.environ.get("STAMP", "0") == "1"
STATE = pathlib.Path("/tmp/t6-nac-state"); STATE.mkdir(exist_ok=True)
DEV = "leaf01"
CUR = STATE / f"{DEV}.cfg"          # 假想的"设备当前运行配置"（流程的落盘即"部署"）

# ---- 意图文件（SoT 的最小化身："数据"）----
INTENT = """\
device: leaf01
bgp_as: 65001
interfaces:
  - {name: Ethernet1, description: to_spine1, mtu: 9214, enabled: true}
  - {name: Ethernet2, description: to_spine2, mtu: 9214, enabled: true}
  - {name: Ethernet3, description: to_host_a, mtu: 1500, enabled: false}
  - {name: Management0, description: oob_mgmt, mtu: 1500, enabled: true}
ntp_servers: [10.0.0.1, 10.0.0.2]
"""

# ---- Jinja2 模板（"模板"）：确定性输出 = 同输入必同输出 ----
TEMPLATE = """\
hostname {{ device }}
ip routing
router bgp {{ bgp_as }}
{% for i in interfaces %}interface {{ i.name }}
   description {{ i.description }}
   mtu {{ i.mtu }}
{% if i.enabled %}   no shutdown{% else %}   shutdown{% endif %}

{% endfor %}{% for s in ntp_servers %}ntp server {{ s }}
{% endfor %}"""

def fail(stage, what, why, fix):
    print(f"[LINT-FAIL] {stage}: {what}\n  为什么: {why}\n  怎么修: {fix}")
    sys.exit(1)

def lint(d):
    if not isinstance(d, dict) or not {"device", "bgp_as", "interfaces", "ntp_servers"} <= set(d):
        fail("schema", "意图缺必需字段", "流水线第一步就约定了契约（B1#22 的 CI lint 阶段）",
             "补全 device/bgp_as/interfaces/ntp_servers")
    if not re.fullmatch(r"[a-z][a-z0-9-]{2,15}", str(d["device"])):
        fail("schema", f"device 名 {d['device']!r} 不合规", "渲染出的 hostname 要进设备解析", "改为小写字母数字连字符")
    for i in d["interfaces"]:
        if not re.fullmatch(r"(Ethernet|Management)\d+", str(i.get("name", ""))):
            fail("schema", f"接口名 {i.get('name')!r} 不合规", "防止模板渲染出设备不认的接口", "改成 Ethernet<N>/Management<N>")
        m = i.get("mtu", 1500)
        if not (isinstance(m, int) and 68 <= m <= 9214):
            fail("schema", f"{i.get('name')} 的 mtu={m!r} 越界", "mtu 必须是 68..9214 的整数", "修正意图里的 mtu")
        if not str(i.get("description", "")).strip():
            fail("schema", f"{i.get('name')} 缺 description", "无描述接口三个月后没人敢动", "补 description")
    for s in d["ntp_servers"]:
        if not re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", str(s)):
            fail("schema", f"NTP 地址 {s!r} 不是点分 IPv4", "模板按 IPv4 渲染 ntp server 行", "修正 ntp_servers")

def render(d):
    env = Environment(trim_blocks=True, lstrip_blocks=True)
    out = env.from_string(TEMPLATE).render(**d).rstrip() + "\n"
    if STAMP:                            # 非确定性注入：每次渲染都不同 -> 幂等被破坏
        out = f"! generated-at {time.time():.3f}\n" + out
    return out

# ---- [1] LINT：先验证意图，坏数据不进模板 ----
data = yaml.safe_load(INTENT)
lint(data)
print("[1] LINT      : 意图文件通过 schema 校验（设备名/接口名/MTU 范围/NTP 地址）")

# ---- [2] RENDER：数据 x 模板 = 期望配置 ----
new_cfg = render(data)
print("[2] RENDER    : Jinja2 渲染完成（数据与模板分离，B1#19）")

# ---- [3] DRY-RUN：与"设备当前配置"求 diff ----
cur = CUR.read_text() if CUR.exists() else ""
if not cur:
    print("[3] DRY-RUN   : 首次部署（无存量配置，全部为新增）")
if DRIFT and cur and "手工救火" not in cur:
    cur += "ip route 0.0.0.0/0 10.0.0.254   ! 手工救火时加的\n"
    print("[3] DRY-RUN   : [DRIFT] 已在设备配置里注入一条手工 stray 配置，观察漂移如何被 diff 揪出")
diff = list(difflib.unified_diff(cur.splitlines(True), new_cfg.splitlines(True),
                                 fromfile=f"{DEV}(设备当前)", tofile="rendered(意图)"))
if not diff:
    print("[3] DRY-RUN   : 无差异——设备已收敛到意图，本次变更为 no-op（幂等成立，B1#22/#23）")
    sys.exit(0)
print("".join(diff))

if DRY_RUN:
    print("[4] APPLY     : DRY_RUN=1，只预演不落盘")
    sys.exit(0)

# ---- [4] APPLY：落盘即"部署" ----
CUR.write_text(new_cfg)
print(f"[4] APPLY     : 已部署 -> {CUR}（真实世界=经 NETCONF/CI 推送到设备）")

# ---- [5] VERIFY：复跑一次，校验幂等 ----
again = render(yaml.safe_load(INTENT))
ok = (again == CUR.read_text())
print(f"[5] VERIFY    : 复跑渲染 vs 已部署 -> {'一致，幂等 OK' if ok else '不一致！幂等被破坏'}")
if not ok:
    print("             （STAMP=1 时的预期现象：非确定性模板让每次输出都不同，永远无法收敛）")
    sys.exit(1)
PYEOF
