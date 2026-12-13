# RFC 2865 · Remote Authentication Dial In User Service (RADIUS)

> 通用 · 认证计费 · 2000-06 · 状态：INTERNET STANDARD
> Obsoletes: RFC 2138（1997 初版） · Obsoleted by: 无（2865 仍为正典） · DOI: 10.17487/RFC2865

---

## 一句话定位**

网络接入的 AAA 管家：**Access-Request/Accept/Reject/Challenge 的四消息学**（PAP 式的密码转发与 CHAP 式的挑战代理）、**属性（AVP）的 TLV 大篷车**（一切皆属性的扩展哲学）、**共享密钥的 UDP 安全模型**（Response Authenticator 的 HMAC 式验证——**Request-Authenticator 的防重放**）、Proxy 的运营商漫游链——拨号时代的遗产如何统治 WiFi/VPN/5G 的当代认证——全球运营商的隐形中枢三十年。

## 历史坐标**

Rigney（Merit Network——Michigan 的学术网（拨号时代的中坚）、Willens（Livingston——原厂商）、Rubens（Merit）2000 年 6 月、取代 2138（1997——**血统的拨号基因**：MERIT 的拨号接入管理（NSFNET 时代的用户记账——**Livingston 的 PortMaster**（网络接入服务器 NAS 的原厂——**AAA 的三问**：你是谁（Authentication（能干什么（Authorization（干了什么（Accounting——**RADIUS 的一体化回答**——**TACACS+ 的对照**（Cisco 路线的分体式——**DIAMETER 的继任困境**（3588/6733 的难产——**RADIUS 的实际不死**：WiFi 的 802.1X 后端（EAP 的载体——**运营商的 5G 延续**——**企业网的身份中枢**——**三十年正典的生命力**）。

## 核心机制解析**

**其一，四消息的会话学（§4?）**.Access-Request（用户的敲门——Access-Accept（放行+授权属性——Access-Reject（拒绝——Access-Challenge（**二次盘问**（OTP/双因素的通道——**挑战的会话延续**：Request→Challenge→新 Request——**双因素的协议原生支持**——**Accept 的属性载荷**：IP 分配/过滤器/VLAN——**授权的属性化表达**——**四消息的完备性**：认证的一切形态）。

**其二，Request-Authenticator 的双面人生（§3 名段）**.16 字节的随机字段——**Request 侧**：随机数（防重放的 nonce——**Response 侧**：**HMAC 的角色**——Response Authenticator=MD5(响应+密钥+Request-Auth)——**一字段两用**：请求的 nonce（响应的 MAC 基——**无签名协议的轻密码学**——**共享密钥的隐式认证**——**简化 TLS 的 1997 方案**——**对 PAP 密码的加密**（User-Password 的 MD5 混淆——**加密 vs 认证的混用**——1997 年的密码学考古）。

**其三，AVP 的 TLV 大篷车（§5）**.Type(1)+Length(1)+Value 的三元——**60+ 标准属性**（User-Name(1)/User-Password(2)/NAS-IP(4)...——**属性的语义世界**：认证（授权（计费的三域属性——**Vendor-Specific(26) 的厂商逃生舱**——26 号的子 TLV——**VSA 的产业膨胀**（Cisco/Microsoft 的私有帝国——**大篷车的扩展哲学**（与 DHCP 选项同族——**一切皆属性的架构**——**属性号的治理学**（IANA 注册表）。

**其四，UDP 的传输选择（§2.?）**.UDP 1812/1813 的双端口（认证/计费——**UDP 的理由**（1997：轻量与 NAS 的简化——**重传的客户端责任**（2 次超时重发——**幂等的依赖**（重复请求的容忍——**计费的 At-Most-Once 问题**——**丢包的计费损失**（运营商的真金白银——**TCP 变体的长期讨论（6613）——**DIAMETER 的 TCP/SCTP 纠正**——**RADIUS over TLS（6614）的现代补救**——**传输选择的世代账**。

**其五，Proxy 的漫游链（§?）**.RADIUS proxy 的转发链——**转发/响应的双模式**——**漫游的商业场景**：用户在他乡（家域的认证——**Realm 的路由依据**（user@realm 的 NAI 格式——**Proxy- State 属性的链路保持**——**多跳的状态携带**——**运营商互联的信任链**——**eduroam 的学术漫游**（全球校园 WiFi 的骨架——**Proxy 链的世纪实践**）。

**其六，EAP 的 piggyback（3579/5247）**.802.1X 时代的扩展：EAP-Message 属性的分片携带——**EAP 的端到端透传**（RADIUS 只做管道——**EAP 的认证外置**（TLS/SIM 的现代方法——**WiFi 认证的完整栈**：802.1X（EAPOL（RADIUS（EAP——**四层套娃**——**管道与载荷的分工**——**EAP 让 RADIUS 续命二十年**）。

**其七，Accounting 的记账学（2866 配套）**.Acct-Request 的 Start/Stop/Interim——**会话的记账三元组**——**Acct-Session-Id 的关联**——**Interim 的周期快照**（长会话的中途记录——**计费属性的运营词汇**（时长/字节/原因——**运营商的计费系统接口**——**事后审计的数据流**——**AAA 的第三 A 落地**）。

**其八，DIAMETER 的继任困境（谱系一）**.3588（2003）的全面重造：**对 RADIUS 每缺点的修复**（TCP/SCTP/能力协商/错误处理——**修复的部署税**：全部重写的成本——**继任的二十年难产**：EAP 场景的部分采用（CMS 的 5G 核心——**RADIUS 的不死原因**：够用+惯性+生态——**继任者悖论**：更好的没人换——**与 IPv6 的同款困境**——**协议更替的社会学**——**DIAMETER 的教训**：兼容层（radsec 类）比继任者更受欢迎）。

**其九，AAA 的三分架构学（谱系二）**.认证/授权/计费的分离与合一：**RADIUS 的合一**（一次会话三服务——**TACACS+ 的分体**（AAA 三协议——**分离与合一的权衡**：效率（解耦——**现代的再分离**：OAuth 的授权独立（计费的 SaaS 化——**AAA 的历史钟摆**——**合一的 1990s 逻辑**：拨号的一体场景——**分离的 2020s 逻辑**：云的微服务——**架构的周期律**）。

**其十，隐形中枢的三十年（元层）**.RADIUS 的当代统治：**WiFi 的每次连接**（企业网的后端——**VPN 的身份验证**——**5G 核心的 CMS 变体——**eduroam 的全球学术网——**ISP 的宽带认证**（PPPoE 的搭档——**每天亿万次的隐形调用**——**无人知晓的协议**（用户不知（运维依赖——**基础设施的匿名美学**——**拨号遗产的长尾统治**——**1997 协议的 2020s 生活**——**协议考古学的活地层**）。

**其十一，密码混淆的历史工艺（§5.2 User-Password 细读）**.PAP 密码的 MD5 混淆算法：**b1=MD5(S+RA)** 的第一块密钥——**逐块的链式**（b2=MD5(S+b1)——**密码的 pad 到 16 倍数——**解密的对称**（服务器的逆向——**这不是加密**（密钥即共享密钥（中间人即破——**逐块链式的巧妙**（同 RA 下的扩散——**历史密码学的教科书**：混淆 vs 加密的界线——**CHAP 的更好路线**（密码不出门——**EAP 的终极方案**（外置认证——**密码处理的三代演进**：转发（混淆（不出门。

**其十二，Status 属性的 EAI? 不 — 错误诊断学（§应答码与属性诊断）**.Reject 的诊断携带：**Reply-Message(18)** 的人类可读理由——**Error-Cause(101)** 的机器码（代理链的诊断——**Reject 的信息分层**：用户提示（Reply（运维诊断（Error-Cause——**不泄露原则**（安全的拒理由模糊——**诊断与安全的张力**——**运维的日志义务**（详细记（简短答——**认证失败的沟通伦理**。

## 协议细节精读

```
四消息: Request(敲门)→Accept(放行+授权属性)/Reject/Challenge(二次盘问)
   挑战=双因素的原生通道 — Accept的属性化授权
RA双面: Request侧=随机nonce(防重放) · Response侧=MAC基
   Resp-Auth=MD5(响应+密钥+RA) — 一字段两用 — 1997轻密码学
AVP: Type+Len+Value三元 — 60+标准属性 — VSA(26)厂商逃生舱
   一切皆属性 — DHCP选项的姊妹架构
UDP: 1812认证/1813计费 — 重传客户端责任 — 计费At-Most-Once
   radsec(6614)的现代补救 — DIAMETER的TCP纠正
Proxy: realm路由(user@realm的NAI) — Proxy-State链路保持
   漫游信任链 — eduroam全球骨架
EAP: EAP-Message属性的分片透传 — 802.1X+EAPOL+RADIUS四层套娃
   EAP让RADIUS续命二十年
计费: Start/Interim/Stop三元 + Session-Id关联 — 运营计费接口
DIAMETER困境: 修复一切缺点+全部重写税 — 继任者悖论 — radsec>继任
```

**“Request-Authenticator 的一字段两用”**是 RADIUS 最精妙的 1997 密码学设计——请求侧：**16 字节随机数**——响应侧：**Response Authator 的计算基**——MD5(响应头+属性+Request-Auth+共享密钥)——**一石二鸟**：请求的防重放（nonce 的新鲜（响应的完整性（MAC 的绑定——**无签名体系的替代品**：对称密钥的隐式验证——**字段复用的经济性**（字节的节省——1997 的带宽敏感——**密码学审美的争议**（现代眼光的粗糙——**但三十年未破的实战**——**简单方案的生命力**——**够用的密码学**（perfect vs adequate 的工程辩论）。

**其十三，NAS-IP 与 NAS-Identifier 的身份多轨（§NAS 标识细读）**.请求来源的多重标识：NAS-IP-Address(4)/NAS-Identifier(32)/NAS-Port(5) 的三层——**IP 标识的直白**（来源地址的冗余声明——**字符串标识的运维友好**（人类可读的设备名——**端口的物理定位**（接入端口的编号——**多轨的原因**：代理环境下的原始 NAS 保留（**标识的代理穿透**——**冗余声明的信任模型**（声明 vs 来源的验证缺——**属性伪造的面**（安全审计的注意点——一切多标识协议的通病——标识的层级与验证的配套义务。

## 设计权衡与批评**

2865 的批评：**密码学的时代粗糙**（MD5 的混淆（User-Password 的可解密——**爆破的面**（共享密钥的离线猜测（MS-CHAPv2 的中途站攻击——**UDP 的计费丢失**——**属性膨胀的治理缺**（VSA 的无序——**无能力协商**（版本的僵化——**半径代理的信任传递**（链条的每一环——**爆破工具的产业**（asleap 类的武器——**radsec/安全改进的迟来**。遗产侧：**AAA 的完整正典**、**属性大篷车的扩展范本**、**全球漫游的协议骨架**、**拨号遗产的活统治**。

## 知识库锚点**

- **通用/AAA 族·正典册**：2138→**2865（本篇·认证）**+2866（计费）/2868（扩展）/3579（EAP 适配）；DIAMETER 3588/6733（继任困境）；TACACS+（分体对照）。
- **T4**：一字段两用（nonce+MAC 基）；属性大篷车（一切皆属性）；继任者悖论（DIAMETER 教训）；AAA 合一/分离的钟摆。
- 谱系对读：2138→2865→6613/6614（传输改良线）；3579/5247（EAP 时代续命）；eduroam 的全球实践。

## 实践速查**

- 考点：四消息与挑战的会话；Request/Response Authenticator 的双面；AVP 结构与 VSA；UDP 双端口与重传；Proxy 链与 NAI；EAP 透传的四层栈；计费三元组；DIAMETER 困境。

- 排错视角：`radtest`/eapol_test 的手工会话（四消息的逐步观察）；共享密钥不匹配的静默丢弃（排错第一嫌疑）；计费丢失的 Interim 调参；eduroam 的 realm 路由追踪（Proxy-State 链）；EAP 方法协商失败的分层定位（802.1X/EAPOL/RADIUS 三层分离）；Reply-Message 的用户侧提示审计。

- 考古法：User-Password 混淆算法的手工推演（MD5 链式的理解）；VSA 的厂商生态盘点（26 号内的帝国群像）；DIAMETER 与 RADIUS 的逐项 diff（继任者的完整修复清单）。
- 关联链：2865（本篇·认证正典）+2866（计费）/2868（扩展）/3579（EAP 适配）——家族四册；3588/6733（DIAMETER 继任困境）；802.1X/EAP 体系（上游依赖）；6613/6614（TCP/TLS 改良线）；TACACS+（分体式对照）。
