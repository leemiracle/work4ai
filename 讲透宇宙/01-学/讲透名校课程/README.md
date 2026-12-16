# 讲透名校课程：斯坦福 · MIT · CMU（本科 CS/数学全目录详解）

> 用户令（2026-11-22）：bulletin.stanford.edu CS 本科所有课程详解 + 斯坦福数学课程；追加 CMU 数学+CS+AI；恢复会话纳入 MIT EECS+数学。
> 全部数据来自**三校官方目录**（抓取 2026-11-22），课程描述为官方原文；导读与选课逻辑为本目录手写层。

## 快速入口

| 想做什么 | 看哪个 |
|---|---|
| 了解三校培养体系差异、规划自学路线 | **[GUIDE.md](GUIDE.md)**（总导读，一图流+选课逻辑） |
| 旧公开课课号（6.006/6.824）换算现课号 | GUIDE.md 第二节 **MIT 课号改革对照表** |
| 查某门课的官方描述/先修/开设学期 | 各校 md（下方）→ 目录表定位课号 → 逐课详解节 |
| 做选课/培养方案的数据分析 | data/*.json（结构化，官方字段全保留） |

## 全目录文件

| 文件 | 范围 | 门数 |
|---|---|---|
| [STANFORD-CS.md](STANFORD-CS.md) | 斯坦福 Computer Science（含研究生课向本科开放） | 373 |
| [STANFORD-MATH.md](STANFORD-MATH.md) | 斯坦福 Mathematics | 133 |
| [MIT-EECS.md](MIT-EECS.md) | MIT Course 6（EECS，含 AI/ML 全谱） | 457 |
| [MIT-MATH.md](MIT-MATH.md) | MIT Course 18（Mathematics） | 199 |
| [CMU-CS.md](CMU-CS.md) | CMU SCS（15-/10- 系号段） | （扫描中） |
| [CMU-MATH.md](CMU-MATH.md) | CMU 数学（21- 系） | （扫描中） |

每份 = 文首路线导读 + 全目录表（课号/名称/学分学期）+ 逐课详解（官方描述/先修/学期）。

## 数据源与通道（钉版 2026-11-22）

- 斯坦福：ExploreCourses 官方 API 分页（`explorecourses.stanford.edu`，curl -sk + Cookie jsenabled=1）
- MIT：catalog.mit.edu 官方目录服务端渲染页（courseblock 块解析；联合课 [J] 描述自动跳转主开课系补抓）
- CMU：catalog.cmu.edu 域名 2026-11 已不解析 → **ScottyLabs 课程 API**（course.apis.scottylabs.org/course/{num}，号段扫描）
- 原始页缓存 data/raw/，全部脚本幂等可断点续跑（见 [PROGRESS.md](PROGRESS.md)）

## 与讲透宇宙其他单元的关系

本单元在 `讲透宇宙/01-学/` 下——"学"区的第一块砖：名校课程地图是自学的坐标系，配合书库（book-library skill 原料）与论文区使用。例：学 CSAPP 对应 CMU 15-213；学算法导论对应 MIT 6.1210；Strang 18.06 线代对应本库线性代数教材线。
