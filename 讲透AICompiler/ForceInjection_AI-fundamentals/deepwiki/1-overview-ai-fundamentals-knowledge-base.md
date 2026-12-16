<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 1 Overview: AI-fundamentals Knowledge Base · fetched 2026-11-17 -->

# Overview: AI-fundamentals Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [99_misc/README.md](99_misc/README.md)
- [99_misc/book-recommendations.md](99_misc/book-recommendations.md)
- [99_misc/v4-release/article.md](99_misc/v4-release/article.md)
- [99_misc/v4-release/img/kvpool-three-states.png](99_misc/v4-release/img/kvpool-three-states.png)
- [99_misc/v4-release/img/repo-portal.png](99_misc/v4-release/img/repo-portal.png)
- [99_misc/v4-release/img/star-history.png](99_misc/v4-release/img/star-history.png)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



本仓库是一个全面的人工智能基础设施（AI Infrastructure）知识库与学习资源集合，采用简体中文编写，涵盖从硬件底层到高级 AI 应用的完整技术栈。内容涉及硬件架构与互连、GPU/NPU 编程、集群运维、云原生平台、大模型理论、推理系统、智能体（Agent）、RAG 与知识图谱，以及实战课程 [README.md:1-8, CLAUDE.md:5-12]。

作为一个面向系统架构师、AI 工程师和研究人员的知识库，仓库通过语义化的数字前缀目录组织所有技术领域，并为每个一级目录配备了详尽的门户说明文件 `README.md` [CLAUDE.md:5-12]。

For details on directory mappings, file counts, and navigation entry points, see [Repository Layout and Navigation](#1.1).
For details on authoring rules, pre-commit checks, and the article authoring pipeline, see [Contribution Workflow and Authoring Conventions](#1.2).

```mermaid
graph TD
    sub5[""Natural Language Space: Repository Portal""]
    sub6[""Code Entity Space: Root Configuration""]

    sub5 -->|"Top-level Index"| A[""README.md:1-8""]
    sub6 -->|"Governance"| B[""CLAUDE.md:1-14""]
    sub6 -->|"Pre-commit Hooks"| C[".pre-commit-config.yaml:1-20"]

    A --> D[""01_hardware_architecture/README.md""]
    A --> E[""03_ai_cluster_ops/README.md""]
    A --> F[""04_cloud_native_ai_platform/README.md""]
    A --> G[""09_inference_system/README.md""]
    A --> H[""08_agentic_system/README.md""]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Repository Architecture and Domain Flow bridging portal definitions to top-level domains.*

Sources: `README.md:1-15`, `CLAUDE.md:1-14`, `.pre-commit-config.yaml:1-20`

---

## 1.1. Repository Layout and Navigation

仓库采用语义化的数字前缀目录结构（`01_` 至 `11_`，外加 `98_` 与 `99_` 杂项），将庞大的 AI 基础设施知识体系划分为若干个高度聚焦的子领域 [CLAUDE.md:5-12]。每个一级目录均包含一个独立的 `README.md` 门户文件，用作该子领域的导航地图和索引 [CLAUDE.md:25-30]。

有关每个 numbered 目录（`01`-`11`, `98`, `99`）的详细主题映射、文件统计及入口 `README.md` 的完整清单，请参见子页面：**[Repository Layout and Navigation](#1.1)** [CLAUDE.md:5-12]。

Sources: `README.md:1-110`, `CLAUDE.md:5-14`

---

## 1.2. Contribution Workflow and Authoring Conventions

为了确保知识库内容的工程严谨性与风格统一，仓库制定了严格的贡献指南、提交规范以及自动化检查机制。所有参与者和自动化智能体（如 Claude Code）在编写或维护文档时，均需遵循 `CLAUDE.md` 中定义的规范 [CLAUDE.md:1-14]。

有关 `CLAUDE.md` / `AGENTS.md` 的具体使用准则、Conventional Commits 提交规范（含各领域 scope）、基于 `md-structure-checker` 的 pre-commit 结构检查钩子，以及 `tech-article-pipeline` 沉浸式写文章技能链的详细文档，请参见子页面：**[Contribution Workflow and Authoring Conventions](#1.2)** [CLAUDE.md:15-59, .pre-commit-config.yaml:1-20]。

Sources: `CLAUDE.md:15-76`, `.pre-commit-config.yaml:1-20`, `AGENTS.md:1-6`

---

