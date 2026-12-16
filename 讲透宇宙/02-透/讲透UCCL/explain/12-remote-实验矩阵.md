# 12 · scripts/remote：真机实验矩阵——13 个脚本四条线

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7）。**勘误**：旧版称"共 14 脚本"——实测为 **13 个 .sh**（algosweep/deploy/kernel_smoke/mixed/mixed22/mixed4/model_zoo/modelzoo_sweep/path3_sweep/regress-m0/tp_cross/vllm_arms/vllm_xnode）。图谱 L14 层主力。

## 1. 角色定位

一句话：**scripts/remote/ 是 UCCL 全部真机主张的剧本集**——每个脚本钉死一次实验的完整编排（同步→构建→预检→端口卫生→env 注入→收割），踩过的坑以带日期的"钉版注释"固化在头部。四条线：

| 线 | 脚本 | 验证的问题 |
|---|---|---|
| 部署回归 | deploy.sh / regress-m0.sh | 单栈单节点构建+对拍 |
| 混合域编排 | mixed.sh / mixed4.sh / mixed22.sh | 1+1 / 3+1 / （名义 2+1+1） |
| 扫描矩阵 | path3_sweep / modelzoo_sweep / algosweep / model_zoo | 三路径 / GD-QPS×2D / ALGO×PROTO / 动物园 |
| 接管端到端 | tp_cross / vllm_arms / vllm_xnode / kernel_smoke | torch 跨厂商 TP / vLLM 三 arm / vLLM 跨节点 / kernel 构建 |

实验床：.14（天数 ts）、.15（沐曦 mx）、.11（NV，K8s）、.18（海光 hg）。

## 2. 内部结构

**deploy.sh（72 行）**五步：rsync 带 --delete（L14）；`rm -rf /tmp/uccl-r` 后全新 cmake 配置构建（L17——对照后文 algosweep 前提）；L1 测试循环；四厂商 SMI 选空闲卡 inline heredoc（L24-63：nv 走 nvidia-smi CSV、ts 按设备节点取卡 0、mx 解析 mx-smi 双行表、hg 解析 rocm-smi 列 6/7）；全忙跳过 GPU 步（L64-65）；末步 compare_origin 对拍（L70）。**regress-m0.sh（31 行）**：头部"⚠️ 须用户显式点头"（L2）；用 /tmp/uccl-build/host-release 本地树布局（L18）；M0 只真跑 world=1（L29）。

**mixed.sh（46 行）**——最小混合域。**任务书点名的"连发 KV 29520 残留互踩已修"**在 L19-27：注释钉版"残留 mixed_run（缓慢退出的 KV server）会打死新一轮 bind 29520——lstm 轮连环 AR 失败/值错、KV bind Address already in use"；修复=双节点 `pkill -9 -x mixed_run`（L21-23，-x 防自匹配）+ `ss -tln` 15 秒轮询等释放（L24-27）。runRank（L31-40）注入 provider 三元组+COMM_ID+XPLANE+GD 透传。**mixed4.sh（43 行）**：3+1 拓扑；L5 端口钉版"29521 被 DROP→connect 挂 ~2min×1001 重试=永挂"；rank0 先起 2 秒（KV 属主时序，L34/L38）。**mixed22.sh（51 行）——本篇最重要勘误**：L2 注释宣称"2+1+1 三域三栈、三厂商同场史上首次"，但 runRank（L43-47）只有 .14×2 + **.11×2**，C(.15 沐曦) 从未参与；L51 读 C 节点 r3.log 必空。L3 注释自解"双卡全闲时可改回 2+2"——现网就是 2+2 版、头部注释未同步。**引用必须按 2+2 双域双栈口径**。另 L6-8 钉版 .11 K8s 坑。

**path3_sweep.sh（199 行）**：三路径对照（tcp/ibv/gd，L4-9）。纪律三件套：占用硬闸（L57-63，余量<1536MiB 或 util>50% 记 blocked exit 3）；每 rep 独立进程对取中位；双端过值校验才 ok（L125）。卫生步 L102-104 与 mixed.sh 同款。汇总段（L147-198）α/B 拟合——α=固定开销、B=渐近带宽。**modelzoo_sweep.sh（217 行）**：四臂 gdbase/gdqps2/d2tcp/d2ibv（L5-8；GD 与 2D 互斥）。特色是 2D 确认跑（L110-126）：MIXED_DEBUG=1+cnn 最小日程+1 iter，grep "mixdbg 2D" 与回退计数进 raw——防 2D 臂静默回退还报数。**algosweep.sh（88 行）**：天数 ALGO×PROTO×尺寸 63 组。**任务书点名的"deploy-aligosweep 前提勘误"**：L42 rsync 无 --delete + L43 只 find-touch 后 `cmake --build /tmp/uccl-r` 增量、**无配置步**——前提是 /tmp/uccl-r 已配置存在（先跑过 deploy/mixed/path3），被清则直接挂，**新节点必须先 deploy.sh**。另两钉版：占用闸选双卡（L30-35，需真实跨卡 P2P）；空 env 串被原厂判非法（L48-50）。**model_zoo.sh（130 行）**：四 phase（L123-130）。prep 探测 kccl-lab 容器挂载并拷入 corex 库（L44-52）；shapes 容器内 dump 梯度形状三跳回本地仓（L59-71）；zoo 加载姿势钉版（L80-83）：LD_LIBRARY_PATH 污染加载器致 _ctypes 崩→必须 LD_PRELOAD，corex NCCL 需双挂 libcuda+libixml。

**tp_cross.sh（87 行）**：torch 跨厂商 TP（.14 rank0 × .11 rank1）。端口钉版（L5-6）：TCPStore=11430 / KV=18515（29520 留给 mixed_run）。两大配方：find-touch 强制重建（L26/L28，rsync 保留 mtime 骗过增量构建）；**LD_PRELOAD 指真实文件**（L21-24：构建树 libuccl.so.0 是绝对路径 symlink，挂进容器链断→preload 被静默忽略→掉回真 nccl——其临时端口被 .14 白名单 REJECT，反向实证固定端口设计）。rank0 文件级接管五步（L51-58：cp 原厂→cp libuccl→patchelf --add-needed→--set-soname→ln 顶替）；rank1 加 /dev/infiniband 挂载与 NCCL_IB_DISABLE=1（L61-63，无 IB 容器内 NV nccl init 段错误实证）。**vllm_arms.sh（107 行）**：三 arm。**ucclreal（L29-67）是 2026-11-12 勘误产物**：注释直书"旧 uccl arm 是 LD_PRELOAD 单挂=假接管（corex torch 走 ixccl*/dlopen，preload 拦不住——开销≈0/指纹同 native）"；真接管=文件替换+patchelf+preload 三件套，临时容器随停随清（kccl 残留 6 天之鉴，L33）。90×5s 健康轮询+死亡吐日志（L60-64）；L8-9 钉公平口径：vLLM pynccl 用 dlopen+dlsym 绕过 preload——两库接管面相同。**vllm_xnode.sh（77 行）**：vLLM 跨节点 TP（ray head .14 × worker .11）。端口全钉版（L4-6：GCS=11430/obj-mgr=20003+20004/KV=18515 独占）；python 补丁版差用 MATCH_LEVEL=minor 化解（L7）；SETUP_A/SETUP_B 内联接管配方（L16-33，"export 必须单行多赋值"）。**kernel_smoke.sh（27 行）**：天数首栈五坑配方（-x ivcore/wrapper 头在 lib64/kylin gcc triple/cmath constexpr/链接也要 gcc-install-dir）；nm -D 验收（L25）。GD 前置件。

## 3. 外部连接

- **消费仓内二进制**：tests/mixed_run（mixed 家族与 sweep 执行体）、compare_origin（deploy 对拍）、tools/uccl_info（deploy L68）、tests/models/{model_zoo_ddp,tp_cross}.py——图谱 L14→L13 及 tests 边。
- **产物落点**：infra-analysis/measured/{algosweep,path3,modelzoo2}/——BASELINES 与论文数据源。
- **脚本互引**：model_zoo 调 mixed.sh/mixed4.sh（L106-117）；path3/modelzoo 互抄卫生步与 pick_gpu；vllm 两脚本引 tp_cross 配方。
- **环境依赖**：ssh root 免密、rsync、远端 cmake、四家 SMI、docker、patchelf（.14 从 kccl-lab 拷）。

## 4. 数据流

以"复测 GD 多 QP 增益"为例：kernel_smoke.sh 备 KLIB → `UCCL_GD_EXTRA="UCCL_GD_QPS=4" bash scripts/remote/path3_sweep.sh 64,16777216 3` → [1] 双端 SMI 快照选卡（硬闸不过 exit 3）→ [2] rsync+构建+KLIB 验证 → [3] 每尺寸×3 路径×3 rep：卫生步→双端 runRank 并发（gd 臂自动加 UCCL_GD=1+KERNEL_LIB）→ scp 日志→内联 python 解析 "op":"AR"、ms_gate=max(msA,msB) 记 busbw → [4] 中位表+α/B 拟合。54 个数据点连同失败明细全落 jsonl。

## 5. 设计决策

- **每脚本自带全编排**：可复现单元是脚本本身——换人重跑同口径；代价是每次 rsync+构建，换远端状态永远新鲜。
- **占用硬闸+blocked 记录而非排队**：实验床共享（.14 曾被 vLLM 占 85%），负结果进 jsonl 保成功率分母诚实。
- **端口固定而非临时**：.14 白名单稀缺；真 nccl 临时端口被 REJECT（tp_cross L23）反向实证。
- **卫生步注释互认不抽公共库**：bash source 放大 quoting 复杂度，"XX 同款"复制更稳。
- **假接管三件套标准化**：从 tp_cross 固化，"LD_PRELOAD 单挂"作为反例写进注释防退化。
- **负结果一等公民**：单端失败/回退计数全进 raw，ok 判据要双端过校验。

## 6. 新人提示

- **上手顺序**：deploy.sh → mixed.sh → path3_sweep（纪律最全的 sweep 模板）→ 接管线三件套。每个脚本先读头 10 行——钉版坑密度最高。
- **坑 1（任务书点名）**：mixed.sh 连发前让 L21-27 卫生步跑完；绕过脚本手起 mixed_run，残留 KV server 会打死下轮 bind 29520——症状是"AR 失败/值错"而非端口报错。
- **坑 2（任务书点名）**：algosweep 不自足——增量构建前提 /tmp/uccl-r 已配置；新节点先 deploy.sh。
- **坑 3**：mixed22.sh 注释与代码矛盾——现网 2+2 双域双栈，别引用它证明"三厂商同场"。
- **坑 4**：接管 preload 必须指真实文件（libuccl.so.0.1.0）——symlink 链断时 preload 被静默忽略、假接管照跑；验真 grep /proc/<pid>/maps 或看 18515/29520 监听。
- **坑 5**：rsync 除 deploy 外不带 --delete——远端累积已删文件。
- **纪律**：.11 是 K8s 节点（store 全在 .14 侧）；跑前占用快照硬要求；新节点实验需用户点头。
