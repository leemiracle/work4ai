# 审计报告：13-net-automation-2nd.md

- 审计对象：`C:\workspace\network\knowledge\books\13-net-automation-2nd.md`（95 行）
- 审计角色：独立事实审计员（不读 PDF 原书；基准为领域知识 + 外部公开源核验书籍元信息）
- 日期：2026-09-23

## 统计

- 通读全文，共审计知识性断言约 65 条（协议/RFC/端口、工具职责、书内容归属、结构要素）。
- ❌ 错误 4 条：其中 3 条同源于书籍元信息/成书时间（年份、作者、LLM 章节），1 条为术语误用（低危）。
- ⚠️ 存疑 4 条：2 条不精确（gNMI 编码、NETCONF 覆盖缺口），2 条需回原书确认（Scrapli 推荐度、四板块概括）。
- 💡 补充 3 条。
- 结构六要素：缺"与其他书关联"；全文 0 处 [nn] 交叉引用（无越界引用，但也没有任何引用）。
- 未发现内部硬矛盾（笔记自洽地错在"2023/AI"叙事上，见 ❌#1/#3）。
- 网络协议/工具知识面（RFC 号、端口、方法名、工具职责划分）总体准确率高：YANG RFC 6020/7950、NETCONF RFC 6241/SSH 830、RESTCONF RFC 8040、gNMI Get/Set/Subscribe、NAPALM 方法名、Nornir/Netmiko/Scrapli 定位、NetBox 职责、pyATS 归属均正确。

## ❌ 错误

### 1. 出版年份：2023 → 实际 2022【置信 [V]，多源一致】

- 原文摘录：「**出版**：O'Reilly Media, 2023」；「### 9. 2023 版新内容：AI/ML 与 LLM 辅助运维」
- 问题：第 2 版实际出版于 2022 年 7 月（两位署名作者 Scott Lowe 与 Matt Oswalt 均于 2022-07-08 发博文宣布发售；ISBN 978-1098109128）。注：本次审计任务描述中也写"2023"，与笔记同错；若本地 PDF 版权页确为 2023 印次请以实物为准，但公开书目数据一致指向 2022-07。
- 更正：出版年份改为 2022（O'Reilly, July 2022）；「2023 版新内容」相应改为「第 2 版新增内容」。
- 来源：[O'Reilly 书目页](https://www.oreilly.com/library/view/network-programmability-and-automation-2nd/9781098109931/)、[Scott Lowe 博客公告](https://blog.scottlowe.org)、[Matt Oswalt 博客公告](https://oswalt.dev)、[Google Books](https://books.google.com/books/about/Network_Programmability_and_Automation.html?id=bEnREAAAQBAJ)

### 2. 第 2 版作者：Jonathan Lozano 不是作者，新增者是 Christian Adell【置信 [V]】

- 原文摘录：「第 2 版作者阵容更新，加入 Jonathan Lozano 等」
- 问题：第 2 版署名四位作者为 Matt Oswalt、Christian Adell、Scott S. Lowe、Jason Edelman——Edelman 并未退出，真正新增的是 Christian Adell；Jonathan Lozano（网络自动化社区另一位工程师）未出现在任何署名名单中。第 1 版（2018）作者三人写法正确。
- 更正：「第 2 版在原班作者（Edelman/Oswalt/Lowe）基础上新增 Christian Adell，共四位作者」。
- 来源：[O'Reilly 书目页](https://www.oreilly.com)、[Google Books](https://books.google.com/books/about/Network_Programmability_and_Automation.html?id=bEnREAAAQBAJ)

### 3. "AI/ML 与 LLM 辅助运维"章节归属：时代错位，不可能出自本书【置信 [V]（时代错位推断）/[R]（原书是否含 ML 残余内容待核）】

- 原文摘录：「并大幅扩充云原生与 AI 内容」；「4. …AI/ML 与 LLM 辅助网络运维」；「### 9. 2023 版新内容：AI/ML 与 LLM 辅助运维…LLM 场景：…提示工程与知识库（RAG）在网络 runbook 场景的早期实践」；「第 2 版新增的云原生与 AI 辅助运维章节」
- 问题：本书 2022 年 7 月成书（ChatGPT 于 2022-11 才发布），不可能包含 LLM 辅助运维、提示工程、RAG runbook 实践等内容；公开渠道显示第 2 版的新增方向是 Go、Terraform 等云原生/基础设施代码化工具，而非 LLM。该节更像是笔记作者自行延伸的 2023+ 实践，却被标注为"第 2 版新增章节"，属内容归属错误。
- 更正：将 §9 整节（及板块 4、元信息、精读推荐中对应表述）从"书内容"剥离，改标为"笔记作者补充/延伸阅读"；或回原书目录核实后仅保留书中确有的 ML/数据分析内容。
- 来源：[O'Reilly 书目页](https://www.oreilly.com)、[Scott Lowe 博客公告](https://blog.scottlowe.org)

### 4. "Intent-based NAC" 术语误用【置信 [V]，低危】

- 原文摘录：「意图引擎（Intent-based NAC，如 Cisco DNA/Catalyst Center）」
- 问题：意图网络的标准缩写是 IBN（Intent-Based Networking）；NAC 惯指 Network Access Control（802.1X/ISE 场景），与本句语义不符，且与笔记自身 §5 定义的 NaC（Network as Code）缩写冲突，易误导。
- 更正：「意图引擎（IBN，如 Cisco Catalyst Center）」。

## ⚠️ 存疑

### 1. gNMI "protobuf 编码" 表述不精确【[V]，低危】

- 原文摘录：「gNMI（OpenConfig）：gRPC 传输 protobuf 编码」
- 问题：protobuf 是 gNMI 协议消息（信封）的定义与编码格式；被携带的遥测**数据**编码另由 encoding 字段指定，实践中最常用 JSON 与 JSON_IETF，proto 编码只是选项之一。现表述易被读成"数据以 protobuf 编码"。
- 建议：改为"gRPC 信道 + protobuf 协议消息，数据载荷常用 JSON/JSON_IETF 编码"。

### 2. NETCONF 语义覆盖缺口（不精确，非硬错误）【[V]】

- 原文摘录：「操作 get / get-config / edit-config（含 merge/replace/create/delete）、candidate/running 数据存储」
- 问题：(a) RFC 6241 的 datastore 还有 :startup（以及 URL 形式），现表述读起来像只有 candidate/running；(b) 未区分 `<get>`（配置+状态）与 `<get-config>`（仅配置）——这是 NETCONF 最常考的语义差；(c) 未提 subtree/xpath 过滤；(d) edit-config 操作还含 remove（"含"字提示非穷举，最轻）。
- 建议：补 startup；一句话点明 `<get>` vs `<get-config>` 的状态/配置之别；补 xpath 过滤示例。

### 3. "Scrapli 是新书的重点推荐"【[R]】

- 原文摘录：「Scrapli：异步（asyncio）SSH/Telnet 驱动，性能远超 Netmiko，是新书的重点推荐」
- 问题：Scrapli 支持 sync/async 双模式（"异步驱动"略偏）、性能优于 Netmiko 是社区共识，属正确；但"新书重点推荐"需回原书核实——搜索显示第 2 版新增重心在 Go/Terraform，Scrapli 在书中的篇幅与推荐强度未知。
- 建议：回原书目录/正文确认后再保留"新书重点推荐"的定性。

### 4. "四大板块（以 PDF 目录为准）"的概括忠实度【[R]】

- 原文摘录：「第 2 版主线（以 PDF 目录为准，可概括为四大板块）」
- 问题：既然声称"以目录为准"，需与实际目录逐一对齐；其中板块 4 的"AI/LLM"部分已判为错（❌#3），其余板块（如 Go/Terraform 是否被漏掉）建议回目录复核。

## 💡 补充（≤3 条）

1. **YANG 语义不全**：笔记只列 containers/lists/leafs 与类型系统，缺 YANG 四类节点中的 rpc 与 notification（以及 leaf-list、anydata、grouping/uses/augment）；rpc/notification 正是"操作+事件"模型与 NETCONF `<get>`/notification 流的衔接点，建议补一句。
2. **gNMI 订阅模式未展开**：Subscribe 的 once / stream 两类，stream 内又有 sample（周期）与 on_change（变化触发），这是 gNMI 遥测的核心语义，也是与 SNMP 轮询对比的关键论据，建议补入 §2 或 §7。
3. **NetBox 字段模型未细化**：审计关注点 site→rack→device→interface 层级及 IPAM（ip-address 与 interface 的关联、VLAN/VRF 归属）在笔记中只有功能级描述（IPAM/DCIM/线路/机架/VLAN），可补一行层级链，支撑"可被动态 inventory 消费"的说法。

## 结构与引用检查

- **结构六要素**：元信息 ✓（「书籍元信息」）、结构脉络 ✓（「全书结构脉络」）、核心知识提炼 ✓（「核心知识提炼」）、独特视角/路线图 ✓（「网络工程师转型路线图」）、推荐精读 ✓（「推荐精读章节」）、**与其他书关联 ✗（缺失）**——全文无任何与其他笔记/书目的对比或关联小节，也未与系列内其他书（如 Python 网络编程、SDN 类）互链。建议补一节（例如与 NPA 第 1 版、Eric Chou《Mastering Python Networking》的取舍对比）。
- **[nn] 书号引用**：grep 确认全文 0 处 `[nn]` 式引用，不存在越界（01–15 之外）问题；但也意味着零交叉引用，与上一条缺失互为表里。
- **内部一致性**：笔记内部无自相矛盾；其"2023 + AI/LLM"叙事内部自洽但与书籍事实不符（已计入 ❌#1/#3）。

## 结论

网络技术知识面（协议、RFC、工具职责）基本可靠，可作为复习材料；主要风险集中在**书籍元信息与"新增内容"归属**：年份错（2023→2022）、作者错（Lozano→Adell）、LLM/RAG 章节时代错位。建议先按 ❌#1–#3 修订元信息与 §9，再补"与其他书关联"一节后归档。
