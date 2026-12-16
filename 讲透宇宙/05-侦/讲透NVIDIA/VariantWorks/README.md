# 讲透 VariantWorks（NVIDIA）

> NVIDIA VariantWorks——**基因变异检测深度学习库**：VCF/pileup 编解码 IO+任务类型体系（snp/cnn）+双样例（simple_snp_trainer/simple_consensus_caller）+CI 发布链。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**218n/317e/5 层/8 步 tour**，双 validate 0/0，fingerprints 98@d09fa44e |
| README（自含小仓口径） | ✅ 2026-11-18 | 本文件（98 文件小仓） |

## 甄别精选（源码级实证）

1. **snp 版 pileup_hdf5_generator 多 reader label_idx 重置互相覆盖**
2. **`_parse_vcf_cyvcf` 名不副实**——实为 pysam 实现（features.rst "cyvcf2/AlexNext" 两处文档失准）
3. **PileupEncoder 有状态复用 layer_tensors 非线程安全**
4. DistributedSampler 分支引用不存在的 self._dataset（死代码）
5. hooks/pre-push 构建防线；conda/Docker 双发布

## 分层速览（5 层，98 文件节点）

治理文档(17) → variantworks 核心(18) → samples 双样例(17) → CI 发布(8+) → 测试与数据(26)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 四仓 X）*
