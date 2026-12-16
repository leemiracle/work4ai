# 08 · homelab 网络技能族——五张"规划门+执行层"分层的家庭机房知识包

## 一、角色定位

`homelab-*` 五张卡是 ECC 独有技能里最大的同前缀实操家族（`wc -l` 实测共 1188 行）：homelab-network-setup 129 行、homelab-network-readiness 169 行、homelab-pihole-dns 274 行、homelab-vlan-segmentation 311 行、homelab-wireguard-vpn 305 行。frontmatter 全部标 `origin: community`（五文件 grep 实测），与 ito 族的 `origin: ECC` 形成来源对照——这是社区贡献知识被收编进 ECC 分发渠道的样本。家族还有五个不带前缀的近亲（cisco-ios-patterns/netmiko-ssh-automation/network-bgp-diagnostics/network-config-validation/network-interface-health，合计 865 行），在 See Also 里互相引用，构成"家庭机房+网工"双域。

五张卡的角色分层非常清楚：**readiness 是规划门，setup 是入门规划，pihole/vlan/wireguard 三张是执行知识**。readiness 第一段就自我限定（homelab-network-readiness/SKILL.md:12-14）："This is a planning and review skill. Do not turn it into copy-paste router, firewall, or VPN configuration unless the target platform, current topology, rollback path, console access, and maintenance window are all known"——五个前置条件不齐不准给命令。

## 二、内部结构

**网络拓扑与 IP 计划是全族共享的骨架**。setup 卡的五段式 IP 规划（homelab-network-setup/SKILL.md:54-67）：192.168.10/20/30/40/99 五个 /24（trusted/IoT/servers/guest/management），网关约定 .1、基础设施保留 .2-.49、动态 DHCP 池 .50-.240、备用 .241-.254；vlan 卡的 VLAN 设计模板（homelab-vlan-segmentation/SKILL.md:46-52）逐字复用同一套子网与网关。开篇还给出反直觉忠告：计划用 VPN 就别用 <内网地址>/24（setup:51-52，会与酒店/办公室/ISP 路由器冲突）。

- **homelab-network-setup**：角色分离图（:23-37，gateway/managed switch/AP/servers 五层）+ 网关选型表（:39-47，ISP 路由器/UniFi/OPNsense 或 pfSense/MikroTik/Linux router 五档）。两个递进示例（:98-115）：Beginner Upgrade（不动硬件先稳定）与 VLAN-Ready Plan（先买支持 VLAN 的设备但不启用）。
- **homelab-pihole-dns**：最厚的 DNS 专题。Docker 推荐安装（:45-66，compose 带 pinned tag 与 .env 密钥）与裸机安装（:77-103）；三种网络指向方式（:106-128，路由器 DHCP 下发/逐设备/接管 DHCP），其中次级 DNS 的取舍讲得很诚实（:112-114，留空=严格阻断，填公共 DNS=可用性换绕过）；blocklist 管理（:130-154）、cloudflared DoH 上游（:156-189）、本地 DNS 记录（:191-216）、排障命令（:218-238）。
- **homelab-vlan-segmentation**：三平台全覆盖——UniFi（:87-140）、pfSense/OPNsense（:142-205）、MikroTik RouterOS 七步命令序列（:207-259，bridge vlan-filtering 到 firewall filter）。防火墙规则顺序纪律是精华：:172 "Rules are processed top-to-bottom, first match wins"，:175 IoT→Pi-hole DNS 放行 "MUST come before the RFC1918 block rule"，:199-204 例外规则插位法（新例外插在 Rule 2 之前）。
- **homelab-wireguard-vpn**：服务端/客户端配置（:42-114）、split vs full tunnel 三态对比（:116-132，多子网 split 是"most common homelab use case" :129）、Python 密钥管理脚本（:134-181，generate_keypair/build_client_config/build_server_peer_block）、DDNS 两方案（:207-240，Cloudflare env 文件与 DuckDNS cron）。
- **homelab-network-readiness**：家族门卫。Required Inventory 八域表（:47-56，internet edge 到 recovery）、信任区默认策略表（:62-69）、八步变更序列（:125-138，快照→保留地址→建区不迁设备→单客户端验证→窄例外→低险组→VPN 最窄策略→归档）、审查清单（:140-150）与反模式（:152-163）。

## 三、外部连接

安装拓扑上家族是**裂开的**：manifests 三层清单 grep 实测，只有 network-readiness 与 network-setup 被 curate 进 `devops-infra` 模块（manifests/install-modules.json:665-679 的 paths 列表含两卡+三个 network-* 近亲），pihole/vlan/wireguard 三张厚卡在三份 manifest 里**零命中**——它们只能靠 addSyntheticSkillComponents 合成的单技能安装面触达（scripts/lib/install-manifests.js:151-185 给每个未覆盖的 skills/ 目录合成 `skill-<id>` 模块+:161 与 `skill:<id>` 组件，:281 处注入）。`full` profile 含 devops-infra（manifests/install-profiles.json:95），即 full 装机拿到的 homelab 知识只有两张规划卡，三张执行卡要单点安装——策展层与内容厚度倒挂。族内耦合与 ito 族一样是 prose 级：pihole:270-274、vlan:307-311、wireguard:301-305 三卡互列 Related Skills，readiness:165-169 指向 setup 与两个 network-* 近亲，图谱零边。

## 四、数据流

以一次真实迁移串起五卡：readiness 先收八域 inventory（拓扑/子网/管理面可达性/回滚手段），产出信任区计划与八步变更序列 → setup 补 IP 计划与设备选型 → vlan 卡按平台执行（VLAN 建好后立即加防火墙规则，:282-284 反模式警告"VLANs without firewall rules do not provide security"）→ pihole 卡部署 DNS（先保留地址再改 DHCP 选项，readiness:84-87 同款纪律）→ wireguard 卡最后叠加远程访问（readiness:105-121 的四模式表先决定 VPN 能到哪，再生成密钥开端口）。Pi-hole 的位置贯穿全族：vlan 卡 :63 与 :301 钉死放 Servers VLAN（192.168.30.x），pihole 本地记录示例同样用 <内网地址>（pihole:205），IoT 段只放行到它的 53 端口（vlan:80）。

## 五、设计决策

- **BAD/GOOD 反模式是共享文体**：五卡都有 Anti-Patterns 节，全部写成成对句式（如 wireguard:272-288 六对，pihole:243-258 四对），把"为什么错"压缩进注释——技能卡的教训沉淀格式。
- **安全卫生内嵌到命令级**：pihole 卡要求 pinned release tag 拒用 latest（:68-70）、web 密码走 .env+chmod 600 且不入 git（:72-73）、安装脚本先 less 审后跑（:90-93）、cloudflared 二进制校验 checksum（:163-166）；wireguard 卡私钥 umask 077（:50）、 scoped iptables 规则拒绝 blanket FORWARD ACCEPT（:61-67 注释+反模式 :287-288）。
- **维护窗口与逐步验证的默认值**：vlan 开篇（:12-14）与 wireguard 开篇（:12-14）都要求 maintenance window + 每步后验证；readiness 的"Move one test client and validate"（:132-133）把灰度发布思维搬进了家庭机房。
- **两处口径漂移值得批评**：①本地域名不一致——setup:69-70 按 RFC 8375 推荐 `home.arpa`，pihole 卡却全程用 `.home.lan` 示例（:19/:193/:204-207），其自注（:195-198）承认 `.home.arpa` 才是标准、Best Practices（:267）又写"Set `home.lan` as your local domain"，同卡自相矛盾；②wireguard 卡的示例拓扑是 <内网地址>/24 扁平网（:34/:105/:110）——恰是 setup:51 明令避开的前缀，VLAN 化场景只在 :129-131 补了一段。读的时候要带着 setup 卡的 IP 纪律去矫正三张执行卡的示例。

## 六、新人提示

研究这个家族按"readiness → setup → 三张执行卡"顺序读最快；想要可运行的参照系，直接抄 vlan:46-52 的五段式 IP 表+pihole:45-66 的 compose+wireguard:55-78 的服务端配置就能拼出一套标准 homelab。三个提醒：①示例 IP 三套并存（192.168.3.x 扁平/pihole 安装用、192.168.1.x wireguard 用、192.168.10-99.x 规划用），别混抄，以规划版为准；②想装齐五卡要靠单技能合成组件逐个点名，devops-infra 模块只带两张规划卡（install-modules.json:673-674）；③五卡的"近亲"network-config-validation/network-interface-health 在 See Also 反复出现（setup:128-129、readiness:168-169），做网工场景时与 cisco-ios-patterns、netmiko-ssh-automation 一起构成第二梯队。
