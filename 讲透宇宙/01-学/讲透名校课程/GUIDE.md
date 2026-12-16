# 讲透名校课程：斯坦福 · MIT · CMU 本科课程全目录总导读

> 数据源（均为官方目录，抓取 2026-11-22）：
> - **斯坦福**：ExploreCourses 官方 API（explorecourses.stanford.edu），CS 373 门 + MATH 133 门
> - **MIT**：Course Catalog 官方目录（catalog.mit.edu/subjects/6, /18），EECS 457 门 + 数学 199 门
> - **CMU**：ScottyLabs 课程 API（course.apis.scottylabs.org，catalog.cmu.edu 域名 2026-11 已不解析），SCS 十系号段扫描
>
> 每门课的描述均为官方原文。本文给路线图与选课逻辑——先看这里再进各校全目录。

---

## 一、三校培养体系一图流

```
        斯坦福 CS                  MIT Course 6              CMU SCS
入学 →  CS 106A (Python)          6.100A/6.1000 (Python)     15-110/15-112 (Java)
        ↓                          ↓                          ↓
        CS 106B (C++/DS)           6.100B (计算思维)           15-122 (命令式/Java)
        ↓                          ↓                          ↓
        CS 107  (系统原理)         6.1010 (编程基础)           15-150 (函数式/ML)
        ↓                          ↓                          ↓
        CS 110  (OS)               6.1020 (软件构造)           15-213 (CSAPP 系统课)
        │                          ↓                          ↓
        ├─ 理论线                   6.1910 (组成) ──┐          15-251 (理论大课)
        │   CS 103→109→161→154      6.1800 (系统) ←─┘          ↓
        ├─ AI 线                    6.1210 (算法)              ├─ 15-410 OS
        │   CS 229→230→231N         6.3900 (ML)                ├─ 15-445 DB
        └─ 应用线                   │                          ├─ 15-441 网络
            CS 143/144/148          └─ 6.58xx 研究生课开放      └─ 10-601 ML (ML 系)
```

三校哲学差异一眼可见：**斯坦福重工程实践链**（106 系列是全美最大编程课）、**MIT 重基础口径统一**（新课号体系把整个 Course 6 重编为 6.1xxx-6.9xxx 谱系）、**CMU 重分层严谨**（命令式/函数式/系统三门基石各有一种范式，15-213 即 CSAPP 教材本体课）。

---

## 二、MIT 课号改革对照表（2021-2026 重编，读旧教材/公开课必备）

MIT 在 2022-2024 把 Course 6 全部课号重编。网上大量经典资料（6.006 公开课、6.824 论文）仍是旧号，本表按 2026 官方目录逐门核实：

| 旧号（经典名） | 新号（2026 核实） | 课名 |
|---|---|---|
| 6.001 SICP（更早） | — | 已停开（SICP 精神分流到 6.1020） |
| 6.006 Intro to Algorithms | **6.1210** | Introduction to Algorithms |
| 6.004 Computation Structures | **6.1910** | Computation Structures |
| 6.031 Software Construction | **6.1020** | Software Construction |
| 6.046 Design & Analysis of Algorithms | **6.1220[J]**（=18.410[J]） | Design and Analysis of Algorithms |
| 6.042 Mathematics for CS | **6.1200[J]**（=18.062[J]） | Mathematics for Computer Science |
| 6.045 Automata & Computability | **6.1400[J]** | Computability and Complexity Theory |
| 6.033 Computer Systems Engineering | **6.1800** | Computer Systems Engineering |
| 6.036 Intro to Machine Learning | **6.3900** | Introduction to Machine Learning |
| 6.034 Artificial Intelligence | （已拆分） | ML→6.3900；机器人→6.4210；AI 史→6.4140[J] |
| 6.824 Distributed Systems | **6.5840** | Distributed Computer Systems Engineering |
| 6.830 Database Systems | **6.5830/6.5831** | Database Systems |
| 6.829 Computer Networks | **6.5820/6.5821** | Computer Networks |
| 6.172 Performance Engineering | **6.1060**（软件性能工程） | Software Performance Engineering |
| 18.06 Linear Algebra | 18.06（未变） | Linear Algebra（Strang 体系仍在） |
| 18.404 Theory of Computation | 18.404（未变） | Sipser 教材本体课 |

**识谱规律**：新课号百位分段=子领域（1xxx 基础软件 / 12xx 算论 / 14xx 可计算性 / 18xx-19xx 系统 / 39xx ML 入门 / 4xxx 应用 AI / 58xx 研究生系统 / 7xxx-79xx 研究生 ML）。研究生课对本科高年级开放（GIR 外选修自由），6.5840/6.821 等名课本科可修。

---

## 三、各校选课主线详解

### 斯坦福 CS：三大支柱 + Track 制

2019 级起斯坦福 CS 本科实行 **Track 制**（AI / Systems / Theory / HCI / Graphics / Biocomputation / Human-Centered AI / Special track 等），毕业要求 = 106B + 103 + 107 + 109 + 110（五门核心）+ 161 或 151（算法其一）+ Track 深度课 + 数学（51-53 或 61DM 序列）。

- **入门双门**：CS 106A（Python，全校最大课）→ CS 106B（C++ 抽象数据类型/递归/图算法）。106X 为两者压缩版。
- **系统链**：CS 107（计算机组成原理→系统，UCSD/Stanford 经典 "Computer Systems: A Programmer's Perspective" 前置）→ CS 110（Unix 系统编程/OS，Prerequisite: 107 严格串行）。
- **理论链**：CS 103（数理逻辑/证明/可计算性，106B 后即修）→ CS 109（概率论 for CS）→ CS 161（算法设计与分析；prereq 106B+103+109 三门齐）→ CS 154（自动机与形式语言，理论 track 核心）。
- **AI 链**：CS 229（吴恩达创立的机器学习，数学门槛高，本科高年级可修）→ CS 230（深度学习）→ CS 231N（视觉 CNN 名课）→ CS 224N（NLP）。
- **应用系统**：CS 143（编译器，Monica Lam）→ CS 144（网络，Nick McKeown，mininet/CS144 assignment 体系）/ CS 148（图形学）。
- **数学配合**：MATH 51-52-53（线性代数+多变量，集成序列）或 MATH 61DM（荣誉序列）；CS 学生普遍配 MATH 104（实分析）或 STATS 116/CS 109 二选一。

### MIT EECS：新课号谱系下的主线

- **入口一纵三横**：6.100A/6.1000（Python）→ 6.100B（计算思维与数据科学）；纵向深入 6.1010（编程基础）→ 6.1020（软件构造，MIT 软件工程核心）；三个"via"横切入口：6.3400（通信网络）/6.9080（机器人）/6.4900（医疗）——EECS 改革允许从应用领域进入专业。
- **系统双门**：6.1910（组成结构，数字系统/RISC-V 体系）→ 6.1800（计算机系统工程，OS/网络/分布式基础）。
- **算法与理论**：6.1200[J]（CS 数学=离散数学/证明）→ 6.1210（算法入门）→ 6.1220[J]（算法设计，本科高阶）→ 6.1400[J]（可计算性与复杂度）。
- **ML 主线**：6.3900（ML 入门，prereq 6.1210+18.06）→ 6.7910（深度学习）→ 6.7940（NLP）/6.7960（强化学习）等研究生谱系。
- **数学配合（Course 18）**：18.01-18.02（GIR 必修微积分）→ 18.06（线性代数，Strang）或 18.03（微分方程）；CS 方向配 18.062[J]（CS 数学）/18.200（离散应用数学）/18.404（Sipser 理论课）；AI 方向配 18.063（矩阵微积分 for ML）/18.650[J]（统计学基础）。

### CMU SCS：三门范式基石 + 15-/10- 双系

（数据来自 ScottyLabs API 号段扫描，核心课以抓取结果为准——详见 CMU-CS.md / CMU-MATH.md）

- **入门**：15-112（Java 编程基础，Term Project 文化）→ 15-122（命令式计算，C/契约式设计）→ 15-150（函数式编程，SML/递归证明风格）——三三门各代表一种范式，是 CMU 基础教育的招牌。
- **系统**：15-213（Introduction to Computer Systems = CSAPP 教材本体课，Bryant & O'Hallaron）→ 15-410（OS）/15-441（网络）/15-445（数据库）。
- **理论**：15-251（Great Theoretical Ideas，将离散数学/概率/图论/复杂度融为一门大课）。
- **ML（10- 系，机器学习系独有）**：10-601（Machine Learning）→ 10-701（研究生 ML）→ 10-708（PGM）——CMU 是全球唯一设机器学习系（本科可修 10-xxx）的大学。
- **数学（21- 系）**：21-241（矩阵代数）→ 21-259（微积分）→ 21-269（向量分析）/21-228（离散数学）/21-325（概率论）。

---

## 四、怎么用这套目录

1. **选课/自学排线**：按第三节主线找课号 → 进对应学校全目录文件看官方描述、先修、学期开设（斯坦福 terms 字段标 FA/WI/SP/SU；MIT terms 标 Fall/Spring；"Not offered" 表示本学年不开）。
2. **配公开课**：旧号课（6.006/6.824/CS106B 等）先查第二节 MIT 对照表换算新号，再在目录里确认现开课名。
3. **判难度**：MIT level 字段 U=本科 G=研究生；斯坦福 200+ 号段多为研究生课但向本科高年级开放；CMU 课程号第二段 7xx/8xx 为研究生级。
4. **数据核验**：所有 JSON 原始数据在 `data/`（stanford_courses.json / mit_courses.json / cmu_courses.jsonl），md 目录由 `data/gen_catalog.py` 程序化生成，可随时重生成。

## 五、文件清单

| 文件 | 内容 |
|---|---|
| STANFORD-CS.md | 斯坦福 CS 全部 373 门（目录表+逐课详解） |
| STANFORD-MATH.md | 斯坦福数学 133 门 |
| MIT-EECS.md | MIT Course 6 全部 457 门 |
| MIT-MATH.md | MIT Course 18 全部 199 门 |
| CMU-CS.md / CMU-MATH.md | CMU SCS/数学（号段扫描产物） |
| data/*.json | 原始结构化数据（官方字段全保留） |
| data/raw/ | 官方页面原始 HTML/JSONL（可复验） |
