# 讲透程序设计语言 · 人机接口的语法与语义

> 这支负责：**人类意图如何变成机器可执行的文本**——文法、类型系统、
> 范式（函数式/命令式/逻辑式）、内存模型。语言设计是软件家族的"制宪"环节。
>
> GB/T 13745：52040·程序设计及其语言（支名轻规范化）。
> 家族：[讲透计算机软件](../README.md)。

## 诞生

FORTRAN 1957（第一个高级编译器，32 人年）；Algol 60（BNF——语言第一次有了
形式文法，"语法"从此是数学对象）；Lisp 1958（代码即数据，λ 演算落地）；
Simula 67（对象）；C 1972（可移植汇编）；ML/Haskell 系（类型推断与纯度）；
Rust 2010s（所有权——类型系统吞下内存安全）。七十年一场"约束迁移"：
**把运行时错误逐步搬进编译期**。

## 核心问题（已解决/未解决）

- ✅ 形式文法与自动分析（LR/LL——文法可判定层）
- ✅ Hindley–Milner 类型推断（无需注解的全局推断）
- ✅ 语义三派（操作/指称/公理）及其协调
- ✅ 所有权与借用检查（Rust：数据竞争在类型层绝迹）
- 🔄 渐进类型（动态语言的类型渐进补装——TypeScript/mypy 的理论与实践）
- ❌ "最好的语言"（伪问题——语言=约束组合的选择题，无全序最优）

## 这支最美的一个事实

**λ 演算（1936，丘奇）比计算机早诞生、比大多数语言更长寿**——一门为
逻辑发明的三符号语言（变量/抽象/应用），是今天一切函数式语言的本体。

## 假设与依赖

假设"表达力"的度量是错误前置（见家族 02 章）；图灵完备是地板不是天花板。
上游：[../讲透软件理论/](../讲透软件理论)（类型论/语义的数学）；
数学本体：[数学宇宙·计算机数学](讲透宇宙/01-学/讲透数学//讲透计算机数学)。

## 教材锚

- Pierce《Types and Programming Languages》
- Scott《Programming Language Pragmatics》（全景）
- 《Crafting Interpreters》（Nystrom——动手走廊）

<!-- csdiy-bridge -->
- csdiy 对应课程：CS50: This is CS50x · Introductory C Programming Specialization · Amirkabir University of Technology 1400-2: Advanced Programming Course · Stanford CS106B/X: Programming Abstractions in C++ · CS106L: Standard C++ Programming · CS3110：OCaml Programming Correct + Efficient + Beautiful · Haskell MOOC · MIT 6.092: Introduction To Programming In Java · CS50P Introduction to Programming with Python · MIT6.100L: Introduction to CS and Programming using Python · CS110L: Safety in Systems Programming · CS220: Programming Principles · Cambridge: Semantics of Programming Languages · CS242 Programming Languages → [bridge/编程入门](../../../../../code领域/01-学习路线/csdiy/bridge/编程入门.md) · [bridge/编程语言设计与分析](../../../../../code领域/01-学习路线/csdiy/bridge/编程语言设计与分析.md)
- 在哪学：[CS50x 官网](https://cs50.harvard.edu/x/) · [edX](https://www.edx.org/) · [网易公开课](https://open.163.com/) · [哔哩哔哩知识区](https://www.bilibili.com/v/knowledge) · [Coursera](https://www.coursera.org/) · [MOOC.fi](https://mooc.fi/) · [MIT OCW](https://ocw.mit.edu/) · [CS50P 官网](https://cs50.harvard.edu/python/) · [Harvard Online](https://www.harvardonline.harvard.edu/) · [MIT Open Learning Library](https://openlearninglibrary.mit.edu/)
<!-- /csdiy-bridge -->

## 五问章目宪法（待产记账）

| # | 章 | 状态 |
|---|----|------|
| 00-04 | 体系结构/近五年创新/语言特征/可构造与结构/程序设计语言转代码 | 📝 |

## 上下游

- 上游：[../讲透软件理论/](../讲透软件理论)
- 下游：[../讲透编译系统/](../讲透编译系统)（语言的自动翻译器）、
  [讲透代码生成](讲透宇宙/01-学/讲透代码生成)（LLM 学的就是这些语言的语料）
