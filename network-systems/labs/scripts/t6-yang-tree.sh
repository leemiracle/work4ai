#!/usr/bin/env bash
# E6.1 脚本化：YANG 模型 lint + 树形视图。
# 主路径：拉取官方 openconfig/public 的 openconfig-interfaces 及其依赖闭包（需外网）；
# 无外网时自动回退到内嵌最小模型（含 rpc/notification，官方接口模型恰好没有这两类节点）。
# 用法：bash labs/scripts/t6-yang-tree.sh
set -euo pipefail
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# ---- 0) 依赖检查：pyang（pip 可装，无需容器）----
PYANG=""
if command -v pyang >/dev/null 2>&1; then PYANG=pyang
elif [ -x "$HOME/t6venv/bin/pyang" ]; then PYANG="$HOME/t6venv/bin/pyang"
else
  echo "== 安装 pyang 到用户目录 =="
  pip3 install --user -q pyang && PYANG="$HOME/.local/bin/pyang" || {
    echo "== pip3 --user 失败（可能为 PEP 668 externally-managed，Ubuntu 23.04+），回退 venv: ~/t6venv =="
    python3 -m venv "$HOME/t6venv" && "$HOME/t6venv/bin/pip" install -q pyang && PYANG="$HOME/t6venv/bin/pyang" \
      || { echo "MISSING: pip3 --user 与 venv 回退均失败（sudo apt install -y python3-venv 后重试）"; exit 1; }
  }
fi
echo "pyang: $($PYANG --version 2>&1 | head -1)"

# ---- 1) 内嵌最小模型（离线保底；演示四类数据节点 + rpc + notification）----
cat > "$TMP/t6-lab-interfaces.yang" <<'YANG'
module t6-lab-interfaces {
  namespace "urn:lab:t6:interfaces";
  prefix t6if;
  revision 2026-09-23 {
    description "T6 实验内嵌最小模型：list/key、config/state 分离、rpc、notification";
  }
  container interfaces {
    list interface {
      key "name";
      leaf name {
        type string;
      }
      container config {
        leaf mtu {
          type uint16 { range "68..9214"; }
          default 1500;
        }
        leaf enabled {
          type boolean;
          default true;
        }
        leaf-list tag {
          type string;
          description "leaf-list：同一类型的多值节点";
        }
      }
      container state {
        config false;
        leaf oper-status {
          type enumeration { enum UP; enum DOWN; enum TESTING; }
        }
        leaf in-octets {
          type uint64;
          description "计数器类遥测量";
        }
      }
    }
  }
  rpc reset-interface {
    description "rpc 节点：可被调用的操作（NETCONF RPC / gNMI Set 之外的动作面）";
    input {
      leaf name { type string; mandatory true; }
    }
    output {
      leaf reset-at { type string; }
    }
  }
  notification interface-state-change {
    description "notification 节点：设备主动上报的事件（流式遥测的模型层入口）";
    leaf name { type string; }
    leaf new-status { type string; }
  }
}
YANG

# ---- 2) 官方 openconfig 模型及其依赖闭包（7 个文件）----
BASE="https://raw.githubusercontent.com/openconfig/public/master"
FILES=(
  "release/models/interfaces/openconfig-interfaces.yang"
  "release/models/types/openconfig-yang-types.yang"
  "release/models/types/openconfig-types.yang"
  "release/models/openconfig-extensions.yang"
  "release/models/optical-transport/openconfig-transport-types.yang"
  "third_party/ietf/ietf-interfaces.yang"
  "third_party/ietf/ietf-yang-types.yang"
)
OK=1
for f in "${FILES[@]}"; do
  curl -sf --max-time 25 -o "$TMP/$(basename "$f")" "$BASE/$f" || { OK=0; break; }
done

# ---- 3) lint + tree ----
if [ "$OK" = 1 ]; then
  TARGET="openconfig-interfaces.yang"
  echo "== 官方模型闭包（openconfig/public, $(date +%F) 快照）已拉取: ${#FILES[@]} 个文件 =="
else
  TARGET="t6-lab-interfaces.yang"
  echo "== 外网不可用，回退内嵌最小模型 t6-lab-interfaces =="
fi

echo
echo "== [1] 语法校验（lint）: $TARGET =="
if [ "$TARGET" = "openconfig-interfaces.yang" ]; then
  $PYANG --lint --path "$TMP" "$TMP/$TARGET" && echo "lint: PASS"
else
  # --lint 执行 RFC 8407 文档纪律（每个节点须有 description/模块须有 organization 等），
  # 教学用最小模型未写满这些子语句，故只做语法+导入校验（官方模型是 --lint PASS 的对照）。
  $PYANG --path "$TMP" "$TMP/$TARGET" && echo "syntax check: PASS（--lint 会按 RFC 8407 报缺 description，见实验 Q2）"
fi

echo
echo "== [2] 树形视图（pyang -f tree）: 结构骨架 =="
$PYANG -f tree --path "$TMP" "$TMP/$TARGET" | head -22

echo
echo "== [3] 结构观察点 =="
echo "-- config(可写意图) 与 state(只读状态) 成对出现："
$PYANG -f tree --path "$TMP" "$TMP/$TARGET" | grep -E "rw config|ro state|rw interface" | head -6
echo "-- oper-status / 计数器是遥测的数据源（ro 节点）："
$PYANG -f tree --path "$TMP" "$TMP/$TARGET" | grep -E "oper-status|in-octets|admin-status" | head -5
if [ "$TARGET" = "t6-lab-interfaces.yang" ]; then
  echo "-- rpc 与 notification 节点（官方接口模型没有这两类，内嵌模型补齐观察）："
  $PYANG -f tree --path "$TMP" "$TMP/$TARGET" | sed -n '/rpcs:/,$p'
fi
echo
echo "提示: 完整树可在 /tmp 之外自行保存；本脚本结束即清理 $TMP"
