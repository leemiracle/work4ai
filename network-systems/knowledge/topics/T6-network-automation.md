# T6 · 网络自动化与运维演进

> 一句话定位：把网络配置从"人敲的命令序列"变成"数据 + 模板 + 流水线"——模型驱动 API、Source of Truth、网络即代码与流式遥测构成的现代运维范式。｜主要来源：[13]｜对照：[05]｜底座：[04]｜前置：无（T1 的连接知识是其运行载体）｜配套实验：[labs/T6-automation-labs.md](../../labs/T6-automation-labs.md)

## A 区 · 体系叙述（理解用）

### A1 概念阶梯

每一级都在解决上一级的瓶颈，四级链是本主题主干 [13]：

1. **问题：CLI 手工运维**。人敲命令→设备回文本→人眼读；自动化只能"模拟人"（screen scraping）：脆弱（格式一变就崩）、不可扩展（每厂商每版本一套解析）、无事务性（改一半失败没有回滚）[13]。
2. **第一级：结构化 API**。配置从"命令序列"变为"结构化数据+声明式意图"，经 YANG 模型与 NETCONF/RESTCONF/gNMI 读写——机器之间交换数据，不再交换给人看的文本 [13]。
3. **第二级：数据驱动 SoT**。意图与设备分离：NetBox 作为 Source of Truth 存放"网络应当是什么样"，配置从 SoT 生成，而非散落在脚本里 [13]。
4. **第三级：网络即代码（NaC）**。配置进 Git：变更=提 PR、评审=代码评审、发布=CI/CD 推送——网络变更获得与软件同样的可审计、可回滚能力 [13]。
5. **第四级（状态面）：流式遥测**。前三级管"配置"，这一级管"状态"：SNMP 轮询（pull、分钟级）→ gNMI Subscribe 流式（push、亚秒级、事件驱动、结构化），完成配置管理→状态管理的闭环 [13]。
6. **YANG 是网络世界的 schema**：树形结构描述配置与状态（containers/lists/leafs+类型系统），让"配置=数据"有可校验的形态；OpenConfig 提供厂商中立开放模型族 [13]。
7. **NETCONF 是"配置当数据"的第一个协议**：SSH:830 上的 XML RPC，有会话、有能力协商、有 datastore 语义 [13]。
8. **gNMI 统一配置与遥测**：gRPC+protobuf 上 Get/Set/Subscribe，现代云厂商与大型数据中心主流 [13]。
9. **工具栈按抽象层级分工**：Netmiko（模拟 CLI 的务实派）→ NAPALM（意图级+事务）→ Nornir/Ansible（编排/框架）——SSH 存量派与模型驱动新派长期共存 [13]。
10. **对照史**：[1995·05] 调网络=改内核参数（ioctl 配地址）+重启，知识载体=C 结构体图；[2022·13] 调网络=提 PR+跑流水线，载体=YANG 树+Git 仓库——共同主题是把人的工作不断推向更高抽象层 [05][13]。

### A2 原理深化

**YANG 模型层** [13]：
- 树形建模：模块/子模块、containers/lists/leafs、类型系统 [13]；〔延伸〕YANG（RFC 7950）数据节点共四类——container/list/leaf/leaf-list（同类型多值）；数据节点之外另有 **rpc**（可调用操作）与 **notification**（事件上报）两类 schema 节点，分别对应 NETCONF 的 rpc 调用与遥测事件。
- OpenConfig 建模纪律：每个 list 条目下 **config（rw 意图）与 state（ro 状态）成对**——同一棵树把 get/get-config 之别、配置面与遥测面之别做成结构 [13+延伸·见 E6.1]。
- `pyang` 做语法校验与 `-f tree` 树形视图，是读模型的第一入口 [13]。

**NETCONF 协议层** [13]：
- SSH:830 上的 XML RPC；会话建立即互发 hello 交换 **capabilities**——能力协商决定可用操作集 [13]。
- **get vs get-config**：get=配置+运行状态，get-config=仅配置——排错先想清楚要"设备什么状态"还是"意图是什么" [13]。
- **edit-config 四操作**：merge/replace/create/delete [13]（RFC 6241 实为五操作，另有 remove：目标不存在时不报错的非致命删除〔延伸〕）。
- **datastore**：running（现行）/candidate（候选，提交生效）/startup（开机加载）[13]；〔延伸〕startup 与 running 分离意味着：只改 running 不 copy 到 startup，**重启即回退**——"改了没保存"成为显式行为。
- 〔延伸〕分帧：NETCONF 1.0 用 `]]>]]>` 定界、1.1 用 chunked——**双方 hello 都通告 base:1.1 才切换**（E6.2 的 mock 只通告 1.0 以维持简单分帧）。

**gNMI** [13]：gRPC+protobuf，载荷 JSON/JSON_IETF；Get/Set/**Subscribe** 三类 RPC 把配置与流式遥测合到一条信道 [13]。〔延伸〕订阅模式：**once**（一次快照）/ **stream**（持续）；stream 分 **sample**（周期采样）与 **on-change**（变化才推）——SNMP 轮询≈手工实现的粗粒度 sample。

**工具栈分层的本质** [13]：
- **Netmiko**：基于 paramiko 的厂商 CLI 连接库，统一 send_command/send_config_set、隐藏提示符差异；但**它模拟的是"人敲 CLI"**——进去是命令文本、出来仍是文本，结构化要靠额外解析；存量主力 [13]。
- **NAPALM**：多平台抽象层，get_facts/get_bgp_neighbors 返回结构化数据；load_merge_candidate→**diff→commit/rollback** 把配置加载做成事务——"声明式思想在 SSH 上的模拟"（协议无事务，就在库层造一个）[13]。
- **Nornir**：纯 Python 多线程编排——inventory（Simple/NetBox 插件）+任务图+与 Netmiko/NAPALM/Scrapli 组合；="Ansible 的数据模型+原生 Python 的灵活性" [13]。
- **Ansible**：声明式 YAML、幂等网络模块（cisco.ios.ios_config）、无 agent；代价=每任务 SSH 往返，规模/速度受限 [13]。
- Jinja2+YAML：数据与模板分离，是以上工具的公共底座 [13]。

**NetBox 作为 SoT** [13]：IPAM+DCIM+线路/机架/VLAN 的权威数据源；REST/GraphQL API 被 Ansible/Nornir 动态 inventory 直接消费 [13]。〔延伸〕公开数据模型层级 site→rack→device→interface，IP 挂在 interface 上——"网络的意图"规范化为一张关系图。

**CI/CD 与验证闭环** [13]：流水线=分支→PR 评审→CI 校验（语法/一致性/预演 diff）→CD 推送，tag 即变更版本 [13]；测试金字塔映射：**模型校验→dry-run diff→实验室仿真→生产灰度**；pyATS/Genie 快照对比+pre/post check 闭环 [13]。

**遥测管道** [13]：设备→collector（Telegraf/gnmic）→时序库（InfluxDB/Prometheus）→Grafana+告警；关键指标=接口利用率/错包、BGP 会话与路由抖动、队列丢弃、环境量 [13]。

**LLM/RAG 辅助运维**〔延伸，非书中内容〕：从配置/日志生成解释、辅助生成模板/playbook、意图→配置草稿；纪律=**输出必须经 SoT 校验与人工评审，不可直接下发**。前沿谱系（MeshAgent 约束引导、NetLLM 低秩适配、OpsHarness RCA harness 等）见 [../frontier/LLM-x-NETWORKING.md](../frontier/LLM-x-NETWORKING.md)。

### A3 跨书视角差

本主题是"一个范式 + 两面镜子"：

- **[13] 给范式链本体**：CLI→API→SoT→NaC→流式遥测的演进逻辑+工程栈分工。其内部有一对张力：**务实派与理想派双轨**——SSH 库（Netmiko/NAPALM）服务存量，YANG/NETCONF/gNMI 面向新平台；转型路线明确"先用前者处理存量、同时学后者" [13]。
- **[05] 给时代对照**：1995 年"调网络"=改内核参数与源码（SIOCSIFADDR ioctl 配地址、radix 路由树、改后重编译重启），知识载体是约 500 幅 C 结构体图；可观测=BPF 抓包与计数器。与 [13] 的对照是同一条抽象化曲线的两端：从"改结构体"到"改模型"、从"读源码"到"读 YANG 树"、从"重启生效"到"提 PR 跑流水线" [05][13]。
- **[04] 给协议底座**：NETCONF 跑 SSH:830、RESTCONF 跑 HTTPS、gNMI 遥测关注的 BGP 会话与接口指标都以 [04] 的协议行为为底座——**[04] 答"网络如何工作"，[13] 答"网络如何被编程"** [13 笔记·关联节]。
- 知识载体形态学（跨 [05][13]）：学会"读树"（pyang -f tree）之于本主题，相当于"读结构体图"之于 [05]。

### A4 工程细节与边界条件

- **版次口径**：[2018·13 1e] 三作者（Edelman/Oswalt/Lowe）；[2022-07·13 2e] 四作者（Oswalt/Adell/Lowe/Edelman，新增 Christian Adell），扩充云原生/Go/Terraform [13 笔记·元信息]。引用须分清版次——1e 无云原生板块。
- **协议年代谱**（RFC 号见 [13]，年份为规范公开事实）：SNMP（1988 起）→ NETCONF RFC 6241[2011] → YANG RFC 6020[2010]/7950[2016] → RESTCONF RFC 8040[2017] → gNMI（OpenConfig，现代）。模型驱动浪潮已十余年而 SSH/CLI 存量仍在——**双轨并存是常态而非过渡** [13]。
- **〔待核〕继承**（未核实不得当定论）：①Scrapli 实为 sync/async 双模式，"新书重点推荐"的强度待回原书确认 [13·待核]；②全书板块概括需与实际目录对齐（Go/Terraform 是否漏列）[13 笔记·待核]。
- 〔延伸〕2026 现状：Netmiko/NAPALM 仍是存量主力；gNMI 在超大规模数据中心普遍；NetBox 分支 Nautobot 是活跃开源方向（[13] 笔记"参与开源"已提及）。
- 管理面会话（SSH:830/HTTPS/gRPC）跑在 [04]/[07] 讲透的 TCP/TLS 上——长连接保活、认证边界沿用 T1/T5 结论；LLM 生成物"先校验后评审再下发"的边界见 A2 末条〔延伸，非书中内容〕。

## B 区 · 速查（查阅用）

### B1 考点级事实表

| # | 事实 | 来源 |
|---|---|---|
| 1 | 范式四级链：CLI→结构化 API→SoT→NaC；遥测补状态面（配置管理→状态管理） | [13] |
| 2 | 三层抽象：设备 API→自动化框架→平台/控制器，越上越声明式 | [13] |
| 3 | CLI 三宗罪：文本解析脆弱/不可扩展/无事务性；可编程=结构化数据+声明式意图+API | [13] |
| 4 | YANG（RFC 6020/7950）：树形建模；模块/子模块、containers/lists/leafs、类型系统 | [13] |
| 5 | YANG 节点：四类数据节点（container/list/leaf/leaf-list）+ rpc/notification 两类 schema 节点 | [延伸] |
| 6 | OpenConfig：厂商中立开放模型族（interfaces/BGP/QoS…）；config(rw) 与 state(ro) 成对 | [13] |
| 7 | 工具链：ncclient=NETCONF Python 客户端；pyang=YANG 校验/树视图（-f tree） | [13] |
| 8 | NETCONF（RFC 6241）：SSH:830 XML RPC；hello 交换 capabilities 定可用操作 | [13] |
| 9 | get=配置+运行状态；get-config=仅配置 | [13] |
| 10 | edit-config 四操作：merge/replace/create/delete（RFC 6241 另有 remove，非致命删除） | [13] |
| 11 | datastore：running/candidate/startup；只改 running 不落 startup，重启即回退 | [13][延伸] |
| 12 | RESTCONF（RFC 8040）：REST 风格暴露 YANG，JSON/XML over HTTPS | [13] |
| 13 | gNMI：gRPC+protobuf，JSON/JSON_IETF，Get/Set/Subscribe 三类 RPC | [13] |
| 14 | gNMI 订阅：once/stream/poll；stream 分 sample（周期推）、on-change（变化才推）与 target_defined（目标自选） | [延伸] |
| 15 | Netmiko：paramiko 上的厂商 CLI 库，统一 send_command/send_config_set；本质=SSH 模拟人敲 CLI，输出仍是文本 | [13] |
| 16 | NAPALM：多平台抽象层；load_merge_candidate→diff→commit/rollback=SSH 上的事务化声明式 | [13] |
| 17 | Nornir：纯 Python 多线程编排；inventory（Simple/NetBox）+任务图+组合 Netmiko/NAPALM/Scrapli | [13] |
| 18 | Ansible：声明式 YAML+幂等模块（cisco.ios.ios_config）+无 agent；弱点=每任务 SSH 往返 | [13] |
| 19 | Jinja2+YAML=数据与模板分离（工具栈公共底座） | [13] |
| 20 | NetBox：IPAM+DCIM+线路/机架/VLAN 权威 SoT；REST/GraphQL 供动态 inventory 消费 | [13] |
| 21 | NetBox 层级 site→rack→device→interface（IP 挂 interface） | [延伸] |
| 22 | NaC：分支→PR 评审→CI 校验（语法/一致性/预演 diff）→CD 推送；可审计回滚 | [13] |
| 23 | 测试金字塔：模型校验→dry-run diff→实验室仿真→生产灰度；pyATS 快照+pre/post check | [13] |
| 24 | 遥测：SNMP/Zabbix 轮询（pull、分钟级）→gNMI Subscribe 流式（push、亚秒级、结构化） | [13] |
| 25 | 遥测管道：设备→collector（Telegraf/gnmic）→时序库（InfluxDB/Prometheus）→Grafana+告警 | [13] |
| 26 | 对照史：[05] 调网络=改内核参数+重启（结构体图）；[13] 调网络=提 PR+流水线（YANG 树+仓库）；共同主题=人被推向更高抽象层 | [05][13] |
| 27 | LLM 辅助运维输出必须经 SoT 校验+人工评审，不可直接下发 | [延伸，非书中内容] |
| 28 | Scrapli：性能远超 Netmiko 的 SSH/Telnet 驱动〔待核：sync/async 双模式〕 | [13·待核] |

### B2 排错与决策路径

**场景：给 N 台设备选自动化路径**
```
设备有什么接口？
  ├─ 只有 SSH/CLI ──→ Netmiko（要读）或 NAPALM（要事务写）[13]
  ├─ NETCONF/RESTCONF ──→ YANG 树先行（pyang -f tree），再 get-config 对齐 [13]
  └─ gNMI ──→ Get/Set 管配置 + Subscribe 顺手建遥测 [13]
规模？几十台简单任务→Ansible；上千台并发+复杂数据流→Nornir [13]
意图放哪？──→ 不写死脚本：NetBox 作 SoT，动态 inventory 拉取 [13]
```

**症状：设备状态与 SoT 不一致（配置漂移）**
```
先取证再改：get/遥测拿实际状态 → 与 SoT 渲染结果 diff
  ├─ 设备多出救火手工配置 ──→ 回滚到 SoT（提 PR）或把例外固化进 SoT
  └─ SoT 落后于设备 ──→ 先补 SoT 再自动化，否则下次推送冲掉未登记变更
根治：drift 检测周期化进 CI（B1#22"一致性校验"）[13]
```

**症状：自动化变更出事故**
```
有事务层吗？NAPALM→rollback()；NETCONF candidate→discard-changes（running 未污染）[13]
无事务层 → Git revert+重推（NaC 的回滚=代码回滚）[13]
事后：pyATS pre/post 快照对比定位影响面 [13]
```

**症状：遥测看不到刚发生的事件**
```
轮询间隔的事件盲区？→ 换 on-change 订阅（变化即推）[13+延伸]
推了没人看？→ 沿 B1#25 管道四段查断点（collector→时序库→告警规则）[13]
```

### B3 横向对比表

| 维度 | NETCONF | RESTCONF | gNMI |
|---|---|---|---|
| 传输/编码 | SSH:830，XML | HTTPS，JSON/XML | gRPC，protobuf+JSON/JSON_IETF |
| 风格 | RPC 会话+能力协商 | REST 资源 | 三类 RPC 一站式 |
| 遥测 | 无原生 | 无 | Subscribe 原生流式 |
| 定位 | 第一代"配置即数据" | Web/云生态低门槛门面 | 现代大规模主力 [13] |

| | Netmiko | NAPALM | Nornir | Ansible |
|---|---|---|---|---|
| 抽象层级 | 命令级（模拟 CLI） | 意图级 | 编排级（框架） | 编排级（引擎） |
| 结构化 | 输出是文本 | get_* 结构化 | 用谁决定 | 模块内建 |
| 事务 | 无 | diff→commit/rollback | 组合 NAPALM 可得 | 幂等近似 |
| 并发 | 单设备同步 | 单设备同步 | 多线程原生 | 每任务 SSH 往返（慢） |

| | SNMP 轮询（pull） | 流式遥测（push） |
|---|---|---|
| 时效 | 间隔决定（分钟级） | 亚秒级/事件驱动 |
| 载荷 | MIB OID 弱结构 | 模型化路径结构化 |
| 定位 | 存量监测 | 新建可观测性 [13] |

| | [05] 时代（1995） | [13] 时代（2022） |
|---|---|---|
| 改配置 | ioctl/内核参数+重启 | edit-config/提 PR |
| 知识载体 | C 结构体图 | YANG 树+SoT |
| 变更/回滚 | 源码补丁/再改回来 | Git commit/git revert |

### B4 陷阱清单

1. **Netmiko ≠ 结构化**：它替你敲 CLI，输出仍是文本——要结构化用 NAPALM get_* 或模型驱动接口 [13]。
2. **get/get-config 用反**：拿状态用 get，比对意图用 get-config；拿 get 输出做配置 diff 会混入状态噪声 [13]。
3. **replace 是整体替换**：想改一个 leaf 却用 replace 会抹掉兄弟节点——四操作语义不可混 [13]。
4. **改 running 忘 startup**：datastore 分离下"没保存"是显式状态，重启回退不是 bug [13][延伸]。
5. **幂等不是自动的**：Ansible 模块幂等，裸脚本/模板必须自证（复跑 diff 为空）；非确定性输出（时间戳类）永久破坏收敛（E6.3 STAMP 变体）。
6. **SoT 失真比没有更危险**：以失真 SoT 推送=批量复制错误；drift 检测必须周期化 [13]。
7. **NetBox 是意图权威不是设备镜像**：设备实际状态靠 get/遥测验证，两份数据各有其职 [13]。
8. **Ansible 规模幻觉**：无 agent 好上手，但每任务 SSH 往返——上千台先算往返成本 [13]。
9. **能力协商不是摆设**：candidate/startup 是 capability，设备不支持会直接报错——先查 hello 结果 [13]。
10. **push 遥测 ≠ 验证闭环**：看得见状态≠变更被验证——pyATS pre/post 是另一件事 [13]。
11. **LLM 生成配置禁止直接下发**：先 SoT 校验+人审，生成物正确性无默认保证〔延伸，非书中内容〕。
12. **版次混淆**：引用 [13] 先确认 1e(2018) 还是 2e(2022-07)——云原生/Go/Terraform 是 2e 新增 [13 笔记]。

## 关联

**复习三角**：
1. 时代对照三角：[05]（手工实现时代的"调网络"）+ [13]（自动化时代的"改网络"）+ [04]（两时代共享的协议底座）。
2. 工具选型三角：[13] 内部——Netmiko（命令级）+ NAPALM（意图级）+ Nornir/Ansible（编排级）。
3. 验证闭环三角：[13] 内部——dry-run diff（前）+ pyATS 快照（后）+ 流式遥测（运行中）。

**深读链接**：
- 范式与工具栈全貌 → [../books/13-net-automation-2nd.md](../books/13-net-automation-2nd.md)
- 手工时代对照 → [../books/05-tcpip-vol2-implementation.md](../books/05-tcpip-vol2-implementation.md)（ioctl 配置路径、radix 路由树、BPF）
- 协议底座 → [../books/04-tcpip-vol1-protocols.md](../books/04-tcpip-vol1-protocols.md)

**主题间衔接**：管理会话的连接行为（保活/半开/RST）→ T1；gNMI 流式长连接的传输性能 → T2；NETCONF over SSH 的认证边界 → T5；LLM 辅助运维前沿 → [../frontier/LLM-x-NETWORKING.md](../frontier/LLM-x-NETWORKING.md)〔延伸〕。

**动手验证**：核心考点配 3 个可运行实验 → [T6-automation-labs.md](../../labs/T6-automation-labs.md)（YANG lint 与结构观察、netns 内 NETCONF 会话模拟、配置即代码流水线）。

**前沿延伸**："网络即代码"的下一站——AIOps/LLM 辅助运维（NetLLM、OpsHarness-RCA、Minder、Holmes 等）→ [papers/ 精读索引](../frontier/papers/README.md)、[LLM-x-NETWORKING.md](../frontier/LLM-x-NETWORKING.md)。
