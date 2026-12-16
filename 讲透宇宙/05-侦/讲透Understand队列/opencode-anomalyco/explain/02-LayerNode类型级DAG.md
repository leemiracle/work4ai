# 02 · LayerNode：把 Effect Layer 升格为类型级 DAG

> 主角：packages/core/src/effect/layer-node.ts（333 行，wc -l 实证）+ app-node.ts（14 行）+ location-services.ts（116 行）。行号锚均经 cat -n 现场核实。

## 一、角色定位：Effect 从工具库到架构语言

Effect 生态的标准用法是 `Layer.pipe(Layer.provide(...))` 在**运行时**组合依赖。上游 sst/opencode 已经这么用；fork 走得更远——它把"哪些服务依赖哪些服务"从运行时调用提升为**可静态推理的数据结构**：一个 333 行的 layer-node.ts 定义了类型安全的 DAG 节点（Node）、两级拓扑标签（Tag）、遍历（walk）、提升（hoist）、编译（compile）与运行时替换（replacement）。

值得先钉一个易混点：上游 packages/opencode/src/effect/ 也存在，但内容是 app-runtime/instance-state/bridge 这类**运行时状态**设施；fork 的 packages/core/src/effect/ 是**装配图**设施——同名目录、不同内涵（上游 ls 实证无 layer-node.ts）。图谱里 app-node 的 fanIn=82 为全仓第一——半个仓都踩在这套两极拓扑上。一句话定位：**LayerNode 是 fork 最核心的架构增量——Effect Layer 的"编译器前端"。**

## 二、内部结构：333 行的五层语法

**第一层：Node 即数据**（layer-node.ts:22-31）。`interface Node<A, E, T>` 三泛型：A 服务类型、E 错误类型、T 拓扑标签。字段全是 readonly 数据——`kind: "layer" | "unbound" | "group"` 三态（:23）、name、service、implementation（Effect Layer 本体）、dependencies（依赖数组）、tag。**节点不是 Layer，是描述 Layer 的普通对象**——这是它能被遍历/改写/静态校验的前提。

**第二层：编译期防呆**（:9-14）。`CheckDependencies` 类型在依赖清单无法覆盖 implementation 需要的服务时，产出一个字面量 `{ "Missing dependencies": ... }` 类型的对象塞进参数位——类型系统直接报"Missing dependencies"，拼写错误的依赖在编译期爆。Replacement 同款（:117-133）：换入的实现若带源节点没有的错误类型，报"New replacement errors"。

**第三层：Brand 标签拓扑**（:18-20）。`Tag<Name> = Name & Brand.Brand<"LayerNode.Tag">`，tags() 工厂（:57-67）把配置表变成带 nominal brand 的标签值。app-node.ts:3-6 用三行完成全局拓扑声明：`LayerNode.tags({ location: ["global"], global: [] })`——location 依赖 global、global 无依赖，**两级拓扑的全部规则就这两行**。app-node.ts:11-12 再给出两个工厂 makeGlobalNode/makeLocationNode，:8-9 两个类型 GlobalNode/LocationNode。CheckTags（layer-node.ts:41-45）静态拒绝跨层引用（"Invalid tag dependencies"）。

**第四层：三个构造器**。make()（:81-96）造 layer 节点（service+layer+deps）；unbound()（:98-106）造"只有服务槽没有实现"的占位节点——给宿主留注入位；group()（:108-112）把 N 个节点打包成一个组节点（dependencies 就是成员表）。

**第五层：四个算法**。walk（:171-209）是带 memo cache+visiting 集合+显式栈的 DFS，:189-194 循环检测报错带完整路径；hoist（:211-248）按 tag 把子树**剪出**原地替换为空 group（:234），同名冲突直接 throw（:231）；compile（:250-272）把 Node 树编译回真正的 Effect Layer——依赖经 Layer.provide 组装（:265），根级多节点 reduce provideMerge（:270），unbound 节点在这里爆"Unbound layer node"（:260）；hasUnbound（:321-327）静态探测某 unbound 槽位是否被引用。

replacement 最精巧：Replacement = [源节点, 替身]（:114-115），replacementNode（:135-151）强制**同名同 tag 才可替换**（:144-149 两处 throw），replacementMapFrom（:274-284）在多个替换叠加时链式重写彼此依赖（:279）。

## 三、外部连接：谁在用这套语法

- **location-services.ts 是 36 服务的拓扑单点**（:42-79）。`locationServices = LayerNode.group([...])` 汇聚 36 个 node：Location/Policy/Config/AgentV2/CommandV2/.../Snapshot/SessionRunnerLLM（:43-78 逐行数 36 项，其中 34 个 `.node` 后缀 + ProjectCopy.refreshNode 与 ToolRegistry.toolsNode 两个非标准条目）。图谱摘要的"37"是约数偏差，现场计数 36。
- **app-node-platform.ts（18 行）是 global 极的全部内容**：filesystem（:8）/path（:9）/httpClient（:10）/requestExecutor（:11-15）/llmClient（:16）五个 global node——进程级单例就这五个，其余全是 location 级。
- **app-node-builder.ts（23 行）是装配入口**：build()（:6）先用 hasUnbound 探测根树是否引用 LocationServiceMap 槽位（:10），需要才构建位置服务映射并以 replacement 注入（:12-13），最后 compile（:16）——**按需装配，不引用不构建**。
- **runtime.ts（21 行）+ memo-map.ts（3 行）**：makeRuntime（:5-20）把编译产物包成 ManagedRuntime，runSync/runPromise/runFork 五个运行口；memoMap 由 Layer.makeMemoMapUnsafe() 全局共享（memo-map.ts:3）——同一服务实例跨 runtime 复用。

## 四、数据流：一个 Location 的装配全程

```
build(root, replacements)                        app-node-builder.ts:6
  └─ hasUnbound(root, LocationServiceMap.node)   :10 按需探测
  └─ buildLocationServiceMap(replacements)       location-services.ts:84
       └─ LayerMap.make((ref) => {               :89 每个 Location.Ref 一套
            allReplacements = replacements
              + [Location.node → Location.boundNode(ref)]   :91 绑定具体位置
            location = LayerNode.hoist(
              locationServices, global, allReplacements)    :96 剪出 global 依赖
            return LayerNode.compile(location.node)         :98 编译位置级层
              .pipe(Layer.fresh,                            :99 每位置新实例
                Layer.tap(logInfo "booting location services"),  :100-104
                Layer.provide(compile(location.hoisted)))   :106 补给 global 层
          }, { idleTimeToLive: "60 minutes" })              :109 空闲回收
```

关键注释钉版（location-services.ts:92-95）：**replacement 必须在 hoist 期间应用**——因为"replacements can introduce new tagged dependencies (Location.boundNode depends on Project), and the hoist walk is the only pass that can still slice those back out"。换入的节点可能引入新的 global 级依赖，只有 hoist 的遍历能把它们剪回 global 层再统一供给。:115 还留了一个 `locationServiceMapLayer = buildLocationServiceMap()` 的向后兼容直通层。

## 五、设计决策：为什么不用裸 Layer

1. **可替换性需要数据化**。裸 Layer 组合后无法"拆开换零件"；Node 是纯数据，replacement 机制（同名同 tag 校验+链式依赖重写）让测试可以换掉任意服务、宿主可以按 Location 注入不同实现——这是 36 服务位置隔离的根基。
2. **两级拓扑用类型硬约束**。global/location 的合法依赖方向写在 tags 配置与 CheckTags 类型里，越界引用编译期爆——比"约定文档说别乱引"可靠一个数量级。
3. **hoist 而非双次 compile**。位置级服务树每次实例化都要带上五个 global 单例；hoist 把 global 依赖剪成独立子树一次编译、多处 provide（location-services.ts:106），避免 filesystem/httpClient 在每个 location 重复构建——memoMap 共享再兜一层底。
4. **60 分钟空闲回收**（:109）说明 location 实例有生命周期成本，LayerMap 的 idleTimeToLive 是资源治理一环。
5. **代价**：333 行自研类型机器是认知税；`as` 断言在 walk/compile 边界出现（:245/:271），类型安全在算法内核降级为运行时约定。fork 押注长期回报大于税。

## 六、新人提示

- **读码顺序**：app-node.ts（14 行，先懂两级拓扑）→ layer-node.ts 的 :22-31（Node 数据形状）→ :211-272（hoist/compile）→ location-services.ts（36 服务实战）。
- **TS 报"Missing dependencies"不是 bug**：是这套系统在阻止你漏写依赖——把缺的 node 加进 deps 数组即可。
- **新增位置级服务**：在 location-services.ts:43-78 的 group 数组加一行 `YourService.node`（记得 makeLocationNode 工厂），36 这个数字会变——引用时现场重数。
- **同名替换 throw 不是误报**：replacementNode 的 name/tag 双校验（layer-node.ts:144-149）防的是"换了个零件却以为换的是另一个"。
- **排查"Unbound layer node"爆错**：compile 阶段（:260）说明根树引用了未注入的槽位，去 app-node-builder.ts:10 看 hasUnbound 分支为什么没走到注入。
- 下一篇（03-schema）看事件契约如何独立成包——它是本篇 36 服务里 EventV2 一类的上游契约源。
