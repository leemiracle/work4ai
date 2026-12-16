# 讲透AI-10K — AI×star≥10k 知识基座（1,008 仓）

> 生成：2026-11-19 · 线：awesome-universe ai-10k 轮（清单源头 `ai-10k/A-10k-ONLY.tsv`）
> 定位：AI 宇宙（74,093 被索引项目）中 star≥10k 且 AI 相关的 1,008 仓（核心 432 / 生态 576，≥100k 63 仓）的 DeepWiki 全量知识层。

## 状态总表

| 阶段 | 状态 | 说明 |
|---|---|---|
| 清单 | ✅ | A-10k-ONLY.tsv 1,008 行（ungh star 补抓+canonical 改名去重，报告=ai-10k/REPORT.md） |
| DeepWiki 抓取 | ✅ 2026-11-19 | MCP 通道 10 并发，17:08→17:20（12 分钟） |
| 终判 | ✅ | dw_reconcile_dir 全层级对账 + 2 仓手工终判 |
| repo-docs 兜底 | ✅ | 11 个 NOT_INDEXED 仓 depth1 克隆收割，README 全有 |
| **终态分流** | **✅ 1008/1008** | **DeepWiki TRUE_100 = 997 · repo-docs = 11 · 空仓 = 0** |
| understand / onboard / explain | ⏳ 未做 | 1,008 仓体量，优先级待裁决 |

## 三层分流明细

- **DeepWiki TRUE_100：997 仓 / 42,244 页 / 1015.8 MB** — 一次过 exit0 738 + reconcile 终判 257 + 手工终判 2
- **repo-docs：11 仓**（DeepWiki 未收录，克隆收割仓内 md，产物 `<slug>/repo-docs/` + `_filelist.txt`）：
  apple-aiml-research/ml-stable-diffusion(3md) · dair-ai/ML-YouTube-Courses(1md) · EKKOLearnAI/ekko-studio(189md) · eugeneyan/open-llms(1md) · Evolink-AI/awesome-gpt-image-2-API-Prompts(96md) · hoya012/deep_learning_object_detection(1md) · hydra-ecosystem/hydra(300md 截断) · microsoft/copilot-sdk(91md) · obsidianmd/obsidian-skills(14md) · pathwaycom/serviette(14md) · rocketride-org/rocketride-server(300md 截断)

## 坑钉版（本轮新增）

1. **重音/中点符号归一化盲区**（en-dash 坑新变种）：dw_reconcile_dir 对 `Pokémon`→文件名 `pok-mon`、`MULTI·ON`→`multi-on` 报假 MISSING——页文件实际在盘上，终判须查盘实证；顺带破了 agent 轮 "agents-course 20/21" 悬案（Pokémon 页一直在）。
2. git 2.25.1 不认 `--depth1`（打印 usage 假网络错误）——必须 `--depth 1` 带空格。
3. noexec 挂载复用钉版：repodocs_one.sh 直调报"权限不够"，须 `bash <script>` 解释器派发。
4. ERROR 重试实证：上游 502（matplotlib）单仓重跑即愈；driver 断点判据 grep 的 status 值要跟上一轮写入值同步（CLONE_FAIL≠NOT_INDEXED 空转实录）。

## 目录结构

```
讲透AI-10K/
  <org>__<name>/deepwiki/     # 997 仓：INDEX.md + 全页 + _coverage-check.md
  <org>__<name>/repo-docs/    # 11 仓：仓内 md 镜像 + _filelist.txt
```

台账：`/usr-data/data2/aiplus/awesome-universe/ai-10k/deepwiki-batch/`（worklist/status/logs/reconcile-result.tsv）
