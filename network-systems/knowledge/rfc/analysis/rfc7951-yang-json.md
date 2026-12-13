# RFC 7951 · JSON Encoding of Data Modeled with YANG

> 通用 · 编码配套 · 2016-08 · 状态：RFC 7951（PROPOSED STANDARD）
> Obsoletes: 无 · Obsoleted by: 无 · DOI: 10.17487/RFC7951

---

## 一句话定位**

YANG 的 JSON 方言：**模块命名空间的键编码**（"module:node" 的复合键——JSON 无命名空间原生支持的补偿）、**类型映射学**（leaf-list 的数组/empty 的 null/int64 的字符串化——YANG 类型与 JSON 类型的桥接规则）、**anydata 的递归 JSON——YANG 模型到 JSON 文档的标准映射：RESTCONF/浏览器生态的编码地基——XML 单编码的解放宣言。

## 历史坐标**

Bjorklund（Tail-f/Cisco——语言作者的编码自撰）与 Lhotka（CZ.NIC——Libyang 阵营）2016 年 8 月、与 7950（1.1）同年发布——**编码的时代需求**：1.0 的 XML 绑定（JSON 世界的错位——**RESTCONF（8040）的编码选择**：双编码的官方地位——**Web 生态的 JSON 主流**：2016 的 API 世界已是 JSON 天下——**编码独立的架构意图**：语言（YANG）与编码（XML/JSON）的分离——**映射的技术难点**：命名空间/类型/特殊值的三大挑战——**此前私货的乱局**：各实现的 JSON 方言（RESTCONF draft 的长期演化——**7951 的正典收编**：draft 十年磨一剑——**编码标准化的配套学**：语言 RFC 的编码附录独立成册——**模型-编码的分层出版**——**后续 XML/JSON/CBOR 的三编码生态**（CBOR 的 9254 后来）。

## 核心机制解析**

**其一，模块命名空间的键编码（§4/5 名段）**.JSON 的键 = "module:node"——**命名空间的补偿设计**：JSON 原生无 xmlns——**模块前缀的键嵌入**：ietf-interfaces:interfaces——**祖先命名空间的继承规则**（同模块子树的省略——**命名空间歧义的消解**：augment 的跨模块节点——**键编码的美学争议**：冗长 vs 明确——**对照 XML 的属性声明**——**JSON 生态的命名空间学**——**每种容器格式的 ns 方案对照**（JSON-LD/CBOR 标签——**编码层的补偿设计学**）。

**其二，类型映射学（§6 名章）**.YANG 类型→JSON 类型的系统映射——**string→string（直通——**int/uint→number（数值直映——**64 位整数的精度陷阱**：JS 的 Number 53 位——**int64/uint64→string 的逃生**（安全序列化——**decimal64→string（浮点精度——**boolean→true/false——**empty→[null] 的怪异**（叶子存在的表达——**enumeration→string——**bits→字符串数组——**binary→base64——**identityref→"module:identity" 复合——**每类型的映射规则表**——**映射的精确性义务**（互操作的基础——**类型桥的工程学**——**跨类型系统的损耗分析**）。

**其三，leaf-list 与 list 的 JSON 形态（§5.2-3）**.leaf-list→JSON 数组——**list→对象数组**——**key 的不可见性**：键在元素内（非 JSON 对象键——**YANG list vs JSON map 的错位**：YANG 的 list 是行的数组（JSON 生态的 map 习惯——**错位的设计理由**：多键/复杂行的表达——**社区的适应成本**——**容器(list)的形态统一**——**数据建模的形态对齐学**）。

**其四，元数据注释的 RFC 7952 接口（§与 7952）**.JSON 的元数据携带——**annotation 的插入式设计**——**"@"前缀? — 7952 的方案**——**元数据与数据的分离**——**修改时间/来源等注释**——**元数据编码的标准化**——**数据+元数据的复合文档**）。

**其五，anydata/anyxml 的 JSON 表达（§5.5-6）**.anydata 的递归 JSON——**任意树的 JSON 化**——**anyxml 的原始 XML 保留问题**——**JSON 编码的 anyxml 语义**（内容即 JSON——**编码中立的验证**：anydata 的设计兑现——**任意数据的编码规则**）。

**其六，non-presence 与 presence 容器的区分（§5.1 细节）**.JSON 对象的容器歧义——**np-container 的空对象语义**：{} 存在=配置了——**p-container 的语义差异**——**JSON 的 null 与缺失**——**容器存在性的三态**：缺失/null/{}——**微妙语义的编码表达**——**存在论的 JSON 困境**）。

**其七，默认值的省略规则（§与 6243 联动）**.默认值的序列化政策——**report-all 与 trim 的模式**——**JSON 文档的默认可见性**——**编码层的政策传递**——**默认值存在论的编码面**）。

**其八，编码标准化的配套学（元层一）**.语言-编码的分层出版学：**模型语言（7950**——**编码标准（本篇**——**协议消费（8040/6241**——**三层的独立演化**——**编码作为中间层的接口地位**——**对照 protobuf 的编码内嵌**（语言即编码 vs 分离——**两种架构哲学**：一体化（简洁（vs 分层（灵活——**YANG 的分层选择**：XML/JSON/CBOR 的多编码自由——**编码自由的代价**：映射表的维护——**多编码的生态位**（XML=NETCONF（JSON=REST（CBOR=CoAP——**每编码一个生态**——**分层出版的成功验证**）。

**其九，64 位整数的教训（元层二）**.int64→string 的映射决策：**JS Number 的 53 位天花板**——**JSON 数值的安全区**：±2^53-1——**大整数的 JSON 惨案史**：Twitter ID 的截断事故——**YANG 的保守选择**：int64 一律字符串——**互操作的安全优先**——**解析器的分歧防御**——**类型边界的工程学**：跨系统的类型假设审计——**每次类型映射的位数检查义务**——**JSON 生态的系统性弱点**——**编码标准的防御性设计**）。

**其十，编码生态的三国终局（谱系收官）**.YANG 编码的三国版图：**XML（NETCONF 的正统**——**JSON（RESTCONF 的主流**——**CBOR（CoAP 的轻量**——**三编码的生态位分治**：协议绑定决定编码——**同一模型的三种皮**——**编码中立的终极验证**——**模型核心的编码无关性**——**YANG 架构的三层验证**：语言/编码/协议的正交——**SMI 单编码的时代对照**（BER 的锁定——**编码自由的世代进步**——**本文的枢纽地位**：JSON 编码的唯一正典——**API 时代的 YANG 入场券**。

**其十一，union 的成员优先序（§6.7? 类型细节）**.union 类型的 JSON 匹配：**成员的按序尝试**（第一个匹配者胜——**字符串 union 的兜底效应**：string 成员殿后者全吃——**歧义的解析不确定**：不同实现的匹配差异风险——**1.1 的澄清义务**——**类型系统的不确定性设计**——**union 编码的互操作坑清单**——**建模者的 union 使用建议**（string 位置的谨慎）。

**其十二，instance-identifier 的序列化（§6.11? 细节）**.实例路径的 JSON 表达——**XPath 式路径的字符串化**：/ietf-interfaces:interfaces/interface[name='eth0']——**谓词的保留**（键值的内嵌——**跨编码的路径统一**（XML/JSON 同型——**引用值的编码学**——**leafref/instance-identifier 的消费**——**路径字符串的解析义务**——**一切编码中的路径表达**（JPath? — 自有语法的携带）。

## 协议细节精读

```
键编码: "module:node"复合键 — JSON无ns的补偿 — 祖先同模块可省略
   augment跨模块的歧义消解 — 容器格式的ns方案家族
类型映射: int/uint→number · int64/uint64→string(JS 53位陷阱)
   decimal64→string · empty→[null] · bits→数组 · identityref→复合串
   每类型的规则表 — 桥接的精确性义务
形态: leaf-list→数组 · list→对象数组(key在元素内非JSON键)
   YANG list vs JSON map的形态错位
元数据: 7952的annotation插入 — 数据+元数据复合文档
容器: np-container的{}三态(缺失/null/{}) — 存在论的JSON困境
默认: report-all/trim模式 — 编码层的政策传递
int64教训: JS Number 53位 — Twitter ID截断惨案 — 防御性字符串化
   跨系统映射的位数检查义务
三国: XML(NETCONF)/JSON(REST)/CBOR(CoAP) — 协议定编码
   语言/编码/协议的三层正交 — SMI单编码的世代对照
```

**"int64 一律字符串化”**是 7951 最具防御智慧的映射决策——JSON 的数字类型（IEEE 754 双精度（53 位的安全整数——**64 位 YANG 整数的溢出命运**：JS/Python 等语言的原生 JSON 解析截断——**历史惨案**：Twitter 的 tweet ID（64 位（第三方客户端的静默丢精度——**双 precision 的静默错误**：截断不报错（最难调试——**YANG 的保守选择**：>53 位一律字符串——**互操作的安全优先**（可读性折衷——**解析器的分歧防御**：各语言行为的统一——**"编码安全区"的通用检查表**：每次跨系统映射的位数审计——**JSON 生态的系统性弱点**（数值类型的先天不足——**协议设计者的必查项**：53 的魔数——**防御性编码的范式**）。

## 设计权衡与批评**

7951 的批评：**键编码的冗长税**（"module:node" 的视觉噪音——**JSON 生态的原生美感破坏**（非纯 JSON 的方言感——**list 形态的生态错位**（map 习惯的摩擦——**empty 的 [null] 怪异**——**三编码的维护税**——**小众编码的边缘风险**——**映射规则的记忆负担**。遗产侧：**命名空间补偿的方案正典**、**类型映射的防御性**、**多编码生态的开放**、**API 时代的入场券**。

## 知识库锚点**

- **通用/编码族·JSON 册**：7950（语言）+**7951（本篇·JSON）**；XML（NETCONF 内建）/CBOR 9254（CoAP 轻量）；8040（RESTCONF 的消费方）；7952（元数据注释）。
- **T4**：命名空间补偿设计（容器格式 ns 家族的方案谱）；int64 防御性字符串化（53 位魔数与静默截断的恐怖）；语言/编码/协议三层正交（多编码自由的架构红利）；数据形态对齐学（YANG list vs JSON map 的错位）。
- 谱系对读：draft-lhwrt 十年→RFC 的长跑史；XML/JSON/CBOR 三国分治（协议绑定决定编码）；6243（默认值联动）；Twitter ID 惨案（int64 教训的工业出处）；JSON-LD/CBOR 标签（命名空间方案家族）。

## 实践速查**

- 考点：模块命名空间键编码与祖先省略规则；类型映射表全解（int64/uint64 字符串化理由、empty→[null]、bits→数组、identityref 复合串、decimal64）；list/leaf-list 的 JSON 形态与 map 错位；np-container 三态存在论；元数据 7952 联动；默认值模式；union 匹配优先序；instance-identifier 的路径字符串化。

- 实操法：RESTCONF 响应的 JSON 解析实验（"module:node" 键结构的直观）；int64 的 JS 截断复现（防御必要性的体验）；libyang 的 JSON 编译器对照；augment 节点的跨模块键验证；empty 叶子的 [null] 观测；union 的匹配序实验（string 位置的兜底效应）。

- 考古法：draft-lhwrt-netmod-json-yang 的十年演化检索（私货到正典的路径）；Twitter ID 截断事故的档案（int64 教训的出处）；各实现的 JSON 方言差异采样（标准化前的乱局实证）。
- 关联链：7950（语言 1.1）+7951（本篇·JSON 编码册）+9254（CBOR 轻量编码）——三编码分治生态；8040（RESTCONF——JSON 的最大消费方）；7952（元数据注释接口）；6243（默认值政策联动）；JSON-LD/CBOR 标签（命名空间方案的家族对照）；OpenConfig（JSON 消费的旁支实践）。
