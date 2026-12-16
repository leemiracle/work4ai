# 09 · angular-developer 厚参考结构——薄卡路由 + 35 篇专题的"渐进披露"范式

## 一、角色定位

`angular-developer` 是 ECC 保留技能集里"薄卡厚参考"范式的极致样本：SKILL.md 只有 154 行，是一个纯路由器；真正的知识在 references/ 目录 **35 篇专题共 3845 行**（`wc -l` 实测，35 文件合计；加 SKILL.md 恰 3999）。这个范式在 261 个技能目录里只有 4 家使用（`find skills -maxdepth 2 -type d -name references` 实测：angular-developer/tinystruct-patterns/brand-voice/openclaw-persona-forge），后两家被 ignore 裁给姊妹仓（.understandignore:50/:154），所以 ECC 图谱里厚参考范式就剩两件：angular 是大号（35 篇），tinystruct-patterns 是小号（6 篇）。它的价值在于上下文经济学：触发面描述常驻（SKILL.md:3 的 description 罗列 signals/forms/DI/routing/SSR/ARIA/animations/testing/CLI 全部触发词），大块知识按需加载——这是对 harness token 预算的工程化回应。

## 二、内部结构

**SKILL.md 是九主题路由器**：Components（:53-62）、Reactivity（:64-71）、Forms（:73-82）、DI（:84-92）、Aria（:94-98）、Routing（:100-114）、Styling/Animations（:116-122）、Testing（:124-131）、Tooling（:133-138），每节 2-9 条"问题类型→读哪篇"映射。全文 36 处 `references/` 链接指向 35 个文件——signal-forms.md 被链两次（:32 创建项目时的版本提醒、:80 Forms 节），这是 onboarding 已钉版的计数勘误。体量分布极不均（`wc -l` 排序）：signal-forms.md 795 行独占 20.7%，angular-aria.md 410 行次之，第三名 animations 160 行起迅速衰减——两篇厚参考承载了全族近三分之一的知识量。

**signal-forms.md（795 行）是事实上的镇族之宝**，结构上一个教学文档而非速查表：Imports/Creating a Form/Validation 常规节之后是 "FieldState vs FormField: The Parental Requirement"（:111-125）——用 pirojok-the-cat 猫对象演示 `f.cat.name` 是结构（FormField）、必须调用 `f.cat.name()` 才拿到信号（FieldState），`touched()` 挂在结构上是编译错的。然后是 24 行 WRONG/RIGHT 对照的 Common Pitfalls 表（:507-535，`awk` 计数 26 个表格行含 2 行表头），密度高到每一行都是一次真实踩坑：`form.field.valid()`→`form.field().valid()`、`submit(form, () =>`→必须 async、checkbox 只能绑 boolean 等。:536 起是 Big Form Example 完整工程（app.ts :538/app.html :634 两段约 220 行），收尾 "Recovering from Build Errors"（:755）给三个编译报错各配解法（:759/:770/:781）——把"报错→修复"做成文档体裁，是给 agent 的退路设计。

**angular-aria.md（410 行）是无头组件八件套**：Accordion(:22)/Listbox(:77)/Combobox(:127)/Menu(:183)/Tabs(:230)/Toolbar(:282)/Tree(:323)/Grid(:363) 八章同构（标记结构+键盘交互+ARIA 属性）。开篇 "Styling Headless Components"（:7-16）说清前提：组件零样式，CSS 必须瞄准指令自动切换的 ARIA 属性（`[aria-expanded="true"]` 等）；:20 有安装闸门（先确认 `npm install @angular/aria`）；收尾 "General Rules for Agents"（:406-410）三条铁律——禁用原生 `<select>`、CSS 自管、重内容必须走 `ng-template` 懒加载。

**tinystruct-patterns 是同范式的 Java 镜像**：SKILL.md 203 行+6 篇参考（architecture 90/database 99/system-usage 97/testing 72/routing 64/data-handling 60，共 482 行），参考链接表在 SKILL.md:180-187。核心哲学一句话（:11-13）："CLI and HTTP are equal citizens"——每个 `@Action` 方法同时是终端命令和 web 端点（:54 的示例注释同一条路径两种调用）。零依赖设计贯穿：JSON 走原生 Builder/Builders、持久化走 AbstractData POJO+XML 映射、无 main() 方法（:9/:33-35）。

## 三、外部连接

SKILL.md 自带两级溢出：references 不够时指到官方文档（:62 angular.dev/guide/components、:114 routing guide）；Related Skills（:150-153）横向挂 tdd-workflow/security-review/frontend-patterns 三张通用卡。安装拓扑两极：angular-developer 进了 `framework-language` 模块（manifests/install-modules.json 实测 51 个技能路径，developer 与 full profile 都含它），tinystruct-patterns 三份 manifest 零命中——又是只能靠 `skill:<id>` 合成组件单点安装的孤儿（scripts/lib/install-manifests.js:151-185）。图谱侧 angular-developer 的 35 篇参考全部作为独立 document 节点收进 L15 层，是这个技能在图谱里"看起来很大"的直接原因。

## 四、数据流

一次典型交互的数据路径：用户问 signal 表单校验 → SKILL.md:3 的 description 触发技能加载（154 行进上下文）→ Forms 节 :80 判定走 signal-forms.md → 795 行中按需读 Validation(:71)/Async Validation(:377)/Conditional Validation(:469) 三节 → 若报编译错，:755 起的恢复配方接住。决策类问题不进 references：`ng new` 的版本决策树就在主卡内（:34-51 三步 IF/ELSE：用户点名版本→`npx @angular/cli@<version>`；本机有 `ng version`→直接用；都没有→`npx @angular/cli@latest`），Anti-Patterns 八条（:140-148，含 signal-forms 专属的 null 初始值禁令 :142 与双调用陷阱 :143）也常驻主卡。参考层与主卡层各司其职：主卡放"每次都要看的规则"，参考放"这类任务才看的细节"。

## 五、设计决策

- **渐进披露是范式内核**：不把 3845 行全塞进 SKILL.md，而用 36 个链接做按需加载——对 agent harness 而言这是上下文预算的显式管理。tinystruct 的 6 篇切分（架构/路由/数据/持久化/系统/测试）证明该范式可复制到任何框架域。
- **错误恢复作为一等文档节**：signal-forms 的 Recovering from Build Errors（:755）与 24 行 pitfalls 表（:507-535）都是"agent 卡住时的逃生舱"——训练语料里少见的失败优先（failure-first）写法，比正面教程更防错。
- **版本感知是第一规则**：SKILL.md:21 把"先分析项目 Angular 版本"列为守则第一条，:31-32 新项目默认最新稳定版但 signal forms 仅在版本支持时选用——知识库自己承认时变性。
- **体量分布的幂律是自然生长的证据**：795/410/160/122/120... 两篇巨无霸+长尾小篇，与真实使用频率对应（表单与可访问性是 Angular 咨询量最高的两类），不是均匀规划的产物。
- 可批评处：aria 卡安装闸门（:20）只提醒 npm install，未与 ECC 自己的安装清单体系联动——厚参考技能与 manifests 世界是两套账。

## 六、新人提示

读这个技能从 SKILL.md 的九节路由开始，别先扎进 references；真正要精读的只有 signal-forms.md 和 angular-aria.md 两篇（体量与独占知识都占三分之一强）。写 Angular 代码前扫一眼 :140-148 的八条反模式能省一轮编译。想借鉴此范式做自己的框架技能，抄 tinystruct 的六分法最省事（203 行主卡+482 行参考就覆盖一个完整框架）；记住主卡常驻的东西只有三类：触发面、决策树、反模式。图谱遍历注意：references/ 子目录的文件节点与 SKILL.md 之间是目录共置关系，依赖语义要去读 SKILL.md 的链接行号（:57-:138）才知道哪节挂哪篇。
