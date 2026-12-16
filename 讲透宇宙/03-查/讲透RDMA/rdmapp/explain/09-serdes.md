# 09 · serdes——SFINAE 序列化：大端线格式的 11 个函数如何撑起 QP 交换与 MR 句柄传递

> 文件：`include/rdmapp/detail/serdes.h`（62 行，header-only，无对应 .cc）。消费者：`qp::serialize`/`deserialized_qp::deserialize`（QP 建链线格式）与 `local_mr::serialize`/`remote_mr::deserialize`（MR 句柄交换）。

## ① 角色定位

RDMA 两端要交换的东西全是裸数值：建链要换 lid/qpn/psn/gid（QP 描述），单边操作要换 addr/length/rkey（MR 句柄）。这些数值一旦进 TCP 字节流，字节序就是契约——本机小端、对端可能是大端，不统一即乱码。serdes.h 是全库唯一的线格式底座：**11 个 inline 函数——6 个字节序转换 helper（serdes.h:14-24）+ 5 个 SFINAE 模板（26-60 行）**——把"整数转大端、GID 原样、指针当 64 位整数"三条规则编译期分派干净。

任务书与图谱口径甄别：制作期说法"六个 enable_if serialize/deserialize 合并两节点"——**实际是 5 个 enable_if 模板**（serialize 2 个：整型 26-31、gid 33-37；deserialize 3 个：整型 39-45、void* 47-53、gid 55-60），加 6 个非模板 helper 共 11 个函数；图谱将其合并为 `function:...serdes.h:serialize`/`deserialize` 两节点（summary 分别写"两个/三个 SFINAE 特化重载"，与源码数目一致）。这组 SFINAE 同时是 ONBOARDING 勘误钉过的 tree-sitter 第三类盲区（协程帧/模板特化/SFINAE）的手补实证之一。

## ② 内部结构

**第一层：字节序 helper（14-24 行）**。六个 `static inline` 重载——`ntoh` 三件（uint16/32/64 → `be16toh/be32toh/be64toh`）+ `hton` 三件（→ `htobe16/32/64`），全部转发 `<endian.h>` 的 glibc 扩展而非 `<arpa/inet.h>` 的 ntohs/htonl。差异在覆盖面：arpa/inet 只有 16/32 位，64 位指针序列化必须用 endian.h 家族。函数名沿用网络序习惯（hton=host-to-network），语义即 host↔big-endian。

**第二层：SFINAE 模板（26-60 行）**，两组四型：

- `serialize<T, It>` 整型版（26-31 行）：`enable_if<is_integral<T>>`，先 `hton` 转大端（29 行）再 `std::copy_n` 以字节流写入输出迭代器（30 行）。**输出迭代器只写不推**——`It &it` 按引用传入但 copy_n 内部自增，调用方通常给 `back_inserter`（qp.cc:67/mr.cc:44），无需手动推进。
- `serialize<T, It>` gid 版（33-37 行）：`enable_if<is_same<T, union ibv_gid>>`，16 字节**原样直拷**（36 行）——GID 全球标识符本身按网络序存储（RoCE v2 下内嵌 IPv6 地址），再转一次字节序反而破坏。
- `deserialize<It, T>` 整型版（39-45 行）：copy_n 读入 + **手动 `it += sizeof(T)` 推进**（43 行）+ `ntoh` 转回（44 行）。
- `deserialize<It, T>` void* 版（47-53 行）：按 8 字节读入指针内存，再"假装它是 uint64_t"做 ntoh（52 行 `reinterpret_cast<void*>(ntoh(reinterpret_cast<uint64_t>(value)))`）——指针在两台机器间当然是无效地址，传的是**数值**，对端把它当远端 MR 的 remote_addr 用（RDMA 单边操作的妙处：远端地址本来就是"供本端 HCA 填 WR 的数值"）。
- `deserialize<It, T>` gid 版（55-60 行）：直拷 16 字节。

**serialize 侧没有 void* 重载**——这是刻意的**不对称设计**：序列化指针时由调用方显式转型担责（mr.cc:45 `serialize(reinterpret_cast<uint64_t>(mr_->addr), it)`），反序列化侧才提供 `void*` 便捷重载（mr.h:169 直接喂 `remote_mr.addr_`）。写侧转型是一个"我知道我在传指针数值"的显式声明。

## ③ 外部连接

四个消费者、两条线格式（字段序=线上字节序，两侧严格镜像）：

**QP 线格式（30 字节定长头 + 变长 user_data）**：
- 写侧 `qp::serialize()`（qp.cc:65-75）：lid→qp_num→sq_psn→user_data_size(uint32)→gid 五连 serialize（68-72 行），user_data 裸 copy 追加（73 行）。`kSerializedSize = 2+3×4+16 = 30`（qp.h:26-27）。
- 读侧 `deserialized_qp::deserialize`（qp.h:34-42）：同序五连 deserialize。
- 载体：examples 侧 qp_transmission.cc——`send_qp` 循环发送（7-21 行），`recv_qp` 两段式（23-60 行：先收满 30 字节头，user_data_size>0 再收第二段，44-57 行）。05 篇详析过协议。

**MR 线格式（20 字节定长）**：
- 写侧 `local_mr::serialize()`（mr.cc:42-49）：addr 转型 uint64→length(size_t)→rkey(uint32)。`kSerializedSize = 8+8+4 = 20`（mr.h:118-119）。
- 读侧 `remote_mr::deserialize`（mr.h:167-173）：void*→size_t→uint32_t 三连。
- 载体：helloworld 服务端先 reg_mr 再 send 序列化句柄（helloworld.cc:27-33），客户端 recv 20 字节 deserialize 后直接 `qp->read(remote_mr, ...)`（85 行）——**RDMA 单边操作的引导协议**全靠这 20 字节。

依赖方向：serdes.h 只依赖标准头（algorithm/cstdint/endian.h/netinet/in.h/type_traits）+ `<infiniband/verbs.h>`（仅为 `union ibv_gid`），无任何库内依赖——图谱 L04 底座的干净叶子。

## ④ 数据流：一个 uint32_t 的一生（qp_num 为例）

```
服务端 qp::serialize (qp.cc:69)                客户端 deserialized_qp::deserialize (qp.h:37)
qp_num = 0x00003039 (本机小端内存 39 30 00 00)
  │ serialize<uint32_t>(qp_num, it)
  │   nvalue = hton(0x3039) ──► 0x00003039 大端    serdes.h:29
  │   copy_n(&nvalue, 4, it) ──► 字节流 00 00 30 39  serdes.h:30
  ▼                                                （TCP 字节流，全大端契约）
                                              deserialize<uint32_t>(it, qp_num)
                                                copy_n(it,4,&value)   serdes.h:42
                                                it += 4               serdes.h:43
                                                value = ntoh(value) ──► 0x3039  serdes.h:44
                                              → rtr(dest_qp_num=0x3039, ...)     qp.cc:133
```

GID 旁路直拷：serialize gid（33-37）与 deserialize gid（55-60）都不过 hton/ntoh——两端拿到的 16 字节与网卡查询出的原值逐位一致（device.cc:86 `ibv_query_gid` 的原产物），qp.cc:138 直接填进 `ah_attr.grh.dgid`。

## ⑤ 设计决策

1. **SFINAE 而非重载/继承体系**：整型家族（uint16/32/64/size_t……）用一个 `is_integral` 模板全覆盖，gid/void* 用 `is_same` 精确点名。C++20 仓里其实可用 concepts 约束（`requires std::integral<T>`）写得更直白——serdes.h 保留 enable_if 是与 C++20 过渡期的和解：gcc-10（CI 强制，build.yml:20-22）的 concepts 支持尚有边角，enable_if 最保守。
2. **迭代器协议而非缓冲区指针**：serialize 吃输出迭代器（back_inserter 自动扩容）、deserialize 吃输入迭代器并**按引用推进**——`It &it` 使"连发五连 deserialize"无需调用方算偏移（qp.h:36-40 连续调用、迭代器自动前移）。对照典型的 `memcpy(buf+off, ...)` 式序列化，这里把偏移管理内化进了类型系统。
3. **大端即契约**：选网络字节序做线格式与 TCP 语义一致（QP 交换本来就跑 TCP 上）；两端同为 x86 小端时字节序转换是"白做的两次反转"，但正确性优先于两次 rev 指令的纳秒——且这是**可移植性的保险**：换 PPC/ARM BE 部署无须改一行。
4. **指针当数值传，不做"两端地址映射"**：remote_mr 的 addr 是对端进程的虚拟地址，本端只把它填进 WR 的 remote_addr（qp.cc:308）交给 HCA。有人会想在 serdes 里做句柄表/偏移映射（类似分布式共享内存的 FRMR 方案），本库选择直传——RC 连接的 MR 绑定期内该地址恒有效，直传最简。
5. **`reinterpret_cast<uint8_t*>(&nvalue)` 的严格别名边界**（30/36/42 行）：以字节指针访问 T 对象在 C++ 对象模型下是通行的 type-punning 手法（char 家族别名豁免），实践中无问题；极端洁净派可换 `std::byte`/`memcpy`，此处从简不追。

## ⑥ 新人提示

- **加新字段先对齐两侧顺序**：线格式是"位置即语义"——deserialize 的调用顺序（qp.h:36-40）必须与 serialize（qp.cc:68-72）逐字段镜像。改一处忘另一端，30 字节头错位，对端 gid 读到的是 psn 的字节，建链静默失败在 rtr。
- **user_data_size 先行是两段式的前提**：header 里 user_data_size 在 gid **之前**（qp.h:28-32，序列化在 qp.cc:71）——recv_qp 反序列化整个头后才知道第二段多长（qp_transmission.cc:36-42）。给线格式加变长字段时，长度字段必须在定长头里。
- **别对 float/double 用它**：`is_integral` 不含浮点，`serialize(0.5, it)` 编译不过（enable_if 落空无候选）——这是特性不是缺陷，RDMA 元数据交换没有浮点需求；真要传请转定比特宽整数。
- **enum 也过不了 is_integral**（C++ 起 unscoped enum 可隐转整型但 `is_integral<Enum>` 为 false）——verbs 的枚举要显式 cast 成 uint32_t 再 serialize。
- **20 字节 MR 句柄是单边操作的"钥匙"**：拿到对端 (addr, length, rkey) 即可 read/write/atomic（helloworld.cc:85-104 全套演示）。这把钥匙没有权限衰减——对端 reg_mr 给了什么 access flags（pd.h:49-52 默认四项全开）你就能干什么，敏感内存别全开注册。
