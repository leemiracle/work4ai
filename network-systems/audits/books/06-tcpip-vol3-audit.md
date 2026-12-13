# 审计报告：06-tcpip-vol3-ttcp-http-unix.md

- 审计对象：`C:\workspace\network\knowledge\books\06-tcpip-vol3-ttcp-http-unix.md`
- 审计角色：独立事实审计（不读 PDF 原书，基准为审计员领域知识）
- 日期：2026-09-23
- 标注协议：[W]=确认错误 / [R]=存疑（无法最终裁定）/[V]=核实为正确

## 统计

- 通读全文，审计知识性断言约 65 条。
- ❌ 错误：5 条（实质性 3：T/TCP TIME_WAIT 语义、RFC 归档引用、NNTP 时代错置；轻微 2：PostgreSQL 套接字名、BSD 凭据宏名）。
- ⚠️ 存疑：6 条（以章号/出处/时代边界为主）。
- 💡 补充：3 条（均在审计任务点名的重点区域内）。
- 主要 [V] 核实（抽记）：TAO/CC/CCnew/CCecho 语义、RFC 1379/1644 作者 Braden、最小事务 3 段报文与星号状态、RFC 7413（2014）对应 TFO、HTTP/1.0 仅 GET/HEAD/POST 标准化且 keep-alive 为非标准扩展、304+If-Modified-Since 缓存机制、NNTP RFC 977 命令集与 1xx–4xx 状态码（无 5xx）、sockaddr_un sun_path 108 字节、SCM_RIGHTS 是"复制打开文件描述"而非传数字、connect 需对套接字文件写权限、未 connect 数据报发送 EDESTADDRREQ、Stevens"Unix 域流约为 TCP 回环 2 倍"结论、Linux SO_PEERCRED/struct ucred、systemd socket activation/LISTEN_FDS。T/TCP"未普及"的历史定位整体准确且语境化得当。
- 总体：核心机制区（TAO/CC、HTTP/1.0 基础、Unix 域 API）质量较高；错误集中在"精确数字与编号"类（RFC 号、年份、章节号、宏名、文件名）。

## ❌错误

1. [W] **T/TCP 的 TIME_WAIT 语义（第 38 行）**："TIME_WAIT 状态压缩为 2MSL 的维持连接（MIN）语义"。错误有二：(a) 2MSL 本来就是标准 TCP 的 TIME_WAIT 时长——"压缩为 2MSL"等于没有压缩，且与笔记自己在"动机"段写的"主动关闭方 2MSL（可达 4 分钟）"直接矛盾（内部矛盾）；(b) RFC 1644 对 T/TCP 最小事务连接把 TIME_WAIT 截短为 **8×RTO**（秒级，而非 4 分钟级），期间保留最小控制块以维持对端 CC 缓存（tao_cc）供后续事务继续 TAO——这大概才是笔记想表达的"维持连接"。"MIN"这一常量名在 RFC 1644 / Vol3 的已知材料中无法对应，疑为杂讯。
2. [W] **T/TCP 历史归档句（第 43 行）**："已被标记为 Historic（RFC 8214 之后的历史归档，2021 年 RFC 6247 之前实际早已弃用）"。错误：(a) **RFC 6247 是 2011 年的 RFC，不是 2021 年**；(b) 把 RFC 1644 移为 Historic 的 IETF 动作通常归于 RFC 6247（2011-06）——正确事实与笔记恰好颠倒；(c) "RFC 8214 之后的历史归档"无法对应任何已知的 T/TCP 归档事件，整句从编号到句式均为杂讯拼贴。核心结论"T/TCP 未被广泛实现、被 SYN cookie/TFO 等路线取代"本身无误，仅此句的文献事实错。
3. [W] **NNTP 部分内容归属（第 25 行）**：把"innfeed 式流模式 MODE STREAM 与 CHECK/TAKETHIS 扩展"列为第 25–30 章所讲内容。时代错置：这些流式扩展随 INN 2.x/innfeed（约 1998 年起）出现，2006 年才标准化（RFC 3977/4644 系列）；1996 年成书时 NNTP 部分基于 RFC 977（1986）+ INN 1.x 的 nntpd（IHAVE 推送等）。扩展本身是真实存在的技术，但不是本书内容，也不属于该书时代。作为"全书结构脉络"中的书籍内容断言，判为错误。
4. [W] **PostgreSQL 套接字文件名（第 68 行）**：写作 `/var/run/postgresql/.s.PG.5432`，实际为 **`.s.PGSQL.5432`**（形式为 `.s.PGSQL.<port>`）。轻微但可径改。
5. [W] **BSD 凭据传递宏名（第 28、62 行）**：BSD 是 `SCM_CREDS` + `struct cmsgcred`；**`SCM_CREDENTIALS` 是 Linux 的宏**（配 `struct ucred`），笔记两处把两者嫁接（第 62 行 Linux 一侧是对的，第 28 行 BSD 一侧错）。另第 28 行"SCM_CREDENTIALS 3 字节进程元组"应为"**三元组**（pid/uid/gid）"——cmsgcred 实际还含 euid 与组列表，"3 字节"不成义。

## ⚠️存疑

1. [R] **Unix 域章号"第 31–37 章"与"第 34 章+"（第 27、82 行）**：基准记忆中该书 Unix 域部分为**第 31–33 章（全书 33 章 + 附录）**，仅约 3 章；笔记前文自报的 1–14/15–24/25–30 分段与此吻合，唯独 31–37 突出为 7 章，疑为臆造。连带"推荐精读第 6 条（第 34 章+性能测量）"同样存疑。请对照 PDF 目录核实。
2. [R] **附录含"ping、traceroute 实现要点"（第 7 行）**：ping/traceroute 的实现详解在 Stevens 著作中属 UNP 卷1 的内容（卷1 附录是 sock 程序）；卷3 附录是否覆盖存疑，疑与 ttcp（卷3 的 T/TCP 测量程序，名字与 ping/traceroute 并列易生混淆）串味。
3. [R] **"路径名必须是绝对路径在多数实现中表现更好"（第 64 行）**：POSIX 允许 sun_path 用相对路径（相对进程 CWD 解析），也不存在"绝对路径性能更好"的通行说法；句子把"必须是"与"表现更好"混在一起，疑为记忆杂讯。
4. [R] **"unp_dg" 符号（第 63 行）**：4.4BSD 代码中没有 `unp_dg` 这个符号（Unix 域实现位于 uipc_usrreq.c 的 uipc_usrreq/unp_send 等）。行为描述的方向（无拥塞控制、接收侧满则阻塞/EAGAIN、SO_SNDBUF 限制发送端排队量）大致正确，但该标识符疑为杜撰。
5. [R] **HTTP 部分的 1.0/1.1 边界（第 53–54 行）**：Via、Proxy-Authenticate/Authorization（及 407）、逐跳（hop-by-hop）首部均为 **HTTP/1.1（RFC 2068）**概念，RFC 1945 中不存在；"取 Last-Modified 的 10%"启发式是 RFC 2616 §13.9 的示例规则。笔记用"概念在此成形/这类经验规则"软化表述，但未区分书内实有内容与后世后见，读者易误认为 1.0/本书已含这些字段。（另：RFC 2068 发布于 1997-01，"1996–1999"的起点实为草案期。）
6. [R] **T/TCP 实现宿主（第 16 行）**："4.4BSD 中的 inpcb/tcpcb 扩展（tcp_cc 字段）"不精确：4.4BSD-Lite 发行版本身不含 T/TCP；Vol3 使用的参考实现是 Berkeley 衍生系统（BSD/OS 2.1，后进入 FreeBSD 2.x），CC 相关符号实为 tcpcb 内的 `tao_cc` 缓存与全局计数器 `tcp_ccgen`。"Berkeley 衍生"的大方向对，具体归属不确。

## 💡补充

1. [V] **HTTP/1.0 无 Host 头 → 虚拟主机困境**：笔记详述 1.0 时代性（keep-alive 非标准等）却通篇未提最关键的缺口——1.0 请求只有 URI 路径无主机名，一台 IP 只能服务一个主机名；HTTP/1.1 强制 Host 头才使名称虚拟主机与后来的 CDN 成为可能。建议在 HTTP 节补一句。
2. [V] **SCM_RIGHTS 的发送方关闭语义**：sendmsg 后发送进程立即 close 原描述符不影响接收方——内核为排队消息持有引用、在接收进程生成新描述符表项；反之接收方若从不 recvmsg，随消息排队的描述符会在其套接字关闭时被内核回收。"何时可以关"是描述符传递的头号使用坑，笔记只讲了 cmsg 对齐。
3. [V] **Linux 抽象命名空间**：sun_path 首字节为 '\0' 时是 abstract address——不落文件系统、无权限位/无残留、随最后一个套接字关闭消失；笔记讲了 POSIX 108 限制与"隐式 bind"，宜补这条 Linux 特有行为（Linux 判定地址长度按 struct 全长拷贝，与 POSIX strlen 语义有别，也是真实兼容性坑）。

## 结构与引用检查

- **六要素**：书籍元信息 / 全书结构脉络 / 核心知识提炼 / 对今天的启示 / 推荐精读章节 五节俱全；对照 07 号笔记（另有"与其他书目的关联"一节），本篇缺跨书关联小节（T/TCP↔TFO/QUIC、Unix 域↔UNP 卷1/卷2、HTTP↔04 号卷1 的关联其实都很现成）。属观察项，非硬缺陷。
- **[nn] 书号引用**：全文 0 处 [nn] 交叉引用，不存在越界（01–15）问题。整个 books/ 语料也几乎不用 [nn]（唯一 grep 命中实为 04 号里的 tcpdump 表达式 `tcp[13]`），故本篇缺 [nn] 不构成违规，仅记录。
- **元信息行乱码**：第 4 行"（ addons by Addison-Wesley，1996 年出版…"中 "addons by" 为明显残字/杂讯，应为"Addison-Wesley，1996 年出版"。另中文版权属存疑 [R]：经典三卷中译初版（约 2000 年）由机械工业出版社发行（卷3 胡谷雨等译），人民邮电出版社为后来再版，"由人邮引入"表述不确。
- **内部一致性**：除 ❌1 所述 TIME_WAIT 自相矛盾外，"31–37 章"与"第 34 章+"互相一致但与基准目录冲突（已入存疑 1）；四部分分段（1–14/15–24/25–30）内部自洽。
