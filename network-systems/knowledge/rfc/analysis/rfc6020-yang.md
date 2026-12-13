# RFC 6020 · YANG - A Data Modeling Language for the Network Configuration Protocol (NETCONF)

> 通用 · 数据建模语言·YANG 1.0 · 2010-10 · 状态：PROPOSED STANDARD
> Obsoletes: 无（首版） · Obsoleted by: RFC 7950（YANG 1.1·2016） · DOI: 10.17487/RFC6020

---

## 一句话定位**

网管的数据建模 DSL：**tree schema 的可读美学**（层级树声明——人类与机器的双语）、**四语句的容器词汇**（container/list/leaf/leaf-list——数据结构论的极简四件套）、**RPC 与 notification 的统一建模**（数据/操作/事件的一体语法）、**augment 的横向嫁接**（他人模块的枝上加枝——开放世界的扩展术）、**when/must 的约束表达**（数据模型的业务逻辑内嵌）、**deviation 的差异公示**（实现与标准的诚实偏离声明）——SMI 的 XML 时代超集：从 OID 树到类型化树的范式跃迁。

## 历史坐标**

Bjorklund（Tail-f——XML Schema 的实务磨砺）、Enns（Juniper）、Schoenwaelder（Jacobs——SMI 的学术反思）等 NETCONF 界全明星 2010 年 10 月——**NETCONF 的模型真空期**（4741·2006-2010 的五年——**候选方案的三国**：XML Schema（W3C 的重——RelaxNG（简洁派——**私货先行的教训**：Juniper 的专有模型（实战的参考——**YANG 的自研决断**：一切现成方案的不合用——**DSL 的设计哲学**：领域特化（Schemas 的通用化——**可读性第一**（tree 图的人类友好——**SMI 的经验继承**：MIB 模块的 importing——**类型系统的基因**：SMI 的 typedef 进化——**RPC/通知的统一**（对照 SMI 的数据单能——**扩展性的预留**（extension 语句的元编程——**2011 合流**：与 6241 的双发（协议+模型——**四年的使用检验**（6020→7950——**1.1 的精修**（7950 的迭代——**YANG 的生态爆发**：IETF 模块的标准化（厂商开源（OpenConfig 的旁支（**事实统治的数据建模语言**地位。

## 核心机制解析**

**其一，四语句的容器词汇（§4? 数据节点）**.**container**（聚合的容器——**leaf**（原子值——**leaf-list**（同质数组——**list**（表的行（key 的复合——**四件的完备性**：struct/scalar/array/map 的经典四元——**数据结构论的极简映射**——**命名的大小写规则**（lowerCamelCase? — 各派约定——**无根的森林**（module 的多根树——**树形建模的复兴**（对照关系型的表——**层次=语义**：位置即含义）。

**其二，typedef 的类型工厂（§7?）**.类型别名机制——**base 类型的继承链**——**pattern 的正则约束**——**range 的值域**——**default 的默认——**typedef 的复用经济**——**内建类型的贫富**（string/int/uint/decimal...——**union 的复合类型**——**identityref 的类型多态**——**类型系统的表达力审计**——**对照 SMI 的 TC**（直系进化——**schema 语言的类型谱系**）。

**其三，grouping+uses 的模板复用（§7.11-12 名段）**.grouping 的片段定义——**uses 的实例化引用——**refine 的局部修正**（引用的定制——**模板复用的三件套**：定义/使用/精修——**组合优于继承的 YANG 实践**——**无继承的层次**（uses 的平级复用——**DRY 的模型学**——**augment+grouping 的组合拳**：标准模板+他处嫁接——**复用机制的极简设计**）。

**其四，augment 的横向嫁接（§7.15 名段）**.他人模块的节点追加——**target path 的定位——**when 的条件嫁接——**augment 的开放世界**：标准模块（厂商加枝——**第三方扩展的合法通道**——**模块的可扩展性架构**——**对照 subclass 的纵向**：augment 的横向——**两种扩展哲学**——**风险**：augment 滥用的模块污染——**开放与秩序的平衡**）。

**其五，RPC/notification 的统一建模（§7.13-14）**.input/output 的 RPC 签名——**notification 的事件声明——**数据/操作/事件的三位一体**：一种语法的三种制品——**统一 DSL 的架构红利**：工具链的复用——**对照 SMI 的单能**（仅数据——**RPC 模型的参数化**——**操作语义的模型化**——**API 的 schema 化先声**（OpenAPI 的同期思想）。

**其六，when/must 的约束内嵌（§7?）**.must 的 XPath 断言——**when 的条件存在——**约束的数据内嵌**：业务逻辑的模型化——**XPath 的表达引擎**——**验证的协议配套**（validate 操作——**约束的可执行性**——**声明式验证的范式**——**schema 语言的逻辑深度**）。

**其七，deviation 的诚实偏离（§7.18? 名段）**.实现与标准的差异声明——**not-supported/delete/replace 的三操作——**偏差的公示义务**——**能力的诚实文化**（对照实现的沉默偏离——**符合性的 YANG 化**（SMI 的 Agent-Capabilities 进化——**偏差声明的治理价值**：消费者的适配依据——**诚实作为协议设计原则**——**一切兼容性声明的模板**）。

**其八，module 的版本哲学（§模块机制）**.import 的依赖图——**revision 的历史标注——**1.0 的无版本规则**（7950 的补课——**模块演化的争议区**（不兼容变更的规则缺——**语义版本的社区实践（YSV——**版本治理的空白期——**演进规则的迟到**——**schema 版本学的难题**）。

**其九，可读性的设计美学（元层一）**.YANG 的树形展示——**tree 图的人类友好**：pyang -f tree 的输出——**工程师的直接可读**（对照 XML Schema 的机读优先——**设计的第一价值观**：人的时间>机器——**可读性的技术手段**：缩进树/命名/组织——**DSL 的人因工程**——**对照 JSON Schema/protobuf 的谱系**——**每个 schema 语言的可读性排名**——**YANG 的可读性桂冠**——**领域语言的设计课**）。

**其十，两代建模的范式总账（谱系收官）**.SMI→YANG 的范式跃迁总账：**树形→树形**（但 OID→命名路径——**ASN.1→自有类型**——**数据单能→三位一体**——**MIB 文件→YANG 模块**——**遍历查询→路径查询**——**封闭→augment 开放**——**沉默偏离→deviation 公示**——**每项的进步与代价**——**两代的互操作桥**（SMI-YANG 的翻译——**历史模型的迁移长尾**——**建模语言的世代学**——**YANG 的历史定位**：网管建模的当代正典）。

**其十一，feature 的条件编译学（§7.18? feature 语句）**.可选功能的模块内声明——**feature 的命名能力单元**（如 if-mib 的最小集——**if-feature 的条件引用**：节点/操作的存在前提——**能力协商的模型基础**（NETCONF 的宣告联动——**一套模型多档实现**：功能的子集选择——**feature 的组合逻辑**（and/or 的复合条件——**条件编译的 schema 版**——**模块的档次学**：最小（标准（增强——**可选性的显式建模**——对照 C 的 #ifdef（编译期的 schema 层移植）。

**其十二，choice/case 的互斥分支（§7.9-10 细读）**.互斥节点的建模——**choice 的分支声明——**case 的备选封装——**强制（mandatory）的默认分支——**互斥的结构表达**：枚举的节点级版——**对照 union**：值的互斥（vs 结构的互斥——**两层的互斥机制**——**真实世界的排他选项建模**（配置的 either-or——**DSL 表达力的精细拼图**）。

## 协议细节精读

```
四件: container(聚合)/leaf(原子)/leaf-list(数组)/list(表行·key复合)
   数据结构四元的极简映射 — 层次=语义
typedef: 类型别名+pattern/range/default约束 — union复合/identityref多态
grouping+uses+refine: 模板定义/引用/精修 — 组合优于继承
augment: 他人模块加枝(target path+when条件) — 开放世界扩展
   纵向subclass vs 横向augment的两种哲学
RPC/notification: input/output签名+事件声明 — 三位一体的统一DSL
when/must: XPath断言/条件存在 — 业务逻辑的模型内嵌
deviation: not-supported/delete/replace — 诚实偏离公示
   对照实现的沉默偏离 — 兼容性声明模板
module: import依赖+revision标注 — 1.0的版本规则空白(YSV社区补)
可读性: tree图的人类友好 — 设计第一价值观 — schema语言的可读桂冠
范式账: OID→命名路径·单能→三位一体·封闭→augment·沉默→公示
```

**“augment 的横向嫁接”**是 YANG 最具生态价值的设计——标准模块发布后（任何人的加枝——**target path 的精确定位**：在哪棵树的哪里加——**when 的条件触发**：仅特定场景生效——**开放世界的扩展学**：核心的标准（边缘的自由——**厂商差异的合法表达**：augment 的专有枝——**对照 subclass**：纵向的血统（vs 横向的嫁接——**两种扩展模型的哲学**：继承（树形的秩序（vs 嫁接（网形的自由——**YANG 选嫁接的理由**：模块的不可修改（发布即冻结——**冻结+嫁接=演化的正道**——**开源的 plugin 架构同构**——**可扩展性的架构模式**——**augment 的滥用风险**：污染的枝蔓（治理的必要——**自由与秩序的永恒平衡**）。

## 设计权衡与批评**

6020 的批评由 7950 的修订代答：**版本规则的空白**（演化的争议（YSV 补丁——**anyxml 的逃逸口**（无类型的风险——**pattern 的方言差异**（XML Schema vs YANG 正则——**模块命名空间的僵硬**——**工具链的重型依赖**（pyang 等的生态——**学习曲线的 DSL 税——**可读性与表达力的永恒张力**。遗产侧：**四件套的极简建模**、**augment 的开放扩展**、**三位一体的统一**、**deviation 的诚实文化**、**可读性的第一价值观**。

## 知识库锚点**

- **通用/建模族·语言首版**：SMI 1155/2578（前代）→**6020（本篇·YANG 1.0）**→7950（1.1 精修）；OpenConfig（旁支实践）；pyang/libyang（工具生态）。
- **T4**：四件套数据结构论（struct/scalar/array/map 极简映射）；augment 嫁接学（冻结+嫁接=演化正道·plugin 架构同构）；deviation 诚实文化（兼容性声明模板）；DSL 人因工程（可读性第一价值观）。
- 谱系对读：SMI→YANG 的范式跃迁八项账单；4741 真空期→6020 补全的五年史；XML Schema/RelaxNG 的否决理由存档；OpenConfig 的社区路线（旁支方言的平行演化）。

## 实践速查**

- 考点：四件套语义与数据结构映射；typedef 约束族（pattern/range/union/identityref）；grouping/uses/refine 三件；augment 定位与 when 条件；RPC/notification 的统一建模；when/must 的约束内嵌；deviation 三操作；feature/if-feature 的条件编译；choice/case 的结构互斥。

- 实操法：pyang 的 tree 输出阅读训练（可读性的直观体验）；模块的 pyang --lint 质检；augment 的实战阅读（厂商扩展的树图定位）；deviation 的设备适配审计；feature/if-feature 的能力矩阵推导；choice 互斥的配置实验。

- 考古法：SMI MIB 与 YANG 模块的并排对读（两代建模的直观 diff）；XML Schema 版 NETCONF 数据的史前样本检索；OpenConfig 模块的 YANG 用法风格分析（社区方言的观察）。
- 关联链：SMI 1155/2578→6020（本篇·1.0）→7950（1.1 精修）；6241（协议搭档·同年合流完成双发）；OpenConfig（社区旁支）；pyang/libyang（工具生态）；YSV（社区版本规范）。
