# 讲透调和分析 · Fourier 与分解的艺术（含小波/群上调和）

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-体系结构.md](00-体系结构.md)。
> 🌤 正文 6 篇 md（目录共 7 文件），任务命中才读 · ❄️ 勿默认读：`experiments/` 1 个 py / 五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> 把函数拆成波，再从波里读信息。decoupling 与限制性猜想是本支的前线。
> 家族：[讲透分析](../README.md)（分析书架·主干支）｜五问模板家族成员

## 章目宪法（五问 → 五章，待产记账）

| # | 章 | 对应五问 | 状态 |
|---|----|---------|------|
| 00 | [00-体系结构.md](00-体系结构.md) | Fourier级数→变换→L²理论→奇异积分→限制性→小波 | ✅ |
| 01 | [01-近五年创新.md](01-近五年创新.md) | 2021-2026 本支动向（Wang–Zahl 三维 Kakeya/restriction 两连落定） | ✅ |
| 02 | [02-语言特征.md](02-语言特征.md) | 表达/逻辑/规范化 | ✅ |
| 03 | [03-可构造与结构.md](03-可构造与结构.md) | 可构造性与结构 | ✅ |
| 04 | [04-转代码.md](04-转代码.md) | 本支问题→code | ✅ |

## 实验脚本（experiments/）

| 文件 | 用途 | 状态 |
|------|------|------|
| [`experiments/gibbs_fft.py`](experiments/gibbs_fft.py) | Gibbs 过冲 8.95% 不随 N 消失（N=11/101/1001 实测 8.98/8.95/8.95%）＋ FFT vs 直接卷积加速实测（n=2¹⁴ 达 2024×，断言 >20×） | ✅ |

## 教材锚

- Stein & Shakarchi 卷一（Fourier）
- Grafakos《Classical/Modern Fourier Analysis》
- 工程锚：FFT（家族04章走廊3）

<!-- csdiy-bridge -->
- csdiy 对应课程：UCB EE120: Signal and Systems · MIT 6.007 Signals and Systems → [bridge/电子基础](../../../../../code领域/01-学习路线/csdiy/bridge/电子基础.md)
<!-- /csdiy-bridge -->

## 关系

- 上承 [讲透实分析](讲透宇宙/03-查/讲透实分析)（Lebesgue 积分）
- 下游 [讲透偏微分方程](../讲透偏微分方程)（色散估计）
- 工程化身 JPEG/通信（[讲透信息论](../../讲透信息论)界）

📌 五章+实验已产出（2026-09-06）：00 帝国全图 → 01 限制性战场总攻 → 02 分解/不等式/算子三母语 → 03 不确定性宪法与 Haar 典范 → 04 六走廊与两裂缝。01 章经 Semantic Scholar 检索校准。
