# 02 · git 域三件套：闭包 DI、VCS 扩展点与 merge-base 候选

## 一、角色定位

mods/diff/hooks/git/ 是 diff mod 的数据面：187 个 .ts 文件（find 现场计数），图谱单独占 L08 一层。它回答的问题只有一个——"怎么把仓库的未提交变更读成面板要的数据"，组织成三层：底层子进程词汇（argv/env/failed-run）、中层探针群（probes/ 30 个子域）、顶层 gitBackendOf 装配函数。git/ 之上还有更抽象的 backend/ 域——Backend 接口把"版本控制系统"抽象成六面（backend/types/backend/backend.ts:11-45），git 只是第一个实现。本篇主线：**git 域是"git 版的 Backend"，Backend 域是"任何 VCS 都能坐的座位"**。三件套取自这条线的三个关节：display-path-of（行名显示）、gitBackendOf（闭包 DI 装配）、BackendProbe（VCS 扩展点），外加 merge-base-candidates（branch 基线怎么选）。

## 二、内部结构

### gitBackendOf：闭包 DI 的装配函数

git-backend-of.ts:23-79 整个函数就是一次依赖注入，没有 class：

- **runOf 工厂（:26-41）**：`runOf(pinned)` 返回 GitRun——把 `['git', ...Argv.pinnedLeadOf(pinned), ...argv]` 交 host.run，附 `timeoutMs: Limits.GIT_TIMEOUT_MS` 与 `env: Argv.GIT_CHILD_ENV`，pinned 存在再钉 `cwd: pinned.toplevel`。catch 一律吞掉返回 FAILED_RUN（:38-40），JSDoc（:13-18）点名复刻内置面板的 execPinnedGit。
- **一次 rev-parse 定仓库（:43-47）**：repositoryOf（probes/repository-of/repository-of.ts:17-38）用单条 `rev-parse --path-format=absolute --show-toplevel --git-dir --git-common-dir` 读三样绝对路径；校验极严——"Exactly three absolute lines or nothing"（:13-14）：老 git 不认 `--path-format` 会把旗标回显成一行，宁可不钉仓库也不钉错。拿不到整函数返回 null（:45-47）。
- **baseline 惰性单飞（:51、:67-70）**：`baseline ??= Probes.dirtyPathsOf(run)` 只在首次 fetchDiff 读一次起始脏路径集。
- **depsOf（:53-61）**：把 run/repository/host 的 mtimeOf/entryKindsOf/sessionStartMs/onBranchBase 组装成 GitDeps，交纯函数 fetchDiff/fetchFileHunks。
- **返回 Backend（:63-78）**：repository、`baseModes: GIT_BASE_MODES`、`words: GIT_WORDS`、fetchDiff、fetchFileHunks、headKeyOf 六面俱全。

GIT_BASE_MODES（git-base-modes/git-base-modes.ts:6-10）冻结 `['session','uncommitted','branch']`；GIT_WORDS（git-words/git-words.ts:9-19）是措辞包：base 叫 'HEAD'、命令叫 'git diff'、untracked 提示 `git add :/…`。

### BackendProbe：插在 git 前面的空座位

backend/backend-of.ts:17-30 的 backendOf 是总问询处：按插入序迭代 probes（:21-27），任何一个返回非 null 直接采用；全部答 null 才轮到 `Git.gitBackendOf(host)`（:29）。JSDoc（:8-10）讲清次序哲学：别家先问是为了 "one may claim a working copy by its own rule (the nearer of two markers, say)"，每个探针 "answers null wherever git should govern"。

探针从哪来？installed-backend-probes.ts:12 的 `INSTALLED_BACKEND_PROBES = new Set<BackendProbe>()`——**发行时是空 Set**（:5 "Empty as shipped"）。:7-9 注释解释为什么只能是模块级可变状态：宿主把本模块编译进二进制时，在插件注册前把探针函数塞进去一次；manifest 的 userConfig 传不了函数，per-Host 拷贝没意义。:11 的 `// module-state-allow: ...` 是本仓罕见的"可变模块状态豁免声明"——不变式（加一次、不删不改绑、测试直接传参给 backendOf）写进注释自证清白。

BackendProbe 类型本体在 backend/types/backend-probe/backend-probe.ts:10：`(host: BackendHost) => Promise<Backend | null>`——**null 的语义是"我不治理，请 git 接手"，不是失败**：探针永远不许 throw 表示"这不是我的仓库"。

### merge-base-candidates：branch 模式的候选与"无祖先"态

branch 模式要比对"与默认分支的 merge-base"，probes/merge-base-candidates-of/merge-base-candidates-of.ts:17-38 只做一件事：问两个候选——`merge-base HEAD origin/<default>`（:22-27）与 `merge-base HEAD <default>`（:28），各自 exit 0 才收货（stdout.trim 后过 isSha 校验，:32-35）；**任何一个 exit 1 就记 hasNoCommonAncestor=true（:36）**——JSDoc（:10-11）特别强调这是稳定态而非失败。消费方 branch-base-of（probes/branch-base-of/branch-base-of.ts:19-60）再裁决：detached HEAD 或默认分支名以 `-` 开头答 `{kind:'none'}`（:27-31）；分支即默认分支则 `head-is-base`（:33-35）；首候选缺席且无公共祖先答 none（:44-48）；两候选都在时再跑 `merge-base --is-ancestor` 决定 `origin/<default>` 是否优先（:50-60）——"`origin/<default>` wins unless the local ref's base descends from it"（:12-13）。

### display-path-of：行名的最小词汇

display-path-of/display-path-of.ts:11-17 一行核心：文件没改名显示 path，改了名交 renameDisplayOf（rename-display-of/rename-display-of.ts:13 起）——复刻 git pprint_rename 压缩格式：公共前缀/后缀只数到斜杠，中段差异进花括号，`docs/{notes => renamed}`（:5-7 举例写进 JSDoc）。渲染层拿它"draw and sort by"（:9）。

## 三、外部连接

上游是 register.ts 的 probeBackend（register.ts:123-139）：把 BackendHost 包一层 run（含 "aborted" 的 git 错误折算成"未答"）后调 `Backend.backendOf(probeHost, Backend.INSTALLED_BACKEND_PROBES)`（:128-139）。BackendHost 是 Host 的窄化投影——git 域只要 run/mtimeOf/entryKindsOf/readFile/sessionStartMsOf/onBranchBase 六样（register.ts:77-109 的 backendHostOf）。下游是 register 的 fetchBodies（`pinned.fetchFileHunks`，register.ts:257）与 startPoll（`pinned.headKeyOf`，register.ts:274）。除 Backend 类型外，git 域不 import 任何 mod 外模块。

## 四、数据流

以 branch 模式一次 fetchDiff 为例：

1. pinBackend → backendOf → 探针全 null → gitBackendOf：rev-parse 三行绝对路径钉 Repository（repository-of.ts:20-37）。
2. 之后每个 git 子进程走 `--git-dir=... --work-tree=...` 前导（pinned-lead-of/pinned-lead-of.ts:13-18）——`--git-dir` 给定后 git 不再从 cwd 向上发现仓库，shell 后续 cd 进嵌套仓库也读不歪（:7-8 注释）。
3. 每个子进程披 GIT_CHILD_ENV（argv/git-child-env/git-child-env.ts:8 `{ LC_ALL: 'C', LANGUAGE: '' }`）——C locale 让输出在任何机器同构可解析；此外什么也不钉，partial clone 照常 lazy-fetch（:5-6）。
4. fetchDiff('branch') → branchBaseOf → merge-base 双候选 + is-ancestor → 基线 SHA；再跑 diff 拿 FileStat 列表。
5. 每文件 hunks 经 cut-hunks/cut-hunks.ts:14-29 按 `budget = Limits.MAX_LINES_PER_FILE`（400）逐 hunk 扣减截断，超额即 `isTruncated: true`——"The one bound on every body the pane draws or attaches"（:8-9），无论 hunks 来自 git 还是 transcript。
6. 首次 fetch 顺带 `baseline ??= dirtyPathsOf`——会话起点脏文件快照只读一次，供 session 模式区分会话前/中改动。

## 五、设计决策

**为什么用闭包而不是 class？** gitBackendOf 三段式（runOf 工厂 → rev-parse → depsOf 组装）里，pinned 与 baseline 都是"一次写入后终身只读"的捕获变量——class 字段表达可变状态，这里恰恰要表达"装配完即冻结"。baseline 的 `??=`（:68）是唯一惰性初始化，比构造期急切读脏路径省一次子进程。

**探针为什么"null 不治理"而不是抛错？** 探针职责只是"认领或不认领"，失败语义（网络坏、git 太老）由各 Backend 内部兜底：failed-run/failed-run.ts:7-12 的冻结常量 `FAILED_RUN`（exitCode -1 + 空三流）是统一出路——"a runner never rejects"（:5），下游解析永远拿到 RunResult 形状，不存在异常路径分叉。

**为什么三行绝对路径校验这么苛刻？** repository-of.ts:10-11 给了事故样本：git 过老会把 `--path-format=absolute` 原样回显成第四行，不整包作废就会把旗标文本当 commonDir 钉进 Repository。"pins no repository rather than a wrong one" 是数据面版 fail closed。

**为什么 merge-base 问两个候选？** 单问 `origin/main` 在纯本地仓空手而归，单问 `main` 在落后远端的本地拿到旧基线；双候选加 is-ancestor 仲裁（branch-base-of.ts:50-60）覆盖三态，hasNoCommonAncestor 单独成字段（merge-base-candidates-of.ts:36）就是为了让上层把 exit 1 翻译成"稳定状态"而非错误。

## 六、新人提示

1. **读序**：backend/types/backend/backend.ts:11-45（六面接口）→ backend-of.ts:17-30（问询次序）→ git-backend-of.ts:23-79（装配）→ probes/ 按需。先接口后实现，反序会被 187 个文件淹没。
2. **"探针 null 不治理"是契约**：给别的 VCS 写探针，"目录不是我的"只能答 null；真失败在自己的 Backend 里用 FAILED_RUN 语义表达，别 throw。测试也别改 INSTALLED_BACKEND_PROBES（installed-backend-probes.ts:11 明说测试通道是把 probes 直接传给 backendOf）。
3. **加 git 子进程命令三件事别忘**：NO_OPTIONAL_LOCKS 前导（见 merge-base-candidates-of.ts:23）、GIT_CHILD_ENV、pinned 前导——漏任何一件，解析稳定性或仓库钉住就会破。
4. **改动前先读 JSDoc**：本域几乎每个文件的行为规格都写在头注释（连 pprint_rename 边界规则都进了 rename-display-of.ts:5-7），代码是注释的直译。口径：git 域 187 文件含 probes/ 30 子域（ls 现场计数）；repository-of 的 REPOSITORY_LINES 常量值在 repository-lines/ 现场核对，别凭记忆引用。
