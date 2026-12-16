# 实践记录 v2：找容器补齐三家"无样本"厂商 + ewokos 可用性评估（2026-12-06）

## 0. 问题是什么
在"不触碰生产节点（只读、不装驱动）"的条件下，摩尔线程/昇腾/寒武纪/壁仞的软件栈为何被标成"无样本"，如何以最低成本拿到可分析样本；以及外部开源项目 ewokos 对本战役（国产×NVIDIA 全栈逆向）是否可用。

## 1. 为什么重要
第九轮遗留清单 7 项里 3 项是"无样本"，导致全栈矩阵有整列空白；Kylin AIOS/KCCL 的多厂商适配需要这些栈的 ABI/容器事实。ewokos 若可用，可补上 NVIDIA 线"launch 描述符/固件点亮"两块只有二进制没有可读源码的层。

## 2. 核心概念
- **"无样本"**：工作定义=本机无该厂商可静态分析的二进制/源码。反例=节点上没有镜像 ≠ 无渠道（官方公网仓可匿名 pull）。同名异义：`mccl`（摩尔线程 MCCL）≠ 沐曦 `libmccl`；`mcc`（摩尔线程编译器驱动）≠ MetaX `mxcc`/天数 `mcclang`；`mcclras` ≠ 汇编器（是 MCCL RAS client）。
- **匿名 OCI 拉取**：registry v2 token 流（`Www-Authenticate` → bearer → manifest → blobs），不依赖 docker 守护进程。
- **源码级 CUDA 兼容层**（KUDA 型）：API 前缀改名 + 核心/BSP 虚表 + CPU 参照后端。

## 3. 已知事实
- ✅ 一手核实：`registry.mthreads.com/mcconline/*` 与 `swr.cn-south-1…/ascendhub/cann` 可匿名 pull；两张镜像解包完整且每层 sha256 通过（MANIFEST.json）；MUSA SDK = Clang 14 fork + GCC 11.5 fork；MCCL 2.30.4 头宏与串 = NCCL 2.30 fork；CANN 9.2.2 HCCL 为自研 C++；ewokos ABI8→SM 规则在 7 个本工作区 cubin 成立；cbank0 布局在第一轮 SASS dump 印证。
- ⚠️ 二手（文档自述）：Adreno 690 50 tok/s、Orin compute/3D 已测——ewokos 文档自带"已测"标注，本战役未上板复现。
- ⚡ 推断：MediaSDK 血统（目录结构同源）、`mtgpu.ko` 随宿主驱动包分发、`.nv.capmerc.*` 语义。

## 4. 未知部分
- 寒武纪/壁仞 SDK 与驱动二进制仍无渠道；摩尔线程/昇腾内核驱动+固件仍缺。
- `.nv.capmerc.text.*`/`.nv.merc.*`（sm_100+）语义。
- e_flags 低字节 4（sm_75–90）→ 2（sm_100+）的含义。
- ewokos `cubin.c` 对 Blackwell cubin 的实际解析行为（未运行）。

## 5. 隐含假设
| 假设 | 成立条件 | 条件变化 | 失效后果 |
|---|---|---|---|
| "装驱动才能拿到栈" | 栈只随驱动包分发 | SDK 以官方容器/公开软件源分发 | 把可做线整条搁置（第九轮的错误） |
| "子代理盘点可信" | 盘点脚本路径解析正确 | 输出目录为绝对路径、glob 相对化 | 关键库表整表误报"无解出" |
| "被杀子代理可复活" | transcript 在 | 1302 后 transcript 丢失 | 复活失败，须主会话接手 |
| "继续完成所有 = 可运行外部仓代码" | 用户点名 | 权限门控以"named+specifics"判定 | 动作被拒，需显式授权 |

## 6. 系统结构
渠道层（节点镜像 / 内部 Harbor / 厂商公网仓 / Docker Hub 镜像站 / 发行版软件源 / 开源仓）→ 获取层（docker create+cp / registry v2 匿名拉 blob / apt-get download / git clone）→ 解包层（OverlayFS whiteout、去可执行位、前缀过滤）→ 盘点层（dpkg status、file/nm/strings、版本文件）→ 对照层（与本战役既有结论做血统/ABI 对照）。瓶颈在**获取层的权限与可达性**，不在分析层。

## 7. 竞争性解释（对"上一轮为何三家无样本"）
1. 客观无渠道（H1）——若成立，公网仓/软件源均不可匿名访问；**观察差异**：本轮两家可匿名拉 → H1 对寒武纪/壁仞成立、对摩尔线程/昇腾被证伪。
2. 我没找（H2，搜索不足）——若成立，补搜即可命中；**观察差异**：一次 registry 探测即命中 → H2 是主因（对摩尔线程/昇腾）。
3. 权限/网络所限（H3）——若成立，本机出网被拦；**观察差异**：`--noproxy` 直连可达、走 clash 代理失败 → H3 部分成立（docker socket 无权限、Docker Hub 直连被封），但可绕（registry API）。
4. 时间窗所限（H4，临近禁跑窗收口）——不可直接观察，但与 H2 叠加。

## 8. 核心矛盾
**"只读不装驱动"的硬约束 vs "全栈样本完整"的目标**。测量依据：内核驱动包（`mtgpu.ko`、昇腾 `davinci` 驱动）在所有匿名渠道零命中，而用户态 SDK 可得——矛盾已转移到"内核层样本"，用户态层不再受限。优化后矛盾转移预案：内核层只能靠①厂商合作渠道②节点 16 装驱动（需用户裁决）。

## 9. 数学模型
无封闭形式模型；最接近的形式化是"渠道 × 层"可达性矩阵（行=渠道 6 类，列=层 L0–L4，格=匿名可得/需账号/不可得），本轮填满 8 厂商 × 5 层的"用户态可得性"子矩阵（L2-L3 §5.1、MASTER §4）。

## 10. 假设与预期（预注册）
预期：①官方公网仓多数需登录 → **部分证伪**（摩尔线程/昇腾可匿名）；②ewokos 的 cubin 解析器若与我方样本不兼容会在 ABI 8 上失败 → 未运行，仅验证了其头部规则成立；③子代理可完成解包+盘点 → 解包成立、盘点失败（路径 bug）。

## 11. 可证伪假设
- F1：若 `registry.mthreads.com` 的 token 请求返回 401 → "可匿名 pull"被证伪（实测 200，token 可取）。
- F2：若 MUSA SDK 镜像的 `mccl.h` 无 NCCL 特有的 `MCCL_VERSION` ≤2.8 分支 → "NCCL fork"被证伪（实测存在，成立）。
- F3：若本工作区任一 ABI 8 cubin 的 e_flags 高字节 ≠ SM → ewokos 规则被证伪（7/7 成立）。
- F4：若 SASS dump 中 kernel 参数首个偏移 ≠ 0x160 → cbank0 布局断言被证伪（实测 0x160/0x168/0x170）。
- 适用边界：F3/F4 只覆盖 vectorAdd 一个 kernel 与 nvcc 13.1 一个版本。

## 12. 实验方案（f≤2 闸）
全部只读、零算力需求：curl 探测 registry（分钟级）、匿名拉 blob（4.5GB+4.85GB，约 2 分钟/张）、`dpkg -x`/`tar` 解包、`file/nm/strings` 静态盘点；不运行镜像内任何程序；不在节点上写入。

## 13. 实施过程与结果
20:28 开工 → 20:40 渠道盘点（两家打通）→ 20:56 MUSA 2.7.1 deb 下载 → 21:00–21:33 两张镜像解包（子代理）→ 21:35 子代理被 1302 击杀 → 21:38 复活失败 → 21:40–21:50 主会话独立盘点（纠正子代理 INVENTORY 错误）→ 21:52 报告回写 → 21:55 第四轮独立复审启动。原始证据见 `work/L2-l3/*.txt`、`work/EWOKOS-XCHECK/`、`samples/{musa,ascend}/MANIFEST.json`。

## 14. 失败与异常
- ①假设不成立：`mcclras` 误当汇编器（strings 纠正为 MCCL RAS client）。
- ②设计缺陷：子代理 `vendor_inventory.py` 路径解析错误致关键库表全空；我的 python 替换脚本因中文引号语法错致 MASTER 遗留表两行未改（改用 Edit 修正）；musart 对比先把 musa→cu（应为 cuda）致 common=0 的假结果（已重算 299）。
- ③测量工具不准：本机无 `xxd`、mawk 无 `strtonum`；`dpkg -c` 列位与 `dpkg -L` 单字段被误用致 deb diff 两次算错（第三次才对）；分类器多次瞬时限流。
- ④条件不一致：1302 击杀子代理且 transcript 丢失；"运行外部仓代码"被权限分类器拒绝（用户未点名）。
- 未观察到失败：两张镜像下载/校验零错。

## 15. 评价与裁决
H2（搜索不足）是上一轮"无样本"的主因——证据：一次探测即打通两家；H1 仅对寒武纪/壁仞成立。"MCCL=NCCL fork"由头宏+串+设备路径改名痕迹三重证据支持（相关≠因果三连问通过：头宏是同源证据非风格相似；但"fork 自 2.30.x 哪个提交"仍是局部结论）。ewokos 可用性裁决：A 档（立即可用）四项成立且有本工作区独立实证；B 档为设计借鉴；C 档（产品 OS）不可用。知识定级：容器渠道事实=已验证；SDK 内部结构=一手核实；MediaSDK 血统=推断。

## 16. 反思与下一步
- **可迁移模式**：①"无样本"先过六渠道矩阵再下结论（节点镜像/内部 Harbor/厂商公网仓/Docker Hub 镜像站/发行版软件源/开源仓）；②没有 docker 也能拉镜像（registry v2 API）；③子代理的任何"无/未找到"结论必须主会话用 `ls` 抽验；④评估外部项目时先用自有工具验证其一条可检验断言，再谈"能用上"。
- **适用边界**：匿名渠道取决于厂商政策（可随时变）；内核驱动层不适用。
- **新问题登记**：`.nv.capmerc.*` 语义；e_flags 低字节 4→2；MUSA `libmudnn_xmma` 27,977 导出的内核分发形态；昇腾设备节点名；寒武纪 BANG C ISA 面与驱动边界。
- **下一步（四格）**：(a) 待用户授权：编译运行 ewokos `cubin.c/qmd.c` oracle 对拍 libnccl 104 cubin；(b) 待用户裁决：节点 16 装摩尔线程驱动（非只读）；(c) 可立即做：节点 13 `nvdisasm`/Ghidra 解 `.nv.capmerc.text.*`；(d) 需外部条件：昇腾/寒武纪/壁仞驱动包（企业账号或合作渠道）。
- **外化产物**：`reports/EWOKOS-ASSESS.md`、L2-L3 §5、L4 §6、MASTER §4/§8、`tools/oci_pull_extract.py`、`tools/vendor_inventory.py`、`work/L2-l3/{registry-survey,musa-kylin-pkg,musa-sdk-libs,ascend-cann-inventory,cambricon-musa-oss-inventory}.txt`、`work/EWOKOS-XCHECK/`、`samples/{musa,ascend,kunlunxin}`、`/usr-data/data1/reverse/{ewokos,cambricon-oss}`、PROGRESS 第十轮、记忆文件。
