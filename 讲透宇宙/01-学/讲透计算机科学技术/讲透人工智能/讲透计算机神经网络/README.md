# 讲透计算机神经网络 · 连接主义引擎

> 这支负责：**AI 的方法论心脏**——神经网络的理论与结构；
> 当代 AI 的全部产业成果都建立在这台引擎上。GB/T 三级里的"发动机车间"。
> 家族：[讲透人工智能](../README.md)（GB/T 52020·60）。
> 分工声明：架构工程正主在 [讲透Transformer](../../../讲透Transformer)，本支管学科侧脉络。

## 诞生

1943 McCulloch-Pitts 神经元（逻辑门用神经画）；1958 感知机；1969 XOR 反例
（寒冬）；1986 反向传播（PDP 学派）；1998 LeNet；2012 AlexNet；
2017 Transformer——七十五年一条线：**加层、加数据、加算力**。

## 核心问题

| 问题 | 状态 |
|------|------|
| 通用逼近（表达力） | ✅ 已解（1989；家族 00 章美之时刻①） |
| 训练可行性（梯度不消失） | ✅ 基本解决（ReLU/LN/残差，2011-16） |
| 深度为什么优于宽度 | 🔄 部分（深度分离定理只覆盖特殊函数类） |
| 泛化的理论（过参数化不记忆） | ❌ 未解（双下降现象 2019 后仍无定论） |
| 训练动力学的一般理论 | ❌ 未解（与[优化](讲透宇宙/01-学/讲透数学//讲透优化)共前线） |

**这支最美的一个事实**：残差连接（ResNet 2015）——学 F(x)+x 而不是 F(x)，
一行加法让千层网络可训；等价于把网络变成"每层只需学修正量"的微分方程
离散格式（dx/dt=F(x) 的 Euler 步）——工程补丁与数学结构撞了个满怀。

## 假设与依赖

可微性（梯度方言宪法）；SGD 的隐式正则偏好简单解（经验信念）。
依赖：[优化](讲透宇宙/01-学/讲透数学//讲透优化)（训练=非凸优化）、
[数值分析](讲透宇宙/01-学/讲透数学//讲透分析/讲透数值分析)（浮点与稳定性）、[GPU 体系结构](讲透宇宙/01-学/讲透GPU与系统级)。

## 教材锚

- Goodfellow et al.《Deep Learning》（标准教材）
- [讲透Transformer](../../../讲透Transformer)（架构正主）、家族实验 perceptron_xor_demo.py（引擎最小标本）

<!-- csdiy-bridge -->
- csdiy 对应课程：The Information Theory, Pattern Recognition, and Neural Networks · CMU 11-785: Introduction to Deep Learning · Coursera: Deep Learning · 国立台湾大学：李宏毅机器学习 · MIT 6.7960: Deep Learning · NYU DLSP21: NYU Deep Learning Spring 2021 · 神经网络：从零到英雄 → [bridge/人工智能](../../../../../code领域/01-学习路线/csdiy/bridge/人工智能.md) · [bridge/数学进阶](../../../../../code领域/01-学习路线/csdiy/bridge/数学进阶.md) · [bridge/深度学习](../../../../../code领域/01-学习路线/csdiy/bridge/深度学习.md)
- 在哪学：[Coursera](https://www.coursera.org/) · [DeepLearning.AI](https://www.deeplearning.ai/) · [哔哩哔哩知识区](https://www.bilibili.com/v/knowledge) · [MIT OCW](https://ocw.mit.edu/) · [Andrej Karpathy（YouTube）](https://www.youtube.com/@AndrejKarpathy)
<!-- /csdiy-bridge -->

## 五问章目宪法

| # | 章 | 状态 |
|---|----|------|
| 00-04 | 体系结构/近五年/语言特征/可构造/转代码 | 📝 |

## 上下游

上游：[优化](讲透宇宙/01-学/讲透数学//讲透优化)、[概率论](讲透宇宙/01-学/讲透数学//讲透高维概率)。
下游：[模式识别](../讲透模式识别)、[计算机感知](../讲透计算机感知)、[自然语言处理](../讲透自然语言处理)——三支全是本支的应用面；工程展开[讲透PyTorch源码](讲透宇宙/03-查/讲透PyTorch源码)。
