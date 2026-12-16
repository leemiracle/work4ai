# 06-web-content-pipeline：构建期提取 + 运行期懒加载的双盲区管线

主文件四件：`web/scripts/extract-content.ts`（282 行）· `web/src/lib/constants.ts`（38 行）· `web/src/components/visualizations/index.tsx`（40 行）· `web/src/components/simulator/agent-loop-simulator.tsx`（97 行）

## 角色定位

这组文件不是 agent 运行时代码，而是知识的搬运管线：仓库本体是 agents/*.py 教学代码加 docs/{en,zh,ja} 三语讲义，web 站点把两者变成可浏览、可对比、可回放的交互课程。管线两段：构建期由 extract-content.ts 静态分析 Python 源码，产出 versions.json（实测 1014 行）与 docs.json（217 行）——web/package.json 的 extract 脚本（tsx 直跑）经 predev/prebuild 两个 npm 生命周期钩子在 dev/build 前自动触发；运行期靠两张动态 import 注册表按版本号懒加载组件与场景。所谓"双盲区"：两段依赖都躲在静态 import 图之外——构建期输入靠文件系统枚举、运行期组件靠字符串键查动态 import 表，静态依赖分析对它们全部失明。

## 内部结构

extract-content.ts 五段。路径锚定：__dirname 定位 WEB_DIR、上溯 REPO_ROOT，派出 AGENTS_DIR/DOCS_DIR/OUT_DIR（:12-16），不依赖 cwd。版本号推导：s01_agent_loop.py → s01（:19 注释即此例），正则 `/^(s\d+[a-c]?)_/`（:27）前瞻支持 sNNa-c 后缀；s_full（:24）与 __init__（:25）显式排除。三个静态分析器：extractClasses 抓 `/^class\s+(\w+)/`（:37）、类边界取下一个顶极语句（:44-55）；extractFunctions 抓 `/^def\s+(\w+)\((.*?)\)/`（:67）；extractTools 全文匹配字典字面量里的 `"name": "xxx"`（:85）——不上 AST、纯正则，工具字典双引号单行写法是其隐式契约；countLoc 数非空非注释行（:95-100）。docs 侧：detectLocale 由子目录名推语言（:103-105 注释举 en/zh/ja 三例）；extractDocVersion 从文件名抓 s01（:114）；标题取正文首个 H1（:245-246）。main（:119-279）两处兜底：AGENTS_DIR 缺失即跳过提取、改用预提交数据（:127-131，为 Vercel 只部署 web/ 兜底）；排序按 VERSION_ORDER 建 orderMap、表外版本 ?? 99 沉底（:176-179）。constants.ts 是唯一事实源：VERSION_ORDER 十二版本（:1-3）、LEARNING_PATH = VERSION_ORDER（:5）、VERSION_META 每版五项元数据（:9-29）、LAYERS 五层分组 tools/planning/memory/concurrency/collaboration 各带色号（:31-37）。两张注册表：visualizations/index.tsx 以 React.lazy 挂 12 个组件（:10-21），SessionVisualization 查表、空则 return null、Suspense 骨架兜底（:24-32）；agent-loop-simulator.tsx 以裸动态 import `() => import("@/data/scenarios/sNN.json")` 挂 12 份场景（:11-24）。

## 外部连接

输入：agents/ 下 startsWith("s") 且 .py 结尾的文件（:135-137）加 docs/{en,zh,ja}/*.md（:222）。输出：web/src/data/generated/{versions.json, docs.json}（:16、:261-267），grep 实证 8 个消费端——[version]/page.tsx、layers/compare 页、timeline、diff-content、arch-diagram、doc-renderer、首页。关键一条边：extract-content.ts 直接 import 前端的 constants（:9）——构建脚本与站点共享同一份排序与元数据，单一事实源。另一条勘误镜像：VERSION_META.s06 的 coreAddition 写着"micro-compact + auto-compact + archival"（constants.ts:22），正是 05 篇"三层压缩"勘误的 web 侧源头——讲义叙事一路写进了站点元数据。

## 数据流

构建期：predev/prebuild → tsx 提取 → 逐文件产出 id/loc/tools/classes/functions 与整份 source（:159-173，source 全量入 JSON，1014 行的大头在此）→ 按 VERSION_ORDER 排序（:178-180）→ newTools 相邻差集后置计算（:182-186，须等全部版本读完）→ 沿 LEARNING_PATH 算相邻 diff：新类/新函数/新工具/locDelta（:192-216）→ 三语 docs 归并 → 写盘（:262、:266）。运行期两条懒加载链：组件链由 SessionVisualization({version}) 查 lazy 表触发 chunk 下载，Suspense 骨架（:29-32）盖住加载期；场景链由 AgentLoopSimulator({version})（:30）的 useEffect 查 scenarioModules 取 JSON（:35-40），喂给 useSimulator（:42）——visibleSteps = steps.slice(0, currentIndex+1) 逐条露出（useSimulator.ts:75），节拍 1200/speed 毫秒（useSimulator.ts:61），场景未载完整段不渲染（:53）。

## 设计决策

一、**构建期提取而非运行期解析**：浏览器零解析成本、Python 教学代码零侵入；代价是数据为快照，改 .py 忘跑 extract 就是旧数据——predev/prebuild 钩子堵住人祸，绕过 npm 直接 next dev 仍会踩。二、**正则静态分析而非 AST**：教学代码风格受控所以可行；extractTools 依赖双引号写法（:85），改单引号即静默漏报。三、**双注册表字符串键间接层**：收益是 12 组件与 12 场景 JSON 全部 code-split、首屏只载当前版本；代价即双盲区——sNN 是散落四处的隐式契约（VERSION_ORDER、lazy 表 :10-21、scenarioModules :11-24、scenarios/sNN.json），新增 s13 漏改一处不报错，只静默 null（index.tsx:27 / simulator :53）。四、**兜底一律宽容**：孤儿版本 ?? 99 沉底（:179）、meta?.layer ?? "tools"（:171）、目录缺失跳过（:127-131）——处处选择别把构建搞挂。五、**diff 沿 LEARNING_PATH 而非文件名序**（:192）：人工排定的教学顺序才是"这一课比上一课多了什么"的正确基准。

## 新人提示

改完 agents/*.py 先 npm run extract 再看站点，别被旧 JSON 骗。加 s13 同步清单：constants 两处（VERSION_ORDER+VERSION_META）、两张注册表、scenarios/s13.json、三语 docs；漏 docs 只会让该版本无讲义而非报错。versions.json 的 source 字段整份带源码，代码浏览与 diff 页全靠它，别当冗余优化掉。排查数据不一致先分清本地真提取还是 Vercel 预提交数据（:127-131）。双盲区的工具链影响：依赖扫描与 import 图谱摸不到懒加载组件和动态 JSON import 的边，梳理站点必须同时读静态常量与两张动态注册表，grep "^import" 会漏一半真相。
