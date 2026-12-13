# T6 · 网络自动化实验集

> 对应主题：[T6-network-automation.md](../knowledge/topics/T6-network-automation.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。本主题无真实网络设备，实验全部走"官方模型/本地 mock/本地流水线"路线，结论止于**机制与语义观察级**；容器项标〔需扩展环境〕并给纯本机替代。

## E6.1 · YANG 模型 lint 与结构观察（pyang -f tree × 官方 openconfig 模型）

- **覆盖知识点**：B1#4（树形结构）、B1#5（四类数据节点+rpc/notification）、B1#6（OpenConfig 与 config/state 成对）、B1#7（pyang 工具链）；B1#26（"读树"之于本主题 = "读结构体图"之于 [05]）。
- **目的**：把"YANG=网络世界的 schema"从概念变成亲手产物——lint 官方模型、看树形骨架、找到配置面（rw）与遥测面（ro）在结构上的分界。
- **原理预告**：YANG 模块是带类型系统的树；pyang 先做语法/导入校验，再用 `-f tree` 渲染缩进树；openconfig-interfaces 不是单文件，依赖 7 个文件的小闭包（import 链）。
- **环境**：WSL2 + `pip3 install --user pyang` + curl（拉官方模型需外网；离线自动回退脚本内嵌最小模型。若 pip3 报 externally-managed（PEP 668，Ubuntu 23.04+），改用 `python3 -m venv ~/t6venv && ~/t6venv/bin/pip install pyang`——脚本已内置同款 venv 回退）。
- **步骤**：
  1. 装工具：`pip3 install --user pyang`
  2. 一键复现：`bash labs/scripts/t6-yang-tree.sh`
  3. 手工路径（理解闭包）：建临时目录，从 `raw.githubusercontent.com/openconfig/public/master` 依次拉 `release/models/interfaces/openconfig-interfaces.yang`、`release/models/types/{openconfig-yang-types,openconfig-types}.yang`、`release/models/openconfig-extensions.yang`、`release/models/optical-transport/openconfig-transport-types.yang`、`third_party/ietf/{ietf-interfaces,ietf-yang-types}.yang`，然后 `pyang --lint --path . openconfig-interfaces.yang` 与 `pyang -f tree --path . openconfig-interfaces.yang`。
  4. 定向观察：`... | grep -E "rw config|ro state|oper-status"`。
- **预期观察**：
  ```
  lint: PASS（官方模型满足 RFC 8407 文档纪律）
  module: openconfig-interfaces
    +--rw interfaces
       +--rw interface* [name]        ← list + key
          +--rw config                ← 意图（可写）
          |  +--rw mtu?             uint16
          +--ro state                ← 状态（只读）
          |  +--ro admin-status     enumeration
          |  +--ro oper-status      enumeration
          |  +--ro in-octets?       oc-yang:counter64   ← 遥测的数据源
  ```
  回退路径（无外网）时，内嵌模型末尾多出 `rpcs:` 与 `notifications:` 两段（`+---x reset-interface` / `+---n interface-state-change`）——官方接口模型恰好没有这两类节点，两路径互补。
- **判读与排错**：拉模型 404 → openconfig 仓库路径会演进，用 GitHub API（`api.github.com/repos/openconfig/public/git/trees/master?recursive=1`）查现路径；`imported module not found` → 闭包少文件（7 个一个不能少）；`--lint` 报一串"must have a description" → 这是 RFC 8407 对每个节点都要求文档子语句（教学模型没写满，官方模型写了）——不是语法错误。可证伪标准：`pyang` 退出码 0 且树形输出含 `rw config` 与 `ro state` 成对行。
- **优化与变体**：Q1：在内嵌模型 `config` 里加一个 `leaf-list tag { type string; }`，预测它在树里的形态（多值标记 `tag*`）再验证；Q2：对内嵌模型跑 `pyang --lint`，数一数报错类别——为什么"能过语法"和"能过 lint"差这么多（标准化建模的文档成本）；V：再拉 `openconfig-bgp.yang` 看邻居表（neighbor list）的树；Q3：`rpc` 节点在 NETCONF 里对应什么（客户端可调用的操作），`notification` 对应什么（遥测事件上报）——回 B1#5 画连线。

## E6.2 · netns 内 NETCONF 会话模拟（ncclient × 本地 mock server）

- **覆盖知识点**：B1#7（ncclient）、B1#8（hello 能力协商）、B1#9（get vs get-config）、B1#10（edit-config merge）、B1#11（datastore 概念）。
- **目的**：不依赖真实设备，完整走一遍 NETCONF 会话生命周期——hello 协商 → get-config → edit-config(merge) → get → close-session，亲眼看"配置与状态在协议层是两个东西"。
- **原理预告**：NETCONF 跑在 SSH 之上的 `netconf` 子系统；XML RPC 消息以 `]]>]]>` 分帧（1.0，双方都通告 base:1.1 才切 chunked）。mock 服务器用 paramiko 实现 SSH 服务端 + netconf 子系统，datastore 是内存里的接口表；edit-config 按 `<name>` 实现 merge 语义。
- **环境**：WSL2 + python3；脚本自动装 `pip3 install --user paramiko ncclient`。环回模式零特权；netns 模式需 sudo。
- **步骤**：
  1. 环回一键：`bash labs/scripts/t6-netconf-mock.sh`（服务器 127.0.0.1:8300）
  2. netns 隔离版：`sudo bash labs/scripts/t6-netconf-mock.sh netns`——建 `t6srv` 命名空间 + veth 对，服务器在 10.6.0.2:830，客户端在主机侧，跨 veth 走一条真实 TCP 会话（实验后自动清理 netns）
  3. 对照 6 段输出逐步阅读：协商 → 读 → 写 → 再读 → 读状态 → 关闭。
- **预期观察**（实测）：
  ```
  == [1] hello 能力协商 ==
      urn:ietf:params:netconf:base:1.0
      urn:ietf:params:netconf:capability:startup:1.0
  == [2] get-config(source=running) ==
      <data><interfaces><interface><name>eth0</name><mtu>1500</mtu>...
  == [3] edit-config(merge)：eth0 改 MTU=9000、新增 eth2 → ok
  == [4] 再取 get-config ==
      ... eth0 的 mtu=9000；多出 eth2 条目            ← merge 语义
  == [5] get() ==
      <data>...interfaces 配置... + <interfaces-state><oper-status>up</oper-status>
      <in-octets>123456</in-octets>...                ← state 只在 get 里出现
  == [6] close-session ==
  ```
- **判读与排错**：连接拒绝 → 服务器 2s 内未就绪或端口占用（`ss -tlnp | grep 830`）；netns 版不通 → `sudo ip netns exec t6srv ip addr` 查 10.6.0.2 是否在、`ip -br link` 看 veth 是否 up；若客户端报 `Unknown 'message-id'` → 分帧/会话语义错误（hello 无 message-id 不得回 rpc-reply——本脚本开发时踩过的坑，可直接读 mock 源码的 handle() 看修复方式）；结尾偶见 `Socket exception ... (104)` 是服务器主动收尾的正常余音，非错误。**边界**：mock 是语义级模拟——只实现 merge，candidate/validate/delete 会回 `operation-not-supported`，别当真实设备结论。
- **优化与变体**：Q4：在 mock 的 capabilities 里加 `base:1.1` 会怎样？（ncclient 切 chunked 分帧而 mock 仍写 `]]>]]>`，会话卡死——分帧协商是硬契约）；Q5：给 edit-config 发 `operation="delete"` 的 config，观察 mock 的错误路径，再查真实设备应答什么；V：netns 版另开终端 `sudo tcpdump -i veth-host -nn port 830`——看到的都是 SSH 密文流，对照 T1 的明文抓包体会"管理协议跑在安全信道上"；〔需扩展环境〕接真实开源 NETCONF 服务端：容器跑 `sysrepo/netopeer2` 或 `openconfig/yang` 模拟器（如 `docker run -d -p 830:830 sysrepo/netopeer2`）——同一份 ncclient 客户端脚本原样可连，可验证 mock 没有的 candidate/commit/startup 持久化语义；无 Docker 时本实验环回版即替代。

## E6.3 · 配置即代码小型流水线（YAML 意图 → 模板渲染 → dry-run diff → 幂等校验）

- **覆盖知识点**：B1#3（声明式：期望状态而非命令序列）、B1#18（幂等）、B1#19（数据/模板分离）、B1#22（CI 校验与预演 diff）、B1#23（测试金字塔的 dry-run 层）。
- **目的**：用 ~90 行纯 Python 复现 NaC 流水线骨架（lint → render → dry-run diff → apply → verify），并亲手制造两种经典事故——配置漂移与幂等破坏——再看流水线如何抓住它们。
- **原理预告**：意图（YAML）与模板（Jinja2）分离；**确定性渲染是幂等的前提**（同输入必同输出）；与"设备当前配置"求 unified diff 即预演；复跑一致即收敛证明。本地文件 /tmp/t6-nac-state/leaf01.cfg 充当"设备"。
- **环境**：WSL2 + python3；脚本自动装 `pip3 install --user pyyaml jinja2`。纯本机，无设备、无容器、无外网。
- **步骤**：
  1. 首跑（首次部署）：`bash labs/scripts/t6-config-pipeline.sh` → 全量 `+` diff → APPLY → VERIFY 幂等 OK
  2. 立刻二跑 → `无差异——no-op（幂等成立）`
  3. 模拟漂移：`DRIFT=1 bash labs/scripts/t6-config-pipeline.sh` → 设备里被注入一条救火路由，diff 以 `-` 行揪出，重推后收敛
  4. 只预演不落盘：`rm -rf /tmp/t6-nac-state && DRY_RUN=1 bash labs/scripts/t6-config-pipeline.sh`
  5. 破坏幂等：`STAMP=1 bash labs/scripts/t6-config-pipeline.sh` → 模板注入时间戳，复跑永不一致
  6. `cat /tmp/t6-nac-state/leaf01.cfg` 看渲染产物；重置用 `rm -rf /tmp/t6-nac-state`。
- **预期观察**（实测）：
  ```
  [1] LINT      : 意图文件通过 schema 校验（设备名/接口名/MTU 范围/NTP 地址）
  [3] DRY-RUN   : @@ -0,0 +1,21 @@ +hostname leaf01 ...（首跑全量新增）
  [4] APPLY     : 已部署 -> /tmp/t6-nac-state/leaf01.cfg
  [5] VERIFY    : 复跑渲染 vs 已部署 -> 一致，幂等 OK
  二跑: [3] DRY-RUN : 无差异——no-op（幂等成立，B1#22/#23）
  DRIFT: -ip route 0.0.0.0/0 10.0.0.254   ! 手工救火时加的   ← 漂移被 diff 揪出
  STAMP: [5] VERIFY : 不一致！幂等被破坏（非确定性模板让每次输出都不同）
  ```
- **判读与排错**：lint 失败输出三要素（什么错/为什么/怎么修）后退出 1——故意把 INTENT 里 MTU 改成 99999 或接口名改成 `GigabitEthernet1` 各触发一条规则；二跑仍出 diff → 渲染非确定性（排序/时间戳/随机数），正是 STAMP 演示的病；可证伪标准：步骤 2 输出含"no-op"、步骤 5 的 VERIFY 为"不一致"。**边界**：本流水线的 APPLY=写本地文件，真实世界=NETCONF/CI 推送设备——"期望状态 vs 当前状态求 diff"的语义完全同构。
- **优化与变体**：Q6：在 INTENT 加 `{name: Ethernet9, description: x, mtu: 99999}`，预测哪条 lint 先失败（MTU 越界在接口名之后）；Q7：DRIFT 场景重推会删掉救火路由——什么时候该"回滚到 SoT"、什么时候该"把例外固化进 SoT"（对照主题 B2 漂移决策路径）；V：`git init /tmp/t6-nac-state && git -C /tmp/t6-nac-state add -A && git -C /tmp/t6-nac-state commit -m v1`，再跑一次流水线后 `git -C /tmp/t6-nac-state diff`——这就是最小 NaC（diff 即 PR 预览，commit 即变更版本）；〔需扩展环境〕升级为真实工具链：apt 装 ansible + `cisco.ios` collection（本地 inventory 跑同款意图），或容器跑 NetBox（`docker run -d -p 8000:8000 netboxcommunity/netbox`）把 INTENT 换成"NetBox API 拉取"——渲染与 diff 逻辑不变。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E6.1 | #4 #5 #6 #7（+#26 读树对照） |
| E6.2 | #7 #8 #9 #10 #11 |
| E6.3 | #3 #18 #19 #22 #23 |

未覆盖条目（#1 #2 #12–17 #20 #21 #24–28）：RESTCONF/gNMI、四个工具栈框架、NetBox 与遥测管道均无纯本机开源实现，属平台/记忆型考点，已在主题文件 B2/B3 给选型与对比口径。其中 gNMI 订阅模式（#13 #14）可用容器模拟器（openconfig/gnmi-simulator，gnmic 客户端）验证〔需扩展环境〕；NetBox 层级（#20 #21）随 E6.3 扩展项落地。
