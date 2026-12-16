# ECC 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列（完整配方+为什么 9/10+落点）。
> 素材源：CAPABILITY.md 25 条底账（全部锚证 2026-11-20 现场回源码核实）。

## 9/10 直列

### 1. 状态推导不存储（源自 a3）
- **完整配方**：状态不落盘，每次从事实源确定性重算——①定义封闭状态集（Object.freeze）；②每态绑定事实判据写进注释当行为契约（dirty="never auto-GC"、stale="salvage candidate, never a blind delete"）；③分类器按成本升序排决策序（便宜的布尔判据在前，时间判据在后）；④时间与阈值全部参数注入（{staleThresholdMs, nowMs}）让测试零等待；⑤幂等：同 facts 必得同态。ECC 双实例：worktree 八态（git facts）与 install 九态（文件系统 facts）同哲学回响。
- **为什么 9/10**：一句话可执行（"状态是推导的投影，不是第二真相源"）、双子系统实证、杜绝一整类"存的状态与事实漂移"bug；参数注入模式让状态机测试成本趋零。
- **落点**：武器库卡（agent/harness 状态设计首则）；understand 流水线 explain 写手读 state 机类文件时的判读框架。

### 2. canonical 归一层（源自 a5）
- **完整配方**：多源同义配置对账四件——①每源一个薄 reader（只管读出原生结构）；②归一层 normalize 到版本化规范形（`<ns>.<域>.v1`，schema version 常量开头）；③signature 组合键去重（transport+command+args+url——同一实体在多源写法撞出同一键）；④敏感字段在归一层统一脱敏。铁律：**读取归一而非写入统一**——不改写任何源的原生配置。ECC 三实例：mcp-inventory（ecc.mcp.v1）/session-adapters（ecc.session.v1 双版本）/platform-audit（ecc.platform-audit.v1）。
- **为什么 9/10**：跨 harness/跨系统对账是 agent 工程日常（MCP 目录/会话记录/工具清单），配方三实例同仓验证；版本化规范形让归一层自身可演化（v1→v2 不破消费方）。
- **落点**：skill 候选——并入 agent-development 或新建"多源配置归一"卡；用户 fleet 的多 harness 实验直接可用。

### 3. 跨仓 skills 差集对账算法（源自 c2）
- **完整配方**：python 五步——①os.listdir 取两仓全集（**ls 有隐藏目录盲区，必须 os.listdir**）；②集合交/差；③ignore 清单逐条验证存在性（listed-but-missing 应为空，非空=清单过期）；④保留数=全集−清单−非技能隐藏项，三口径对账闭环；⑤差集输出即新 ignore 清单素材，同名但已分叉的目录（diff 非空）打冲突警告。纪律：注释数与清单条目数不一致时两边都别信，全集重算做裁判。
- **为什么 9/10**：understand 流水线"世代仓/姊妹仓差异化裁剪"的执行侧工具（b1 策略的实现），本轮 262−178−1=83 全闭环实证；隐藏目录陷阱+x-api 分叉盲区两个坑都有解。
- **落点**：固化 pipeline-bin（understand 工具族，与 rust_use_rescan.py 同级）；派发模板引用。

### 4. v1→v2 勘误兑现追踪法（源自 d1）
- **完整配方**：旧世代勘误清单当新世代审计起点——①收集上轮全部勘误（onboarding 坑节/explain 勘误注记/CAPABILITY e 类）；②逐条 grep 新仓同锚点验证现状；③分三档归类：真修复（配置层+枚举+回归测试三件套）/半修复（同坑修一半，grep 同构模式找残存）/未迁移；④输出兑现率+新勘误，滚入下轮。ECC 实证：v1 "agent 类型宣称超前"→v2 真修复（manager.rs:2329+:4544 测试）；v1 "bash ! 只修 SessionStart"→v2 半修复（Stop 三条仍 inline）。
- **为什么 9/10**：understand 流水线增量轮的标准前置步（图谱增量更新轮已自发做过零散版）；升级依赖/接手项目通用；把"考古"变成可重复的计算。
- **落点**：skill 候选——understand 流水线技能的"世代仓审计"节；与 d3 旧图谱人工资产搬回配方（UCCL）互补成增量轮双件。

### 5. 策展层与内容厚度倒挂审计（源自 d2）
- **完整配方**：知识库分发质量审计四步——①对每个资产 grep 全部 manifest/清单计命中数；②量化对比：策展覆盖数×平均行数 vs 全集合计行数；③找倒挂（厚资产零策展命中=只能单点装=事实不可见）；④查救命层是否存在（合成组件/兜底安装面）。ECC 实证：homelab 五卡 1188 行只有 2 张薄规划卡进 devops-infra 模块，pihole 274/vlan 311/wireguard 305 三张最厚的零命中——full profile 用户拿到的 homelab 知识缺一大半；对照 angular 3845 行进 framework-language 属正常样本。
- **为什么 9/10**："能装上≠会被装上，默认套餐才是分发面"是策展系统的普适判据；量化口径（行数×覆盖率）秒级可算；适用于任何推荐位/extras/bundle 设计。
- **落点**：skill 候选——并入 repo-scan 或知识库审计卡；用户自己维护的 skills 体系（55 卡+INDEX）可用同法自查 INDEX 策展与卡厚度的倒挂。

## 8/10 观察（未达直列，留档）

- LLM provider 模板方法网关（a1）：8 行子类接入配方完整（astraflow.py:41-46 类属性+:133 声明式子类），但用户当前单端点（zhipu coding 红线）无多网关实操面，待真实需求触发再升格。
- 姊妹仓图谱差异化策略（b1）：世代分工裁剪思路已在 c2 工具化，策略本体（扫描预算与叙事经济）留在 CAPABILITY 讲清即可。
- 双 harness 镜像治理（b5）：七行调用契约形态新颖，但漂移治理配方姊妹仓 CAPABILITY（c3 md5+e3 门禁）已覆盖主体，本仓增量有限。
- 活查反过期（c4）："Answer from current files, not memory" 一句原则+三条查询命令，并入 skill 写作方法论（b4 形态学）比独立成卡更合适。
- 巨文件考古法（d4）：命令树入口+测试剥离+双口径计数是好动线，但与 explore 子代理默认行为重叠度高，暂作武器库参考。
- 复制粘贴税量化（e6）：grep 同名函数定义数=秒级量化法可借走，但"零依赖路线值不值"是各仓自己的取舍题，无普适配方。

## 汇报线

五条 9/10 候选的落地动作已列（武器库 1+skill 候选 4）；CAPABILITY.md 是完整五类 25 条底账。
