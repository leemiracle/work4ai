# 讲透ai-labs · DeepWiki 知识组

> 2026-11-19 freeze 窗增量轮（14:07-14:25）：B 层待抓清零行动中发现的未探测仓。
> 来源集群：ai-labs（InternLM 7）/agent-repos（AutoSwarm/SimAI/msticpy）。
> 工具链：dw_probe（网页端探测）→ dw_fetch_mcp（MCP 抓取）→ dw_reconcile_dir（全层级终判）。

## 状态表（10/10 TRUE_100）

| 仓 | slug | 页数 | 终判 | 备注 |
|---|---|---|---|---|
| InternLM_lmdeploy | InternLM/lmdeploy | 42 | TRUE_100 | exit1=三级页假阴性，reconcile missing=0 |
| InternLM_xtuner | InternLM/xtuner | 39 | TRUE_100 | 同上 |
| InternLM_Tutorial | InternLM/Tutorial | 24 | TRUE_100 | 同上 |
| InternLM_InternLM | InternLM/InternLM | 30 | TRUE_100 | |
| InternLM_MindSearch | InternLM/MindSearch | 32 | TRUE_100 | |
| InternLM_InternLM-XComposer | InternLM/InternLM-XComposer | 18 | TRUE_100 | |
| InternLM_HuixiangDou | InternLM/Huixiangdou | 22 | TRUE_100 | |
| HKUDS_AutoSwarm | HKUDS/AutoSwarm | 30 | TRUE_100 | |
| microsoft_msticpy | microsoft/msticpy | 19 | TRUE_100 | intel-repos 集群 |
| aliyun_SimAI | aliyun/SimAI | 45 | TRUE_100 | gpu 集群 |

understand/onboard/explain：未做（按需排期；A 层才进 understand 队列）。

## 同轮关联产物

- repo-docs 兜底 8 仓（B 层 NOT_INDEXED，仓内 `<repo>/repo-docs/`）：
  ai-infra-book(300md)/all-rl-algorithms(2)/mcollina_skills(102)/android storage-samples(12)/snippets(6)/security-samples(7)/microsoft Biodiversity(65)/NVIDIA raft(19)
- inventory_all.py 产物判据修复（讲透宇宙四层 glob+别名双查）→ DW_DONE 236→1828
