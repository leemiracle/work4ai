# 《Network Programmability and Automation, 2nd Edition》(O'Reilly, 2022) 知识笔记

## 书籍元信息

- **书名**：Network Programmability and Automation, 2nd Edition
- **出版**：O'Reilly Media, 2022 年 7 月（第 1 版 2018，作者 Jason Edelman、Matt Oswalt、Scott S. Lowe；第 2 版作者为 Oswalt/Adell/Lowe/Edelman 四人，新增者为 Christian Adell，内容扩充方向为云原生/Go/Terraform）
- **定位**：面向网络工程师的"第二技能"教材——从 CLI 手工运维转向模型驱动、API 化、软件定义、可编程的网络自动化工程实践
- **适合谁**：有一定 CLI/协议基础、想转型 NetDevOps 的网络工程师；需要理解网络侧接口的应用/平台开发者

## 全书结构脉络

第 2 版主线（以 PDF 目录为准，可概括为四大板块）〔已核·p.241/p.632：目录中 Go 为第 7 章专章（pp.241–315）、Terraform 为第 12 章大节 Managing Dynamic Infrastructure with Terraform（pp.632–679），原概括确有漏列，已分别补入下方板块 1/3〕：

1. **Python 与 Linux 基础板块**：Python 语言要点、Go 语言（第 2 版新增专章）、数据格式（JSON/YAML/XML）、Linux 网络栈与容器网络基础
2. **设备级可编程板块**：数据模型（YANG）与设备 API（NETCONF / RESTCONF / gNMI）、SSH 库（Netmiko、NAPALM）、模板渲染（Jinja2）与厂商 SDK
3. **框架与工程化板块**：Ansible 自动化、Nornir 框架、Terraform（第 2 版新增大节）、Source of Truth（NetBox）、Git 与 CI/CD 流水线、自动化测试（pyATS/pytest）
4. **平台与前沿板块**：SDN 控制器与意图引擎、遥测与可观测性（Streaming Telemetry）、数据中心/云与 K8s CNI、网络即代码（NaC）、AI/ML 与 LLM 辅助网络运维〔笔记作者延伸，非书中内容〕

## 核心知识提炼

### 1. 范式转变：CLI → API

- 传统模式：人敲 CLI → 文本解析（screen scraping）→ 脆弱、不可扩展、无事务性
- 可编程模式：结构化数据 + 声明式意图 + API 调用，配置从"命令序列"变为"期望状态"
- 三层抽象：设备 API → 自动化框架 → 平台/控制器；越往上越声明式

### 2. 数据模型与设备 API

- **YANG**（RFC 6020/7950）：描述网络配置与状态的标准建模语言；树形结构，模块/子模块、containers/lists/leafs、类型系统
- **NETCONF**（RFC 6241）：基于 SSH:830 的 XML RPC 协议；操作 get（读配置+状态）/ get-config（仅读配置）/ edit-config（含 merge/replace/create/delete）、candidate/running/:startup 数据存储、capabilities 握手
- **RESTCONF**（RFC 8040）：REST 风格暴露 YANG 数据，JSON/XML over HTTPS
- **gNMI**（OpenConfig）：gRPC 信道 + protobuf 协议消息，数据载荷常用 JSON/JSON_IETF 编码，支持 Get/Set/**Subscribe**（流式遥测一站式），是现代云厂商与大型数据中心的主流选择
- OpenConfig 模型：厂商中立的开放 YANG 模型族（interfaces/BGP/QoS…）
- 工具链：`ncclient`（NETCONF 客户端）、`pyang`（YANG 校验/转换树形视图）

### 3. SSH 时代的自动化库（务实派）

- **Netmiko**：基于 paramiko 的厂商 CLI 连接库，统一 send_command / send_config_set 接口，隐藏各厂商提示符差异；仍是存量设备自动化的主力
- **NAPALM**："网络设备多平台抽象层"——`get_facts() / get_bgp_neighbors() / load_merge_candidate() / commit() / rollback()`，把配置加载做成事务（diff→commit/rollback），是声明式思想在 SSH 上的模拟
- **Jinja2 模板**：以变量模板生成配置，配合 YAML 数据实现"数据与模板分离"

### 4. 自动化框架

- **Ansible**：声明式 YAML playbook、幂等模块、网络模块（如 `cisco.ios.ios_config`）、inventory/roles 结构；优点是无 agent、上手快，缺点是规模与速度受限（每任务 SSH 往返）
- **Nornir**：纯 Python 多线程框架，inventory（Simple/NetBox 插件）、任务图、与 Netmiko/NAPALM/Scrapli 组合；"Ansible 的数据模型 + 原生 Python 的灵活性"，适合大规模并发任务
- **Scrapli**：本书无专门章节，全书仅 3 处顺带提及（与其他库并列举例），并非新书的重点推荐〔已核·pp.468/629/750：原文为 "other generalist ones such as scrapli-netconf and netconf-client"（p.468）、"nornir_netmiko, nornir_scrapli, nornir_paramiko, nornir_netconf"（p.629）、"multiplatform libraries (e.g., Netmiko, NAPALM, ncclient, Scrapli, gNMIc)"（p.750）；书中未述及其 sync/async 模式，亦无"性能远超 Netmiko"表述〕

### 5. Source of Truth 与网络即代码

- **NetBox**：IPAM（IP 地址管理）+ DCIM（数据中心资产）+ 线路/机架/VLAN 的权威数据源；REST/GraphQL API，可被 Ansible/Nornir 动态 inventory 直接消费
- **NaC（Network as Code）**：把网络配置放进 Git 仓库——分支开发 → PR 评审 → CI 校验（语法/一致性/预演 diff）→ CD 推送到设备；网络变更获得与软件同样的可审计回滚能力
- Git 工作流：feature branch、代码评审即变更评审、tag 即变更版本

### 6. 测试与验证

- **pyATS / Genie**（思科开源）：网络快照（snapshot）对比、拓扑发现、配置/OS 升级自动化验证
- pytest 编写网络单测/集测；预变更→变更→后验证（pre/post check）的闭环纪律
- 测试金字塔在网络侧的映射：模型校验 → dry-run diff → 实验室仿真 → 生产灰度

### 7. 遥测与可观测性

- 从轮询（SNMP/Zabbix pull）到**流式遥测**（gNMI Subscribe / SNMP traps 的替代）：事件驱动、亚秒级、结构化
- 数据管道：设备 → collector（Telegraf/gnmic）→ 时序库（InfluxDB/Prometheus）→ 可视化（Grafana）与告警
- 关键指标：接口利用率/错包、BGP 会话与路由抖动、队列丢弃、环境量

### 8. 控制器、SDN 与云原生网络

- 控制器模式：集中式控制平面（如 OpenDaylight、APIC、NSX）与意图引擎（IBN，Intent-Based Networking，如 Cisco Catalyst Center）
- K8s CNI：Pod 网络模型、CNI 插件（Calico/BGP、Cilium/eBPF）、东西向网络策略 NetworkPolicy——网络工程师进入容器平台的切入点
- 云网络：VPC/VNet、路由表、安全组、Transit Gateway/对等连接；云 API 就是"终极网络 API"

### 9. AI/ML 与 LLM 辅助运维〔笔记作者延伸，非书中内容〕

- ML 用于异常检测（流量基线、告警降噪）
- LLM 场景：从运行配置/日志生成人类可读解释、辅助生成 Jinja2/playbook、意图→配置草稿；强调 LLM 输出必须经 SoT 校验与人工评审，不可直接下发
- 提示工程与知识库（RAG）在网络 runbook 场景的早期实践

## 网络工程师转型路线图

1. **第 0 步 心态**：从"敲命令的人"到"写系统的工程师"；配置是数据，变更是代码
2. **第 1 步 Python + 数据格式**（JSON/YAML）+ Git 基本操作
3. **第 2 步 设备接口**：先用 Netmiko/NAPALM 处理存量设备，同时学习 YANG/NETCONF/gNMI 面向新平台
4. **第 3 步 框架化**：Ansible（团队协作）或 Nornir（工程深度），配置模板化 + NetBox 作为 SoT
5. **第 4 步 工程化**：CI/CD 流水线、pyATS 验证、流式遥测可观测性
6. **第 5 步 平台化**：K8s CNI / 云网络 / IBN 控制器，最终形成"网络即代码"的平台能力
7. 持续：参与开源（Nautobot、Scrapli、gnmic），用 AI 工具提效但保持怀疑

## 与其他书目的关联

- 与 [04]（TCP/IP 详解 卷1：协议）：本书假设读者已具备协议基础——NETCONF 跑在 SSH:830、RESTCONF 跑在 HTTPS、gNMI 遥测关注的 BGP 会话与接口指标，都以 [04] 讲透的协议行为为底座；[04] 答"网络如何工作"，本书答"网络如何被编程"。
- 与 [05]（TCP/IP 详解 卷2：实现）：时代对照——[05] 代表人工逐行编写、维护协议栈 C 源码的手工实现时代，本书代表网络运维告别 CLI 手工操作、走向模型驱动与自动化；两者共同主题是把人的工作不断推向更高抽象层。

## 推荐精读章节

- 数据模型与 NETCONF/RESTCONF/gNMI 章节（模型驱动的理论根基）
- Netmiko/NAPALM/Nornir 实战章节（可直接落地）
- Source of Truth / Git / CI/CD 章节（网络即代码的工作流核心）
- 遥测与可观测性章节（从配置管理走向状态管理）
- 第 2 版新增的云原生与 Go/Terraform 章节（面向未来 3-5 年）
