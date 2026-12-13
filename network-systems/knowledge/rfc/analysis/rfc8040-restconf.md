# RFC 8040 · RESTCONF Protocol

> 通用 · 网管·REST 路线 · 2017-01 · 状态：PROPOSED STANDARD
> Obsoletes: 无 · Obsoleted by: 无 · DOI: 10.17487/RFC8040

---

## 一句话定位**

YANG 世界的 REST 门面：**资源路径=YANG 树路径**（/restconf/data/ietf-interfaces:interfaces 的 URL 化——数据模型到 REST 资源的自动映射）、**HTTP 动词的操作映射**（GET=读取/PUT=替换/PATCH=merge/POST=创建+action——**.well-known 的根资源发现**——**YANG Patch 的原子编辑扩展**——NETCONF 的事务世界与 REST 的无状态美学的联姻：网管的 Web API 化门面。

## 历史坐标**

Bierman（Brocade——YANG 生态的多产者）、Bjorklund（Tail-f）、Watsen（Watsen's Tools——NETMOD 社区）与 Xu? 等 2017 年 1 月——**REST 化的时代压力**：2010s 的 Web API 帝国（开发者对 NETCONF 的陌生——**两世界的桥需求**：YANG 模型（宝贵的结构）+REST 习惯（熟悉的交互）——**RESTCONF 的定位**：NETCONF 的**子集功能**（无 candidate/无 lock）+ REST 的**接口风格**——**非替代的补充**：运维 NETCONF（开发 RESTCONF——**draft 的漫长演化**（2011-2017——**厂商的期待与拖延**——**HTTP 的动词重载学**：PATCH 的语义之争（8040 自定义 vs 标准 RFC 5789/7386——**YANG Patch 的媒体类型**——**与 7951 的配套成型**（JSON 的正典——**RESTCONF 的部署现实**：厂商的双支持渐成标配——**开发者生态的解锁**——**网管 API 化的里程碑**。

## 核心机制解析**

**其一，YANG 路径→URL 的映射学（§3.5.3 名段）**.API 路径=YANG 数据节点路径——**树路径的 URL 化**：/restconf/data/<模块>:<节点>/...——**key 的谓词编码**：/interface=name='eth0'→/interface=eth0——**路径语法的一比一映射**——**模型即 API 的自动化**：一个 YANG 模块=一组 REST 资源——**模型驱动的 API 生成**——**对照 OpenAPI 的手写 spec**——**声明的单源红利**：模型=文档=API——**RESTful 的正确形态来源**（URL 设计的自动化——**建模即接口设计**）。

**其二，HTTP 动词的操作映射（§3? 映射表）**.GET→get/get-config——POST→create/action/rpc——PUT→replace——PATCH→merge/plain patch——DELETE→delete——**操作语义的借用**：HTTP 动词的成熟语义——**REST 惯例的复用红利**——**POST 的三义**（资源创建+action+RPC 的分场景——**方法的幂等性继承**：PUT/DELETE 幂等（POST 不——**HTTP 语义的模型化对齐**——**动词映射的完整性检查**——**两个动词体系的翻译学**）。

**其三，根发现的 .well-known（§3.1?）**./.well-known/restconf 的定位——**无硬编码路径的发现**——**根资源的能力导航**（版本/流的列表——**REST 传统的借用**（RFC 5785 的 well-known 机制——**API 发现的标准化**——**入口的自描述**——**零配置的 API 起步**）。

**其四，双数据店的 REST 化（§data 与 running）**./data 与 /running 的双根——**运行配置+状态的合并视图**（data——**纯配置的 running 视图——**GET 的区分能力——**NETCONF 语义的 REST 保留**——**两店的 URL 分工**——**配置/状态的资源化区分**）。

**其五，YANG Patch 的原子编辑（§与 8040 附录 YANG Patch）**.RFC 7386 JSON Merge Patch 的不足——**YANG Patch 的编辑列表**：多操作的原子提交——**edit 的操作序列**（create/delete/replace/insert...——**原子性的 REST 实现**：PATCH 的媒体类型扩展——**事务性的部分恢复**——**对照 NETCONF edit-config 的同族——**REST 的简单性与事务的复杂的折衷**——**媒体类型=语义扩展**的设计——**内容协商的操作选择**）。

**其六，错误回复的 REST 化（§错误映射）**.rpc-error→HTTP 状态码+JSON 体——**两层错误的映射**：传输码+应用错——**4xx/5xx 的分配逻辑**——**错误体的结构保留**（NETCONF 错误信息学——**REST 惯例与富错误的兼容**——**状态码的语义损失**（NETCONF 错误的丰富度折衷——**双轨错误的表达**）。

**其七，流与通知的 REST 通道（§SSE 通知）**.Server-Sent Events 的事件流——**HTTP 长连接的推送**——**text/event-stream 的媒体类型——**NETCONF 通知的 REST 化**（5277 的门面——**SSE 的浏览器友好**——**WebSocket 对照的轻量**——**通知的 HTTP 生态适配**——**推送的 REST 方言**）。

**其八，无状态美学与事务现实的张力（元层一）**.RESTCONF 的哲学张力：**REST 的无状态**：每次请求自足——**配置的事务性**：candidate/lock 的有状态——**RESTCONF 的取舍**：砍掉 candidate/lock（只留 running 的直接操作——**简化的大胆**：复杂场景留给 NETCONF——**两个协议的功能分工**：RESTCONF=简单（NETCONF=完整——**功能与易用性的产品分层**——**API 设计的减法勇气**——**80/20 的协议学应用**）。

**其九，模型驱动 API 的范式宣言（元层二）**.RESTCONF 的元意义：**模型即 API**的正式确立——**YANG 模型的三重产出**：NETCONF 接口+RESTCONF 接口+文档——**单源多用的架构**——**对照 OpenAPI 的手写**：spec 的双维护地狱——**代码优先 vs 模型优先的路线**——**gRPC/protobuf 的同族思想**——**IDL 的 API 世代**——**网管界的模型驱动先驱**——**一切 API 平台的学习对象**——**模型驱动 2020s 的正确预言**）。

**其十，配置协议三国的当代终局（谱系收官）**.配置协议的最终版图：**NETCONF（6241**：SSH/XML/事务（运营商的中坚——**RESTCONF（本篇**：HTTP/JSON/轻量（开发者生态——**gNMI（谷歌**：gRPC/protobuf/遥测（云原生——**三国的分层共治**：各层的用户群——**风格与场景的匹配矩阵**——**配置+遥测的融合趋势**（8639/8641 的模型推送——**协议多样性的理性繁荣**——**本文的生态位**：开发世界的 YANG 入口——**网管协议世代的完成拼图**）。

**其十一，内容协商与查询参数（§4? 细节）**.HTTP 内容协商的 YANG 应用：**Accept 的编码选择**（application/yang-data+xml/json——**媒体类型的注册**：yang-data+xml/json 的专属类型——**query 参数的网管化**：?content=config/nonconfig/all——**depth 的裁剪**（?depth=N 的子树限深——**with-defaults 的 URL 化**——**insert/before/after 的列表操作参数——**HTTP 惯例的全面借用**（查询串的参数化——**API 人体工学的网管版**——**参数与能力的对照表**。

**其十二，options 方法的能力自述（§能力发现细节）**.OPTIONS 的 Allow 头——**资源级的方法清单**：此节点支持哪些动词——**逐资源的能力差异**（只读节点的 GET-only——**能力的粒度到节点**——**OPTIONS 的网管语义**——**自描述 API 的 HTTP 传统**——**粒度能力的标准表达**）。

**其十三，NMDA 的 query 参数适配（§与 8342 联动）**.-operational 库的 RESTCONF 适配：**NMDA 架构的查询参数**（origin filter——**content 参数的扩展语义**——**架构演进对协议的反哺**（8342 之后 8040 的适配——**协议与架构的协同演化**——**查询参数作为架构接口**——**两 RFC 的互文关系**）。

## 协议细节精读

```
路径: /restconf/data/模块:节点/... — YANG路径的URL一比一
   key谓词简化: =name'eth0'→=eth0 — 模型即API的自动化
动词: GET读/POST创建+action+rpc三义/PUT替换/PATCH merge/DELETE删
   幂等性继承 — 两动词体系的翻译学
发现: /.well-known/restconf — 无硬编码的根 — 能力导航
双根: /data(配置+状态合并) vs /running(纯配置) — GET的区分
YANG Patch: 编辑列表的原子提交 — 媒体类型=语义扩展
   对照edit-config同族 — 7386 merge patch的不足
错误: rpc-error→HTTP码+JSON体 — 双轨表达(传输+应用)
通知: SSE长连接(text/event-stream) — 5277的REST门面
哲学: REST无状态 vs 配置事务 — 砍candidate/lock的大胆减法
   80/20协议学: 简单RESTCONF·完整NETCONF
范式: 模型即API — YANG三重产出(双协议+文档) — 单源多用
   gRPC/protobuf同族 — IDL的API世代预言
三国: NETCONF(SSH·事务)/RESTCONF(HTTP·轻量)/gNMI(gRPC·遥测)
```

**“模型即 API”**是 RESTCONF 最重要的范式宣言——传统 API 的流程：写代码（写 spec（写文档（三重的漂移——**模型驱动**：一个 YANG 模块（自动产出——**三重产出的一致性**：NETCONF 接口+RESTCONF 接口+文档——**单源的架构红利**：零漂移（零维护——**URL 的自动生成**：树路径=资源路径（设计争议的终结——**OpenAPI 对照**：手写 spec 的双维护地狱——**代码优先 vs 契约优先**的世代之争——**gRPC/protobuf 的同族思想**（接口定义→多语言——**IDL 的 API 世代确立**——**模型驱动 API 的 2020s 全面实现**（gNMI/OpenConfig 的延续——**RESTCONF 的先驱地位**：网管界的第一个模型驱动 API 正典）。

## 设计权衡与批评**

8040 的批评：**事务性的牺牲**（candidate/lock 的缺失——复杂操作回退 NETCONF 的双协议税——运维与开发的双工具链成本）；**PATCH 语义的自定义税**（标准 HTTP 的偏离——YANG Patch 媒体类型的学习负担——**SSE 的单向局限**（双向需求的 WebSocket 对照）；**长轮询的性能边缘场景**；**无订阅管理的通知简单性**（8639 的对照——重连重订的手工）；**HTTP 栈的运维成本**（REST 生态的接入负担——网管面开 HTTP 的安全面扩大）；**厂商实现的进度不齐**（能力矩阵的碎片化）。遗产侧：**模型即 API 的范式确立**、**YANG 路径的 URL 化**、**开发者生态的解锁**、**HTTP 动词的成熟复用**、**网管 API 化的里程碑地位**。

## 知识库锚点

- **通用/网管族·REST 门面册**：6241（NETCONF 正统）+7950/7951（语言与编码供给）→**8040（本篇·RESTCONF 门面）**；gNMI（云原生第三国的对照）；8040bis（修订进行时的延续线）。
- **T4**：模型即 API（单源三产出的零漂移·URL 设计争议的终结）；HTTP 动词翻译学（幂等性继承）；无状态美学 vs 事务现实的减法勇气（80/20 协议学）；媒体类型=语义扩展（PATCH 的原子编辑通道）。
- 谱系对读：draft-netconf-restconf 的 2011-2017 六年长跑；NETCONF/RESTCONF/gNMI 三国功能矩阵；OpenAPI 手写 vs YANG 驱动的工时对照；5277 通知的 SSE 门面化；8342 NMDA 的参数反哺。

## 实践速查**

- 考点：YANG 路径→URL 映射与 key 谓词简化；动词五映射与 POST 三义；well-known 根发现；data/running 双根语义；YANG Patch 的原子编辑列表；错误的双轨表达；SSE 通知通道；内容协商与 query 参数族；OPTIONS 的逐资源能力；NMDA 参数适配。

- 实操法：curl 的 RESTCONF 全流程（well-known 发现→GET→PATCH→DELETE 的完整演练）；YANG Patch 的原子多操作实验（一个 PATCH 多编辑的提交观察）；SSE 的事件流订阅（curl -N 的实时接收）；action 的 POST 调用（RPC 的 REST 形态体验）；OPTIONS 的逐资源方法审计；?depth 与 ?content 参数的裁剪实验。

- 考古法：draft-ietf-netconf-restconf 的 2011-2017 六年演化检索；厂商 RESTCONF 实现的媒体类型差异采样（生态一致性的现状）；OpenAPI 自动生成 vs YANG 模型驱动的工时对比。
- 关联链：6241（NETCONF 正统）+8040（本篇·REST 门面）——配置协议双面；7950/7951（模型与编码的供给链）；5277（NETCONF 通知）/SSE（REST 门面的通知通道）；8639/8641（订阅与推送的续集）；gNMI（云原生第三国）；8342（NMDA 架构——origin 参数的反哺）；8040bis（修订进行时线）。
