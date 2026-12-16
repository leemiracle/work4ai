# Page: Overview: AI-fundamentals Knowledge Base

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

# Page: Repository Layout and Navigation

# Repository Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [10_ai_related_course/README.md](10_ai_related_course/README.md)
- [99_misc/README.md](99_misc/README.md)
- [99_misc/book-recommendations.md](99_misc/book-recommendations.md)
- [99_misc/v4-release/article.md](99_misc/v4-release/article.md)
- [99_misc/v4-release/img/kvpool-three-states.png](99_misc/v4-release/img/kvpool-three-states.png)
- [99_misc/v4-release/img/repo-portal.png](99_misc/v4-release/img/repo-portal.png)
- [99_misc/v4-release/img/star-history.png](99_misc/v4-release/img/star-history.png)
- [README.md](README.md)

</details>



## Purpose and Scope

This document maps the top-level numbered directory convention (`01` through `11`, plus `98` and `99`) utilized across the `ForceInjection/AI-fundamentals` repository [README.md:1-8](). It provides architectural orientation by linking structural domains to their respective entry README files, subsystem file hierarchies, and key code entry points. This enables AI engineers, system architects, and researchers to navigate the knowledge base and locate implementation code, benchmarks, and reference designs.

---

## Directory Navigation and Mapping

The repository is organized into numbered top-level directories that follow the lifecycle of AI infrastructure—spanning hardware primitives, accelerator programming, cloud-native cluster operations, model theory, serving engines, agentic systems, and instructional courses.

| Directory Identifier | Topic Domain | Primary Entry README | Key Subdirectories / Modules |
| :--- | :--- | :--- | :--- |
| `01` | Hardware Architecture & Interconnects | `01_hardware_architecture/README.md` [README.md:19-38]() | `nvidia/`, `ascend/`, `pcie/`, `nvlink/`, `gpudirect/`, `superchips/` |
| `02` | Accelerator Programming (CUDA/TileLang) | `02_gpu_programming/README.md` [README.md:118-129]() | `01_environment/`, `02_cuda/`, `tilelang/` |
| `03` | AI Cluster Operations & Communications | `03_ai_cluster_ops/README.md` [README.md:43-58]() | `01_gpu_ops/`, `02_infiniband/`, `03_nccl/`, `04_datacenter/` |
| `04` | Cloud-Native AI Platforms & Storage | `04_cloud_native_ai_platform/README.md` [README.md:63-109]() | `k8s/`, `gpu_manager/`, `storage/juicefs/`, `storage/deepseek_3fs/` |
| `05` | LLM Theory, Attention & Scaling Laws | `05_llm_theory/README.md` | `attention/`, `transformer/`, `moe/`, `scaling_laws/` |
| `06` | Inference Systems (vLLM, SGLang, KV Cache) | `09_inference_system/README.md` [09_inference_system/README.md:1-111]() | `kv_cache/`, `vllm/`, `sglang/`, `model_optimization/`, `memory_calc/` |
| `07` | Agentic Systems & Frameworks | `07_agentic_systems/README.md` | `concepts/`, `harnesses/`, `memory/`, `multi_agent/`, `mcp/` |
| `08` | RAG, Knowledge Graphs & Training | `08_rag_and_training/README.md` | `rag/`, `graphrag/`, `training_sft/`, `alignment/` |
| `09` | AI-Native Engineering & Courses | `10_ai_related_course/README.md` [10_ai_related_course/README.md:1-11]() | `ai_coding/`, `ai_infra_lecture/`, `trae/`, `multi_agent_system/` |
| `10` | Glossary & Terminology Index | `10_glossary/README.md` | Terminology definitions and codebase cross-references |
| `11` | Reserved / Advanced Topics | `11_advanced/README.md` | Extension modules and cutting-edge research archives |
| `98` | LLM Programming & Samples | `98_llm_programming/README.md` | LangGraph demos, Java AI, Agent-First code assets |
| `99` | Misc, Book Recommendations & Releases | `99_misc/README.md` [99_misc/README.md:1-9]() | `v4-release/`, `ollama/`, `token_factory_talk/` |

Sources: `README.md` [README.md:1-162](), `09_inference_system/README.md` [09_inference_system/README.md:1-111](), `99_misc/README.md` [99_misc/README.md:1-9](), `10_ai_related_course/README.md` [10_ai_related_course/README.md:1-53]()

---

## Subsystem Layout: From Natural Language Topics to Code Entities

To bridge conceptual documentation with concrete codebase implementations, the following diagram maps top-level domain directories to their underlying physical files and major code interfaces.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HW[""01_HardwareArchitecture""]
        CL[""03_ClusterOpsAndNCCL""]
        INF[""06_InferenceSystem""]
    end

    subgraph "CodeEntitySpace"
        NVPCIe["""01_hardware_architecture/pcie/"""]
        NVCUDA["""02_gpu_programming/02_cuda/"""]
        NCCLTest["""03_ai_cluster_ops/03_nccl/"""]
        VLLMCore["""vllm/distributed/kv_transfer/kv_connector/v1/base.py"""]
        SGLScheduler["""sglang/sglang-scheduler.md"""]
        EPLBState["""vllm/distributed/eplb/eplb_state.py"""]
    end

    HW --> NVPCIe
    HW --> NVCUDA
    CL --> NCCLTest
    INF --> VLLMCore
    INF --> SGLScheduler
    INF --> EPLBState
```
*Diagram 1: Mapping Natural Language Domain Directories to Code Entity Paths*

Sources: `README.md` [README.md:17-58](), `09_inference_system/README.md` [09_inference_system/README.md:46-65]()

---

## Inference and KV Cache Subsystem Navigation

The inference subsystem (`09_inference_system/`) represents one of the largest code and documentation corpora in the repository, covering memory calculations, distributed engines (vLLM, SGLang), and KV cache tiering. The following diagram bridges inference concepts to their internal engine classes and control loops.

```mermaid
graph TD
    subgraph "InferenceConcepts"
        ConceptPD[""DisaggregatedPrefillDecode""]
        ConceptEP[""ExpertParallelismAndEPLB""]
        ConceptRadix[""RadixAttentionAndHiCache""]
    end

    subgraph "EngineCodeEntities"
        BaseV1[""KVConnectorBase_V1""]
        NixlWorker[""NixlPullConnectorWorker""]
        EplbMgr[""EplbState.step()""]
        PolicyClass[""DefaultEplbPolicy""]
    end

    ConceptPD --> BaseV1
    ConceptPD --> NixlWorker
    ConceptEP --> EplbMgr
    ConceptEP --> PolicyClass
    ConceptRadix --> SGLangEngine["""sglang/hicache_deep_dive.md"""]
```
*Diagram 2: Inference Concepts Mapped to vLLM/SGLang Class Entities*

Sources: `09_inference_system/README.md` [09_inference_system/README.md:25-66](), `09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md` [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-180]()

---

# Page: Contribution Workflow and Authoring Conventions

# Contribution Workflow and Authoring Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



This page documents the engineering workflows, repository navigation guidelines, commit standards, quality gates, and authoring pipelines established for the `AI-fundamentals` knowledge base. It serves as the reference guide for contributors and AI agents operating within the repository.

Sources: `[CLAUDE.md:1-76](), [AGENTS.md:1-5]()`

---

## 1. Repository Navigation and Guidance Files (`CLAUDE.md` / `AGENTS.md`)

The repository relies on two core guidance files at the root level to direct human contributors and automated coding assistants (such as Claude Code, GitHub Copilot, Trae, and Qoder):
- `[AGENTS.md:1-5]()`: Acts as a stable, minimalist one-line pointer to `[CLAUDE.md:1-76]()`. Automated tools automatically read `AGENTS.md` upon workspace initialization, routing them to the comprehensive instructions in `CLAUDE.md`.
- `[CLAUDE.md:1-76]()`: Defines the complete operational taxonomy, license (Apache 2.0), directory structure, commit standards, file naming rules, and writing conventions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["AGENTS.md"] -->|"Pointers / Auto-read"| C["CLAUDE.md"]
        C -->|"Defines Standards"| D["Repository Conventions"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        C -->|"Governance"| E["01_hardware_architecture/"]
        C -->|"Governance"| F["09_inference_system/"]
        C -->|"Governance"| G["99_misc/token_factory_talk/"]
        C -->|"Pre-commit hooks"| H[".pre-commit-config.yaml"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Governance mapping from guidance metadata to repository entity structures.*

Sources: `[CLAUDE.md:1-14](), [AGENTS.md:1-5]()`

---

## 2. Conventional Commit Standards and Scopes

All version control history must adhere to Conventional Commits with Chinese descriptive messaging format: `type(scope): description`.

### Commit Types and Scope Derivation
- **Types**: `docs`, `chore`, `refactor`, `feat`.
- **Scopes**: Derived directly from topic directories or subject areas (e.g., `inference`, `kv_cache`, `vllm`, `sglang`, `cuda`, `npu`, `agent_infra`, `readme`). Because naming variants exist (e.g., `kv_cache` vs `kv-cache`), contributors must run `git log --oneline` to match the dominant form for the target area `[CLAUDE.md:15-20]()`.
- **AI Attribution Policy**: No AI attribution trailers (`Co-Authored-By` or generated-by annotations) are permitted in commit messages `[CLAUDE.md:21-22]()`.

Sources: `[CLAUDE.md:15-22]()`

---

## 3. Markdown Structure Pre-Commit Hook

To maintain document integrity, the repository uses a pre-commit hook configuration defined in `[.pre-commit-config.yaml:1-20]()` that validates Markdown files for fence closures and Chinese serial number continuity.

### Implementation and Execution Flow
The pre-commit hook dynamically resolves the local user-level skill script (`~/.claude/skills/md-structure-checker/scripts/check_md_structure.py`). If the skill is installed on the local machine, it executes the structure validation on staged `.md` files; otherwise, it executes a graceful skip so that external contributors without the local skill environment are not blocked `[.pre-commit-config.yaml:1-20]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Workflow Trigger"]
        NC["git commit execution"] --> PC[".pre-commit-config.yaml"]
    end

    subgraph CodeEntitySpace ["Validation Logic"]
        PC --> CHK{"Check Local Skill Path"}
        CHK -->|"[ -f check_md_structure.py ]"| EXEC["python3 check_md_structure.py"]
        CHK -->|"Not Found"| SKIP["Graceful Exit (Exit 0)"]
        EXEC --> RES{"Validation Result"}
        RES -->|Pass| OK["Commit Proceeds"]
        RES -->|Fail| ERR["Abort Commit & Report Error"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Pre-commit structure check evaluation pipeline.*

Sources: `[.pre-commit-config.yaml:1-20]()`

---

## 4. The `tech-article-pipeline` Authoring Skill

For complex documentation tasks, source-verified deep dives, and structured articles, the repository relies on an orchestrating user-level skill: `tech-article-pipeline`. 

### Pipeline Stages and Supporting Skills
The pipeline orchestrates several specialized authoring skills across distinct lifecycle phases:

| Phase | Skill / Protocol | Function / Purpose |
| :--- | :--- | :--- |
| **Fact-Checking** | `tech-article-pipeline/references/fact-check-protocol.md` | Line-by-line source code and official documentation verification before drafting `[CLAUDE.md:37-39]()` |
| **Outlining** | `tech-outline-planner` | Implements the C-I-S-T framework (Context, Implementation, Scaling, Trade-offs) for heading structures `[CLAUDE.md:40-40]()` |
| **Reviewing** | `doc-reviewer` | Four-pronged independent review covering outline, content, assets/links, and formatting `[CLAUDE.md:41-41]()` |
| **Humanization** | `humanizer-zh` | Strips Chinese AI writing artifacts; mandatory for external-facing publications `[CLAUDE.md:42-42]()` |
| **Link Validation** | `md-link-checker` | Verifies local and external link connectivity (`-t all`) `[CLAUDE.md:43-43]()` |
| **Structure Check** | `md-structure-checker` | Validates fence closure and Chinese serial numbering continuity `[CLAUDE.md:44-44]()` |

Additional asset and maintenance utilities—such as `wechat-article-downloader`, `web-content-downloader`, `pptx-reader`, `md-translator`, `reference-organizer`, and `update-submitter`—are invoked independently as needed `[CLAUDE.md:46-56]()`.

Sources: `[CLAUDE.md:33-56]()`

---

# Page: Hardware Architecture and Interconnects

# Hardware Architecture and Interconnects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/README.md](01_hardware_architecture/README.md)
- [01_hardware_architecture/ascend/Ascend950_微架构速查.md](01_hardware_architecture/ascend/Ascend950_微架构速查.md)
- [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md](01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md)
- [01_hardware_architecture/pcie/03_pcie_topology_visualization.md](01_hardware_architecture/pcie/03_pcie_topology_visualization.md)
- [01_hardware_architecture/pcie/09_cxl_cli_tools.md](01_hardware_architecture/pcie/09_cxl_cli_tools.md)
- [01_hardware_architecture/performance/01_hbm_evolution.md](01_hardware_architecture/performance/01_hbm_evolution.md)
- [01_hardware_architecture/performance/02_single_gpu_topology_analysis.md](01_hardware_architecture/performance/02_single_gpu_topology_analysis.md)
- [01_hardware_architecture/performance/03_amx_vs_tensorcore.md](01_hardware_architecture/performance/03_amx_vs_tensorcore.md)
- [01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md](01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md)
- [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md](09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md)
- [09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png](09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png)
- [09_inference_system/deepseek_ascend/img/dsasc02_data_path.png](09_inference_system/deepseek_ascend/img/dsasc02_data_path.png)
- [09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png](09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png)

</details>



## Purpose and Scope

This page provides a high-level overview of the hardware architecture layer within the AI infrastructure stack, spanning compute accelerators, internal buses, proprietary links, direct-memory data paths, and system-level integration [01_hardware_architecture/README.md:19-29](). The objective is to establish hardware bottleneck localization capabilities ranging from individual silicon dies to rack-scale multi-domain deployments [01_hardware_architecture/README.md:21-29](). 

For comprehensive technical depth, low-level configuration guides, and benchmarking scripts, refer to the child pages:
- PCIe, CXL and Topology
- NVLink, GPUDirect and Superchips
- NVIDIA GPU Microarchitecture and Ascend/TPU

---

## 2.1 PCIe, CXL and Topology

The interconnect stack for heterogeneous systems balances general-purpose buses like PCIe with emerging memory-semantic protocols like CXL [01_hardware_architecture/README.md:78-90](). PCIe handles device enumeration, control, and general DMA across Root Complexes, Bridges, Switches, and Endpoints (`0000:97:01.0`, `0000:98:00.0`) [01_hardware_architecture/pcie/03_pcie_topology_visualization.md:67-74](). Key operational areas include Advanced Error Reporting (AER) monitoring, BAR1 memory window mapping for Unified Memory, and Linux P2PDMA mechanics supporting GPUDirect Storage [01_hardware_architecture/README.md:78-99]().

Compute Express Link (CXL) extends CPU-memory semantics over physical PCIe layers, decomposing into protocol layers (CXL.io, CXL.cache, CXL.mem) across generations 1.1, 2.0, and 3.0 [01_hardware_architecture/pcie/09_cxl_cli_tools.md:5-15](). Managing CXL hardware resources involves a dedicated user-space toolchain comprising `cxl` (for device, decoder, and region management), `daxctl` (for DAX device reconfiguration between `devdax` and `system-ram`), and `ndctl` (for persistent memory namespace configuration) [01_hardware_architecture/pcie/09_cxl_cli_tools.md:24-32]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PCIe Root Complex"] --> B["PCIe Switch/Bridge"]
        B --> C["GPU / NVMe / NIC Endpoint"]
        D["CXL Host Managed Device"] --> E["CXL.mem / CXL.cache"]
    end
    subgraph "Code Entity Space"
        F["/sys/bus/pci/devices/"]:::file
        G["cxl CLI /sys/bus/cxl/"]:::file
        H["daxctl reconfigure-device"]:::func
        I["ndctl create-namespace"]:::func
    end
    A -.-> F
    C -.-> F
    D -.-> G
    G --> H
    G --> I
```
*Diagram 1: Mapping PCIe/CXL physical hardware hierarchies to Linux sysfs paths and user-space management tools (`cxl`, `daxctl`, `ndctl`).*

For details, see [PCIe, CXL and Topology](#2.1).

**Sources:**
- `01_hardware_architecture/README.md:78-99`
- `01_hardware_architecture/pcie/03_pcie_topology_visualization.md:67-74`
- `01_hardware_architecture/pcie/09_cxl_cli_tools.md:5-44`

---

## 2.2 NVLink, GPUDirect and Superchips

As model parameters scale into hundreds of billions, the primary performance bottleneck shifts from raw arithmetic intensity to the memory wall and I/O wall [01_hardware_architecture/README.md:74-77](). High-bandwidth proprietary links such as NVLink (reaching 1.8 TB/s aggregate on Blackwell Gen5) and NVLink-C2C bridge processors directly within rack-scale superchip layouts like GB300 NVL72 [01_hardware_architecture/README.md:11-15]().

To circumvent CPU-mediated bottlenecks, the GPUDirect family enables direct memory access across devices [01_hardware_architecture/README.md:109-119](). GPUDirect P2P facilitates inter-GPU transfers via PCIe or NVLink fabrics, GPUDirect RDMA connects remote NICs directly to GPU video memory (VRAM), and GPUDirect Storage (GDS) provides zero-copy data paths between NVMe storage controllers and VRAM [01_hardware_architecture/README.md:113-118](). Simultaneously, High Bandwidth Memory (HBM) evolution—from HBM2e on A100 to HBM3e on H200 and B200—provides multi-terabyte-per-second near-memory bandwidth supported by wide 5120-bit to 8192-bit interfaces [01_hardware_architecture/performance/01_hbm_evolution.md:38-46]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["NVLink 5.0 Fabric"] --> B["GB300 Superchip"]
        C["GPUDirect Storage GDS"] --> D["NVMe SSD Storage"]
        E["HBM3e Memory Stacks"] --> F["Tensor Core Engine"]
    end
    subgraph "Code Entity Space"
        G["03_hbm_bandwidth_bench.cu"]:::file
        H["gpudirect/03_gds_basics.md"]:::file
        I["superchips/nvidia_gb300.md"]:::file
    end
    B -.-> I
    D -.-> H
    F -.-> G
```
*Diagram 2: Bridging hardware superchips and GPUDirect paths to corresponding codebase benchmark scripts and documentation files.*

For details, see [NVLink, GPUDirect and Superchips](#2.2).

**Sources:**
- `01_hardware_architecture/README.md:11-15`
- `01_hardware_architecture/README.md:109-119`
- `01_hardware_architecture/performance/01_hbm_evolution.md:38-46`

---

## 2.3 NVIDIA GPU Microarchitecture and Ascend/TPU

AI accelerators diverge into general-purpose GPU architectures (Volta, Ampere, Hopper, Blackwell) featuring Streaming Multiprocessors (SM) and Tensor Cores, versus dedicated Domain-Specific Architectures (DSA) like Google Tensor Processing Units (TPU) and Huawei Ascend NPUs [01_hardware_architecture/README.md:32-35](). 

The Ascend 950 microarchitecture, analyzed alongside sparse attention operators like FlashMLA, exemplifies dedicated NPU design points: each AI Core integrates `1 CUBE Core + 2 VECTOR Core`, partitioned L1 SRAM banks (512 KB), MTE2 asynchronous copy queues (depth 16), and FixPipe output movement engines (`128 Byte/cycle/AI Core`) [01_hardware_architecture/ascend/Ascend950_微架构速查.md:5-30](). These features are orchestrated via specialized compilation frameworks and operator libraries to optimize prefill and decoding phases for mixture-of-experts models [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md:5-24]().

For details, see [NVIDIA GPU Microarchitecture and Ascend/TPU](#2.3).

**Sources:**
- `01_hardware_architecture/README.md:32-71`
- `01_hardware_architecture/ascend/Ascend950_微架构速查.md:5-30`
- `09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md:5-24`

---

# Page: PCIe, CXL and Topology

# PCIe, CXL and Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/README.md](01_hardware_architecture/README.md)
- [01_hardware_architecture/ascend/Ascend950_微架构速查.md](01_hardware_architecture/ascend/Ascend950_微架构速查.md)
- [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md](01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md)
- [01_hardware_architecture/gpudirect/03_gds_basics.md](01_hardware_architecture/gpudirect/03_gds_basics.md)
- [01_hardware_architecture/gpudirect/04_gpudirect_rdma_verification.md](01_hardware_architecture/gpudirect/04_gpudirect_rdma_verification.md)
- [01_hardware_architecture/gpudirect/README.md](01_hardware_architecture/gpudirect/README.md)
- [01_hardware_architecture/nvlink/README.md](01_hardware_architecture/nvlink/README.md)
- [01_hardware_architecture/pcie/01_pcie_comprehensive_guide.md](01_hardware_architecture/pcie/01_pcie_comprehensive_guide.md)
- [01_hardware_architecture/pcie/02_p2pdma_technology.md](01_hardware_architecture/pcie/02_p2pdma_technology.md)
- [01_hardware_architecture/pcie/04_pcie_aer_monitoring.md](01_hardware_architecture/pcie/04_pcie_aer_monitoring.md)
- [01_hardware_architecture/pcie/05_bar1_memory_mapping.md](01_hardware_architecture/pcie/05_bar1_memory_mapping.md)
- [01_hardware_architecture/pcie/06_pcie_topology_hierarchy.md](01_hardware_architecture/pcie/06_pcie_topology_hierarchy.md)
- [01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md](01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md)
- [01_hardware_architecture/pcie/08_cxl_interconnect_overview.md](01_hardware_architecture/pcie/08_cxl_interconnect_overview.md)
- [01_hardware_architecture/pcie/09_cxl_cli_tools.md](01_hardware_architecture/pcie/09_cxl_cli_tools.md)
- [01_hardware_architecture/pcie/README.md](01_hardware_architecture/pcie/README.md)
- [01_hardware_architecture/performance/04_pcie_domain_numa.md](01_hardware_architecture/performance/04_pcie_domain_numa.md)
- [01_hardware_architecture/performance/README.md](01_hardware_architecture/performance/README.md)
- [01_hardware_architecture/superchips/README.md](01_hardware_architecture/superchips/README.md)
- [01_hardware_architecture/tpu/README.md](01_hardware_architecture/tpu/README.md)
- [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md](09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md)
- [09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png](09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png)
- [09_inference_system/deepseek_ascend/img/dsasc02_data_path.png](09_inference_system/deepseek_ascend/img/dsasc02_data_path.png)
- [09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png](09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png)

</details>



## Purpose and Scope

This section covers the PCIe bus architecture, CXL interconnect protocols, and system topology underlying modern AI infrastructure. It provides technical details on root complexes, bridges, switches, BAR1 memory mapping, AER monitoring, NUMA domain affinity, and the `cxl`/`daxctl`/`ndctl` toolchain used for managing disaggregated and pooled memory.

---

## 1. PCIe Architecture, Switch vs Bridge, and Topology Visualization

PCIe serves as the foundational interconnect standard for heterogeneous systems, handling communication between CPUs, GPUs, network interface cards (NICs), and NVMe storage [01_hardware_architecture/pcie/README.md:1-4](). 

### Topology Hierarchy and Structural Models
Modern server topologies rely on a hierarchical model: Root Complex (RC), Bridge/Switch, and Endpoint devices [01_hardware_architecture/pcie/README.md:14-15](). A Root Complex connects the CPU and memory subsystem to the PCIe hierarchy, exposing one or more `domain` numbers. 

```mermaid
graph TD
    RC["RootComplexDomain97"] --> Bridge["PCIeBridge0x97:01.0"]
    Bridge --> GPU["GPUEndpoint0x98:00.0"]
    RC2["RootComplexDomain7F"] --> Port["RootPort0x7F:00.0"]
    Port --> NVMe["NVMeNamespace0x7F:01.0"]

    subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: PCIe topology hierarchy mapping Root Complex, Bridge, and Endpoint structures across domains.*  
Sources: `[01_hardware_architecture/pcie/06_pcie_topology_hierarchy.md:1-30]()`, `[01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:1-50]()`

### Switch vs. Bridge Differentiation
- **PCIe Bridge**: Implements a transparent 1:1 forwarding channel, appearing as a Type 1 Header with a single secondary bus number [01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:11](). It introduces negligible latency (~0ns) [01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:124-135]().
- **PCIe Switch**: Manages multiple downstream ports with independent secondary bus numbers, supporting multicast, Virtual Channels (VC), and Access Control Services (ACS) for peer-to-peer (P2P) traffic isolation [01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:13-24](). Each switch layer adds approximately 100–200 ns of internal crossbar forwarding latency [01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:133]().

Sources: `[01_hardware_architecture/pcie/07_pcie_switch_vs_bridge.md:1-167]()`

---

## 2. PCIe Advanced Error Reporting (AER) and BAR1 Mapping

### BAR1 Memory Mapping
Base Address Register 1 (BAR1) exposes the GPU frame buffer (or a large portion of it) to the host CPU address space, which is critical for Unified Memory performance and GPUDirect operations [01_hardware_architecture/pcie/README.md:9](). 
- Resizable BAR (ReBAR) configuration allows dynamic scaling of the BAR window size to match total VRAM capacity, avoiding performance penalties caused by small legacy 256MB/2GB mapping windows.
- Insufficient BAR1 allocation forces fallback paths, increasing CPU page-fault handling overhead during host-device memory migrations.

### AER Monitoring and Link Health
PCIe Advanced Error Reporting (AER) provides hardware-level error logging across the link layer, transaction layer (TLP), and physical layer. 
- Sysfs exposes AER counters under `/sys/bus/pci/devices/<BDF>/aer_dev_correctable` and associated error status files.
- `nvidia-smi` interfaces with driver counters to track PCIe Replay errors, Receiver errors, and Bad TLP counts, providing a direct metric for signal integrity issues or thermal/power degradation on the PCIe bus.

Sources: `[01_hardware_architecture/pcie/04_pcie_aer_monitoring.md:1-50]`, `[01_hardware_architecture/pcie/05_bar1_memory_mapping.md:1-40]()`

---

## 3. NUMA Domains and Multi-Domain Routing

### Sapphire Rapids Multi-Domain Architecture
Intel Sapphire Rapids (SPR) and modern multi-socket architectures distribute PCIe Root Complexes across multiple sockets and NUMA nodes [01_hardware_architecture/performance/04_pcie_domain_numa.md:9-18](). Each socket contains multiple independent Root Complexes, resulting in distinct PCIe domains (e.g., domain `7f` on Socket 0, domain `97` on Socket 1) [01_hardware_architecture/performance/04_pcie_domain_numa.md:16-36]().

### NUMA Affinity and P2PDMA Constraints
When configuring high-throughput data paths such as GPUDirect Storage (GDS) or P2PDMA between an NVMe SSD and a GPU, maintaining local socket affinity is essential:
- If the GPU and NVMe reside on different NUMA nodes/domains, transactions must cross the inter-socket interconnect (e.g., Intel UPI), increasing latency and consuming cross-socket bandwidth [01_hardware_architecture/pcie/02_p2pdma_technology.md:40-46]().
- Kernel PCIe P2PDMA validation checks whether devices share an appropriate upstream path, restricting or failing direct transfers across unverified Root Complex domains [01_hardware_architecture/pcie/02_p2pdma_technology.md:112-118]().

```mermaid
graph TD
    Socket0["Socket0NUMA0"] --> RC0["RootComplexDomain7F"]
    RC0 --> NVMe["NVMeDrive0x7F:01.0"]
    
    Socket1["Socket1NUMA1"] --> RC1["RootComplexDomain97"]
    RC1 --> GPU["GPU0x98:00.0"]

    NVMe -.->|"Cross-UPIPenalty"| GPU

    subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Cross-NUMA domain mapping showing potential UPI traversal penalties when devices span separate sockets.*  
Sources: `[01_hardware_architecture/performance/04_pcie_domain_numa.md:1-120]()`, `[01_hardware_architecture/pcie/02_p2pdma_technology.md:40-46]()`

Sources: `[01_hardware_architecture/performance/04_pcie_domain_numa.md:1-155]()`

---

## 4. CXL Overview and the `cxl`/`daxctl`/`ndctl` Toolchain

### Compute Express Link (CXL) Protocol Architecture
CXL is built upon the PCIe physical layer and provides cache-coherent, low-latency interconnects tailored for accelerators, memory buffers, and pooled infrastructure [01_hardware_architecture/pcie/README.md:10](). CXL spans three core protocols:
- **CXL.io**: Non-coherent protocol used for initialization, device discovery, enumeration, and register access (identical to standard PCIe transactions).
- **CXL.cache**: Coherency protocol allowing devices (such as accelerators) to cache host system memory with low latency.
- **CXL.mem**: Memory protocol enabling host processors to access device-attached memory (Type 3 CXL devices) using load/store memory semantics.

### Toolchain: `cxl`, `daxctl`, and `ndctl`
Managing CXL memory expanders and persistent memory regions in Linux relies on a specialized userspace toolchain [01_hardware_architecture/pcie/README.md:10-11]().

```mermaid
graph LR
    CXL["CXLDeviceHardware"] --> CXLCLI["cxlToolchain"]
    CXLCLI -->|"cxl create-region"| Reg["DecoderRegion"]
    Reg --> Ndctl["ndctlSubsystem"]
    Ndctl --> Daxctl["daxctlDeviceCreation"]
    Daxctl --> App["DevDax/SystemRAMMapping"]

    subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: CXL management pipeline mapping user tooling (`cxl`, `ndctl`, `daxctl`) to kernel memory device mapping (`devdax`).*  
Sources: `[01_hardware_architecture/pcie/09_cxl_cli_tools.md:1-60]()`, `[01_hardware_architecture/pcie/08_cxl_interconnect_overview.md:1-80]()`

1. **`cxl` Utility**: Discovers CXL topologies, manages decoders, and provisions interleave sets.
   - Example sequence: `cxl list -v` to inspect controllers, followed by `cxl create-region` to bind memory expanders into an active region.
2. **`ndctl` Utility**: Manages Non-Volatile Memory Device sub-systems, handling namespace creation and region formatting for persistent memory media.
3. **`daxctl` Utility**: Configures Device DAX (`devdax`) instances, transforming raw memory regions into character devices optimized for zero-copy direct mapping by user applications and AI frameworks.

Sources: `[01_hardware_architecture/pcie/08_cxl_interconnect_overview.md:1-150]()`, `[01_hardware_architecture/pcie/09_cxl_cli_tools.md:1-120]()`

---

# Page: NVLink, GPUDirect and Superchips

# NVLink, GPUDirect and Superchips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/assets/gpu_physical_data_paths.svg](01_hardware_architecture/assets/gpu_physical_data_paths.svg)
- [01_hardware_architecture/assets/gpu_to_cpu_data_path.png](01_hardware_architecture/assets/gpu_to_cpu_data_path.png)
- [01_hardware_architecture/gpudirect/01_gpudirect_technology.md](01_hardware_architecture/gpudirect/01_gpudirect_technology.md)
- [01_hardware_architecture/gpudirect/02_gpudirect_p2p.md](01_hardware_architecture/gpudirect/02_gpudirect_p2p.md)
- [01_hardware_architecture/gpudirect/assets/gdr.jpeg](01_hardware_architecture/gpudirect/assets/gdr.jpeg)
- [01_hardware_architecture/gpudirect/assets/gpudirect-rdma.png](01_hardware_architecture/gpudirect/assets/gpudirect-rdma.png)
- [01_hardware_architecture/gpudirect/assets/gpudirect-storage.png](01_hardware_architecture/gpudirect/assets/gpudirect-storage.png)
- [01_hardware_architecture/gpudirect/references/IBM Spectrum Sclae and Nvidia GPU Direct Storage — Ingo Meents IT Achitect.pdf](01_hardware_architecture/gpudirect/references/IBM Spectrum Sclae and Nvidia GPU Direct Storage — Ingo Meents IT Achitect.pdf)
- [01_hardware_architecture/nvlink/nvlink_intro.md](01_hardware_architecture/nvlink/nvlink_intro.md)
- [01_hardware_architecture/pcie/03_pcie_topology_visualization.md](01_hardware_architecture/pcie/03_pcie_topology_visualization.md)
- [01_hardware_architecture/performance/01_hbm_evolution.md](01_hardware_architecture/performance/01_hbm_evolution.md)
- [01_hardware_architecture/performance/02_single_gpu_topology_analysis.md](01_hardware_architecture/performance/02_single_gpu_topology_analysis.md)
- [01_hardware_architecture/performance/03_amx_vs_tensorcore.md](01_hardware_architecture/performance/03_amx_vs_tensorcore.md)
- [01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md](01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md)
- [01_hardware_architecture/performance/ai_latency_pyramid.md](01_hardware_architecture/performance/ai_latency_pyramid.md)
- [01_hardware_architecture/performance/img/ai_latency_pyramid_overview.png](01_hardware_architecture/performance/img/ai_latency_pyramid_overview.png)
- [01_hardware_architecture/superchips/img/gh200_cpu_gpu_connection.png](01_hardware_architecture/superchips/img/gh200_cpu_gpu_connection.png)
- [01_hardware_architecture/superchips/nvidia_gb300.md](01_hardware_architecture/superchips/nvidia_gb300.md)
- [01_hardware_architecture/superchips/nvlink_c2c.md](01_hardware_architecture/superchips/nvlink_c2c.md)
- [09_inference_system/deployment/qwen2_vl_7b_huawei.md](09_inference_system/deployment/qwen2_vl_7b_huawei.md)
- [09_inference_system/deployment/slo_calc_v2.py](09_inference_system/deployment/slo_calc_v2.py)
- [09_inference_system/kv_cache/02_systems/nixl/nixl_introduction.md](09_inference_system/kv_cache/02_systems/nixl/nixl_introduction.md)
- [09_inference_system/model_optimization/illustrated-speculative-decoding.md](09_inference_system/model_optimization/illustrated-speculative-decoding.md)
- [09_inference_system/sglang/hicache_deep_dive.md](09_inference_system/sglang/hicache_deep_dive.md)

</details>



## Purpose and Scope
This page details the hardware interconnects, superchip architectures, GPUDirect verification workflows, HBM memory evolution, and heterogeneous compute units (AMX vs. Tensor Core) for modern AI infrastructure. It covers physical topologies, bandwidth parameters, data paths, and underlying code/API patterns.

Sources: `[01_hardware_architecture/superchips/nvidia_gb300.md:1-10]()`, `[01_hardware_architecture/nvlink/nvlink_intro.md:1-25]()`

---

## 1. NVLink and NVLink-C2C Interconnect Architecture

NVLink replaces traditional PCIe buses with high-speed point-to-point links designed to bypass CPU bottlenecks, enabling multi-GPU scaling and unified memory semantics.

### Protocol and Physical Layer Evolution

NVLink employs PAM-4 or NRZ signaling with Flit-based transmission achieving over 94% payload efficiency. NVLink-C2C provides chip-to-chip connectivity inside superchips at 900 GB/s bidirectional bandwidth (`[01_hardware_architecture/superchips/nvidia_gb300.md:50-55]()`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        NVLinkDriver["cudaDeviceEnablePeerAccess\n[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:180-185]()"]
        P2PAPI["cudaMemcpyPeerAsync\n[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:195-200]()"]
        UVA["Unified Virtual Addressing (UVA)\n[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:65-72]()"]
    end
    subgraph "NaturalLanguageSpace"
        NL_NVLink["NVLink / NVSwitch Fabric\n[01_hardware_architecture/nvlink/nvlink_intro.md:20-35]()"]
        NL_C2C["NVLink-C2C CPU-GPU Interconnect\n[01_hardware_architecture/superchips/nvidia_gb300.md:50-55]()"]
    end
    NL_NVLink -->|maps to| UVA
    NL_C2C -->|invokes| NVLinkDriver
    UVA --> P2PAPI
```
*Diagram Title: "Mapping NVLink Concepts to CUDA Code Entities"*

Sources: `[01_hardware_architecture/nvlink/nvlink_intro.md:70-120]()`, `[01_hardware_architecture/superchips/nvidia_gb300.md:50-56]()`, `[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:65-72]()`, `[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:180-200]()`

---

## 2. Grace Blackwell (GB300) and Grace Hopper (GH200) Superchips

Superchips integrate ARM Neoverse CPUs with Blackwell/Hopper GPUs via NVLink-C2C, delivering massive high-bandwidth channels directly between CPU and GPU memory domains.

### GB300 NVL72 Topology and Specifications

The GB300 system links 36 Grace CPUs and 72 Blackwell Ultra GPUs into a unified compute domain (`[01_hardware_architecture/superchips/nvidia_gb300.md:7-10]()`).

```mermaid
graph LR
    subgraph "GB300_NVL4_Node"
        CPU0["Grace CPU 0\n[01_hardware_architecture/superchips/nvidia_gb300.md:68-72]()"]
        CPU1["Grace CPU 1\n[01_hardware_architecture/superchips/nvidia_gb300.md:74-78]()"]
        GPU0["Blackwell GPU 0\n[01_hardware_architecture/superchips/nvidia_gb300.md:70]()"]
        GPU1["Blackwell GPU 1\n[01_hardware_architecture/superchips/nvidia_gb300.md:71]()"]
        GPU2["Blackwell GPU 2\n[01_hardware_architecture/superchips/nvidia_gb300.md:76]()"]
        GPU3["Blackwell GPU 3\n[01_hardware_architecture/superchips/nvidia_gb300.md:77]()"]
    end
    CPU0 <== "NVLink-C2C 450GB/s" ==> GPU0
    CPU0 <== "NVLink-C2C 450GB/s" ==> GPU1
    CPU1 <== "NVLink-C2C 450GB/s" ==> GPU2
    CPU1 <== "NVLink-C2C 450GB/s" ==> GPU3
    CPU0 <== "Clinks ~150GB/s" ==> CPU1
```
*Diagram Title: "GB300 NVL4 Interconnect Topology"*

Sources: `[01_hardware_architecture/superchips/nvidia_gb300.md:1-60]()`, `[01_hardware_architecture/superchips/nvidia_gb300.md:81-99]()`

---

## 3. GPUDirect Verification: P2P, RDMA, and Storage (GDS)

GPUDirect bypasses CPU host memory to optimize data paths between GPUs, NICs, and storage devices.

### GPUDirect P2P, RDMA and GDS Data Flows
- **GPUDirect P2P**: Direct D2D transfer via PCIe Switch or NVLink (`[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:38-46]()`).
- **GPUDirect RDMA**: NIC directly reads/writes GPU BAR memory via `ibv_reg_mr` (`[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:80-90]()`).
- **GPUDirect Storage (GDS)**: Bypasses Page Cache and bounce buffers using `cuFileRead` (`[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:130-140]()`) via `nvidia-fs.ko`.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CuFile["cuFileRead / libcufile\n[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:134-136]()"]
        NvidiaFs["nvidia-fs.ko Kernel Module\n[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:135-145]()"]
        IbvMr["ibv_reg_mr (RDMA)\n[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:80-85]()"]
        P2PEnable["cudaDeviceEnablePeerAccess\n[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:180-185]()"]
    end
    subgraph "NaturalLanguageSpace"
        GDS["GPUDirect Storage (GDS)"]
        GDR["GPUDirect RDMA"]
        GD_P2P["GPUDirect P2P"]
    end
    GDS --> CuFile
    CuFile --> NvidiaFs
    GDR --> IbvMr
    GD_P2P --> P2PEnable
```
*Diagram Title: "GPUDirect Subsystems Mapped to Code Entities"*

Sources: `[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:1-95]()`, `[01_hardware_architecture/gpudirect/01_gpudirect_technology.md:130-155]()`, `[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:1-60]()`, `[01_hardware_architecture/gpudirect/02_gpudirect_p2p.md:180-185]()`

---

## 4. HBM Evolution and Memory Subsystem

High Bandwidth Memory (HBM) uses 3D die stacking and TSV technology with ultra-wide interfaces to overcome the memory wall (`[01_hardware_architecture/performance/01_hbm_evolution.md:1-10]()`).

### HBM Generations and Metrics

| Generation | Stack Bandwidth | Max Stack Count | Max Bus Width | Max Total Bandwidth | Representative GPU |
| :--------- | :-------------- | :-------------- | :------------ | :------------------ | :----------------- |
| HBM2       | 307 GB/s        | 4               | 4096-bit      | 900 GB/s            | V100 (32 GB)       |
| **HBM2e**  | **410 GB/s**    | **5**           | **5120-bit**  | **2039 GB/s**       | A100 (80 GB)       |
| HBM3       | 665 GB/s        | 6               | 6144-bit      | 3.35 TB/s           | H100 (80 GB)       |
| HBM3e      | 1.15 TB/s       | 8               | 8192-bit      | 4.8 TB/s            | H200 / B200        |

> **Profiling Note**: As noted in `[01_hardware_architecture/performance/01_hbm_evolution.md:75-80]()`, measuring true HBM bandwidth requires SM-driven kernels (e.g., `03_hbm_bandwidth_bench.cu`), whereas Copy Engine (`cudaMemcpy`) only reaches ~40% of peak.

Sources: `[01_hardware_architecture/performance/01_hbm_evolution.md:1-55]()`, `[01_hardware_architecture/performance/01_hbm_evolution.md:70-85]()`

---

## 5. Heterogeneous Compute: Intel AMX vs NVIDIA Tensor Core

Comparing CPU-based matrix extensions (Intel AMX) with GPU Tensor Cores for inference and preprocessing pipelines (`[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:1-15]()`).

### Comparison Table

| Dimension | Intel AMX (Sapphire Rapids) | NVIDIA Tensor Core (RTX 5090 / Blackwell) |
| :-------- | :-------------------------- | :---------------------------------------- |
| Core Type | AVX-512 + AMX tile (8x1KB) `[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:11-19]()` | 5th Gen Tensor Core (170 SMs) `[01_hardware_architecture/superchips/nvidia_gb300.md:18-20]()` |
| BF16 Math | `tdpbf16ps` `[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:15-18]()` | High-throughput Warp Tensor Instructions    |
| Memory    | DDR5 (~480 GB/s) `[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:40-45]()` | GDDR7 / HBM3e (1.79 TB/s - 8.0 TB/s)      |
| Latency   | Ultra-low (No PCIe overhead)| Requires PCIe transfer                    |
| Best For  | Small batch inference (<4)  | Large batch training & high-throughput    |

Sources: `[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:1-55]()`, `[01_hardware_architecture/performance/03_amx_vs_tensorcore.md:60-105]()`, `[01_hardware_architecture/superchips/nvidia_gb300.md:15-20]()`

---

# Page: NVIDIA GPU Microarchitecture and Ascend/TPU

# NVIDIA GPU Microarchitecture and Ascend/TPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/README.md](01_hardware_architecture/README.md)
- [01_hardware_architecture/ascend/Ascend950_微架构速查.md](01_hardware_architecture/ascend/Ascend950_微架构速查.md)
- [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md](01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md)
- [01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md](01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md)
- [01_hardware_architecture/nvidia/README.md](01_hardware_architecture/nvidia/README.md)
- [01_hardware_architecture/nvidia/mig_hands_on.md](01_hardware_architecture/nvidia/mig_hands_on.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md](01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/README.md](01_hardware_architecture/nvidia/understand_gpu_architecture/README.md)
- [01_hardware_architecture/nvlink/nvlink_diagnostics.md](01_hardware_architecture/nvlink/nvlink_diagnostics.md)
- [01_hardware_architecture/pcie/09_cxl_cli_tools.md](01_hardware_architecture/pcie/09_cxl_cli_tools.md)
- [02_dpu_programming/README.md](02_dpu_programming/README.md)
- [02_dpu_programming/doca/doca_programming_guide.md](02_dpu_programming/doca/doca_programming_guide.md)
- [02_gpu_programming/04_profiling/07_nsight_systems_cli.md](02_gpu_programming/04_profiling/07_nsight_systems_cli.md)
- [02_gpu_programming/04_profiling/08_p2p_bandwidth.md](02_gpu_programming/04_profiling/08_p2p_bandwidth.md)
- [05_model_training_and_fine_tuning/README.md](05_model_training_and_fine_tuning/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/README.md](05_model_training_and_fine_tuning/ai_ops_design/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md](05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md)
- [05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md](05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md)
- [05_model_training_and_fine_tuning/sft_example/README.md](05_model_training_and_fine_tuning/sft_example/README.md)
- [05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb](05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb)
- [05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md](05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md)
- [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md](09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md)
- [09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png](09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png)
- [09_inference_system/deepseek_ascend/img/dsasc02_data_path.png](09_inference_system/deepseek_ascend/img/dsasc02_data_path.png)
- [09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png](09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png)

</details>



## Purpose and Scope

This page delivers a technical deep dive into modern AI hardware accelerators, focusing on NVIDIA's GPGPU microarchitecture evolution (Volta to Blackwell), hardware-level Multi-Instance GPU (MIG) virtualization, and a comparative architectural analysis against Domain-Specific Architectures (DSAs) such as the Huawei Ascend 950 (featuring FlashMLA sparse attention operators) and Google TPU systolic arrays [01_hardware_architecture/README.md:32-72]().

---

## 1. NVIDIA GPU Microarchitecture Deep Dive (Volta to Blackwell)

NVIDIA data-center accelerators are structured around a hierarchy of Streaming Multiprocessors (SMs), high-bandwidth memory (HBM), and specialized matrix-multiply engines known as Tensor Cores [01_hardware_architecture/README.md:36-45](). 

### Architectural Evolution and Tensor Cores
Each generation of NVIDIA hardware refines the SIMT (Single Instruction, Multiple Threads) execution model by scaling specialized matrix hardware:
* **Volta (V100)**: Introduced Tensor Cores supporting mixed-precision FP16/FP32 matrix multiply-accumulate operations (`MMA`).
* **Ampere (A100)**: Added TF32 (TensorFloat-32) for drop-in FP32 acceleration, structural sparsity (2:4 sparse Tensor Cores), and HBM2e memory subsystems [01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md]().
* **Hopper (H100) & Blackwell (B200/GB300)**: Shifted focus toward FP8 and FP4 precisions, asynchronous copy pipelines (`cp.async`), and hardware-accelerated Transformer Engine dynamic scaling [01_hardware_architecture/README.md:38-45]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["StreamingMultiprocessor"] --> B["TensorCoreEngine"]
      B --> C["GlobalMemoryHBM"]
      C --> D["SharedMemoryL1Cache"]
    end
    subgraph "CodeEntitySpace"
      E["__shared__ float smem[]"] --> F["mma.sync"]
      F --> G["cp.async.cg.shared.global"]
      G --> H["cudaStream_t"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    classDef default stroke:#000,fill:none;
```

### Sources
- `01_hardware_architecture/README.md`:36-45
- `01_hardware_architecture/nvidia/README.md`:1-20
- `01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md`:1-50

---

## 2. Multi-Instance GPU (MIG) Virtualization

Multi-Instance GPU (MIG), introduced with the Ampere architecture (A100), allows a single physical GPU to be partitioned into up to seven hardware-isolated instances [01_hardware_architecture/nvidia/README.md:20-24](). Unlike software-level time-slicing, MIG provides hardware-enforced fault isolation and quality of service (QoS) for memory bandwidth, L2 cache allocation, and SM compute engines.

### Partitioning Hierarchy
* **GPU Instances (GI)**: Slices of the physical GPU containing distinct combinations of SMs, memory controllers, and DMA engines.
* **Compute Instances (CI)**: Sub-partitions of a GPU Instance that allocate a specific fraction of the parent GI's streaming multiprocessors.

```bash
# Query current MIG status and available profiles
nvidia-smi mig -lgip

# Create a GPU instance (e.g., 1g.10gb profile)
nvidia-smi mig -cgi 19 -C
```

### Sources
- `01_hardware_architecture/README.md`:20-24
- `01_hardware_architecture/nvidia/mig_hands_on.md`:1-40

---

## 3. GPGPU vs NPU Architectural Comparison

As large language models dominate infrastructure workloads, hardware design choices have diverged into two main paradigms: General-Purpose GPUs (GPGPUs) and Domain-Specific NPUs (DSAs).

| Architectural Dimension | NVIDIA GPGPU (e.g., Hopper / Blackwell) | Domain-Specific NPU (e.g., Ascend 950 / Google TPU) |
| :--- | :--- | :--- |
| **Core Execution Model** | SIMT with warp schedulers and general-purpose registers | Systolic Arrays / Cube-Vector decoupled pipelines |
| **Programming Flexibility** | High (native CUDA C++, PTX, arbitrary control flow) | Domain-specific DSLs (TileLang, XLA, specialized operator libraries) |
| **Precision Support** | FP64, FP32, TF32, FP16, FP8, FP4 | Optimized for low-precision INT8, FP8, FP4, BF16 |
| **Interconnect Integration** | NVLink / NVSwitch, high-radix GPU-to-GPU fabric | Dedicated high-speed mesh and on-chip routing |
| **Energy Efficiency (TOPS/W)** | Moderate (sacrifices peak efficiency for universal compute) | Extremely High (specialized data paths, fixed-function pipelines) |

### Sources
- `01_hardware_architecture/README.md`:32-36
- `01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md`:1-45

---

## 4. Huawei Ascend 950 Microarchitecture and FlashMLA

The Huawei Ascend 950 NPU architecture represents a dedicated DSA design optimized for transformer workloads. Detailed through the official FlashMLA sparse attention release, the microarchitecture exposes distinct hardware constraints and data-path mechanics [01_hardware_architecture/README.md:65-71]().

### AI Core Structure: 1 Cube + 2 Vector
Each AI Core on the Ascend 950 comprises:
* **1 CUBE Core**: Capable of 4096 FMA/cycle (with HF32 mode enabled) [01_hardware_architecture/ascend/Ascend950_微架构速查.md:5-14]().
* **2 VECTOR (AIV) Cores**: Responsible for vector operations, dequantization, and memory shuffling. Dual vector cores are required to prevent data-movement bottlenecks against the high throughput of the CUBE core [01_hardware_architecture/ascend/Ascend950_微架构速查.md:43-46]().

### Memory Hierarchy and Pipeline Constraints
* **L1 Cache**: 512 KB, partitioned into two distinct banks (`0-256K` and `256-512K`). Tensors must be split across both banks to saturate memory bandwidth [01_hardware_architecture/ascend/Ascend950_微架构速查.md:15-20]().
* **MTE2 Queue Depth**: Limited to 16 in-flight requests per Vector Core, requiring strip-mining techniques like `gather2` (`burst_count=2`) to fetch multiple tokens per issue [01_hardware_architecture/ascend/Ascend950_微架构速查.md:24-27]().
* **FixPipe**: Unloads accumulation results from `L0C` to Unified Buffer (UB) at a rate of 128 Byte/cycle/AI Core [01_hardware_architecture/ascend/Ascend950_微架构速查.md:27]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      GM["GlobalMemoryGM"] --> MTE2["MemoryTransferEngine2"]
      MTE2 --> UB["UnifiedBufferUB"]
      UB --> SIMD["SIMDVectorFilter"]
      SIMD --> L1["L1CacheDualBank"]
      L1 --> L0["L0A_L0B_Buffers"]
      L0 --> Cube["CubeMatrixMultiplyUnit"]
      Cube --> L0C["L0C_Accumulator"]
      L0C --> FixPipe["FixPipeUnloader"]
      FixPipe --> GM
    end
    subgraph "CodeEntitySpace"
      KBody["kernel_body.h"] --> Config["config.h"]
      Config --> Gather2["gather2_macro"]
      Gather2 --> ND2NZ["nd2nz_layout_conversion"]
    end
    MTE2 -.-> KBody
    SIMD -.-> ND2NZ
    Cube -.-> Config
    FixPipe -.-> Gather2

    classDef default stroke:#000,fill:none;
```

### FlashMLA Sparse Attention Operators
FlashMLA implements DeepSeek Sparse Attention (DSA) on the Ascend platform, achieving high utilization during prefill and decoding phases through:
1. **Online Softmax & Skip-Scale**: Managing running maximums and sum-exps with a rescale threshold (`RESCALE_THRES = 6`) to avoid expensive intermediate scaling operations [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md:43-72]().
2. **Layout Transformation**: Because BIU hardware requires both source and destination to be contiguous for direct merging, KV cache data is explicitly routed through the UB and transformed from ND layout to NZ layout using SIMD vector instructions prior to L1 staging [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md:143-150]().

### Sources
- `01_hardware_architecture/README.md`:65-71
- `01_hardware_architecture/ascend/Ascend950_微架构速查.md`:1-57
- `01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md`:1-156
- `09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md`:42-78

---

## 5. Google TPU Systolic Array Notes

Google Tensor Processing Units (TPUs) discard traditional general-purpose instruction decoders and thread schedulers in favor of **systolic arrays** [01_hardware_architecture/README.md:53-58]().

### Systolic Execution Principles
* **Data Flow**: PEs (Processing Elements) are arranged in a grid. Data streams rhythmically through the array of multipliers and accumulators without requiring intermediate register file lookups.
* **XLA Compilation**: TPU execution depends heavily on the Accelerated Linear Algebra (XLA) compiler, which fuses operations and optimizes memory layouts statically before dispatching kernels to the systolic matrix unit.

### Sources
- `01_hardware_architecture/README.md`:53-58

---

# Page: Accelerator Programming

# Accelerator Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/nvidia/README.md](01_hardware_architecture/nvidia/README.md)
- [01_hardware_architecture/nvidia/mig_hands_on.md](01_hardware_architecture/nvidia/mig_hands_on.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md](01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/README.md](01_hardware_architecture/nvidia/understand_gpu_architecture/README.md)
- [01_hardware_architecture/nvlink/nvlink_diagnostics.md](01_hardware_architecture/nvlink/nvlink_diagnostics.md)
- [02_dpu_programming/README.md](02_dpu_programming/README.md)
- [02_dpu_programming/doca/doca_programming_guide.md](02_dpu_programming/doca/doca_programming_guide.md)
- [02_gpu_programming/02_cuda/16_async_copy_pipeline.md](02_gpu_programming/02_cuda/16_async_copy_pipeline.md)
- [02_gpu_programming/02_cuda/17_roofline_optimization.md](02_gpu_programming/02_cuda/17_roofline_optimization.md)
- [02_gpu_programming/02_cuda/18_cuda_debugging.md](02_gpu_programming/02_cuda/18_cuda_debugging.md)
- [02_gpu_programming/02_cuda/README.md](02_gpu_programming/02_cuda/README.md)
- [02_gpu_programming/02_cuda/code/16_async_copy_bench.cu](02_gpu_programming/02_cuda/code/16_async_copy_bench.cu)
- [02_gpu_programming/02_cuda/code/18_debug_demo.cu](02_gpu_programming/02_cuda/code/18_debug_demo.cu)
- [02_gpu_programming/02_cuda/code/README.md](02_gpu_programming/02_cuda/code/README.md)
- [02_gpu_programming/04_profiling/07_nsight_systems_cli.md](02_gpu_programming/04_profiling/07_nsight_systems_cli.md)
- [02_gpu_programming/04_profiling/08_p2p_bandwidth.md](02_gpu_programming/04_profiling/08_p2p_bandwidth.md)
- [02_gpu_programming/04_profiling/README.md](02_gpu_programming/04_profiling/README.md)
- [02_gpu_programming/README.md](02_gpu_programming/README.md)
- [02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md](02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md)
- [02_npu_programming/07_rag_on_npu/rag_eval.py](02_npu_programming/07_rag_on_npu/rag_eval.py)
- [02_npu_programming/07_rag_on_npu/rag_eval_ragas.py](02_npu_programming/07_rag_on_npu/rag_eval_ragas.py)
- [02_npu_programming/07_rag_on_npu/rag_pipeline.py](02_npu_programming/07_rag_on_npu/rag_pipeline.py)
- [02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md](02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md)
- [02_npu_programming/11_llm_inference/02_fp16_nan_debug.md](02_npu_programming/11_llm_inference/02_fp16_nan_debug.md)
- [02_npu_programming/11_llm_inference/README.md](02_npu_programming/11_llm_inference/README.md)
- [02_npu_programming/11_llm_inference/llm_inference.py](02_npu_programming/11_llm_inference/llm_inference.py)
- [02_npu_programming/README.md](02_npu_programming/README.md)

</details>



## Purpose and Scope
This page provides a high-level overview of accelerator programming curricula, benchmarking suites, and tooling for NVIDIA GPUs (CUDA), Huawei Ascend NPUs (CANN/Ascend C), and NVIDIA BlueField DPUs (DOCA). It bridges the gap between hardware architecture and high-performance kernel implementation, offering structured learning paths and benchmark codes for SIMT/Tile-based models, profiling, and multi-accelerator execution.

Sources: `02_gpu_programming/README.md:1-13`, `02_npu_programming/README.md:1-4`, `02_dpu_programming/README.md:1-10`

---

## 3.1 CUDA Programming Curriculum

The CUDA curriculum spans fundamental execution models to modern tile-based asynchronous architectures. It transitions learners from the classical SIMT (Single-Instruction Multiple-Threads) model—organized via Grids, Blocks, Warps, and Threads—to tile-based abstractions targeting Tensor Cores [02_gpu_programming/README.md:35-43]. Key topics include asynchronous copy pipelines (`cp.async`), shared memory bank conflict mitigation via padding and swizzling, Warp-level primitives, CUDA Graphs for launch overhead reduction, and TileLang compiler integration.

For a comprehensive breakdown of articles and benchmarks, see the [CUDA Programming Curriculum](#3.1) and `02_gpu_programming/02_cuda/README.md` [02_gpu_programming/02_cuda/README.md:1-124].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SIMTExecutionModel"] --> B["TileBasedProgramming"]
        C["AsyncCopyPipeline"] --> D["TensorCoreGEMM"]
    end
    subgraph "CodeEntitySpace"
        B --> E["cuTile / wmma::fragment"]
        C --> F["cp_async / cuda::pipeline"]
        D --> G["cudaTensorCoreGemm"]
    end
```
Sources: `02_gpu_programming/README.md:35-67`, `02_gpu_programming/02_cuda/README.md:1-124`

---

## 3.2 Profiling, Benchmarking and Debugging

Writing correct kernels is only the first step; validating hardware utilization requires rigorous profiling across kernel, system, and fabric layers. This domain covers Nsight Compute (`ncu`) for microarchitectural kernel analysis (SM occupancy, memory throughput), Nsight Systems (`nsys`) for CPU-GPU timelines and NCCL scheduling, `compute-sanitizer` for memory safety and race detection, and `cuda-gdb` for register/shared memory inspection [02_gpu_programming/04_profiling/README.md:1-12, 02_gpu_programming/02_cuda/18_cuda_debugging.md:1-12]. Additionally, tools like `nvbandwidth` evaluate HBM and PCIe limits [02_gpu_programming/04_profiling/README.md:20-27].

For detailed workflows, roofline analysis guides, and debugging standard operating procedures, see the [Profiling, Benchmarking and Debugging](#3.2) and `02_gpu_programming/04_profiling/README.md` [02_gpu_programming/04_profiling/README.md:1-35].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["KernelProfiling"] --> I["SystemTimeline"]
        J["MemorySafety"] --> K["BandwidthMeasurement"]
    end
    subgraph "CodeEntitySpace"
        I --> L["nsys profile"]
        H --> M["ncu --section ComputeWorkloadAnalysis"]
        J --> N["compute-sanitizer --tool racecheck"]
        K --> O["nvbandwidth"]
    end
```
Sources: `02_gpu_programming/04_profiling/README.md:1-35`, `02_gpu_programming/02_cuda/18_cuda_debugging.md:1-125`

---

## 3.3 Ascend NPU Programming

Ascend NPU programming bridges Huawei's DaVinci architecture (featuring Cube, Vector, and Scalar processing units) with standard deep learning frameworks [02_npu_programming/README.md:1-68]. Developers utilize PyTorch via `torch_npu` for rapid migration (replacing `.cuda()` with `.npu()`) or leverage MindSpore for native static/dynamic graph execution [02_npu_programming/README.md:30-42]. The ecosystem includes `npu-smi` and `ascend-dmi` for hardware telemetry, Ascend C for custom operator development via `msopgen`, and reference pipelines covering FlashAttention, DDP distributed training, LoRA fine-tuning, and NPU-backed RAG workflows (`rag_pipeline.py`) [02_npu_programming/README.md:7-22, 02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-25].

For full architectural deep-dives, migration strategies, and mini-GPT implementations, see the [Ascend NPU Programming](#3.3) and `02_npu_programming/README.md` [02_npu_programming/README.md:1-121].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P["AscendRuntime"] --> Q["FrameworkAdapter"]
        R["HardwareDiagnostics"] --> S["DistributedTraining"]
    end
    subgraph "CodeEntitySpace"
        P --> T["AscendCL / CANN"]
        Q --> U["torch_npu / MindSpore"]
        R --> V["npu-smi / ascend-dmi"]
        S --> W["HCCL AllReduce"]
    end
```
Sources: `02_npu_programming/README.md:1-121`, `02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-25`

---

# Page: CUDA Programming Curriculum

# CUDA Programming Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/README.md](02_gpu_programming/01_environment/README.md)
- [02_gpu_programming/02_cuda/01_gpu_programming_introduction.md](02_gpu_programming/02_cuda/01_gpu_programming_introduction.md)
- [02_gpu_programming/02_cuda/02_cuda_cores.md](02_gpu_programming/02_cuda/02_cuda_cores.md)
- [02_gpu_programming/02_cuda/05_cuda_numa_api.md](02_gpu_programming/02_cuda/05_cuda_numa_api.md)
- [02_gpu_programming/02_cuda/06_device_attributes.md](02_gpu_programming/02_cuda/06_device_attributes.md)
- [02_gpu_programming/02_cuda/07_cuda_streams_concurrency.md](02_gpu_programming/02_cuda/07_cuda_streams_concurrency.md)
- [02_gpu_programming/02_cuda/08_kernel_launch_latency.md](02_gpu_programming/02_cuda/08_kernel_launch_latency.md)
- [02_gpu_programming/02_cuda/09_cuda_graphs.md](02_gpu_programming/02_cuda/09_cuda_graphs.md)
- [02_gpu_programming/02_cuda/10_reduction.md](02_gpu_programming/02_cuda/10_reduction.md)
- [02_gpu_programming/02_cuda/11_tensor_core_gemm.md](02_gpu_programming/02_cuda/11_tensor_core_gemm.md)
- [02_gpu_programming/02_cuda/12_gpu_memory_management.md](02_gpu_programming/02_cuda/12_gpu_memory_management.md)
- [02_gpu_programming/02_cuda/13_shared_memory_bank_conflict.md](02_gpu_programming/02_cuda/13_shared_memory_bank_conflict.md)
- [02_gpu_programming/02_cuda/assets/GPU-CPU-architecture-block-diagram.jpg](02_gpu_programming/02_cuda/assets/GPU-CPU-architecture-block-diagram.jpg)
- [02_gpu_programming/02_cuda/assets/spider-man-ray-tracing.png](02_gpu_programming/02_cuda/assets/spider-man-ray-tracing.png)
- [02_gpu_programming/02_cuda/bank-conflict-visual.html](02_gpu_programming/02_cuda/bank-conflict-visual.html)
- [02_gpu_programming/02_cuda/code/05_cuda_numa_demo.cu](02_gpu_programming/02_cuda/code/05_cuda_numa_demo.cu)
- [02_gpu_programming/02_cuda/code/06_device_attributes.cu](02_gpu_programming/02_cuda/code/06_device_attributes.cu)
- [02_gpu_programming/02_cuda/code/07_streams_concurrency_bench.cu](02_gpu_programming/02_cuda/code/07_streams_concurrency_bench.cu)
- [02_gpu_programming/02_cuda/code/08_kernel_launch_latency.cu](02_gpu_programming/02_cuda/code/08_kernel_launch_latency.cu)
- [02_gpu_programming/02_cuda/code/09_cuda_graphs_demo.cu](02_gpu_programming/02_cuda/code/09_cuda_graphs_demo.cu)
- [02_gpu_programming/02_cuda/code/10_reduction_bench.cu](02_gpu_programming/02_cuda/code/10_reduction_bench.cu)
- [02_gpu_programming/02_cuda/code/11_tensor_core_gemm_bench.cu](02_gpu_programming/02_cuda/code/11_tensor_core_gemm_bench.cu)
- [02_gpu_programming/02_cuda/code/13_bank_conflict_bench.cu](02_gpu_programming/02_cuda/code/13_bank_conflict_bench.cu)
- [02_gpu_programming/02_cuda/gpu-memory-visual.html](02_gpu_programming/02_cuda/gpu-memory-visual.html)
- [02_gpu_programming/03_tilelang/01_tilelang_quick_start.md](02_gpu_programming/03_tilelang/01_tilelang_quick_start.md)
- [02_gpu_programming/03_tilelang/README.md](02_gpu_programming/03_tilelang/README.md)
- [02_gpu_programming/04_profiling/01_nvbandwidth_best_practices.md](02_gpu_programming/04_profiling/01_nvbandwidth_best_practices.md)
- [02_npu_programming/06_advanced/02_gpu_to_npu_migration.md](02_npu_programming/06_advanced/02_gpu_to_npu_migration.md)
- [04_cloud_native_ai_platform/k8s/04_lws_intro.md](04_cloud_native_ai_platform/k8s/04_lws_intro.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/chatbox_intent_recognition_and_semantic_understanding.md](06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/chatbox_intent_recognition_and_semantic_understanding.md)
- [08_agentic_system/agent_skills/pdf_translator/test_output.md](08_agentic_system/agent_skills/pdf_translator/test_output.md)

</details>



## Purpose and Scope
This document outlines the advanced CUDA programming curriculum for the `ForceInjection/AI-fundamentals` repository (`[02_gpu_programming/02_cuda/01_gpu_programming_introduction.md]()`). It provides an in-depth technical reference spanning the Single-Instruction Multiple-Threads (SIMT) execution model, hardware device attributes, tile-based programming paradigms via TileLang, stream-based concurrency, CUDA graphs, reduction optimizations, Tensor-Core GEMM pipelines, shared-memory bank conflict mitigation, asynchronous copy workflows, and memory management.

Sources: `[02_gpu_programming/02_cuda/01_gpu_programming_introduction.md]()`, `[02_gpu_programming/03_tilelang/README.md]()`

---

## 1. SIMT Execution Model and Device Attributes

Modern NVIDIA GPUs execute code via the Single-Instruction Multiple-Threads (SIMT) architecture, organizing work hierarchically into grids, thread blocks, and warps (`[02_gpu_programming/02_cuda/01_gpu_programming_introduction.md]()`). To query underlying hardware capabilities dynamically rather than relying on compile-time assumptions, the runtime API provides `cudaDeviceGetAttribute` (`[02_gpu_programming/02_cuda/06_device_attributes.md]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HardwareCapabilityQuery"] --> B["PCIeAtomicSupport"]
        A --> C["ManagedMemoryAccess"]
    end
    subgraph "CodeEntitySpace"
        D["cudaDeviceGetAttribute"] --> E["cudaDevAttrHostNativeAtomicSupported"]
        D --> F["cudaDevAttrConcurrentManagedAccess"]
        D --> G["cudaDevAttrCooperativeLaunch"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Associating hardware capability concepts with `cudaDeviceGetAttribute` attributes and runtime query functions.*

Sources: `[02_gpu_programming/02_cuda/01_gpu_programming_introduction.md]()`, `[02_gpu_programming/02_cuda/06_device_attributes.md]()`, `[02_gpu_programming/02_cuda/code/06_device_attributes.cu]()`

---

## 2. Tile-Based Models and TileLang Abstraction

Traditional SIMT programming forces developers to manually manage warp-level intrinsics, index calculations, and register tiling. Tile-based domain-specific languages like **TileLang** elevate the programming abstraction by treating data tiles as first-class citizens (`[02_gpu_programming/03_tilelang/README.md]()`).

```mermaid
graph TD
    T1["PythonicDSLCode"] --> T2["TileLangCompiler"]
    T2 --> T3["T.Kernel"]
    T2 --> T4["T.alloc_shared"]
    T2 --> T5["T.gemm"]
    T3 --> T6["GeneratedOptimizedPTX/CUDA"]
```
*Diagram 2: TileLang compilation flow from Python API constructs to low-level GPU kernels.*

Sources: `[02_gpu_programming/03_tilelang/README.md]()`, `[02_gpu_programming/03_tilelang/01_tilelang_quick_start.md]()`

---

## 3. Streams, Concurrency, and Kernel Launch Optimization

Default streams enforce synchronous, serial execution. Explicit streams (`cudaStreamCreate`) enable overlapping Host-to-Device (H2D) transfers, kernel execution, and Device-to-Host (D2H) transfers across asynchronous copy engines (`[02_gpu_programming/02_cuda/07_cuda_streams_concurrency.md]()`).

```c
// Example asynchronous stream execution pattern
cudaMemcpyAsync(d_in[i], h_in[i], size, cudaMemcpyHostToDevice, stream[i]);
my_kernel<<<grid, block, 0, stream[i]>>>(d_in[i], d_out[i], N);
cudaMemcpyAsync(h_out[i], d_out[i], size, cudaMemcpyDeviceToHost, stream[i]);
```

Kernel launches carry a fixed CPU-to-GPU dispatch overhead of approximately ~2.3–2.6 μs (`[02_gpu_programming/02_cuda/08_kernel_launch_latency.md]()`). Small, highly frequent kernels can easily become launch-bound rather than compute-bound.

Sources: `[02_gpu_programming/02_cuda/07_cuda_streams_concurrency.md]()`, `[02_gpu_programming/02_cuda/08_kernel_launch_latency.md]()`, `[02_gpu_programming/02_cuda/code/07_streams_concurrency_bench.cu]()`, `[02_gpu_programming/02_cuda/code/08_kernel_launch_latency.cu]()`

---

## 4. CUDA Graphs and Execution Recording

To eliminate repetitive launch latency in iterative solvers or inference engines, **CUDA Graphs** decouple the submission phase from execution (`[02_gpu_programming/02_cuda/09_cuda_graphs.md]()`).

```mermaid
graph TD
    GC1["cudaStreamBeginCapture"] --> GC2["RecordKernelNodes"]
    GC2 --> GC3["cudaStreamEndCapture"]
    GC3 --> GC4["cudaGraphInstantiate"]
    GC4 --> GC5["cudaGraphLaunch"]
```
*Diagram 3: CUDA Graph capture and launch lifecycle.*

Sources: `[02_gpu_programming/02_cuda/09_cuda_graphs.md]()`, `[02_gpu_programming/02_cuda/code/09_cuda_graphs_demo.cu]()`

---

## 5. Reduction Algorithms and Warp Shuffle

Reduction kernels aggregate array elements via tree-based patterns. Optimizing reductions requires eliminating warp divergence, preventing shared-memory bank conflicts, and leveraging warp shuffle intrinsics (`[02_gpu_programming/02_cuda/10_reduction.md]()`).

```c
// Warp-level reduction using shuffle down
for (int offset = 16; offset > 0; offset /= 2) {
    mySum += __shfl_down_sync(0xffffffff, mySum, offset);
}
```

Sources: `[02_gpu_programming/02_cuda/10_reduction.md]()`, `[02_gpu_programming/02_cuda/code/10_reduction_bench.cu]()`

---

## 6. Tensor-Core GEMM and Async Copy Pipelines

Tensor Cores accelerate matrix multiply-accumulate (MMA) operations. High-performance General Matrix Multiplication (GEMM) kernels utilize asynchronous copy instructions (`cp.async`) to hide HBM latency by staging data through shared memory (`[02_gpu_programming/02_cuda/11_tensor_core_gemm.md]()`).

```mermaid
graph TD
    S1["HBMGlobalMemory"] -->|"cp.async"| S2["SharedMemoryTile"]
    S2 -->|"wmma::load_matrix_sync"| S3["WarpRegisters"]
    S3 -->|"nvcuda::wmma::mma_sync"| S4["TensorCoreUnits"]
```
*Diagram 4: Data movement pipeline for Tensor Core GEMM operations.*

Sources: `[02_gpu_programming/02_cuda/11_tensor_core_gemm.md]()`, `[02_gpu_programming/02_cuda/code/11_tensor_core_gemm_bench.cu]()`

---

## 7. Shared-Memory Bank Conflicts and Memory Management

Shared memory is physically partitioned into 32 independent memory banks. When multiple threads in the same warp access different addresses within the same bank, requests are serialized, causing bank conflicts (`[02_gpu_programming/02_cuda/13_shared_memory_bank_conflict.md]()`).

| Conflict Level | Concurrent Access Pattern | Bandwidth Penalty |
| -------------- | ------------------------- | ----------------- |
| 1-way (None)   | Distinct banks            | 100% (Peak)       |
| 2-way          | 2 threads per bank        | 50%               |
| 32-way         | 32 threads, same bank     | 3.125%            |

Memory management also involves NUMA-aware host allocation (`cudaMallocHost`, `cudaHostAlloc`) and Unified Memory directives (`cudaMemAdvise`, `cudaMemPrefetchAsync`) to optimize cross-socket CPU-GPU communication (`[02_gpu_programming/02_cuda/05_cuda_numa_api.md]()`, `[02_gpu_programming/02_cuda/12_gpu_memory_management.md]()`).

Sources: `[02_gpu_programming/02_cuda/05_cuda_numa_api.md]()`, `[02_gpu_programming/02_cuda/12_gpu_memory_management.md]()`, `[02_gpu_programming/02_cuda/13_shared_memory_bank_conflict.md]()`, `[02_gpu_programming/02_cuda/code/13_bank_conflict_bench.cu]()`

---

# Page: Profiling, Benchmarking and Debugging

# Profiling, Benchmarking and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/03_cuda_metal_install_guide.md](02_gpu_programming/01_environment/03_cuda_metal_install_guide.md)
- [02_gpu_programming/02_cuda/16_async_copy_pipeline.md](02_gpu_programming/02_cuda/16_async_copy_pipeline.md)
- [02_gpu_programming/02_cuda/17_roofline_optimization.md](02_gpu_programming/02_cuda/17_roofline_optimization.md)
- [02_gpu_programming/02_cuda/18_cuda_debugging.md](02_gpu_programming/02_cuda/18_cuda_debugging.md)
- [02_gpu_programming/02_cuda/README.md](02_gpu_programming/02_cuda/README.md)
- [02_gpu_programming/02_cuda/code/16_async_copy_bench.cu](02_gpu_programming/02_cuda/code/16_async_copy_bench.cu)
- [02_gpu_programming/02_cuda/code/18_debug_demo.cu](02_gpu_programming/02_cuda/code/18_debug_demo.cu)
- [02_gpu_programming/02_cuda/code/README.md](02_gpu_programming/02_cuda/code/README.md)
- [02_gpu_programming/04_profiling/02_pcie_bandwidth_measurement.md](02_gpu_programming/04_profiling/02_pcie_bandwidth_measurement.md)
- [02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md](02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md)
- [02_gpu_programming/04_profiling/04_power_management.md](02_gpu_programming/04_profiling/04_power_management.md)
- [02_gpu_programming/04_profiling/05_pcie_transfer_efficiency.md](02_gpu_programming/04_profiling/05_pcie_transfer_efficiency.md)
- [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md](02_gpu_programming/04_profiling/09_gpu_transfer_methods.md)
- [02_gpu_programming/04_profiling/README.md](02_gpu_programming/04_profiling/README.md)
- [02_gpu_programming/04_profiling/code/02_pcie_bandwidth_bench.cu](02_gpu_programming/04_profiling/code/02_pcie_bandwidth_bench.cu)
- [02_gpu_programming/04_profiling/code/03_hbm_bandwidth_bench.cu](02_gpu_programming/04_profiling/code/03_hbm_bandwidth_bench.cu)
- [02_gpu_programming/04_profiling/code/05_pcie_transfer_efficiency.cu](02_gpu_programming/04_profiling/code/05_pcie_transfer_efficiency.cu)
- [02_gpu_programming/04_profiling/code/09_gpu_transfer_methods.cu](02_gpu_programming/04_profiling/code/09_gpu_transfer_methods.cu)
- [02_gpu_programming/04_profiling/code/README.md](02_gpu_programming/04_profiling/code/README.md)
- [02_gpu_programming/04_profiling/gpu-transfer-methods-visual.html](02_gpu_programming/04_profiling/gpu-transfer-methods-visual.html)
- [02_gpu_programming/README.md](02_gpu_programming/README.md)
- [03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md](03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md)
- [03_ai_cluster_ops/03_nccl/README.md](03_ai_cluster_ops/03_nccl/README.md)

</details>



This page covers the profiling, benchmarking, and debugging workflows for high-performance AI infrastructure and GPU-accelerated computing [02_gpu_programming/README.md:11](). It details tools such as Nsight Compute (`ncu`), Nsight Systems (`nsys`), Compute Sanitizer, and `cuda-gdb`, alongside hardware benchmarks measuring High Bandwidth Memory (HBM) and PCIe bandwidth, multi-GPU transfer mechanisms, and hardware power management [02_gpu_programming/04_profiling/README.md:1-35]().

---

## 1. Kernel and System Profiling Workflows

GPU performance analysis requires crossing multiple granularity levels, from individual CUDA kernel execution quality to system-wide timeline interactions between the CPU, GPU, and network fabrics [02_gpu_programming/04_profiling/README.md:5-11](). 

Performance profiling relies on two primary NVIDIA tools:
* **Nsight Compute (`ncu`)**: A kernel-level profiler providing micro-architectural metrics including SM occupancy, memory throughput, and instruction mix [02_gpu_programming/04_profiling/README.md:17]().
* **Nsight Systems (`nsys`)**: A system-wide profiler visualizing CPU-GPU interaction timelines, API launch overheads, and NCCL communication scheduling gaps [02_gpu_programming/04_profiling/README.md:18]().

The profiling workflow connects abstract performance targets to specific code entities and diagnostic CLI commands as shown in the diagram below.

```mermaid
graph TD
    A["SystemTimelineAnalysis"] --> B["nsysCLI"]
    C["KernelExecutionQuality"] --> D["ncuCLI"]
    B --> E["CPU_GPU_Interaction"]
    B --> F["NCCL_Communication"]
    D --> G["SM_Occupancy"]
    D --> H["MemoryThroughput"]
    
    sub5["Code Entity Space"]
    I["07_cuda_streams_concurrency.md"] --> B
    J["17_roofline_optimization.md"] --> D
    K["07_cuda_streams_concurrency_bench.cu"] --> B
    L["11_tensor_core_gemm_bench.cu"] --> D
```
*Diagram 1: Profiling workflow bridging system and kernel analysis to source implementations.*

Sources: `[02_gpu_programming/04_profiling/README.md:1-35]`, `[02_gpu_programming/02_cuda/README.md:45-120]()`

---

## 2. HBM and PCIe Bandwidth Benchmarks

Evaluating memory throughput involves measuring both internal device bandwidth (HBM/GDDR7) and host-to-device (H2D) PCIe interconnect performance [02_gpu_programming/04_profiling/README.md:25-27]().

### HBM Bandwidth Testing
Device-to-device memory copy tests (such as `cudaMemcpyDeviceToDevice` or custom kernels) reveal the actual achievable DRAM bandwidth relative to theoretical maximums [02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md:4-29](). For instance, on an A100-SXM4 platform featuring HBM2e memory, theoretical peak bandwidth reaches approximately 2,039 GB/s, while kernel-driven read/write operations achieve high utilization when hitting L2 cache and DRAM page limits [02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md:13-184]().

### PCIe Bandwidth Testing
Host-to-Device (H2D) and Device-to-Host (D2H) measurements validate PCIe link gen and lane widths (`pcie.link.gen.current`) [02_gpu_programming/04_profiling/02_pcie_bandwidth_measurement.md:25-53](). Zero-dependency CUDA benchmarks utilize pinned host memory allocated via `cudaMallocHost` to eliminate pageable copy overheads [02_gpu_programming/04_profiling/02_pcie_bandwidth_measurement.md:89-91]().

Sources: `[02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md:1-194]`, `[02_gpu_programming/04_profiling/02_pcie_bandwidth_measurement.md:1-217]()`

---

## 3. GPU-to-GPU Transfer Methods

Data transfers between multiple GPUs in tensor-parallel (TP) or pipeline-parallel (PP) serving engines rely on distinct physical paths and CUDA programming abstractions [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:1-19](). 

```mermaid
graph TD
    A["GPUDirectTransferManager"] --> B["m1_peer"]
    A --> C["m2_d2d"]
    A --> D["m3_cpu"]
    A --> E["m4_zc"]
    A --> F["m5_um"]

    B --> G["cudaMemcpyPeer"]
    C --> H["cudaMemcpyDeviceToDevice"]
    D --> I["cudaMemcpyHostToDevice"]
    E --> J["cudaHostAllocMapped"]
    F --> K["cudaMallocManaged"]

    subgraph "Code Entity Space"
    L["09_gpu_transfer_methods.cu"] --> A
    M["09_gpu_transfer_methods.md"] --> A
    end
```
*Diagram 2: Mapping GPU-to-GPU transfer abstraction functions to underlying runtime implementations.*

Four primary methods govern multi-GPU data exchange:
1. **P2P Direct via NVLink / PCIe P2P (`m1_peer` / `m2_d2d`)**: Bypasses host memory entirely, achieving maximum throughput (up to ~249 GB/s on A100 NVLink 3.0) when peer access is explicitly enabled via `cudaDeviceEnablePeerAccess` [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:40-128]().
2. **CPU Relay (`m3_cpu`)**: Transfers data through pinned host memory buffers (`cudaMallocHost`), reducing bandwidth to roughly ~12 GB/s due to double PCIe traversal [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:41-156]().
3. **Zero-Copy (`m4_zc`)**: Maps host system memory into the GPU address space via `cudaHostAlloc` and `cudaHostGetDevicePointer`, yielding lower direct transfer rates (~2.9 GB/s) [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:42-145]().
4. **Unified Memory (`m5_um`)**: Relies on page-fault-driven migrations (`cudaMallocManaged`), which can introduce high overhead on large buffers due to granular page fault penalties [02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:43-154]().

Sources: `[02_gpu_programming/04_profiling/09_gpu_transfer_methods.md:1-176]`, `[02_gpu_programming/04_profiling/code/09_gpu_transfer_methods.cu:1-166]()`

---

## 4. Power Management and Clock State Control

GPU power consumption directly constrains thermal design limits, dynamic boost clock frequency scaling, and cluster-level operating expenditures [02_gpu_programming/04_profiling/04_power_management.md:7-16](). 

* **P-States**: Hardware automatically transitions performance states from idle (`P8`) under low utilization to peak performance (`P0`) under heavy computational loads [02_gpu_programming/04_profiling/04_power_management.md:15-21]().
* **Power Limits (`-pl`)**: Administrative controls through `nvidia-smi -pl` allow capping board power consumption to optimize energy efficiency without proportional performance degradation [02_gpu_programming/04_profiling/04_power_management.md:43-56]().
* **Clock Locking (`-lgc` / `-lmc`)**: Fixing core and memory frequencies eliminates jitter in high-performance benchmarking runs [02_gpu_programming/04_profiling/04_power_management.md:114-126]().
* **NVML API Integration**: Programmatic monitoring leverages `nvmlDeviceGetPowerUsage` to query real-time power metrics directly within custom C++/CUDA instrumentation [02_gpu_programming/04_profiling/04_power_management.md:190-201]().

Sources: `[02_gpu_programming/04_profiling/04_power_management.md:1-211]()`

---

## 5. Debugging and Sanitization Workflows

Isolating memory corruptions, race conditions, and synchronization errors in CUDA kernels utilizes specialized debugging utilities [02_gpu_programming/02_cuda/18_cuda_debugging.md:1-120]().

* **`cuda-gdb`**: Provides standard breakpoint debugging, register inspection, shared memory visualization, and NaN coordinate tracking for compiled device code [02_gpu_programming/02_cuda/18_cuda_debugging.md:115-117]().
* **`compute-sanitizer`**: Detects out-of-bounds global/shared memory accesses, race conditions (`--tool racecheck`), uninitialized memory reads, and memory leaks [02_gpu_programming/02_cuda/18_cuda_debugging.md:117-118]().
* **Error Handling Patterns**: Production kernels require robust `cudaError_t` checks combined with compilation flags like `-lineinfo` to map runtime faults back to source line numbers [02_gpu_programming/02_cuda/18_cuda_debugging.md:118-119]().

Sources: `[02_gpu_programming/02_cuda/18_cuda_debugging.md:1-120]`, `[02_gpu_programming/02_cuda/code/README.md:39-40]()`

---

# Page: Ascend NPU Programming

# Ascend NPU Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_npu_programming/01_environment/01_ascend_environment_setup.md](02_npu_programming/01_environment/01_ascend_environment_setup.md)
- [02_npu_programming/01_environment/02_hello_npu_first_program.md](02_npu_programming/01_environment/02_hello_npu_first_program.md)
- [02_npu_programming/01_environment/hello_npu.py](02_npu_programming/01_environment/hello_npu.py)
- [02_npu_programming/02_ascend_architecture/01_davinci_architecture.md](02_npu_programming/02_ascend_architecture/01_davinci_architecture.md)
- [02_npu_programming/03_pytorch_npu/01_cuda_to_npu_migration.md](02_npu_programming/03_pytorch_npu/01_cuda_to_npu_migration.md)
- [02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md](02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md)
- [02_npu_programming/03_pytorch_npu/train_resnet50.py](02_npu_programming/03_pytorch_npu/train_resnet50.py)
- [02_npu_programming/04_mindspore/02_mindspore_ascend_training.md](02_npu_programming/04_mindspore/02_mindspore_ascend_training.md)
- [02_npu_programming/04_mindspore/test_mindspore.py](02_npu_programming/04_mindspore/test_mindspore.py)
- [02_npu_programming/04_mindspore/train_mindspore.py](02_npu_programming/04_mindspore/train_mindspore.py)
- [02_npu_programming/05_tools/01_npu_smi_reference.md](02_npu_programming/05_tools/01_npu_smi_reference.md)
- [02_npu_programming/05_tools/02_ascend_dmi_reference.md](02_npu_programming/05_tools/02_ascend_dmi_reference.md)
- [02_npu_programming/05_tools/diag.sh](02_npu_programming/05_tools/diag.sh)
- [02_npu_programming/06_advanced/atc_convert.sh](02_npu_programming/06_advanced/atc_convert.sh)
- [02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md](02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md)
- [02_npu_programming/07_rag_on_npu/02_rag_evaluation.md](02_npu_programming/07_rag_on_npu/02_rag_evaluation.md)
- [02_npu_programming/07_rag_on_npu/rag_eval.py](02_npu_programming/07_rag_on_npu/rag_eval.py)
- [02_npu_programming/07_rag_on_npu/rag_eval_ragas.py](02_npu_programming/07_rag_on_npu/rag_eval_ragas.py)
- [02_npu_programming/07_rag_on_npu/rag_pipeline.py](02_npu_programming/07_rag_on_npu/rag_pipeline.py)
- [02_npu_programming/08_npu_profiling/profile_ops.py](02_npu_programming/08_npu_profiling/profile_ops.py)
- [02_npu_programming/09_flash_attention/01_flash_attention.md](02_npu_programming/09_flash_attention/01_flash_attention.md)
- [02_npu_programming/09_flash_attention/README.md](02_npu_programming/09_flash_attention/README.md)
- [02_npu_programming/09_flash_attention/flash_attention.py](02_npu_programming/09_flash_attention/flash_attention.py)
- [02_npu_programming/10_mini_gpt/01_mini_gpt_training.md](02_npu_programming/10_mini_gpt/01_mini_gpt_training.md)
- [02_npu_programming/10_mini_gpt/README.md](02_npu_programming/10_mini_gpt/README.md)
- [02_npu_programming/10_mini_gpt/train_gpt.py](02_npu_programming/10_mini_gpt/train_gpt.py)
- [02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md](02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md)
- [02_npu_programming/11_llm_inference/02_fp16_nan_debug.md](02_npu_programming/11_llm_inference/02_fp16_nan_debug.md)
- [02_npu_programming/11_llm_inference/README.md](02_npu_programming/11_llm_inference/README.md)
- [02_npu_programming/11_llm_inference/llm_inference.py](02_npu_programming/11_llm_inference/llm_inference.py)
- [02_npu_programming/12_ddp/01_ddp_training.md](02_npu_programming/12_ddp/01_ddp_training.md)
- [02_npu_programming/12_ddp/README.md](02_npu_programming/12_ddp/README.md)
- [02_npu_programming/14_quantization/01_quantization_theory.md](02_npu_programming/14_quantization/01_quantization_theory.md)
- [02_npu_programming/14_quantization/README.md](02_npu_programming/14_quantization/README.md)
- [02_npu_programming/14_quantization/quantization_demo.py](02_npu_programming/14_quantization/quantization_demo.py)
- [02_npu_programming/14_quantization/quantization_guide.html](02_npu_programming/14_quantization/quantization_guide.html)
- [02_npu_programming/14_quantization/quantization_viz.html](02_npu_programming/14_quantization/quantization_viz.html)
- [02_npu_programming/README.md](02_npu_programming/README.md)

</details>



## Purpose and Scope

This page provides a technical reference for Ascend NPU programming, covering environment setup, the DaVinci architecture, PyTorch-NPU and MindSpore training frameworks, `npu-smi`/`ascend-dmi` hardware tooling, NPU profiling, FlashAttention implementations, mini-GPT training, DDP distributed training, quantization theory, RAG pipelines on NPU, and CUDA-to-NPU migration paths based on the `02_npu_programming` repository structure [02_npu_programming/README.md:1-23]().

Sources: `[02_npu_programming/README.md:1-23]()`

---

## 1. Environment Setup, CANN Stack, and Hello NPU

Compute Architecture for Neural Networks (CANN) serves as the heterogeneous computing layer for Ascend NPUs, equivalent to NVIDIA CUDA [02_npu_programming/README.md:45-47](). CANN exposes AscendCL, PyTorch adaptations (`torch_npu`), and ATC at the application layer, GE graph engine and TBE/Ascend C at the operator layer, and Runtime/HCCL at the driver layer [02_npu_programming/README.md:47-53]().

To initialize the environment correctly, the shell must source the CANN toolkit configuration script before activating any Python virtual environment (`venv`). Reversing this order breaks dynamic library resolution for components like `libhccl.so` and `libascendcl.so` [02_npu_programming/README.md:54-55]().

```bash
source /usr/local/Ascend/ascend-toolkit/set_env.sh
source /root/npu-learning/venv/bin/activate
```

When migrating code from CUDA to Ascend NPU, most PyTorch API calls substitute `cuda` with `npu`, requiring an explicit `import torch_npu` statement to register the backend device type [02_npu_programming/01_environment/02_hello_npu_first_program.md:58-78]().

```mermaid
graph TD
    A["UserEnvironment"] -->| "source_set_env" | B["CANNToolkit"]
    B -->| "activate_venv" | C["PythonVirtualEnv"]
    C -->| "import_torch_npu" | D["TensorBackendRegistration"]
    D -->| "tensor.npu()" | E["AscendDeviceExecution"]

    subclass NaturalLanguageSpace
        A
    end

    subclass CodeEntitySpace
        B
        C
        D
        E
    end
```
*Diagram 1: Environment initialization and backend registration workflow connecting configuration scripts to runtime execution (`/usr/local/Ascend/ascend-toolkit/set_env.sh`, `torch_npu`) [02_npu_programming/01_environment/02_hello_npu_first_program.md:32-78]().*

Sources: `[02_npu_programming/README.md:45-55]()`, `[02_npu_programming/01_environment/02_hello_npu_first_program.md:32-78]()`

---

## 2. DaVinci Architecture and CANN Software Stack

Ascend accelerators (such as the Ascend 910B3) rely on the DaVinci microarchitecture, which departs from the traditional NVIDIA SIMT model by organizing execution around three primary computing units within each AI Core:

- **Cube Unit**: Optimizes matrix multiplication (`C = A @ B + C`) via high-throughput 16x16 matrix multiply-accumulate operations.
- **Vector Unit**: Handles element-wise, reduction, and vector operations.
- **Scalar Unit**: Manages control flow, branch instructions, and address generation.

The CANN software stack exposes a seven-layer hierarchy connecting application frameworks to firmware:
1. **Application Enablement**: AscendCL, PyTorch-NPU, ATC compiler.
2. **Graph Engine (GE)**: Graph compilation and optimization.
3. **Operator Development**: TBE and Ascend C custom kernels.
4. **Runtime**: Stream management, memory allocation, and event synchronization.
5. **Communication**: Huawei Collective Communication Library (HCCL).
6. **Driver**: Kernel-space device management.
7. **Firmware**: Hardware-level microcode and power management.

Sources: `[02_npu_programming/README.md:45-67]()`, `[02_npu_programming/02_ascend_architecture/01_davinci_architecture.md]()`

---

## 3. PyTorch-NPU and MindSpore Training

Ascend training supports two primary framework paradigms: PyTorch via `torch_npu` adaptation and Huawei's native MindSpore framework [02_npu_programming/README.md:72-84]().

### PyTorch-NPU Integration
PyTorch code migration requires minimal changes, substituting `.cuda()` with `.npu()` and utilizing `torch.npu.amp.autocast()` alongside `torch.cuda.amp.GradScaler()` equivalents for Automatic Mixed Precision (AMP) training [02_npu_programming/README.md:85-91]() [02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md:1-25](). During initial execution, the CANN Graph Engine (GE) compiles and optimizes the PyTorch compute graph, introducing a one-time JIT compilation latency (10-30 seconds) before subsequent steps execute from cache [02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md:30-33]().

### MindSpore Integration
MindSpore adopts a functional gradient paradigm via `ms.value_and_grad` and supports both PyNative (dynamic graph) and Graph (static graph) execution modes [02_npu_programming/README.md:92-97]().

```mermaid
graph TD
    A["ModelDefinition"] -->| "nn.Module_or_Cell" | B["TrainingLoop"]
    B -->| "torch_npu.amp" | C["PyTorchNPUExecution"]
    B -->| "ms.value_and_grad" | D["MindSporeGraphExecution"]
    C -->| "GE_Compiler" | E["AscendAIIcore"]
    D -->| "Graph_Compiler" | E

    subclass NaturalLanguageSpace
        A
    end

    subclass CodeEntitySpace
        B
        C
        D
        E
    end
```
*Diagram 2: Training framework execution pipelines bridging user-defined modules (`nn.Module`, `nn.Cell`) to backend compilation (`torch_npu`, `ms.value_and_grad`) [02_npu_programming/README.md:72-97]() [02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md:30-33]().*

Sources: `[02_npu_programming/README.md:72-97]()`, `[02_npu_programming/03_pytorch_npu/02_resnet50_amp_training.md:1-33]()`

---

## 4. Hardware Tooling: npu-smi, ascend-dmi, and ATC

Ascend provides CLI toolchains corresponding to NVIDIA equivalents:

- **`npu-smi`**: Lightweight device inspection tool (`npu-smi info`) that reads chip health, real-time power consumption, temperatures, HBM utilization, and AICore usage directly from driver interfaces without requiring full CANN toolkit initialization [02_npu_programming/README.md:101-105]() [02_npu_programming/05_tools/01_npu_smi_reference.md:3-56](). It also reports multi-chip interconnect topologies (`npu-smi info -l`) showing full-mesh HCCS (Huawei Cache Coherence System) links across 8-card clusters [02_npu_programming/05_tools/01_npu_smi_reference.md:69-87]().
- **`ascend-dmi`**: Comprehensive diagnostic and hardware benchmark tool (`ascend-dmi --bw`) for measuring HBM device-to-device and host-to-device bandwidth, compute throughput, and running 12 diagnostic checks [02_npu_programming/README.md:106]() [02_npu_programming/05_tools/02_ascend_dmi_reference.md]() [02_npu_programming/05_tools/diag.sh:58-73]().
- **`atc` (AI Tensor Compiler)**: Compiles ONNX graphs into Ascend offline model (`.om`) files configured via `atc_convert.sh` with flags like `--model`, `--framework=5`, `--output`, and `--soc_version=Ascend910B3` [02_npu_programming/06_advanced/atc_convert.sh:83-90]().

Sources: `[02_npu_programming/README.md:101-108]()`, `[02_npu_programming/05_tools/01_npu_smi_reference.md:3-87]()`, `[02_npu_programming/05_tools/diag.sh:58-73]()`, `[02_npu_programming/06_advanced/atc_convert.sh:83-90]()`

---

## 5. NPU Profiling and Benchmarking

Performance analysis is managed using `torch_npu.profiler` within `ProfileRunner` wrappers (`[02_npu_programming/08_npu_profiling/profile_ops.py:39-68]()`). The profiling context enables CPU and NPU activity recording and exports Chrome trace JSON artifacts via `tensorboard_trace_handler`:

```python
with profile(
    activities=activities,
    record_shapes=self.record_shapes,
    on_trace_ready=tensorboard_trace_handler(trace_path),
):
    yield
```
`[02_npu_programming/08_npu_profiling/profile_ops.py:54-58]()`

Real-time telemetry collection is executed programmatically by parsing `npu-smi info -t usages` outputs inside `npu_smi_snapshot` to extract metrics like `aicore_pct`, `hbm_usage_pct`, and `hbm_bw_pct` [02_npu_programming/08_npu_profiling/profile_ops.py:72-96]().

Sources: `[02_npu_programming/08_npu_profiling/profile_ops.py:39-96]()`

---

## 6. Advanced Kernels and Models: FlashAttention, Mini-GPT, and LLM Inference

### FlashAttention & Mini-GPT
FlashAttention optimizations on Ascend implement tiling and online softmax algorithms to reduce memory reads and writes, lowering scaling complexity from $O(N^2)$ to $O(N)$ [02_npu_programming/README.md:17]() [02_npu_programming/09_flash_attention/flash_attention.py](). The repository also contains a character-level decoder-only transformer (`train_gpt.py`) with ~11M parameters [02_npu_programming/10_mini_gpt/train_gpt.py]() [02_npu_programming/10_mini_gpt/01_mini_gpt_training.md:1-4](), implementing self-attention projections, causal masking (`masked_fill(-inf)`), multi-head splitting, pre-layer normalization, and position embeddings [02_npu_programming/10_mini_gpt/01_mini_gpt_training.md:63-178]().

### LLM Inference & FP16 NaN Diagnosis
Deploying models like Qwen2.5-7B-Instruct on Ascend requires handling numerical stability [02_npu_programming/11_llm_inference/README.md:1-3](). In FP16 mode, deep transformer layers combined with large head dimensions ($d_k = 128$) produce dot products in $QK^T$ that exceed the maximum representable FP16 value ($65,504$), generating `NaN` outputs [02_npu_programming/11_llm_inference/02_fp16_nan_debug.md]() [02_npu_programming/11_llm_inference/README.md:14-17](). Switching to BF16 resolves this by preserving an 8-bit exponent range matching FP32, which is natively supported under CANN 8.0.1 and `torch_npu` [02_npu_programming/11_llm_inference/README.md:16-17]().

Sources: `[02_npu_programming/README.md:17-19]()`, `[02_npu_programming/10_mini_gpt/01_mini_gpt_training.md:1-178]()`, `[02_npu_programming/11_llm_inference/README.md:1-18]()`

---

## 7. Distributed Training, Quantization, and RAG on NPU

### Distributed Training (DDP)
Multi-card distributed training uses HCCL to synchronize gradients across devices (`AllReduce`), scaling training jobs across 8-card clusters for models such as 14B architectures [02_npu_programming/README.md:20]() [02_npu_programming/12_ddp/01_ddp_training.md]().

### Quantization Theory
Quantization maps floating-point parameters and activations to integers [02_npu_programming/14_quantization/01_quantization_theory.md:1-3](). Symmetric quantization fixes the zero-point at 0 (suited for weights), while asymmetric quantization introduces a dynamic `zero_point` to handle skewed activation distributions (such as post-ReLU outputs) [02_npu_programming/14_quantization/01_quantization_theory.md:53-162](). Outliers in transformer features (representing ~0.1% of channels) are preserved in higher precision to prevent accuracy degradation [02_npu_programming/14_quantization/01_quantization_theory.md:136-137]().

### RAG Pipeline on NPU
The retrieval-augmented generation pipeline (`rag_pipeline.py`) coordinates local NPU inference with external generation services [02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-9]() [02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md:15-24]().

```mermaid
graph TD
    A["DocumentLoader"] -->| "load_dir" | B["TextChunker"]
    B -->| "chunk" | C["EmbeddingEngine"]
    C -->| "_encode_batch" | D["NPUTransformerForward"]
    D -->| "mean_pooling_and_normalize" | E["FAISSVectorIndex"]
    E -->| "search" | F["LLMGenerationEndpoint"]

    subclass NaturalLanguageSpace
        A
    end

    subclass CodeEntitySpace
        B
        C
        D
        E
        F
    end
```
*Diagram 3: RAG pipeline execution data flow mapping raw document loading (`DocumentLoader`), chunking (`TextChunker`), NPU tensor encoding (`EmbeddingEngine`), vector indexing (`FAISSVectorIndex`), and generation (`LLMGenerationEndpoint`) [02_npu_programming/07_rag_on_npu/rag_pipeline.py:30-192]().*

Sources: `[02_npu_programming/README.md:20-22]`, `[02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-192]()`, `[02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md:1-62]()`, `[02_npu_programming/14_quantization/01_quantization_theory.md:1-162]()`

---

# Page: AI Cluster Operations and Cloud-Native Platform

# AI Cluster Operations and Cloud-Native Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/01_nvidia_container_setup.md](02_gpu_programming/01_environment/01_nvidia_container_setup.md)
- [03_ai_cluster_ops/02_infiniband/health/README.md](03_ai_cluster_ops/02_infiniband/health/README.md)
- [03_ai_cluster_ops/02_infiniband/monitor/README.md](03_ai_cluster_ops/02_infiniband/monitor/README.md)
- [03_ai_cluster_ops/03_nccl/k8s/README.md](03_ai_cluster_ops/03_nccl/k8s/README.md)
- [03_ai_cluster_ops/README.md](03_ai_cluster_ops/README.md)
- [04_cloud_native_ai_platform/README.md](04_cloud_native_ai_platform/README.md)
- [04_cloud_native_ai_platform/gpu_manager/README.md](04_cloud_native_ai_platform/gpu_manager/README.md)
- [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md](04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md)
- [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md](04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md)
- [04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md](04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md)
- [04_cloud_native_ai_platform/k8s/05_llm_d_intro.md](04_cloud_native_ai_platform/k8s/05_llm_d_intro.md)
- [04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md](04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md)
- [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md](04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md)
- [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md)
- [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md](04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md)
- [04_cloud_native_ai_platform/storage/juicefs/README.md](04_cloud_native_ai_platform/storage/juicefs/README.md)

</details>



## Purpose and Scope
This page provides an overview of day-2 operations for multi-GPU clusters and Kubernetes-based AI platforms. Managing single-node workloads differs fundamentally from operating a cluster of hundreds of accelerators where network topology, synchronization overhead, scheduling policies, and resource isolation dictate system stability. For details on individual components, see the linked child pages below.

---

## 4.1. GPU Operations and Monitoring
Ensuring hardware visibility across an AI cluster requires a combination of real-time telemetry, driver management, and health verification. Metrics such as `GPU-Util` reported by standard utilities do not always reflect actual Streaming Multiprocessor (SM) engagement, necessitating deeper diagnostic workflows.

For details, see [GPU Operations and Monitoring](03_ai_cluster_ops/01_gpu_ops/README.md) and related guides on device queries `[03_ai_cluster_ops/README.md:18-30]()`.

Diagram Title: GPU Telemetry Pipeline and Monitoring Entities
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["DeviceCapabilityQuery"] --> B["UtilizationVerification"]
        B --> C["HealthDiagnostics"]
    end
    subgraph CodeEntitySpace
        D["nvidia_smi_guide.md"] --> E["nvtop_guide.md"]
        E --> F["dcgm_monitoring.md"]
        F --> G["gpu_driver_troubleshooting.md"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `03_ai_cluster_ops/README.md:18-30`

---

## 4.2. NCCL and InfiniBand Networking
Distributed training and serving architectures rely heavily on high-speed interconnects like InfiniBand and RoCE, paired with the NVIDIA Collective Communications Library (NCCL). Monitoring physical port status, tracking performance counters, and executing path benchmarks help isolate latency degradation before jobs fail.

For details, see [InfiniBand High-Performance Network](03_ai_cluster_ops/02_infiniband/README.md) and [NCCL Distributed Communication Testing](03_ai_cluster_ops/03_nccl/README.md) `[03_ai_cluster_ops/README.md:33-60]()`, `[03_ai_cluster_ops/02_infiniband/monitor/README.md:1-50]()`, `[03_ai_cluster_ops/02_infiniband/health/README.md:1-30]()`.

Diagram Title: InfiniBand Monitoring and NCCL Testing Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["NetworkTopology"] --> B["BandwidthMonitoring"]
        B --> C["CollectiveCommunication"]
    end
    subgraph CodeEntitySpace
        D["ib_bandwidth_monitor.sh"] --> E["ib_health_check.sh"]
        E --> F["allreduce_perf"]
        F --> G["nccl_debug_output.md"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `03_ai_cluster_ops/README.md:33-60`, `03_ai_cluster_ops/02_infiniband/monitor/README.md:1-50`, `03_ai_cluster_ops/02_infiniband/health/README.md:1-30`

---

## 4.3. GPU Scheduling and Datacenter Capacity
At scale, default Kubernetes scalar resource models are insufficient for deep learning workflows. Topology-aware scheduling, Gang Scheduling (All-or-Nothing execution via Volcano or Coscheduling), and GPU sharing mechanisms (MIG, MPS, time-slicing) optimize hardware utilization and reduce fragmentation.

For details, see [GPU Scheduling](03_ai_cluster_ops/04_gpu_scheduling/README.md) and [Datacenter Market and Capacity](03_ai_cluster_ops/04_datacenter/README.md) `[03_ai_cluster_ops/README.md:63-78]()`.

Sources: `03_ai_cluster_ops/README.md:63-79`

---

## 4.4. GPU Manager: Virtualization and Resource Management
The `gpu_manager` platform layer handles hardware virtualization, partitioning, runtime interception, and remote execution. It implements abstractions to share expensive accelerators across multiple containerized inference and training tasks via technologies like HAMi.

For details, see [GPU Management Technical Deep Dive](04_cloud_native_ai_platform/gpu_manager/README.md) `[04_cloud_native_ai_platform/gpu_manager/README.md:1-80]()`.

Diagram Title: GPU Virtualization and Resource Management Components
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["GPUVirtualization"] --> B["ResourcePartitioning"]
        B --> C["RemoteGPUAccess"]
    end
    subgraph CodeEntitySpace
        D["unified_memory_manager.c"] --> E["cuda_api_intercept.c"]
        E --> F["remote_gpu_protocol.c"]
        F --> G["mig_device_plugin.go"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:1-80`

---

## 4.5. Kubernetes Integration and Storage
Integrating GPUs into container runtimes requires tools such as the NVIDIA Container Toolkit and Kubernetes Device Plugin. Furthermore, high-throughput storage engines like JuiceFS, DeepSeek 3FS, and NVIDIA Inference Context Memory Storage (ICMS) provide critical data paths and KV cache offloading tiers for large language models.

For details, see [Cloud-Native AI Platform](04_cloud_native_ai_platform/README.md), [Kubernetes GPU Management](04_cloud_native_ai_platform/k8s/README.md), and [NVIDIA ICMS Architecture](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md) `[04_cloud_native_ai_platform/README.md:26-70]`, `[04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:1-15]()`.

Sources: `04_cloud_native_ai_platform/README.md:26-70`, `04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:1-15`

---

# Page: GPU Operations and Monitoring

# GPU Operations and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_ai_cluster_ops/01_gpu_ops/01_device_query.md](03_ai_cluster_ops/01_gpu_ops/01_device_query.md)
- [03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md](03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md)
- [03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md](03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md)
- [03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md](03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md)
- [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md](03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md)
- [03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md](03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md)
- [03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md](03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md)
- [03_ai_cluster_ops/01_gpu_ops/08_gpu_driver_troubleshooting.md](03_ai_cluster_ops/01_gpu_ops/08_gpu_driver_troubleshooting.md)
- [03_ai_cluster_ops/01_gpu_ops/09_gpu_busy_check.md](03_ai_cluster_ops/01_gpu_ops/09_gpu_busy_check.md)
- [03_ai_cluster_ops/01_gpu_ops/README.md](03_ai_cluster_ops/01_gpu_ops/README.md)
- [03_ai_cluster_ops/02_infiniband/README.md](03_ai_cluster_ops/02_infiniband/README.md)
- [03_ai_cluster_ops/03_nccl/01_nccl_theory.md](03_ai_cluster_ops/03_nccl/01_nccl_theory.md)
- [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md](03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md)
- [03_ai_cluster_ops/03_nccl/04_nccl_benchmark.md](03_ai_cluster_ops/03_nccl/04_nccl_benchmark.md)
- [03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md](03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md)
- [03_ai_cluster_ops/03_nccl/06_nccl_path_benchmark.md](03_ai_cluster_ops/03_nccl/06_nccl_path_benchmark.md)
- [03_ai_cluster_ops/03_nccl/assets/nccl_path_benchmark.svg](03_ai_cluster_ops/03_nccl/assets/nccl_path_benchmark.svg)

</details>



## Purpose and Scope
This document provides a comprehensive operational guide for NVIDIA GPU infrastructure management, transitioning from basic capability queries and metric interpretation to real-time telemetry, multi-tier health verification, and process isolation. It addresses common operational misconceptions—most notably the "GPU Utilization" myth—and establishes structured troubleshooting protocols for driver faults, NVLink degradation, and resource contention in high-performance AI clusters.

---

## 1. Device Capabilities and Attribute Query
Before executing or deploying CUDA kernels, operators and developers must query hardware attributes to ensure compatibility with block dimensions, thread limits, and shared memory allocations. Two primary APIs serve this purpose: the **CUDA Runtime API** (`cudaGetDeviceProperties()`) and the **CUDA Driver API** (`cuDeviceGetAttribute()`) `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:9-19]()`.

```cpp
#include <cuda_runtime.h>

int deviceCount;
cudaGetDeviceCount(&deviceCount);

for (int i = 0; i < deviceCount; i++) {
    cudaDeviceProp prop;
    cudaGetDeviceProperties(&prop, i);
    printf("Device %d: %s (CC %d.%d, %d SMs, %zu MB global mem)\n",
           i, prop.name, prop.major, prop.minor,
           prop.multiProcessorCount,
           prop.totalGlobalMem / (1024 * 1024));
}
```
*Sources: `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:26-40]()`*

Key hardware constraints impacting kernel execution include:
- `maxThreadsPerBlock`: Hard ceiling on threads per block (e.g., `1024` on Tesla T4 and A100) `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:57-57]()`.
- `multiProcessorCount`: Total number of Streaming Multiprocessors (SMs), dictating parallelism limits `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:37-37]()`.
- `sharedMemPerBlock`: High-speed scratchpad memory per block (e.g., `48 KB` standard, extendable via `cudaFuncSetAttribute`) `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:82-82]()`.

Sources: `[03_ai_cluster_ops/01_gpu_ops/01_device_query.md:1-145]()`

---

## 2. The GPU Utilization Myth: GPU-Util vs. SM Efficiency vs. MFU
A widespread operational misconception is equating the `GPU-Util` metric reported by `nvidia-smi` with actual computational throughput or compute power utilization `[03_ai_cluster_ops/01_gpu_ops/README.md:7-7](), [03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:1-6]()`.

```mermaid
graph TD
  A["GPU-Util"] -->|Measures| B["Kernel Presence Time"]
  C["SMACT"] -->|Measures| D["Active SM Cycles / Warp Occupancy"]
  E["MFU"] -->|Measures| F["Observed FLOPs vs Theoretical Peak FLOPs"]
  B -.->|Misleading| G["Can show 100% with only memory read/writes"]
  D -.->|Accurate| H["Reflects true core saturation"]
  F -.->|Accurate| I["Reflects model-level compute efficiency"]
```
*Sources: `[03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:24-37]()`*

### Metric Comparison
- **`GPU-Util`**: Defined by NVML as the fraction of time over the past sample period during which one or more kernels were executing on the GPU. A single thread executing a memory-bound operation can report `100%` GPU utilization `[03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:24-36]()`.
- **`SM Efficiency` (SM Active / `GRACT`)**: Measures the percentage of cycles in which at least one warp is active on an SM. This metric identifies whether CUDA kernels effectively saturate the streaming multiprocessors `[03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:84-88]()`.
- **`MFU` (Model Floating-Point Utilization)**: Ratio of observed token processing throughput to the theoretical peak FLOPs of the hardware `[03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:16-16]()`. Large Language Model training typically achieves MFU values between `35%` and `45%` under optimal pipeline configurations `[03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:18-18]()`.

Sources: `[03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md:1-83](), [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:84-93]()`

---

## 3. Real-Time and Interactive Monitoring Toolchain
Operational monitoring spans lightweight CLI snapshots, interactive TUI consoles, and enterprise-grade time-series telemetry exporters.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["QuickSpotCheck"]
    B["MultiInstanceTUI"]
    C["DeepTelemetry"]
  end
  subgraph "CodeEntitySpace"
    D["nvidia-smi"]
    E["nvtop"]
    F["dcgmi"]
    G["dcgm-exporter"]
  end
  A --> D
  B --> E
  C --> F
  C --> G
```
*Sources: `[03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:10-12](), [03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md:25-30](), [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:40-42]()`*

### Tool Comparison
- **`nvidia-smi`**: Best for rapid script-based queries, single-shot health snapshots, and process enumeration via `nvidia-smi --query-compute-apps` `[03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:47-52]()`.
- **`nvtop`**: An interactive terminal UI (`htop` equivalent) providing multi-GPU sparklines, process mapping, and sorting (`F6`) `[03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md:3-50]()`.
- **`dcgmi` and DCGM Exporter**: Data Center GPU Manager provides fine-grained profiling via specific Field IDs (e.g., Field `203` for SM Active `GRACT`, Field `204` for memory controller utilization `MCUTL`) and Prometheus metric integration `[03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:3-18](), [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:84-90]()`.

Sources: `[03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:1-189](), [03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md:1-117](), [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md:1-197]()`

---

## 4. Cluster Health Verification Framework
GPU health verification is stratified into three distinct execution tiers to isolate hardware degradation, ECC faults, and interconnect failures `[03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md:7-16]`:

| Tier | Duration | Verification Scope | Target Frequency |
| :--- | :--- | :--- | :--- |
| **L1: Quick Glance** | $< 10\text{s}$ | Temperature, power draw, memory used, `GPU-Util` | Upon login |
| **L2: Structural Check** | $< 1\text{min}$ | NVLink topology matrices, ECC volatile/aggregate errors, MIG consistency, PCIe link width | Pre-deployment / Post-fault |
| **L3: Stress Validation** | $> 5\text{min}$ | DCGM diagnostic levels (`dcgmi diag`), `simpleP2P` bandwidth, `nccl-tests` AllReduce throughput | Post-hardware change |

*Sources: `[03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md:10-16]()`*

### Diagnostic Commands & Anomaly Detection
- **NVLink Topology**: Check for non-`NV12` entries in `nvidia-smi topo -m`. Entries showing `SYS`, `NODE`, or `PXB` indicate severed or degraded links `[03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md:68-84]()`.
- **ECC and Remapped Rows**: Monitor `Remapped Rows` and `DRAM Uncorrectable` errors. If `Remapping Failure Occurred: Yes` or `Uncorrectable Error > 0`, the GPU hardware requires immediate replacement `[03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md:155-180]()`.

Sources: `[03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md:1-233]()`

---

## 5. Process Management and Resource Isolation
Resource sharing and process isolation across multi-user nodes rely on several mechanisms `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:1-3]`:

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ProcessIsolation"]
    B["MultiProcessSharing"]
    C["ZombieCleanup"]
  end
  subgraph "CodeEntitySpace"
    D["CUDA_VISIBLE_DEVICES"]
    E["nvidia-cuda-mps-control"]
    F["fuser_dev_nvidia"]
    G["cudaSetDevice"]
  end
  A --> D
  A --> G
  B --> E
  C --> F
```
*Sources: `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:55-64](), [03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:101-103](), [03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:124-128]()`*

### Isolation Mechanisms
- **Compute Modes**: `Default` (multi-process shared execution), `EXCLUSIVE_PROCESS` (single CUDA context allowed per GPU, recommended for production training), and `PROHIBITED` `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:23-28]()`.
- **MPS (Multi-Process Service)**: Enables concurrent kernel execution across multiple client processes on Volta and later architectures without time-slice serialization `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:44-53]()`. Started via `nvidia-cuda-mps-control -d` `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:55-57]()`.
- **Environment Filtering**: `CUDA_VISIBLE_DEVICES=0,3,5` remaps physical device indices into process-local contiguous device identifiers `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:124-144]()`.
- **Zombie CUDA Context Cleanup**: When processes terminate abruptly without releasing video memory, use `fuser -v /dev/nvidia*` to detect dangling file descriptors and trigger driver persistence resets (`nvidia-smi -pm 0 && nvidia-smi -pm 1`) to reclaim resources `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:96-118]()`.

Sources: `[03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md:1-277]()`

---

## 6. Driver Troubleshooting and Error Recovery
When `nvidia-smi` fails or returns driver communication errors, operational recovery follows systematic diagnostic paths:
- **Driver Unloaded / Version Mismatch**: Verify kernel module presence via `lsmod | grep nvidia`. Rebuild DKMS modules if kernel headers change.
- **PCIe AER (Advanced Error Reporting)**: Check kernel logs via `dmesg | grep -i "NVRM\|Xid\|AER"` to identify bus errors, signal integrity loss, or corrupted transaction layers `[03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:179-183]()`.
- **GPU Reset**: For recovered Xid errors or locked device contexts, force a hardware reset using administrative privileges:
  ```bash
  nvidia-smi -i <GPU_ID> --gpu-reset
  ```
  *(Note: Requires all active compute processes on the target GPU to be terminated first).*

Sources: `[03_ai_cluster_ops/01_gpu_ops/README.md:1-31](), [03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:179-189]()`

---

# Page: NCCL and InfiniBand Networking

# NCCL and InfiniBand Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/03_cuda_metal_install_guide.md](02_gpu_programming/01_environment/03_cuda_metal_install_guide.md)
- [02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md](02_gpu_programming/04_profiling/03_hbm_bandwidth_test.md)
- [02_gpu_programming/04_profiling/04_power_management.md](02_gpu_programming/04_profiling/04_power_management.md)
- [03_ai_cluster_ops/01_gpu_ops/01_device_query.md](03_ai_cluster_ops/01_gpu_ops/01_device_query.md)
- [03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md](03_ai_cluster_ops/01_gpu_ops/02_gpu_utilization_myth.md)
- [03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md](03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md)
- [03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md](03_ai_cluster_ops/01_gpu_ops/04_nvtop_guide.md)
- [03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md](03_ai_cluster_ops/01_gpu_ops/05_dcgm_monitoring.md)
- [03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md](03_ai_cluster_ops/01_gpu_ops/06_gpu_health_check.md)
- [03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md](03_ai_cluster_ops/01_gpu_ops/07_gpu_process_management.md)
- [03_ai_cluster_ops/01_gpu_ops/08_gpu_driver_troubleshooting.md](03_ai_cluster_ops/01_gpu_ops/08_gpu_driver_troubleshooting.md)
- [03_ai_cluster_ops/01_gpu_ops/09_gpu_busy_check.md](03_ai_cluster_ops/01_gpu_ops/09_gpu_busy_check.md)
- [03_ai_cluster_ops/01_gpu_ops/README.md](03_ai_cluster_ops/01_gpu_ops/README.md)
- [03_ai_cluster_ops/02_infiniband/README.md](03_ai_cluster_ops/02_infiniband/README.md)
- [03_ai_cluster_ops/02_infiniband/health/README.md](03_ai_cluster_ops/02_infiniband/health/README.md)
- [03_ai_cluster_ops/02_infiniband/monitor/README.md](03_ai_cluster_ops/02_infiniband/monitor/README.md)
- [03_ai_cluster_ops/03_nccl/01_nccl_theory.md](03_ai_cluster_ops/03_nccl/01_nccl_theory.md)
- [03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md](03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md)
- [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md](03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md)
- [03_ai_cluster_ops/03_nccl/04_nccl_benchmark.md](03_ai_cluster_ops/03_nccl/04_nccl_benchmark.md)
- [03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md](03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md)
- [03_ai_cluster_ops/03_nccl/06_nccl_path_benchmark.md](03_ai_cluster_ops/03_nccl/06_nccl_path_benchmark.md)
- [03_ai_cluster_ops/03_nccl/README.md](03_ai_cluster_ops/03_nccl/README.md)
- [03_ai_cluster_ops/03_nccl/assets/nccl_path_benchmark.svg](03_ai_cluster_ops/03_nccl/assets/nccl_path_benchmark.svg)
- [03_ai_cluster_ops/03_nccl/k8s/README.md](03_ai_cluster_ops/03_nccl/k8s/README.md)
- [03_ai_cluster_ops/README.md](03_ai_cluster_ops/README.md)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference for NVIDIA Collective Communications Library (NCCL) theory, single-node and multi-node verification, performance benchmarking, debug output interpretation, Kubernetes testing suites, and InfiniBand (IB) health and monitoring tooling within the cluster operations infrastructure.

---

## 1. NCCL Architecture, Theory, and Execution Flow

NCCL provides inter-GPU communication primitives (such as `AllReduce`, `AllGather`, `Broadcast`, and `ReduceScatter`) optimized for NVIDIA hardware topologies including NVLink, NVSwitch, PCIe P2P, and InfiniBand RDMA `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:7-19]()`. During initialization, NCCL evaluates the physical device topology and constructs communication channels using either **Ring** or **Tree** algorithms depending on message size and rank counts `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:11-18]()`.

### Diagram: NCCL Routing and API Mapping
```mermaid
graph TD
    subgraph "Control Plane"
    A["ncclGetUniqueId"] --> B["ncclCommInitRank"]
    B --> C["TopologyDetection"]
    end
    subgraph "Data Plane Routing"
    C --> D["NVSwitch/NVLink"]
    C --> E["PCIeP2P"]
    C --> F["InfiniBandRDMA"]
    end
    subgraph "Execution Primitives"
    D --> G["ncclAllReduce"]
    E --> G
    F --> G
    G --> H["cudaStreamSynchronize"]
    end
```
*Sources: [03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:75-105](), [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:52-65]()*

---

## 2. Verification, HelloWorld, and Single-Node Execution

Validating NCCL on single or multi-GPU environments ensures that shared libraries (`libnccl.so`) and headers (`nccl.h`) are correctly linked via `nvcc` `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:20-21]`. 

### Code Structure for Single-Rank Initialization
- **Version Query**: `ncclGetVersion(&nccl_version)` extracts the runtime version `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:50-57]()`.
- **Communicator Initialization**: `ncclCommInitRank(&comm, 1, id, 0)` creates the single-node communication context `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:80-86]()`.
- **Compiling Verification Binaries**:
  ```bash
  nvcc -I/usr/include -L/usr/lib/x86_64-linux-gnu -lnccl -o /tmp/nccl_hello /tmp/nccl_hello.cu
  ```
  `[03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:108-111]()`

*Sources: [03_ai_cluster_ops/03_nccl/02_nccl_helloworld.md:44-114]()*

---

## 3. Benchmarking and Path Performance Analysis

NCCL performance is evaluated using benchmark suites like `allreduce_perf` compiled from `nccl-tests`. The repository provides automation scripts (`nccl_benchmark.sh`, `nccl_container_manager.sh`) to execute performance sweeps across various payload sizes and transport backends `[03_ai_cluster_ops/03_nccl/README.md:19-28]()`.

### Diagram: Benchmark Pipeline and Script Mapping
```mermaid
graph TD
    A["nccl_container_manager.sh"] --> B["nccl_benchmark.sh"]
    B --> C["gpu_topology_detector.sh"]
    B --> D["all_reduce_perf"]
    D --> E["NVLinkPath316GBps"]
    D --> F["PCIePath24GBps"]
    D --> G["InfiniBandRDMA"]
```
*Sources: [03_ai_cluster_ops/03_nccl/README.md:19-28](), [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:40-49]()*

### Transport Backend Selection Matrix
| Backend | Parameter Flag | Target Topology | Expected Bus Bandwidth |
| :--- | :--- | :--- | :--- |
| **NVLink** | `--network nvlink` | Pure NVSwitch | > 250 GB/s @ 512MB `[03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:56-58]()` |
| **InfiniBand** | `--network ib` | Multi-node RDMA | Line rate (200/400 Gbps) `[03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:59-60]()` |
| **PXN** | `--network pxn` | Multi-node NVLink + IB | Optimized hybrid path `[03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:61-62]()` |
| **Socket** | `--network socket` | Fallback (No RDMA) | < 10 GB/s `[03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:63-64]()` |

*Sources: [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:52-65]()*

---

## 4. Debug Output Interpretation

Setting `NCCL_DEBUG=INFO` prints extensive initialization metrics, routing tables, and hardware backend selections `[03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md:3-11]()`. 

### Key Log Patterns and Indicators
- **Scheduler Configuration**: `Comm config nvlinkCentricSched set to 1` confirms NVLink priority scheduling `[03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md:49-54]()`.
- **Multicast Support**: `NVLS multicast support is available on domain 0` indicates NVSwitch multi-cast hardware acceleration is active `[03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md:98-109]()`.
- **Path Verification**: Look for `via P2P/NVLink/X`. If output displays `via P2P/PCIe` or `via NET`, communication has degraded to slow PCIe or network paths due to faulty links `[03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md:110-114]()`.

*Sources: [03_ai_cluster_ops/03_nccl/05_nccl_debug_output.md:30-125]()*

---

## 5. Kubernetes Integration and NCCL Tests

Multi-node containerized validation is orchestrated via Kubernetes deployment templates located in `k8s/` subdirectories `[03_ai_cluster_ops/03_nccl/README.md:15]()`. 

```bash
cd k8s/ && ./deploy.sh deploy --gpus 4 --test-size 1G --test-duration 120
```
`[03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:33-34]`

These tests deploy daemon sets or distributed job manifests configured with host-network namespaces, `IPC_LOCK` capabilities, and device plugin volume mounts to guarantee low-latency RDMA and NVLink access across pods.

*Sources: [03_ai_cluster_ops/03_nccl/03_nccl_tutorial.md:30-37](), [03_ai_cluster_ops/03_nccl/k8s/README.md:1-1]()*

---

## 6. InfiniBand Health and Monitoring Tooling

InfiniBand infrastructure requires specialized health checks and performance monitoring tools to diagnose fabric congestion, packet drops, and physical link degradations (`02_infiniband/health/`, `02_infiniband/monitor/`) `[03_ai_cluster_ops/README.md:33-44]()`.

- **Link State Verification**: Inspect active width and speed using OpenSM and `ibv_devinfo` queries.
- **Error Counters**: Monitor symbol errors, link recovery counters, and port transmit/receive disconnections.
- **Monitoring Integration**: Correlate metrics with DCGM to ensure lossless RDMA traffic is not throttled by fabric congestion or subnet manager misconfigurations.

*Sources: [03_ai_cluster_ops/README.md:33-44](), [03_ai_cluster_ops/02_infiniband/health/README.md:1-1](), [03_ai_cluster_ops/02_infiniband/monitor/README.md:1-1]()*

---

# Page: GPU Scheduling and Datacenter Capacity

# GPU Scheduling and Datacenter Capacity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03_ai_cluster_ops/04_datacenter/README.md](03_ai_cluster_ops/04_datacenter/README.md)
- [03_ai_cluster_ops/04_datacenter/assets/dc-phases-timeline.png](03_ai_cluster_ops/04_datacenter/assets/dc-phases-timeline.png)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-01-global-capacity-overview.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-01-global-capacity-overview.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-02-capacity-and-capex.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-02-capacity-and-capex.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-03-retail-vs-wholesale-utilization.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-03-retail-vs-wholesale-utilization.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-04-cloud-market-phases-capex.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-04-cloud-market-phases-capex.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-05-eddws-hubs-clusters.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-05-eddws-hubs-clusters.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-06-shaoguan-network-conditions.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-06-shaoguan-network-conditions.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-07-cluster-operating-committed-capacity.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-07-cluster-operating-committed-capacity.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-08-vierint-ulanchabu-construction.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-08-vierint-ulanchabu-construction.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-09-tencent-tblock-modular.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-09-tencent-tblock-modular.jpg)
- [03_ai_cluster_ops/04_datacenter/assets/semianalysis-10-top5-cloud-demand.jpg](03_ai_cluster_ops/04_datacenter/assets/semianalysis-10-top5-cloud-demand.jpg)
- [03_ai_cluster_ops/04_datacenter/china-dc-boom-semianalysis.md](03_ai_cluster_ops/04_datacenter/china-dc-boom-semianalysis.md)
- [03_ai_cluster_ops/04_gpu_scheduling/01_gpu_scheduling_problem.md](03_ai_cluster_ops/04_gpu_scheduling/01_gpu_scheduling_problem.md)
- [03_ai_cluster_ops/04_gpu_scheduling/02_gang_scheduling_for_training.md](03_ai_cluster_ops/04_gpu_scheduling/02_gang_scheduling_for_training.md)
- [03_ai_cluster_ops/04_gpu_scheduling/03_topology_aware_scheduling.md](03_ai_cluster_ops/04_gpu_scheduling/03_topology_aware_scheduling.md)
- [03_ai_cluster_ops/04_gpu_scheduling/04_gpu_sharing_scheduling.md](03_ai_cluster_ops/04_gpu_scheduling/04_gpu_sharing_scheduling.md)
- [03_ai_cluster_ops/04_gpu_scheduling/README.md](03_ai_cluster_ops/04_gpu_scheduling/README.md)

</details>



## Purpose and Scope
This page covers the architectural challenges and infrastructure solutions for GPU cluster scheduling and physical datacenter capacity scaling. It examines why default Kubernetes scalar resource models fail for AI workloads, detailing three core scheduling bottlenecks: GPU fragmentation, topology unawareness, and the absence of Gang scheduling. It evaluates concrete implementations including Volcano Coscheduling, Kubernetes `SchedulingGates`, NVIDIA topology-aware filtering, hardware/software sharing models (MIG, MPS, Time-slicing), and integrates macro-level datacenter analysis from the SemiAnalysis China Datacenter Model.

Sources: `[03_ai_cluster_ops/04_gpu_scheduling/01_gpu_scheduling_problem.md:1-105]`, `[03_ai_cluster_ops/04_gpu_scheduling/README.md:1-25]`, `[03_ai_cluster_ops/04_datacenter/china-dc-boom-semianalysis.md:1-114]`

---

## 1. The GPU Scheduling Bottleneck Triad
Kubernetes treats GPUs as scalar resources (`nvidia.com/gpu: 1`), functioning identically to CPU requests. For AI clusters executing distributed training and multi-tenant inference, this scalar model introduces three structural failures:
1. **GPU Fragmentation**: Having 4 free GPUs on a node does not mean a 4-GPU training job can run if the free GPUs are physically scattered across disjoint PCIe switches or NVSwitch domains, degrading NCCL collective communication bandwidth.
2. **Topology Unawareness**: Default schedulers do not inspect inter-GPU communication pathways (NVLink vs. PCIe vs. QPI/UPI), causing sub-optimal placement that increases latency by an order of magnitude.
3. **Missing Gang Scheduling**: Distributed training frameworks require an `All-or-Nothing` startup. If a job requests 8 GPUs (`TP=8`) but only 6 pods are scheduled while 2 remain pending, the active pods block indefinitely in `init_process_group`, holding GPU memory while performing zero computation.

Sources: `[03_ai_cluster_ops/04_gpu_scheduling/01_gpu_scheduling_problem.md:1-97]`

---

## 2. Gang Scheduling: All-or-Nothing Distributed Training
To prevent partial allocation deadlocks and multi-resource waste, cluster operations rely on `Gang Scheduling` to ensure atomic scheduling decisions across job ranks.

### 2.1 Volcano Coscheduling vs. K8s SchedulingGates
Volcano introduces the `PodGroup` CRD and a custom queue scheduler that evaluates multi-pod requirements atomically. If cluster resources are insufficient for the entire `minMember` count, the group enters an `Inqueue` state without occupying physical hardware. Alternatively, Kubernetes 1.26+ `SchedulingGates` can delay pod processing until an external controller clears the gate, though it still delegates individual pod binding to the default scheduler.

```mermaid
graph TD
    subcode["Code Entity Space"]
    PG["PodGroup spec: scheduling.volcano.sh/v1beta1"]
    Sched["Scheduler: volcano"]
    Anno["Pod Label: scheduling.volcano.sh/podgroup"]
    Gate["Pod spec: schedulingGates"]
    
    JobReq["Training Job Submission"] --> PG
    PG -->|minMember: 8| Sched
    Sched -->|All-or-Nothing Check| NodeAlloc["Node GPU Assignment"]
    JobReq --> Anno
    JobReq --> Gate
```
*Figure 1: Gang scheduling control flow bridging configuration entities to scheduler execution.*

Sources: `[03_ai_cluster_ops/04_gpu_scheduling/02_gang_scheduling_for_training.md:1-122]`

---

## 3. Topology-Aware Scheduling
Topology-aware scheduling operates across three tiers: GPU affinity (NVSwitch domains), NUMA affinity (CPU-to-GPU proximity), and cross-node affinity (preventing tensor parallelism across network boundaries).

### 3.1 Implementation and Data Flow
NVIDIA GPU Operator utilizes `nvidia-smi topo -m` profiling data to feed custom scheduler plugins (`nvidia-topology-aware-scheduler`). The scheduler executes two core phases during placement:
- **Filter**: Eliminates nodes that do not contain a unified NVSwitch domain matching the requested GPU count (`nvidia.com/gpu.topology.prefer: "nvswitch"`).
- **Score**: Ranks filtered nodes, favoring intra-NVSwitch and local NUMA alignments to eliminate PCIe fallback penalties.

```mermaid
graph TD
    subcode["Topology Filtering Code Path"]
    PodReq["Pod nvidia.com/gpu: 4"] --> Filter["Topology Filter Phase"]
    Filter -->|Check topo graph| NVSwitchCheck["NVSwitch Domain Match?"]
    NVSwitchCheck -->|Yes| Score["Topology Score Phase"]
    NVSwitchCheck -->|No| Reject["Drop Node Candidate"]
    Score --> Bind["K8s API Server Bind"]
```
*Figure 2: Topology-aware filter and score execution pipeline.*

Sources: `[03_ai_cluster_ops/04_gpu_scheduling/03_topology_aware_scheduling.md:1-144]`

---

## 4. GPU Sharing and Virtualization Models
Multi-tenant inference, development notebooks, and small experiments require sharing physical hardware. Kubernetes exposes sharing via three distinct resource abstraction mechanisms:
1. **MIG (Multi-Instance GPU)**: Hard physical partitioning of VRAM, SMs, and memory bandwidth exposed as custom resource types (`nvidia.com/mig-1g.10gb`). Provides strict fault and performance isolation.
2. **MPS (Multi-Process Service)**: Shares computation (SM concurrency) across multiple CUDA contexts while sharing the underlying VRAM pool. Does not alter the Kubernetes resource model (`nvidia.com/gpu: 1`), requiring careful memory management to prevent out-of-memory (OOM) collisions.
3. **Time-Slicing**: Exposes physical GPUs as multiple logical replicas via the GPU Operator Device Plugin configuration, dividing computation into time slices without hardware VRAM isolation.

Sources: `[03_ai_cluster_ops/04_gpu_scheduling/04_gpu_sharing_scheduling.md:1-106]`

---

## 5. Datacenter Capacity and China Buildout Analysis
Macro-level infrastructure capacity dictates cluster-scale operations. Based on the SemiAnalysis China Datacenter Model, the AI infrastructure market exhibits distinct structural characteristics:

### 5.1 Wholesale vs. Retail Dual-Speed Market
Traditional retail colocation spaces (legacy telecom data centers with <2kW per cabinet density) suffer from high vacancy rates (50%–60% utilization), whereas AI-grade wholesale facilities built for high-density cluster workloads maintain utilization exceeding 70% with massive delivery backlogs.

### 5.2 "东数西算" (Eastern-Data-Western-Computing) and Policy Enforcement
Construction velocity is tightly regulated by energy consumption quotas issued by local Development and Reform Commissions (的发改委). Projects exceeding 10MW require strict energy audit approvals. While policy forces construction away from saturated eastern hubs toward western clusters (e.g., Inner Mongolia, Ulanqab, Shaoguan), actual site selection is governed by optical fiber latency and power pricing economics:
- **Power and Bandwidth Integration**: Western hubs leverage low-cost renewable energy and dedicated 400G optical routes to reduce inter-region latency to under 3 milliseconds (e.g., Shaoguan to Greater Bay Area).
- **Delivery Velocity**: Standard 100MW facility delivery cycles have compressed from 18 months in the cloud era to approximately 12 months in the AI super-cycle, driven by speculative prefabricated steel structures, modular T-Block designs, and accelerated grid capital expenditure.

Sources: `[03_ai_cluster_ops/04_datacenter/china-dc-boom-semianalysis.md:1-114]`

---

# Page: GPU Manager: Virtualization and Resource Management

# GPU Manager: Virtualization and Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/01_nvidia_container_setup.md](02_gpu_programming/01_environment/01_nvidia_container_setup.md)
- [02_npu_programming/07_rag_on_npu/README.md](02_npu_programming/07_rag_on_npu/README.md)
- [02_npu_programming/08_npu_profiling/01_npu_profiling.md](02_npu_programming/08_npu_profiling/01_npu_profiling.md)
- [02_npu_programming/08_npu_profiling/README.md](02_npu_programming/08_npu_profiling/README.md)
- [04_cloud_native_ai_platform/README.md](04_cloud_native_ai_platform/README.md)
- [04_cloud_native_ai_platform/gpu_manager/01_basic_theory.md](04_cloud_native_ai_platform/gpu_manager/01_basic_theory.md)
- [04_cloud_native_ai_platform/gpu_manager/02_virtualization.md](04_cloud_native_ai_platform/gpu_manager/02_virtualization.md)
- [04_cloud_native_ai_platform/gpu_manager/03_resource_management.md](04_cloud_native_ai_platform/gpu_manager/03_resource_management.md)
- [04_cloud_native_ai_platform/gpu_manager/04_practice.md](04_cloud_native_ai_platform/gpu_manager/04_practice.md)
- [04_cloud_native_ai_platform/gpu_manager/README.md](04_cloud_native_ai_platform/gpu_manager/README.md)
- [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md](04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md)
- [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md](04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md)
- [04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md](04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md)
- [04_cloud_native_ai_platform/k8s/05_llm_d_intro.md](04_cloud_native_ai_platform/k8s/05_llm_d_intro.md)
- [04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md](04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md)
- [04_cloud_native_ai_platform/storage/README.md](04_cloud_native_ai_platform/storage/README.md)
- [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md](04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md)
- [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md)
- [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md](04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md)
- [04_cloud_native_ai_platform/storage/juicefs/README.md](04_cloud_native_ai_platform/storage/juicefs/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive deep dive into the `gpu_manager` codebase tree located in `04_cloud_native_ai_platform/gpu_manager/` [04_cloud_native_ai_platform/gpu_manager/README.md:1-108](). It covers hardware-level virtualization, kernel and user-state isolation, CUDA API interception, resource partitioning (MIG and HAMi), scheduling algorithms, memory management (unified memory, hot migration, overcommit), remote GPU invocation protocols, and Kubernetes/HAMi production integrations.

---

## 1. Codebase Architecture and Module Layout

The `gpu_manager` component is organized into documentation sections, reference implementations (`code/`), deployment configurations (`configs/`), and HAMi integration resources (`hami/`). 

```mermaid
graph TD
    A[""Cloud Native AI Platform""] --> B[""gpu_manager Root Directory""]
    B --> C[""01_basic_theory.md""]
    B --> D[""02_virtualization.md""]
    B --> E[""03_resource_management.md""]
    B --> F[""04_practice.md""]
    B --> G[""code/ Directory""]
    B --> H[""configs/ Directory""]
    B --> I[""hami/ Directory""]
    
    G --> G1[""memory/unified_memory_manager.c""]
    G --> G2[""scheduling/gpu_scheduler.c""]
    G --> G3[""virtualization/cuda_api_intercept.c""]
    G --> G4[""remote/remote_gpu_protocol.c""]
    G --> G5[""hami/mig_device_plugin.go""]

    style B fill:none
    style G fill:none
```
Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:37-64`

---

## 2. Virtualization Layers and Implementation

GPU virtualization spans three tiers: hardware-level (SR-IOV, MIG), kernel-state (vGPU Manager, VFIO), and user-state (CUDA API interception). 

### 2.1 Hardware Passthrough and VFIO Framework
Hardware passthrough assigns physical GPUs directly to virtual machines or containers via the VFIO (Virtual Function I/O) framework. The kernel implementation configures PCI device unbinding, VFIO driver registration, and IOMMU mapping.

```c
// VFIO GPU device binding implementation structure
struct vfio_gpu_device {
    struct pci_dev *pdev;          // PCI device pointer
    struct vfio_device vdev;       // VFIO device structure
    void __iomem *bar_regions[6];  // BAR region mappings
    struct mutex ops_lock;         // Operation mutex lock
    bool device_opened;            // Device open status
};
```
Sources: `04_cloud_native_ai_platform/gpu_manager/02_virtualization.md:126-137`

### 2.2 User-State CUDA API Interception
When kernel-level virtualization is too heavyweight, user-state virtualization intercepts CUDA driver and runtime API calls (`cudaMalloc`, `cudaLaunchKernel`) via dynamic library interposition (`LD_PRELOAD`) or custom shims (`cuda_api_intercept.c`). This maps application-level memory pointers and stream execution to partitioned slices of a shared physical GPU.

```mermaid
graph LR
    A[""AI Application""] -->|"cudaMalloc / cudaLaunchKernel"| B[""cuda_api_intercept.c""]
    B --> C[""Virtual Context Manager""]
    C --> D[""Physical GPU Driver API""]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
```
Sources: `04_cloud_native_ai_platform/gpu_manager/02_virtualization.md:57-70`, `04_cloud_native_ai_platform/gpu_manager/README.md:47-48`

Sources: `04_cloud_native_ai_platform/gpu_manager/02_virtualization.md:107-167`, `04_cloud_native_ai_platform/gpu_manager/README.md:41-53`

---

## 3. Resource Partitioning and Scheduling

To maximize utilization without violating multi-tenant performance boundaries, `gpu_manager` implements time-slice scheduling and hardware partitioning strategies.

### 3.1 Time-Slice and Priority Scheduling
The reference scheduler `gpu_scheduler.c` implements multi-level queue allocation, priority queuing, and time-slice distribution for GPU cores.

```c
// Core data structures for GPU scheduling
struct gpu_task {
    uint32_t task_id;
    uint32_t priority;
    uint64_t compute_time_slice_ns;
    uint64_t allocated_memory_bytes;
};

struct gpu_scheduler_queue {
    struct gpu_task *tasks;
    int head;
    int tail;
    int capacity;
};
```
Sources: `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:37-40`, `04_cloud_native_ai_platform/gpu_manager/README.md:45-46`

### 3.2 MIG and HAMi Hardware Integration
Multi-Instance GPU (MIG) physically partitions an NVIDIA GPU (e.g., A100, H100) into isolated instances (e.g., `1g.5gb`, `2g.10gb`, `4g.20gb`). HAMi integrates MIG with Kubernetes by providing custom device plugins and scheduler extensions that discover and allocate physical MIG slices to Pods.

```mermaid
graph TD
    A[""Kubernetes Scheduler Extender""] -->|""HAMi Scheduler""| B[""HAMi Device Plugin""]
    B --> C[""MIG Instance: 1g.5gb (Pod A)""]
    B --> D[""MIG Instance: 2g.10gb (Pod B)""]
    B --> E[""MIG Instance: 4g.20gb (Pod C)""]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:143-168`, `04_cloud_native_ai_platform/gpu_manager/README.md:51-53`

Sources: `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:37-65`, `04_cloud_native_ai_platform/gpu_manager/README.md:45-53`

---

## 4. Memory Management & Advanced Features

GPU memory management in `gpu_manager` spans unified memory spaces, hot migration across NUMA domains, and advanced overcommit techniques.

### 4.1 Unified Memory and Hot Migration
The memory subsystem manages virtual address spaces across host DRAM and device HBM. 
- `unified_memory_manager.c` implements Unified Virtual Memory (UVM) bridging host and device spaces.
- `memory_hot_migration.c` handles cross-NUMA node VRAM migration logic during container rescheduling or fault recovery.
- `memory_overcommit_advanced.c` provides over-subscription and page-swapping abstractions when tenant demands exceed physical HBM bounds.

Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:41-44`

---

## 5. Remote GPU Calls and Protocols

When workloads outstrip local GPU capacity or nodes lack physical accelerators, `remote_gpu_protocol.c` facilitates network-transparent GPU access. Client CUDA calls are serialized, transmitted over TCP/RDMA streams to a remote server daemon, executed on a target physical GPU, and results are marshaled back to the caller.

```mermaid
sequenceDiagram
    participant Client as ""AI Application Client""
    participant Protocol as ""remote_gpu_protocol.c""
    participant Server as ""Remote GPU Daemon""
    participant GPU as ""Physical GPU Hardware""

    Client->>Protocol: Capture CUDA API Call
    Protocol->>Server: Serialize & Transmit via Network
    Server->>GPU: Execute Target CUDA Function
    GPU-->>Server: Return Execution Results
    Server-->>Protocol: Marshal & Send Response
    Protocol-->>Client: Return Result to Application
```
Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:49-50`

Sources: `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:95-125`, `04_cloud_native_ai_platform/gpu_manager/README.md:49-50`

---

## 6. Kubernetes and HAMi Integration

Production clusters deploy HAMi alongside Kubernetes to enforce fine-grained memory and compute quotas. The core registration flow is handled via `mig_device_plugin.go`, reporting hardware topology and available MIG instances to the Kubelet.

```yaml
# Example HAMi integration deployment snippet
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hami-device-plugin
  namespace: kube-system
spec:
  selector:
    matchLabels:
      name: hami-device-plugin
  template:
    metadata:
      labels:
        name: hami-device-plugin
    spec:
      containers:
      - name: device-plugin
        image: hami/gpu-manager:latest
        securityContext:
          privileged: true
        volumeMounts:
        - name: device-plugin
          mountPath: /var/lib/kubelet/device-plugins
```
Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:51-61`

Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:51-64`, `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:143-168`

---

# Page: Kubernetes Integration and Storage

# Kubernetes Integration and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/01_nvidia_container_setup.md](02_gpu_programming/01_environment/01_nvidia_container_setup.md)
- [02_npu_programming/07_rag_on_npu/README.md](02_npu_programming/07_rag_on_npu/README.md)
- [02_npu_programming/08_npu_profiling/01_npu_profiling.md](02_npu_programming/08_npu_profiling/01_npu_profiling.md)
- [02_npu_programming/08_npu_profiling/README.md](02_npu_programming/08_npu_profiling/README.md)
- [04_cloud_native_ai_platform/README.md](04_cloud_native_ai_platform/README.md)
- [04_cloud_native_ai_platform/gpu_manager/01_basic_theory.md](04_cloud_native_ai_platform/gpu_manager/01_basic_theory.md)
- [04_cloud_native_ai_platform/gpu_manager/02_virtualization.md](04_cloud_native_ai_platform/gpu_manager/02_virtualization.md)
- [04_cloud_native_ai_platform/gpu_manager/03_resource_management.md](04_cloud_native_ai_platform/gpu_manager/03_resource_management.md)
- [04_cloud_native_ai_platform/gpu_manager/04_practice.md](04_cloud_native_ai_platform/gpu_manager/04_practice.md)
- [04_cloud_native_ai_platform/gpu_manager/README.md](04_cloud_native_ai_platform/gpu_manager/README.md)
- [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md](04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md)
- [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md](04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md)
- [04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md](04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md)
- [04_cloud_native_ai_platform/k8s/05_llm_d_intro.md](04_cloud_native_ai_platform/k8s/05_llm_d_intro.md)
- [04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md](04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md)
- [04_cloud_native_ai_platform/storage/README.md](04_cloud_native_ai_platform/storage/README.md)
- [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md](04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md)
- [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md)
- [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md](04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md)
- [04_cloud_native_ai_platform/storage/juicefs/README.md](04_cloud_native_ai_platform/storage/juicefs/README.md)

</details>



This page covers the cloud-native infrastructure stack for AI workloads on Kubernetes, focusing on GPU containerization, device plugin protocols, multi-tenant scheduling extensions (Kueue, HAMi, LWS, `llm-d`), container runtime log analysis, and high-performance distributed storage systems designed for AI checkpoints and inference context memory (JuiceFS, DeepSeek 3FS, and NVIDIA ICMS).

---

## 1. NVIDIA Container Toolkit and Device Plugin Architecture

The integration of GPUs into containerized environments requires bridging the gap between standard Linux container isolation primitives (namespaces and cgroups) and proprietary hardware runtimes. The **NVIDIA Container Toolkit** achieves this through a layered architecture comprising core libraries, OCI runtime shims, and CDI (Container Device Interface) hooks [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md:103-112]().

### 1.1 Core Components and Execution Pipeline
The toolkit stack consists of the following foundational layers:
- **`libnvidia-container1`**: The base C library responsible for low-level GPU device discovery, driver capability enumeration, and container rootfs modification [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md:133-149]().
- **`nvidia-container-runtime`**: An OCI-compatible runtime shim that intercepts container creation requests to inject NVIDIA driver libraries and device nodes [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md:120-138]().
- **`nvidia-ctk` & `nvidia-cdi-hook`**: Command-line utilities and CDI specification generators that enable standards-compliant device injection without modifying low-level container runtime daemons [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md:144-164]().

Complementing the runtime is the **Kubernetes Device Plugin** (`k8s-device-plugin`), which implements the standard `gRPC` device plugin interface defined by `kubelet` [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md:1-10](). The primary control interfaces include:
- `ListAndWatch`: A streaming gRPC endpoint that continuously pushes discovered GPU devices and their health status to `kubelet` [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md:79-109]().
- `Allocate`: Translates abstract device IDs into concrete runtime configurations, including environment variables (`NVIDIA_VISIBLE_DEVICES`), device node mounts (`/dev/nvidia0`), and CDI spec structures [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md:113-160]().
- `GetPreferredAllocation`: Optimizes multi-GPU placement considering NUMA topology and NVLink affinity [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md:162-211]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["GPU Container Request"] --> B1["Device Discovery"]
        B1 --> C1["Runtime Injection"]
    end

    subgraph "Code Entity Space"
        A2["kubelet"] -->|Calls gRPC| B2["ListAndWatch / Allocate"]
        B2 --> C2["nvidia-container-runtime"]
        C2 --> D2["libnvidia-container1"]
        D2 --> E2["nvidia-cdi-hook"]
    end

    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2

    style A1 fill:none
    style B1 fill:none
    style C1 fill:none
    style A2 fill:none
    style B2 fill:none
    style C2 fill:none
    style D2 fill:none
    style E2 fill:none
```

Sources: 
- `04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md`
- `04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md`

---

## 2. Multi-Tenant Scheduling and Distributed AI Workloads (Kueue, HAMi, LWS, llm-d)

Scaling large language models and distributed training jobs across Kubernetes requires advanced scheduling mechanisms that go beyond native Pod lifecycles.

### 2.1 Kueue and HAMi Integration
- **Kueue**: Acts as a batch job queueing controller, managing multi-tenant cluster capacity, job priorities, and Gang Scheduling (ensuring all Pods in a distributed training job start simultaneously) [04_cloud_native_ai_platform/README.md:13]().
- **HAMi (Heterogeneous AI Manager)**: Provides fine-grained GPU sharing and virtualization in Kubernetes environments through user-space CUDA API interception (`hami-core`) and custom device plugins (`mig_device_plugin.go`) [04_cloud_native_ai_platform/gpu_manager/README.md:10-53](). HAMi integrates with NVIDIA MIG to statically or dynamically partition hardware instances while exposing unified scheduling attributes to Kubernetes [04_cloud_native_ai_platform/gpu_manager/03_resource_management.md:143-167]().

### 2.2 LeaderWorkerSet (LWS) and llm-d
- **LWS (Leader Worker Set)**: A Kubernetes native API designed specifically for LLM distributed training and inference workloads. It manages a set of Pods grouped into a leader-worker topology, ensuring coordinated rollout, scaling, and failure recovery [04_cloud_native_ai_platform/README.md:34]().
- **`llm-d`**: A distributed inference architecture built on Kubernetes that coordinates disaggregated prefill and decode stages across specialized node pools [04_cloud_native_ai_platform/README.md:35]().

### 2.3 Containerd Runtime Log Analysis
In large-scale AI clusters, tracking container runtime logs via `containerd` is critical for debugging OOM kills, NCCL communication timeouts, and CUDA initialization errors. The `containerd` log analysis tooling examines log stream formatting under `/var/log/pods/` to correlate container stdout/stderr with kernel `dmesg` GPU fault events [04_cloud_native_ai_platform/README.md:36]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Batch Queueing"] --> B["Fine-Grained GPU Sharing"]
        B --> C["Distributed Worker Set"]
    end

    subgraph "Code Entity Space"
        A_CODE["Kueue Controller"] --> B_CODE["HAMi hami-core / mig_device_plugin.go"]
        B_CODE --> C_CODE["LWS LeaderWorkerSet API"]
        C_CODE --> D_CODE["llm-d Inference Orchestrator"]
    end

    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE

    style A fill:none
    style B fill:none
    style C fill:none
    style A_CODE fill:none
    style B_CODE fill:none
    style C_CODE fill:none
    style D_CODE fill:none
```

Sources:
- `04_cloud_native_ai_platform/README.md`
- `04_cloud_native_ai_platform/gpu_manager/03_resource_management.md`

---

## 3. Cloud-Native Distributed Storage: JuiceFS and DeepSeek 3FS

AI training and checkpointing demand storage systems capable of handling massive throughput for large files while maintaining POSIX semantics or high-performance zero-copy APIs.

### 3.1 JuiceFS Architecture and File Modification Mechanism
JuiceFS separates metadata storage (backed by transactional DBs like Redis or TiKV) from data storage (backed by object storage like S3 or MinIO) [04_cloud_native_ai_platform/storage/juicefs/README.md:5](). Its internal data layout is organized into three layers:
1. **Chunk Layer**: Logical file splitting at fixed 64MB boundaries [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md:22-44]().
2. **Slice Layer**: Represents individual write operations (max 64MB), supporting Copy-on-Write (CoW) and overlapping writes via timestamps [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md:44-55]().
3. **Block Layer**: Physical immutable storage units of default 4MB size uploaded to object storage [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md:57-70]().

### 3.2 DeepSeek 3FS Design Notes
DeepSeek 3FS is a high-performance distributed file system designed for AI infrastructure running on RDMA (InfiniBand or RoCE) networks [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md:7-9]().
- **Components**: Cluster Manager, Metadata Service (stateless, backed by FoundationDB using Serializable Snapshot Isolation), Storage Services managing local SSDs with Chain Replication with Apportioned Queries (CRAQ) for strong consistency, and Clients [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md:7-17]().
- **Async Zero-Copy API**: To overcome FUSE performance bottlenecks (kernel-user memory copying and spinlock contention on multi-threaded small reads), 3FS provides a local client with an `io_uring`-inspired asynchronous zero-copy API [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md:29-54](). Key structures include:
  - `Iov`: Shared memory region between user processes and the local client for zero-copy InfiniBand I/O [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md:49-50]().
  - `Ior`: Ring buffer for batching read/write requests between user space and the local client daemon [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md:51-53]().

Sources:
- `04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md`
- `04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md`

---

## 4. Inference Context Memory Storage (ICMS) and KV Cache Layering

Modern large-scale inference (long context windows and Agentic AI) generates massive Key-Value (KV) cache data that exceeds GPU HBM capacity [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:3-31](). NVIDIA introduces **Inference Context Memory Storage (ICMS)** in the Rubin platform as a pod-level storage tier [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:3-9]().

### 4.1 Memory Hierarchy and G3.5 Layer Positioning
ICMS establishes the **G3.5 tier**—an Ethernet-connected flash storage layer positioned between high-speed GPU HBM (G1) and scalable shared object storage (G4) [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:3-29]().
- **Purpose**: Dedicated to caching and sharing reusable, latency-sensitive KV cache blocks across GPU cluster nodes within a compute pod [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:3-49]().
- **Hardware Integration**: Driven by **BlueField-4 DPU** (providing 800 Gb/s connectivity, line-speed encryption, CRC protection, and protocol termination for NVMe-oF/RDMA) and interconnected via **Spectrum-X Ethernet RDMA** [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:3-81]().
- **Software Stack**: Coordinated by **NVIDIA Dynamo**, **NVIDIA Inference Transfer Library (NIXL)**, and **NVIDIA DOCA** to manage context placement, KV block pre-staging, and asynchronous migration from G3.5 back to GPU HBM (G1) or host DRAM (G2), reducing decode stalls and improving token generation throughput by up to 5× [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:56-127]().

```mermaid
graph TD
    subgraph "Memory Hierarchy"
        G1["G1: GPU HBM (Low Latency)"]
        G2["G2: Host DRAM (Buffer)"]
        G3["G3: Local SSD"]
        G35["G3.5: ICMS Flash + RDMA"]
        G4["G4: Shared Object Storage"]
    end

    G1 --> G2
    G2 --> G35
    G35 --> G4

    subgraph "ICMS Subsystem"
        BF4["BlueField-4 DPU"]
        SX["Spectrum-X RDMA"]
        DYN["NVIDIA Dynamo / NIXL"]
    end

    G35 --- BF4
    BF4 --- SX
    SX --- DYN

    style G1 fill:none
    style G2 fill:none
    style G3 fill:none
    style G35 fill:none
    style G4 fill:none
    style BF4 fill:none
    style SX fill:none
    style DYN fill:none
```

Sources:
- `04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md`

---

# Page: LLM Theory and Fundamentals

# LLM Theory and Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md](05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md)
- [06_llm_theory_and_fundamentals/README.md](06_llm_theory_and_fundamentals/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md](06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md](06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md)
- [09_inference_system/agent_serving/agent-workload-serving.md](09_inference_system/agent_serving/agent-workload-serving.md)
- [09_inference_system/deployment/b300-deployment-and-kv-cache.md](09_inference_system/deployment/b300-deployment-and-kv-cache.md)
- [09_inference_system/hbf-vs-hbm.md](09_inference_system/hbf-vs-hbm.md)
- [09_inference_system/kv_compression/01-post-kv-cache-era.md](09_inference_system/kv_compression/01-post-kv-cache-era.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



本页面是 `06_llm_theory_and_fundamentals` 目录的父级总览页 [06_llm_theory_and_fundamentals/README.md:1-4]()。本章旨在梳理大语言模型（LLM）的底层理论与基础组件，涵盖从 Transformer 架构、注意力演进、嵌入与量化，到 Scaling Laws、推理时扩展（Test-time Scaling）以及上层工作流编排与深度研究（Deep Research）的全景知识图谱。

作为 PARENT 页面，本章提供各核心子主题的高阶概览，并链接至对应的子页面以获取深入的代码级实现与数学推导。

---

## 5.1 Attention Architecture Evolution (GPT-2 to Kimi K3)

注意力机制是现代 Transformer 的核心计算瓶颈与性能引擎。从 2019 年纯粹的 GPT-2 标准 Softmax 注意力开始，为了解决自回归解码中平方级增长的计算量与 KV Cache 带宽瓶颈，架构经历了一系列演进：多头共享（MQA/GQA）、低秩压缩（DeepSeek MLA 与 Gated MLA）、线性注意力（DeltaNet、Gated DeltaNet、KDA）以及多支路混合架构（如 Kimi K3 的 KDA + 混合注意力） [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:27-28]()。

在代码实现层面，以 `GPT2Attention` 和带有 KV Cache 缓存管理的注意力模块为基础，现代推理引擎通过算子融合和缓存优化来降低显存带宽开销 [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-152]()。

Title: "Attention Architecture Evolution to Code Entity Mapping"
```mermaid
graph TD
    A["Natural Language: Standard Attention"] --> B["Code Class: GPT2Attention"]
    C["Natural Language: KV Cache Management"] --> D["Code Function: GPT2AttentionWithCache.forward"]
    E["Natural Language: MLA Compression"] --> F["Code Config: vllm/config/model.py"]
    B --> G["PyTorch Module: nn.Linear / F.softmax"]
    D --> H["Tensor Operations: torch.cat"]
    F --> I["Model Config Handler: use_mla"]
```

For details, see [Attention Architecture Evolution (GPT-2 to Kimi K3)](#5.1).

Sources: `06_llm_theory_and_fundamentals/README.md:27-28`, `06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-152`

---

## 5.2 Transformer Internals, MoE and Scaling Laws

Transformer 内部结构由自注意力、FFN（如 SwiGLU）、层归一化（RMSNorm）及位置编码（从 Sinusoidal 到 RoPE 及其 NTK/YaRN 外推技术）共同构成 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:11-13]()。在此基础上，混合专家模型（MoE）通过稀疏激活机制，在不线性放大推理计算成本的前提下扩展参数规模。

在缩放定律（Scaling Laws）方面，从 Kaplan 到 Chinchilla 以及 MoE 时代的三角博弈正在面临数据墙的挑战。前沿探索引入了推理时间 Scaling（Test-time Scaling），例如通过将推理轨迹作为条件状态前置（Trace as State），在长上下文和复杂推理任务中显著提升模型性能 [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:17-60]()。同时，模型幻觉成因、主流 Benchmark 评估体系以及 AI 内容水印（Watermarking）技术构成了完整的模型质量与合规底座。

For details, see [Transformer Internals, MoE and Scaling Laws](#5.2).

Sources: `06_llm_theory_and_fundamentals/README.md:11-18`, `06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:17-60`

---

## 5.3 Embeddings, Quantization and Model Formats

文本嵌入（Embedding）将离散符号映射为稠密向量空间，是 RAG、聚类和语义检索的共同底座 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:16]()。模型量化（Quantization）子 corpus 涵盖了从传统 FP16/INT8/INT4 到现代 FP8（block-wise e4m3）以及 NVFP4 的精度压缩路径，用于降低显存占用与推理延迟 [09_inference_system/deployment/b300-deployment-and-kv-cache.md:25-28]()。

在文件格式方面，GGUF、GGML 与 Safetensors 定义了权重的存储结构、元数据布局与互转规则 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:24]()。意图检测与思维链（CoT）则为上层应用提供了基础推理意图识别能力。

Title: "Quantization Formats to Engine Config Code Mapping"
```mermaid
graph TD
    A["Natural Language: FP8 E4M3 Quantization"] --> B["CLI Flag: --kv-cache-dtype fp8_e4m3"]
    C["Natural Language: NVFP4 MXFP4 Runner"] --> D["Code Parameter: moe-runner-backend flashinfer_mxfp4"]
    E["Natural Language: Model File Formats"] --> F["File Structure: Safetensors / GGUF"]
    B --> G["Engine Server: sglang serve"]
    D --> H["Engine Loader: vLLM / SGLang Config"]
    F --> I["Storage Parser: weight_loader"]
```

For details, see [Embeddings, Quantization and Model Formats](#5.3).

Sources: `06_llm_theory_and_fundamentals/README.md:16-25`, `09_inference_system/deployment/b300-deployment-and-kv-cache.md:25-136`

---

## 5.4 Workflow Orchestration and Deep Research

当大模型从独立的 Playground 走向业务系统时，需要通过工作流编排平台与智能体应用进行落地 [06_llm_theory_and_fundamentals/README.md:3-4]()。开源编排平台（如 Dify、AnythingLLM、Ragflow、n8n）提供了不同的功能矩阵与商用许可选择，用于企业级服务集成 [06_llm_theory_and_fundamentals/README.md:39-41]()。

此外，以 Deep Research（如 Cursor DeepSearch、通义 DeepResearch、Databricks Data Agent 以及 DeepWiki）为代表的深度研究智能体，将搜索、阅读、规划与写作能力协同，实现了从简单问答到自动化复杂技术研究报告生成的架构跃升 [06_llm_theory_and_fundamentals/README.md:31-33]()。

For details, see [Workflow Orchestration and Deep Research](#5.4).

Sources: `06_llm_theory_and_fundamentals/README.md:3-4`, `39-43`, `31-33`

---

# Page: Attention Architecture Evolution (GPT-2 to Kimi K3)

# Attention Architecture Evolution (GPT-2 to Kimi K3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-01-wall.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-01-wall.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-02-softmax.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-02-softmax.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-03-kvwall.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-03-kvwall.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-04-reassoc.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-04-reassoc.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-05-cost.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-05-cost.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-06-delta.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-06-delta.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-07-norm.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-07-norm.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-08-chunk.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-08-chunk.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-09-gdn.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-09-gdn.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-10-kda.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/attn-10-kda.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-01-hook.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-01-hook.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-02-mha.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-02-mha.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-03-gqa.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-03-gqa.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-04-mla.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-04-mla.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-05-swa.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-05-swa.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-06-routes.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-06-routes.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-07-seven-years.png](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/assets/kvcache-07-seven-years.png)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



本页面为 AI 基础设施知识库第 5.1 节，系统梳理大语言模型注意力机制从 2019 年 GPT-2 的标准 Softmax 注意力，到现代前沿混合架构（如 Kimi K3、DeepSeek MLA、DeltaNet 与 Gated DeltaNet）的技术演进脉络。重点剖析 Softmax 注意力计算瓶颈、KV Cache 的空间与带宽墙、线性注意力与递归状态更新、低秩联合压缩（MLA）、以及混合架构中的 LatentMoE、SiTU 与 AttnRes 设计，并辅以 PyTorch 代码 sketch 与源码引用。

---

## 一、GPT-2 与 Softmax 注意力机制的起点

作为最纯粹的 Decoder-Only Transformer 架构，GPT-2 奠定了现代自回归生成的基础。其核心在于多头自注意力（Multi-Head Self-Attention）与因果掩码（Causal Mask）的结合。

### 1.1 核心代码与数据流

在源码 `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-60]()` 中定义了 `GPT2Attention` 类，通过一次线性投影同时生成 Query、Key 和 Value，随后拆分多头并计算缩放点积注意力：

```python
class GPT2Attention(nn.Module):
    """GPT-2 的多头自注意力（含因果 mask）。"""
    def __init__(self, n_embd=768, n_head=12, dropout=0.1):
        super().__init__()
        assert n_embd % n_head == 0
        self.n_head = n_head
        self.d_head = n_embd // n_head   # 64
        self.c_attn = nn.Linear(n_embd, 3 * n_embd, bias=True)
        self.c_proj = nn.Linear(n_embd, n_embd, bias=True)
        # ...
```

数据流经 `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:38-59]()` 的 `forward` 函数处理：输入张量 `x` 形状为 `[B, T, C]`，经 `c_attn` 投影并拆分为 `q, k, v` 后，计算注意力矩阵 `(q @ k.transpose(-2, -1)) * (1.0 / self.d_head ** 0.5)`，应用上三角因果掩码后通过 `softmax` 与 `v` 相乘。

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InputTokenSequence"] --> B["CombinedQKVProjection"]
    end
    subgraph "CodeEntitySpace"
        B --> C["GPT2Attention.forward()"]
        C --> D["TensorSplit[B,T,3*C]"]
        D --> E["MultiHeadReshape[B,nh,T,dh]"]
        E --> F["SoftmaxAttention[Q@K^T]"]
        F --> G["CausalMaskAndScale"]
        G --> H["OutputProjection[c_proj]"]
    end
```

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-60]()`

---

## 二、KV Cache：空间换时间与内存带宽墙

在自回归解码阶段，若每生成一个新 token 都将整个历史序列重新输入模型，其计算量随序列长度 $T$ 呈平方级增长 $O(T^2)$。通过引入 KV Cache，历史 token 的 Key 和 Value 被缓存下来，新步骤仅计算当前 token 的投影。

### 2.1 缓存机制与带宽瓶颈

在 `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:131-151]()` 中实现了带有缓存支持的 `GPT2AttentionWithCache`：

```python
class GPT2AttentionWithCache(GPT2Attention):
    def forward(self, x, kv_cache=None):
        B, T, C = x.shape
        qkv = self.c_attn(x).split(C, dim=-1)
        q, k, v = [t.view(B, T, self.n_head, self.d_head).transpose(1, 2) for t in qkv]
        if kv_cache is not None:
            k_cache, v_cache = kv_cache
            k = torch.cat([k_cache, k], dim=2)
            v = torch.cat([v_cache, v], dim=2)
        # ...
        return y, (k, v)
```

尽管 KV Cache 将计算复杂度从 $O(T^2)$ 降为 $O(T)$，但随着上下文变长，每步解码需要从高带宽内存（HBM）中流式读出全部历史 KV Cache，导致系统受限于**内存带宽（Memory-Bound）**。

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AutoregressiveTokenGeneration"] --> B["PrefillPhase[ComputeAllKV]"]
        B --> C["DecodePhase[StreamKVFromHBM]"]
    end
    subgraph "CodeEntitySpace"
        C --> D["GPT2AttentionWithCache.forward()"]
        D --> E["TensorConcat[k_cache, k]"]
        E --> F["ScaledDotProduct[Q@K_full^T]"]
        F --> G["MemoryBandwidthLimit"]
    end
```

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:128-181]()`

---

## 三、注意力结构的存储演进：MHA、GQA 与 MLA

为了缓解 KV Cache 带来的显存膨胀，注意力架构经历了从多头注意力（MHA）到多组查询注意力（GQA），再到多头潜在注意力（MLA）的演进。

### 3.1 存储开销对比

- **MHA**：每个头拥有独立的 K 和 V，显存开销随头数线性增长。
- **GQA**：多组 Q 共享同一组 K/V，大幅减少显存占用 (`[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md:58-87]()`)。
- **MLA**：如 DeepSeek-V2/V3 采用低秩联合压缩，将 K 和 V 投影到低维隐向量 $c^{KV}$ 中，仅缓存隐向量与解耦的 RoPE 位置键 (`[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md:89-116]()`)。

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md:27-116]()`

---

## 四、线性注意力、DeltaNet 与 Gated DeltaNet

标准 Softmax 注意力由于非线性的 Softmax 算子，无法改变矩阵乘法的结合律 `(Q @ K^T) @ V`。线性注意力通过将 Softmax 替换为核函数 $\phi(Q)\phi(K)^T$，利用结合律重组为 `Q @ (K^T @ V)`，将计算与存储复杂度降至常数级 $O(1)$。

### 4.1 递归状态更新模型

DeltaNet 与 Gated DeltaNet 进一步引入了基于门控机制的线性递归状态更新：
- 状态更新方程：$S_t = g_t \odot S_{t-1} + k_t^T v_t$
- 输出计算：$o_t = q_t S_t$

这使得模型在推理时完全摆脱了传统的 KV Cache，将历史信息压缩进固定大小的循环隐状态中。

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md:20-24]()`

---

## 五、KDA、MLA/GatedMLA 与现代混合架构（Kimi K3 方向）

现代超大规模模型（如 Kimi K3）走向了混合架构（Hybrid Architecture），结合了 Transformer 的强表达能力与线性注意力的长文本高效推理特性。

### 5.1 核心组件剖析
- **KDA (Kernel Delta Attention)**：在核注意力与线性递归之间寻求平衡，兼顾检索精度与恒定内存开销。
- **LatentMoE**：在隐空间中进行专家路由（Mixture of Experts），减少高维 FFN 层的计算冗余。
- **SiTU (Sigmoid-based Token-to-Token Unit)**：采用 Sigmoid 替代部分非线性激活或注意力权重计算，优化稀疏化过程中的梯度流。
- **AttnRes (Attention Residuals)**：引入更深层的注意力残差连接，缓解超长上下文下的信号衰减。

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:1-12]()`

---

# Page: Transformer Internals, MoE and Scaling Laws

# Transformer Internals, MoE and Scaling Laws

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md](05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md)
- [06_llm_theory_and_fundamentals/README.md](06_llm_theory_and_fundamentals/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md](06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md](06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_block_visual.html](06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_block_visual.html)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md](06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md)
- [09_inference_system/agent_serving/agent-workload-serving.md](09_inference_system/agent_serving/agent-workload-serving.md)
- [09_inference_system/deployment/b300-deployment-and-kv-cache.md](09_inference_system/deployment/b300-deployment-and-kv-cache.md)
- [09_inference_system/hbf-vs-hbm.md](09_inference_system/hbf-vs-hbm.md)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md](09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md)
- [09_inference_system/kv_cache/01_concepts/eviction/key_key_semantic_affinity.md](09_inference_system/kv_cache/01_concepts/eviction/key_key_semantic_affinity.md)
- [09_inference_system/kv_cache/02_systems/lmcache/lmcache_storage_overview.md](09_inference_system/kv_cache/02_systems/lmcache/lmcache_storage_overview.md)
- [09_inference_system/kv_cache/02_systems/lmcache/local_cpu_backend.md](09_inference_system/kv_cache/02_systems/lmcache/local_cpu_backend.md)
- [09_inference_system/kv_cache/02_systems/lmcache/local_disk_backend.md](09_inference_system/kv_cache/02_systems/lmcache/local_disk_backend.md)
- [09_inference_system/kv_compression/01-post-kv-cache-era.md](09_inference_system/kv_compression/01-post-kv-cache-era.md)
- [09_inference_system/parallelism/README.md](09_inference_system/parallelism/README.md)
- [09_inference_system/parallelism/expert_parallelism_deep_dive.md](09_inference_system/parallelism/expert_parallelism_deep_dive.md)
- [09_inference_system/parallelism/parallelism_visual.html](09_inference_system/parallelism/parallelism_visual.html)
- [09_inference_system/sglang/sglang-kv-cache-dataflow-analysis.md](09_inference_system/sglang/sglang-kv-cache-dataflow-analysis.md)
- [09_inference_system/vllm/module_analysis/pagedattention_retirement.md](09_inference_system/vllm/module_analysis/pagedattention_retirement.md)

</details>



This wiki page covers the core theoretical and architectural foundations of modern Large Language Models (LLMs). It details transformer block anatomy, positional encodings, Mixture of Experts (MoE) routing mechanisms, scaling laws and test-time scaling paradigms, as well as hallucination mitigation, evaluation frameworks, and AI content watermarking/defense mechanisms.

---

## 1. Transformer Block Anatomy and Data Flow

The modern Decoder-only transformer block (following LLaMA, Qwen, and DeepSeek architectures) breaks away from the original post-layer normalization design in favor of pre-layer normalization combined with Root Mean Square Normalization (RMSNorm) and SwiGLU feed-forward networks [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:169-191]().

The data flow within a single transformer decoder layer processes token embeddings `[batch, seq_len, d_model]` through alternating attention and feed-forward sublayers with residual connections [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:200-208]().

### Diagram: Transformer Block Natural Language Space to Code Entity Mapping
```mermaid
graph TD
    Input[""TokenEmbeddings[batch,seq_len,d_model]""] --> RMSNorm1[""RMSNorm::forward(x)""]
    RMSNorm1 --> Attn[""SelfAttention::forward(Q,K,V,mask)""]
    Attn --> Res1[""ResidualAdd(+)"""]
    Input -.->|"Shortcut"| Res1
    Res1 --> RMSNorm2[""RMSNorm::forward(x)""]
    RMSNorm2 --> FFN[""SwiGLU::forward(x)<br>gate_proj * SiLU(up_proj) -> down_proj""]
    FFN --> Res2[""ResidualAdd(+)"""]
    Res1 -.->|"Shortcut"| Res2
    Res2 --> Output[""NextBlockInput""]
```

The mathematical formulation for RMSNorm removes the mean-centering step of traditional LayerNorm, saving computational overhead during large-scale training [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:177-181]():

$$\text{RMSNorm}(x) = \gamma \cdot \frac{x}{\sqrt{\text{mean}(x^2) + \varepsilon}}$$

Sources: 
- `06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:1-208`
- `06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_block_visual.html:1-170`

---

## 2. Positional Encoding and Tokenization

Because self-attention operates concurrently across token positions without inherent sequence awareness [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:139-143](), explicit positional information must be injected into the architecture.

- **Absolute Positional Encodings**: Early models added sinusoidal functions or learned embeddings directly to the input token representations (`input_i = x_i + p_i`) [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:145-149]().
- **Relative Positional Encodings (RoPE)**: Modern open-source architectures (LLaMA, Qwen, DeepSeek) apply Rotary Position Embedding, which rotates the Query and Key vectors in complex planes. This naturally encodes relative distances into the inner product $Q \cdot K^\top$, supporting context window extrapolation without retraining [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:149-152]().

Tokenization utilizes subword algorithms like Byte-Pair Encoding (BPE) or WordPiece to map raw character streams into discrete vocabulary integer IDs, balancing vocabulary size and sequence length [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:7-9]().

Sources:
- `06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:7-9`
- `06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md:139-152`

---

## 3. Mixture of Experts (MoE) Architecture and Routing

When scaling dense models beyond hundreds of billions of parameters becomes cost-prohibitive for inference, Mixture of Experts (MoE) architectures decouple parameter capacity from active computation.

### Routing and Expert Parallelism
- **Sparse Activation**: Each token is routed to a subset of experts (e.g., Top-2 or Top-8 out of 256 experts) via a gating network [09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-5]().
- **Expert Parallelism (EP)**: Routes tokens across multiple GPUs using `All-to-All` communication primitives (`Dispatch` and `Combine`), ensuring that only the required expert weights are utilized per token [09_inference_system/parallelism/expert_parallelism_deep_dive.md:58-95]().
- **Shared Experts**: Certain architectures (such as DeepSeek-V3) maintain shared experts that process all tokens unconditionally alongside routed experts, capturing universal linguistic patterns [09_inference_system/parallelism/expert_parallelism_deep_dive.md:50-53]().

Sources:
- `09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-153`

---

## 4. Scaling Laws and Test-Time Scaling

### Training Scaling Laws
Model performance scales predictably as a power-law function of compute ($C$), dataset size ($D$), and parameter count ($N$). 
- **Kaplan Scaling Laws**: Emphasized parameter scale over data size.
- **Chinchilla Scaling Laws**: Established that parameters and training tokens should scale in equal proportions (e.g., roughly 20 token per parameter) [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/scaling_laws.md:1-21]().

### Test-Time Scaling and Trace as State
As pre-training data approaches internet-scale exhaustion, post-training inference-time scaling (via sampling, search, and reasoning chains) has emerged as a primary growth vector [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:17-34](). 

Recent findings (such as *Trace as State*, arXiv:2609.02702) demonstrate that prepending reasoning traces to long-context inputs (`[T, x, q]`) radically outperforms appending them (`[x, T, q]`) by conditioning the initial transformer state on task trajectories before re-reading raw source text [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:3-85]().

### Diagram: Trace as State Pipeline Mapping
```mermaid
graph TD
    RawInput[""RawDocument[x]""] --> FirstPass[""InferenceEngine::generate(M, x, q)<br>Produce Reasoning Traces [T]""]
    FirstPass --> Serialize[""SerializeTrace<br>T = π(r_1, ..., r_ntr)""]
    Serialize --> PrependState[""ConstructPrompt<br>[T, x, q] (Trace as State)""]
    PrependState --> SecondPass[""InferenceEngine::generate(M, [T, x, q])<br>Re-read with active state""]
    SecondPass --> FinalOutput[""EnhancedAnswer[a']""]
```

Sources:
- `06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/scaling_laws.md:1-38`
- `06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:1-160`

---

## 5. Hallucination, Evaluation, and Watermarking

### Hallucination and Mitigation
Hallucinations originate across data layers (unverified pre-training corpora), training layers (exposure bias), and inference layers (decoding temperature and cumulative error) [06_llm_theory_and_fundamentals/llm_basic_concepts/hallucination/llm_hallucination_and_mitigation.md:1-10](). Mitigation strategies span Retrieval-Augmented Generation (RAG), constraint decoding, and verification agents [06_llm_theory_and_fundamentals/llm_basic_concepts/hallucination/llm_hallucination_and_mitigation.md:9-12]().

### Evaluation Frameworks
Standard benchmarks assess capabilities across domains:
- **MMLU / GSM8K**: Knowledge retrieval and multi-step mathematical reasoning.
- **HumanEval**: Code generation and logical correctness.
- **MT-Bench / LLM-as-Judge**: Open-ended conversational alignment.
Key evaluation traps include data contamination and prompt sensitivity [06_llm_theory_and_fundamentals/llm_basic_concepts/evaluation/llm_evaluation.md:1-50]().

### Watermarking and Attack/Defense Ecosystems
To comply with regulatory frameworks (such as the EU Artificial Intelligence Act Article 50), LLM outputs embed statistical watermarks [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md:1-17]:
- **Statistical Watermarks (KGW / SynthID-Text)**: Biases token selection toward a cryptographically pseudo-random "green list" during sampling, verifiable via secret key lookup [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md:33-36]().
- **Adversarial Scrubbing**: Tools like `watermarks-remover` employ sentence-level paraphrasing and structural reconstruction to rewrite token distributions, effectively breaking statistical watermark traces [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md:37-45]().

Sources:
- `06_llm_theory_and_fundamentals/llm_basic_concepts/hallucination/llm_hallucination_and_mitigation.md:1-12`
- `06_llm_theory_and_fundamentals/llm_basic_concepts/evaluation/llm_evaluation.md:1-50`
- `06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md:1-103`

---

# Page: Embeddings, Quantization and Model Formats

# Embeddings, Quantization and Model Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_npu_programming/12_ddp/01_ddp_training.md](02_npu_programming/12_ddp/01_ddp_training.md)
- [02_npu_programming/12_ddp/README.md](02_npu_programming/12_ddp/README.md)
- [02_npu_programming/14_quantization/01_quantization_theory.md](02_npu_programming/14_quantization/01_quantization_theory.md)
- [02_npu_programming/14_quantization/README.md](02_npu_programming/14_quantization/README.md)
- [02_npu_programming/14_quantization/quantization_demo.py](02_npu_programming/14_quantization/quantization_demo.py)
- [02_npu_programming/14_quantization/quantization_guide.html](02_npu_programming/14_quantization/quantization_guide.html)
- [02_npu_programming/14_quantization/quantization_viz.html](02_npu_programming/14_quantization/quantization_viz.html)
- [06_llm_theory_and_fundamentals/deep_research/README.md](06_llm_theory_and_fundamentals/deep_research/README.md)
- [06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md](06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md)
- [06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md](06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md](06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md](06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md)
- [06_llm_theory_and_fundamentals/workflow/README.md](06_llm_theory_and_fundamentals/workflow/README.md)
- [06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md](06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md)
- [06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md](06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md)
- [06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md](06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md)

</details>



This page provides a deep technical exploration of model quantization theory, numerical representation mechanics, serialization formats, and natural language understanding pipelines including intent detection and chain-of-thought (CoT) reasoning. It bridges mathematical formulation with concrete code implementation from the repository.

---

## 1. Model Quantization Theory and Mathematical Foundations

Quantization compresses floating-point weights and activation values into lower-bit integers. The fundamental trade-off is between dynamic range and numerical precision: smaller scaling factors (`scale`) increase precision but narrow the representational window, making systems susceptible to outlier degradation `[02_npu_programming/14_quantization/01_quantization_theory.md:1-3]()`.

### 1.1 Symmetric Quantization

Symmetric quantization maps floating-point values to a signed integer range where the zero point is explicitly pinned to `0` `[02_npu_programming/14_quantization/01_quantization_theory.md:53-56]()`:

$$\text{Quantization: } q = \text{clamp}\left(\text{round}\left(\frac{x}{\text{scale}}\right), -q_{\max}, q_{\max}\right)$$
$$\text{Dequantization: } x' = q \times \text{scale}$$
$$\text{where: } \text{scale} = \frac{\max(|x|)}{q_{\max}}$$

For INT8, the range is $[-127, 127]$, yielding 255 distinct representational levels (excluding $-128$) `[02_npu_programming/14_quantization/01_quantization_theory.md:66-69]()`. Symmetric quantization is preferred for network weights because weights are initialized near zero and remain symmetrically distributed post-training, eliminating the need to store a `zero_point` tensor `[02_npu_programming/14_quantization/01_quantization_theory.md:70-71]`.

```python
import numpy as np

def symmetric_quantize(x, bits=8):
    qmax = 2 ** (bits - 1) - 1
    scale = np.max(np.abs(x)) / qmax
    if scale == 0: scale = 1e-9
    q = np.clip(np.round(x / scale), -qmax, qmax).astype(np.int8 if bits <= 8 else np.int32)
    return q, scale

def symmetric_dequantize(q, scale):
    return q.astype(np.float32) * scale
```
*Sources: [02_npu_programming/14_quantization/01_quantization_theory.md:100-112]()*

### 1.2 Asymmetric Quantization

Asymmetric quantization introduces a `zero_point` parameter to accommodate skewed data distributions, such as post-ReLU activation values `[02_npu_programming/14_quantization/01_quantization_theory.md:145-148]`:

$$\text{Quantization: } q = \text{clamp}\left(\text{round}\left(\frac{x}{\text{scale}}\right) + \text{zero\_point}, 0, 255\right)$$
$$\text{Dequantization: } x' = (q - \text{zero\_point}) \times \text{scale}$$
$$\text{where: } \text{scale} = \frac{x_{\max} - x_{\min}}{255}, \quad \text{zero\_point} = \text{round}\left(-\frac{x_{\min}}{\text{scale}}\right)$$

This maps the floating-point minimum $x_{\min}$ exactly to integer `0` and maximum $x_{\max}$ to `255`, preventing the 50% capacity waste typical of symmetric quantization on non-negative distributions `[02_npu_programming/14_quantization/01_quantization_theory.md:157-162]`.

Sources: `[02_npu_programming/14_quantization/01_quantization_theory.md:1-219]()`

---

## 2. Quantization Precision and Memory Footprint Analysis

To evaluate how quantization bit-widths affect memory footprint, scale factors, and rounding error distribution, the repository provides interactive testing harnesses `[02_npu_programming/14_quantization/README.md:1-23]()`. 

The table below summarizes memory savings, utilization rates, and root mean square error (RMSE) metrics across different integer precisions for a standard test distribution containing outliers `[02_npu_programming/14_quantization/quantization_viz.html:133-163]`:

| Precision | Level Count | HBM (7B Model) | Scale Factor | Utilization Rate | Max Error | Mean Error | RMSE | HBM Savings |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **INT8** | 256 | ~7.0 GB | Dynamic | High (~92%) | Low | Low | Low | 50% |
| **INT4** | 16 | ~3.5 GB | Dynamic | Medium (~65%) | Moderate | Moderate | Moderate | 75% |
| **INT3** | 8 | ~2.6 GB | Dynamic | Low (~40%) | High | High | High | 81% |
| **INT2** | 4 | ~1.8 GB | Dynamic | Critical (~20%) | Extreme | Extreme | Extreme | 88% |

### Outlier Desynchronization and Handling
In Transformer architectures, approximately 0.1% of feature dimensions contain extreme outlier values that span 10x to 100x the magnitude of normal activations `[02_npu_programming/14_quantization/01_quantization_theory.md:136-137]`. When pooled into standard per-tensor scaling calculations, these outliers inflate the `scale` factor, forcing normal values into a tiny subset of quantization tiers. 

Production techniques like `LLM.int8()` isolate these outlier dimensions into separate FP16 matrix multiplication streams while routing the remaining 99.9% through INT8 paths `[02_npu_programming/14_quantization/01_quantization_theory.md:136-137]`.

Sources: `[02_npu_programming/14_quantization/01_quantization_theory.md:1-219]()`, `[02_npu_programming/14_quantization/quantization_viz.html:1-181]()`

---

## 3. Intent Detection and Chain-of-Thought Workflows

Modern LLM integration frameworks utilize structured extraction (`zod` schemas and native tool calling) to route user utterances and resolve intent context before dispatching to execution engines `[02_npu_programming/14_quantization/README.md]`, `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:152-171]()`.

### 3.1 LLM-Based Intent Classification Architecture

The intent classification module maps conversational context and user queries into typed enums using validation libraries `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:120-176]()`.

```typescript
import { z } from 'zod';

export enum FoodContextType {
    RECIPE = "RECIPE",
    GENERAL = "GENERAL"
}

export enum FoodIntentType {
    RECIPE_QA = "RECIPE_QA",
    RECIPE_SUGGEST = "RECIPE_SUGGEST",
    RECIPE_TRANSLATE = "RECIPE_TRANSLATE",
    RECIPE_EXPLAIN = "RECIPE_EXPLAIN",
    GENERAL_QA = "GENERAL_QA",
    GENERAL_RECOMMENDATION = "GENERAL_RECOMMENDATION"
}

const zDetectFoodIntentResponse = z.object({
    foodIntent: z.array(
        z.object({
            foodContextType: z.nativeEnum(FoodContextType)
                .describe('Type of context the user is in'),
            foodIntentType: z.nativeEnum(FoodIntentType)
                .describe('Predict food related intent'),
            reasoning: z.string()
                .describe('Reasoning around the predicted intent')
        })
    )
});

type FoodIntentDetectionResponse = z.infer<typeof zDetectFoodIntentResponse>;
```
*Sources: [06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:120-176]()*

### 3.2 Chain-of-Thought (CoT) vs. Direct Prompting

Chain-of-Thought prompting forces models to generate explicit step-by-step reasoning tokens before emitting a final answer `[06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md:5-11]()`. 

```text
Standard Prompting:  [User Input] ──> [LLM Blackbox] ──> [Direct Answer] (Error-prone on multi-step logic)
CoT Prompting:       [User Input] ──> [Step 1 Decomposition] ──> [Step N Calculation] ──> [Boxed Result]
```

#### Key Characteristics & Limitations
* **Emergence**: Significant performance gains emerge primarily in models exceeding 10B parameters (e.g., GSM8K math accuracy jumps from 17% to 58% on PaLM-540B) `[06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md:9-10]`.
* **Error Accumulation**: Intermediate calculation flaws propagate directly to the terminal conclusion, compounding inaccuracies across deep reasoning chains `[06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md:172-174]`.

Sources: `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:1-235]`, `[06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md:1-186]`

---

## 4. Natural Language to Code Entity Mapping

To bridge abstract theoretical constructs with physical codebase implementations, the following architecture diagrams trace natural language tasks directly to their corresponding software symbols and execution modules.

### Diagram 1: Quantization Theory to NumPy Implementation Pipeline
This diagram maps natural language descriptions of floating-point compression to their corresponding Python functions and files.

```mermaid
graph TD
    NL1[""Natural Language: Symmetric Quantization Range [-127, 127]"""] --> Code1[""File: 02_npu_programming/14_quantization/01_quantization_theory.md""]
    Code1 --> Func1[""Function: symmetric_quantize(x, bits=8)""]
    
    NL2[""Natural Language: Asymmetric Zero-Point Compensation""] --> Code2[""File: 02_npu_programming/14_quantization/01_quantization_theory.md""]
    Code2 --> Math2[""Equation: q = round(x / scale) + zero_point""]
    
    Func1 --> NumPy[""NumPy Array Processing Module""]
    Math2 --> NumPy
```
*Sources: [02_npu_programming/14_quantization/01_quantization_theory.md:53-154]()*

### Diagram 2: Intent Detection to TypeScript Validation Classes
This diagram bridges business intent specifications with TypeScript runtime type validators and enum definitions.

```mermaid
graph TD
    NLIntent[""Natural Language: User Intent Routing & Classification""] --> CodeIntent[""File: 06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md""]
    
    CodeIntent --> Enum1[""Enum: FoodContextType (RECIPE, GENERAL)""]
    CodeIntent --> Enum2[""Enum: FoodIntentType (RECIPE_QA, GENERAL_QA)""]
    CodeIntent --> ZodSchema[""Zod Schema: zDetectFoodIntentResponse""]
    
    Enum1 --> LangChain[""LangChain Structured Output Pipeline""]
    Enum2 --> LangChain
    ZodSchema --> LangChain
```
*Sources: [06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:120-176]()*

Sources: `[02_npu_programming/14_quantization/01_quantization_theory.md:53-154]`, `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:120-176]`

---

# Page: Workflow Orchestration and Deep Research

# Workflow Orchestration and Deep Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06_llm_theory_and_fundamentals/deep_research/README.md](06_llm_theory_and_fundamentals/deep_research/README.md)
- [06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md](06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md)
- [06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md](06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md](06_llm_theory_and_fundamentals/llm_basic_concepts/cot/chain_of_thought_cot_intro.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md](06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md)
- [06_llm_theory_and_fundamentals/workflow/README.md](06_llm_theory_and_fundamentals/workflow/README.md)
- [06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md](06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md)
- [06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md](06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md)
- [06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md](06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical reference for Section 5.4 of the AI-fundamentals knowledge base. It covers the architectural trade-offs and licensing models of open-source LLM orchestration platforms, containerized microservice deployments for Coze Studio, multi-agent state management using n8n, and advanced Deep Research agent designs incorporating intent detection and structured output parsing.

---

## 1. Open-Source LLM Orchestration Platforms Comparison

Modern enterprise AI integration requires bridging raw model APIs with structured data ingestion, multi-round context management, RAG pipelines, and agentic workflows. Five open-source/fair-code platforms stand out: **Dify**, **AnythingLLM**, **Ragflow**, **n8n**, and **Coze Studio**.

### 1.1 Architectural and Functional Feature Matrix

- **Dify**: Focuses on unified app building, prompt orchestration, rich RAG pipelines, and developer-friendly APIs `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:13-20]()`.
- **AnythingLLM**: Specializes in private desktop/server deployment, local document retrieval, full MCP (Model Context Protocol) compatibility, and no-code agent building `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:33-50]`.
- **Ragflow**: Geared towards deep document understanding (`DeepDoc` layout analysis), infinite-token parsing, agentic workflows, and Text-to-SQL `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:59-76]`.
- **n8n**: A general workflow automation tool adapted for AI, offering robust JavaScript scripting nodes and multi-agent HTTP/webhook routing `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:85-91]`.
- **Coze Studio**: ByteDance's open-source platform offering a visual bot builder, multi-modal support, complex workflow branching, and official plugin ecosystems `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:104-122]`.

### 1.2 Licensing and Commercial Risk Analysis

| Tool Name | License Type | Commercial Use Constraints |
| :--- | :--- | :--- |
| **Dify** | `Apache 2.0` + Additions | Permissive core, but includes design patent protections, contributor agreement adjustments, and mandatory trademark/logo retention `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:21-27]` |
| **AnythingLLM** | `MIT License` | Fully permissive for commercial SaaS and private hosting `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:52-53]` |
| **RAGFlow** | `Apache 2.0` | Unrestricted commercial use and derivative closed-source distribution `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:78-79]` |
| **n8n** | Sustainable Use License (Fair-code) | **Restricted**: Prohibits white-label charging or managed hosting services without a paid `n8n Embed` agreement; allows internal automation and consulting `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:92-98]` |
| **Coze Studio** | `Apache 2.0` | Fully permissive for commercial SaaS and enterprise deployment `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:123-124]` |

Sources: `[06_llm_theory_and_fundamentals/workflow/open_source_llm_orchestration_platforms_comparison.md:1-161]()`

---

## 2. Coze Studio Containerized Deployment Architecture

Coze Studio adopts a containerized microservice architecture deployed via Docker Compose, bridging application layers, persistent data stores, and message queues `[06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md:7-30]`.

### 2.1 Microservice Layer Topology

```mermaid
graph TD
    User[""ClientBrowser""] -->|HTTP:8888| Web[""coze-web:80""]
    Web -->|ReverseProxy| Server[""coze-server:8888""]
    Server --> MySQL[""mysql:3306""]
    Server --> Redis[""redis:6379""]
    Server --> ES[""elasticsearch:9200""]
    Server --> MinIO[""minio:9000""]
    Server --> Milvus[""milvus:19530""]
    Server --> Etcd[""etcd:2379""]
    Server --> NSQ[""nsqd:4150""]
```

### 2.2 Component Configuration Summary

- **Application Services**: `coze-web` (Nginx static proxy container) and `coze-server` (Go-based business logic API) `[06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md:15-18]()`.
- **Persistence & Vector DB**: `MySQL 8.4.5` for relational records, `Bitnami Redis 8.0` for caching, `Milvus v2.5.10` for high-dimensional vector retrieval backed by `MinIO` object storage `[06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md:37-175]()`.
- **Infrastructure**: `etcd 3.5` for distributed configuration and `NSQ v1.2.1` (`nsqlookupd`, `nsqd`, `nsqadmin`) for asynchronous message routing `[06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md:139-189]()`.

Sources: `[06_llm_theory_and_fundamentals/workflow/coze_deployment_and_configuration_guide.md:1-261]()`

---

## 3. n8n Multi-Agent Workflow Implementation

Building multi-agent systems (MAS) in `n8n` abstracts individual AI agents into isolated workflows that communicate via webhooks, HTTP requests, and centralized state stores `[06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md:27-32]`.

### 3.1 Natural Language Space to n8n Code Entity Mapping

The following diagram maps high-level multi-agent routing concepts to concrete `n8n` node execution classes and script modules.

```mermaid
graph TD
    NL[""UserPromptPlanningSpace""] -->|Triggers| Webhook[""WebhookTriggerNode""]
    Webhook --> Func[""FunctionNodeJavaScript""]
    Func --> LLM[""OpenAIFunctionsAgentNode""]
    LLM --> Redis[""RedisStateTrackingNode""]
```

### 3.2 Three-Agent Collaboration Pattern

A typical multi-agent execution pipeline decomposes user inputs across specialized roles:
1. **Planning Agent**: Receives raw requests via `WebhookTriggerNode` and invokes an LLM node to break objectives into structured sub-tasks `[06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md:137-160]`.
2. **Execution Agents**: Process sub-tasks in parallel using custom `FunctionNodeJavaScript` blocks and return performance metrics `[06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md:161-180]`.
3. **Auditing Agent**: Polls `Redis` state nodes to verify completion counts, aggregates results, and returns the final payload `[06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md:182-200]`.

Sources: `[06_llm_theory_and_fundamentals/workflow/n8n_multi_agent_guide.md:1-214]()`

---

## 4. Deep Research Agent Design Patterns

Deep Research agents move beyond single-turn QA by performing autonomous planning, multi-source searching, cross-referencing, and structured synthesis `[06_llm_theory_and_fundamentals/deep_research/README.md:1-3]`.

### 4.1 Natural Language Space to TypeScript Zod Schema Mapping

Intent detection and routing form the backbone of deep research agents. The mapping below connects natural language intent classification to strict type definitions using `Zod` and `LangChain` `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:112-176]`.

```mermaid
graph TD
    NLPQuery[""UserQueryRecipeRequest""] -->|ParsedInto| ZodSchema[""zDetectFoodIntentResponse""]
    ZodSchema --> ContextEnum[""FoodContextType""]
    ZodSchema --> IntentEnum[""FoodIntentType""]
    IntentEnum --> Method[""predictIntentMethod""]
```

### 4.2 Structured Output and Intent Extraction Implementation

To handle ambiguous queries (e.g., distinguishing between general chat and recipe translation), agents use Zod schemas to enforce structured classification:

```typescript
export enum FoodContextType {
    RECIPE = "RECIPE",
    GENERAL = "GENERAL"
}

export enum FoodIntentType {
    RECIPE_QA = "RECIPE_QA",
    RECIPE_SUGGEST = "RECIPE_SUGGEST",
    RECIPE_TRANSLATE = "RECIPE_TRANSLATE",
    RECIPE_EXPLAIN = "RECIPE_EXPLAIN",
    GENERAL_QA = "GENERAL_QA",
    GENERAL_RECOMMENDATION = "GENERAL_RECOMMENDATION"
}
```
*Source: `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:120-136]()`*

### 4.3 End-to-End Research and Fulfillment Scenarios

Advanced vertical agents (such as Order Fulfillment and Academic Research Assistants) integrate multi-step planning loops with strict operational guardrails:
- **Order Fulfillment Agents**: Parse unstructured customer change remarks, query decentralized warehouse inventory levels, and evaluate ROI-driven inventory redistribution vs. product substitutions `[06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md:11-30]`.
- **Research Assistants**: Execute evidence-chain tracking, citation consistency checks via BibTeX normalization, and automated research graph building across multi-source academic APIs (arXiv, Semantic Scholar, Crossref) `[06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md:7-157]`.

Sources: 
- `[06_llm_theory_and_fundamentals/deep_research/README.md:1-32]()`
- `[06_llm_theory_and_fundamentals/deep_research/design/order_fulfillment_agent_requirement_analysis.md:1-240]()`
- `[06_llm_theory_and_fundamentals/deep_research/design/research_assistant.md:1-160]()`
- `[06_llm_theory_and_fundamentals/llm_basic_concepts/intent_detection/intent_detection_using_llm.zh-CN.md:1-235]()`

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/cost_analysis/README.md](09_inference_system/cost_analysis/README.md)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [09_inference_system/model_optimization/README.md](09_inference_system/model_optimization/README.md)
- [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md](09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md)
- [09_inference_system/model_optimization/inference_quantization.md](09_inference_system/model_optimization/inference_quantization.md)
- [09_inference_system/reference_design/README.md](09_inference_system/reference_design/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This page serves as the parent overview for Section 6 (**Inference System**), the largest domain within the `ForceInjection/AI-fundamentals` repository (`[09_inference_system/README.md:1-6]()`). The inference system domain addresses the core architectural contradictions of large language model (LLM) serving: **insufficient VRAM capacity**, **compute underutilization during token generation**, and **latency jitter caused by long prefill phases blocking decodes** (`[09_inference_system/README.md:3-3]()`). 

This parent page introduces the six sub-domains of modern inference engineering: serving engines, KV cache subsystems, parallelism and post-KV-cache architectures, model optimization, enterprise deployment, and token economics. For deep technical implementation details, refer to the respective child pages linked throughout.

---

## 6.1 Serving Engines: vLLM and SGLang

Modern serving engines bridge high-level model definitions with hardware execution primitives, abstracting continuous batching, memory management, and parallel execution. 

- **vLLM Internals**: Implements unified token-level scheduling, ExtensibleTensor/VMM memory management, KVCacheLayout abstractions, and DeepSeek-V3/V4 pipeline integration (`[09_inference_system/README.md:46-52]()`).
- **SGLang Scheduler**: Focuses on `event_loop_overlap`, UnifiedRadixTree prefix caching, chunked prefill, and HiCache / HiSparse tiering (`[09_inference_system/README.md:54-65]()`).

```mermaid
---
title: "Serving Engine Abstraction and Routing Architecture"
---
graph TD
    Client["Client Request"] --> Router["Semantic Router / SGLang Scheduler"]
    Router -->|Prefill Phase| PrefillWorker["Prefill Worker (Compute-Bound)"]
    Router -->|Decode Phase| DecodeWorker["Decode Worker (Memory-Bound)"]
    
    subgraph "vLLM & SGLang Core Entities"
    PrefillWorker --> BaseV1["KVConnectorBase_V1\n[vllm/distributed/kv_transfer/kv_connector/v1/base.py]"]
    BaseV1 --> Factory["KVConnectorFactory\n[vllm/distributed/kv_transfer/kv_connector/v1/factory.py]"]
    Factory --> NixlWorker["NixlPullConnectorWorker\n[pull_worker.py:301-316]"]
    DecodeWorker --> EplbState["EplbState.step()\n[vllm/distributed/eplb/eplb_state.py]"]
    end
```
*Sources: `[09_inference_system/README.md:46-65]()`, `[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-155]()`*

For details, see [Serving Engines: vLLM and SGLang](#6.1).

---

## 6.2 KV Cache Subsystem

The KV cache subsystem manages the memory footprint of attention keys and values across execution phases. It covers formats (MHA, MQA, GQA, MLA, CSA-HCA), PagedAttention memory pooling, Prefix Caching via Radix trees, hierarchical offloading (L1-L4 tiering), and distributed transfer (PD disaggregation via `NixlConnector` and `MooncakeConnector`) (`[09_inference_system/README.md:29-33](), [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:42-50]()`). It also incorporates FAST'26 storage research such as SolidAttention and programmable page caches (`[09_inference_system/deployment/README.md:44-46]()`).

For details, see [KV Cache Subsystem](#6.2).

---

## 6.3 Parallelism and Post-KV-Cache Architectures

As models scale past single-node limits, tensor parallelism (TP), pipeline parallelism (PP), expert parallelism (EP), and data parallelism (DP) must be co-designed with memory management. This domain explores expert load balancing (EPLB) (`[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:125-155]()`), multi-head latent attention (MLA) KV redundancy patterns, linear attention state serving (delta-rule models like Gated DeltaNet), and DeepSeek V4/V4.1 CSA/HCA compression mechanics (`[09_inference_system/README.md:9-19]()`).

```mermaid
---
title: "Distributed KV Transfer and Expert Parallelism Mapping"
---
graph TD
    Producer["KV Producer (Prefill Rank)"] -->|ZMQ Handshake| Consumer["KV Consumer (Decode Rank)"]
    Producer -->|NIXL RDMA Pull/Push| Consumer
    
    subgraph "Code Entity Architecture"
    Consumer --> ConnectorBase["KVConnectorBase_V1\n[kv_connector/v1/base.py:21-40]"]
    ConnectorBase --> TransferWorker["NixlPullConnectorWorker\n[pull_worker.py]"]
    Consumer --> ExpertBalancer["EplbState\n[eplb_state.py:526-658]"]
    ExpertBalancer --> Policy["DefaultEplbPolicy\n[policy/default.py:23-73]"]
    end
```
*Sources: `[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-180]()`*

For details, see [Parallelism and Post-KV-Cache Architectures](#6.3).

---

## 6.4 Model Optimization: Quantization, Speculative Decoding, MTP

Model-level optimizations compress parameter footprints and bypass serial decoding bottlenecks:
- **Quantization**: FP8 (E4M3 vs E5M2), SmoothQuant, AWQ, and GPTQ quantization algorithms (`[09_inference_system/model_optimization/inference_quantization.md:20-125]()`).
- **Speculative Decoding & MTP**: Multi-Token Prediction (MTP) and block-diffusion drafting architectures (`[09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:50-75]()`).
- **Drafting Code Entities**: Utilizing `DFlashDraftModel` and `Qwen3DFlashAttention` for parallel token drafting (`[09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:55-72]()`).

For details, see [Model Optimization: Quantization, Speculative Decoding, MTP](#6.4).

---

## 6.5 Deployment, Reference Design and Agent Serving

Enterprise rollout requires rigorous SLO verification, hardware-specific optimization recipes (NVIDIA H20/B300, Huawei Ascend 950), and precision diagnosis tools (`[09_inference_system/deployment/README.md:1-48]()`). 

- **Precision Diagnosis**: Utilizing `logprobs=N` API parameters to quantitatively distinguish between hardware floating-point noise and state-corruption bugs (`[09_inference_system/deployment/logprobs-precision-diagnosis.md:29-80]()`).
- **Cluster Scaling**: Managing agent workloads, high-bandwidth fabric (HBF) vs HBM tradeoffs, and memory storage calculators (`[09_inference_system/README.md:10-18]()`).

For details, see [Deployment, Reference Design and Agent Serving](#6.5).

---

## 6.6 Cost Analysis and Token Economics

The ultimate metric for inference systems is token economics. This domain investigates LLM API pricing dynamics via automated scrapers (`[09_inference_system/README.md:104-105]()`), coding-plan subscription comparisons, and the Token Factory framework which evaluates SLO-goodput capacity against hardware energy efficiency (tokens/watt) (`[09_inference_system/README.md:100-106]()`).

For details, see [Cost Analysis and Token Economics](#6.6).

---

# Page: Serving Engines: vLLM and SGLang

# Serving Engines: vLLM and SGLang

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/prefill_decode/continuous_batching.md](09_inference_system/prefill_decode/continuous_batching.md)
- [09_inference_system/sglang/README.md](09_inference_system/sglang/README.md)
- [09_inference_system/sglang/assets/dpa-01-owner.png](09_inference_system/sglang/assets/dpa-01-owner.png)
- [09_inference_system/sglang/assets/dpa-02-merge.png](09_inference_system/sglang/assets/dpa-02-merge.png)
- [09_inference_system/sglang/assets/dpa-03-axes.png](09_inference_system/sglang/assets/dpa-03-axes.png)
- [09_inference_system/sglang/sglang-0.5.16-release.md](09_inference_system/sglang/sglang-0.5.16-release.md)
- [09_inference_system/sglang/sglang-overlap-scheduling.md](09_inference_system/sglang/sglang-overlap-scheduling.md)
- [09_inference_system/sglang/sglang-scheduler.md](09_inference_system/sglang/sglang-scheduler.md)
- [09_inference_system/vllm/README.md](09_inference_system/vllm/README.md)
- [09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html](09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html)
- [09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md](09_inference_system/vllm/module_analysis/flashattention_deep_dive.md)
- [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md](09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md)
- [09_inference_system/vllm/module_analysis/kimi_k3_attention.md](09_inference_system/vllm/module_analysis/kimi_k3_attention.md)

</details>



## Purpose and Scope

This section provides a high-level overview of modern large language model (LLM) serving engines, specifically focusing on the architectural designs, memory subsystems, and execution scheduling strategies implemented in **vLLM** and **SGLang**. As parent infrastructure components, these engines solve the fundamental challenges of high-throughput memory management, continuous batching, and low-latency scheduling. 

For comprehensive technical deep dives into each engine's internal modules, memory backends, and optimization pipelines, refer to the child pages:
- [vLLM Internals and Module Analysis](#6.1.1)
- [SGLang Scheduler, Overlap Execution and Radix Caching](#6.1.2)

---

## 1. vLLM Engine Internals and Modular Architecture

vLLM redefines LLM serving through token-level execution scheduling and memory virtualization [09_inference_system/vllm/README.md:7-25](). The architecture moves away from static batching paradigms by treating generation steps as unified token budget tracking problems, eliminating the rigid separation between prefill and decode phases [09_inference_system/prefill_decode/continuous_batching.md:122-146]().

Key architectural components include the V1 scheduler, driver-level virtual memory management (`ExtensibleTensor` and `vmm_driver.py`) which replaces static `gpu-memory-utilization` allocation with runtime warmup measurement [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:31-77](), standardized KV cache layouts (`KVCacheLayout`) [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:110-125](), and deep hardware integration spanning FlashAttention [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md:1-10](), DeepSeek V3/V4 pipelines [09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md:1-15](), and Kimi K3 attention structures [09_inference_system/vllm/README.md:25]().

```mermaid
graph TD
    A[""RequestInputQueue""] --> B[""UnifiedScheduler (`scheduler.py`)""]
    B --> C[""KVCacheManager (`vllm/v1/kv_cache_layout.py`)""]
    B --> D[""ExtensibleTensorBuffer (`extensible_tensor.py`)""]
    B --> E[""ModelExecutor (`deepseek_v2.py`)""]
    D --> F[""VMMDriverAPI (`vmm_driver.py`)""]
    
    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```
*Figure 1: vLLM runtime and memory management module mappings.*

Sources: [09_inference_system/vllm/README.md:7-25](), [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:31-125](), [09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md:1-15]()

For detailed module-by-module analysis, memory layout standards, and pipeline walkthroughs, see [vLLM Internals and Module Analysis](#6.1.1).

---

## 2. SGLang Scheduler, Radix Caching and Overlap Execution

SGLang provides an alternative high-performance serving architecture optimized around RadixAttention prefix caching, CPU-GPU execution overlap, and fine-grained request scheduling [09_inference_system/sglang/README.md:1-20](). 

By decoupling request processing from GPU kernel execution via `result_queue` and `FutureMap` relay buffers, SGLang hides CPU-bound sampling and metadata updates behind ongoing GPU forward passes [09_inference_system/sglang/sglang-overlap-scheduling.md:55-139](). It unifies traditional prefix caching across diverse attention types (Full, Mamba, SWA) using the `UnifiedRadixTree`, manages physical KV pools and logical request views via explicit allocation hierarchies, and dynamically optimizes verification windows through DSpark confidence-driven decoding [09_inference_system/sglang/sglang-0.5.16-release.md:16-76]().

```mermaid
graph TD
    A[""IncomingRequests""] --> B[""EventLoopOverlap (`scheduler.py`)""]
    B --> C[""UnifiedRadixTree (`sglang-unified-radix-tree.md`)""]
    B --> D[""KVPoolManager (`sglang-kv-pool-management.md`)""]
    B --> E[""ResultQueue (`scheduler.py`)""]
    B --> F[""FutureMapRelay (`scheduler.py`)""]
    E --> G[""CPUAsyncProcessing""]
    F --> H[""GPUForwardPipeline""]
    
    classDef default stroke:#333,fill:#fff,stroke-width:2px;
```
*Figure 2: SGLang overlap scheduling and radix tree control flow.*

Sources: [09_inference_system/sglang/README.md:1-20](), [09_inference_system/sglang/sglang-overlap-scheduling.md:55-139](), [09_inference_system/sglang/sglang-0.5.16-release.md:16-76]()

For rigorous examinations of the overlap event loop, radix tree internals, HiCache storage, and distributed attention (DCP), see [SGLang Scheduler, Overlap Execution and Radix Caching](#6.1.2).

---

## 3. Comparative Engine Architecture and Selection

While both vLLM and SGLang target state-of-the-art LLM throughput and latency profiles, their foundational design philosophies differ:
- **vLLM** emphasizes modular code boundaries, unified token-level scheduling across arbitrary speculative/prefill/decode boundaries [09_inference_system/prefill_decode/continuous_batching.md:122-146](), and driver-level virtual memory management (`ExtensibleTensor`) [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:70-105]().
- **SGLang** emphasizes aggressive CPU-GPU pipeline overlap (`event_loop_overlap`) [09_inference_system/sglang/sglang-overlap-scheduling.md:55-88](), radix-aware automatic prefix reuse across heterogeneous attention layers (`UnifiedRadixTree`) [09_inference_system/sglang/sglang-0.5.16-release.md:16-19](), and fine-grained dynamic verification budgets (DSpark) [09_inference_system/sglang/sglang-0.5.16-release.md:42-76]().

Sources: [09_inference_system/vllm/README.md:1-25](), [09_inference_system/sglang/README.md:1-20]()

---

# Page: vLLM Internals and Module Analysis

# vLLM Internals and Module Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/memory_calc/README.md](09_inference_system/memory_calc/README.md)
- [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py](09_inference_system/memory_calc/calculate_deepseek_v4_memory.py)
- [09_inference_system/memory_calc/calculate_qwen3_memory.py](09_inference_system/memory_calc/calculate_qwen3_memory.py)
- [09_inference_system/memory_calc/deepseek_v4_pro_config.json](09_inference_system/memory_calc/deepseek_v4_pro_config.json)
- [09_inference_system/memory_calc/memory_analysis.md](09_inference_system/memory_calc/memory_analysis.md)
- [09_inference_system/model_optimization/mtp-multi-token-prediction.md](09_inference_system/model_optimization/mtp-multi-token-prediction.md)
- [09_inference_system/prefill_decode/continuous_batching.md](09_inference_system/prefill_decode/continuous_batching.md)
- [09_inference_system/vllm/README.md](09_inference_system/vllm/README.md)
- [09_inference_system/vllm/module_analysis/assets/gmq_architecture.png](09_inference_system/vllm/module_analysis/assets/gmq_architecture.png)
- [09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html](09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html)
- [09_inference_system/vllm/module_analysis/assets/x3.png](09_inference_system/vllm/module_analysis/assets/x3.png)
- [09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md](09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md)
- [09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md](09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md](09_inference_system/vllm/module_analysis/flashattention_deep_dive.md)
- [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md](09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md)
- [09_inference_system/vllm/module_analysis/kimi_k3_attention.md](09_inference_system/vllm/module_analysis/kimi_k3_attention.md)
- [09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md](09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md)
- [09_inference_system/vllm/routing/router.md](09_inference_system/vllm/routing/router.md)
- [09_inference_system/vllm/routing/semantic_router_deep_dive.md](09_inference_system/vllm/routing/semantic_router_deep_dive.md)

</details>



## Purpose and Scope
This document provides a technical deep-dive into vLLM runtime internals, memory subsystems, scheduler redesigns, attention backends, and pipeline architectures (including DeepSeek V3/V4 and Kimi K3). It bridges high-level inference concepts with concrete codebase entities across vLLM core engine components, memory managers, and attention execution paths.

Sources: `09_inference_system/vllm/README.md:1-27` [09_inference_system/vllm/README.md:1-27]()

---

## 1. vLLM V1 Scheduler and Continuous Batching

The vLLM V1 architecture departs from traditional two-phase batching (separate prefill and decode stages) by unifying request execution around token-level accounting. 

### 1.1 Token-Level Unification
Instead of managing distinct queues for prefill and decode phases, the scheduler (`scheduler.py`) tracks requests via `num_computed_tokens` and `num_tokens_with_spec`. At each iteration step, the scheduler assigns token budgets to close the gap between computed and target tokens. Chunked prefill is handled naturally through `max_num_scheduled_tokens` without specialized routing paths.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["NewRequestQueue"]
        N2["RunningBatch"]
        N3["TokenBudgetAllocation"]
    end
    subgraph "CodeEntitySpace"
        C1["Scheduler"] -->|Calls| C2["schedule()"]
        C2 -->|Evaluates| C3["num_computed_tokens"]
        C2 -->|Allocates| C4["KVCacheManager"]
        C4 -->|Triggers| C5["_preempt_request()"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C4
```
*Diagram 1: Scheduler Natural Language to Code Entity Mapping*

Sources: `09_inference_system/prefill_decode/continuous_batching.md:104-170` [09_inference_system/prefill_decode/continuous_batching.md:104-170]()

---

## 2. Memory Management: VMM and ExtensibleTensor

In vLLM, memory allocation has shifted away from static profiling (`gpu-memory-utilization`) toward dynamic, driver-backed virtual memory management (VMM).

### 2.1 VMM and ExtensibleTensor Mechanics
Using CUDA/HIP VMM driver APIs (`vmm_driver.py`), memory is reserved virtually via `cuMemCreate`/`cuMemMap` without immediate physical commitment. The core abstraction `ExtensibleTensor` (`extensible_tensor.py`) manages `_VirtualBuffer` instances, committing physical memory incrementally via granularity-sized granules.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        M1["GrowableKVCache"]
        M2["PhysicalPageCommitment"]
    end
    subgraph "CodeEntitySpace"
        V1["ExtensibleTensor"] -->|Wraps| V2["_VirtualBuffer"]
        V2 -->|Invokes| V3["vmm_driver.py"]
        V3 -->|Calls| V4["cuMemMap()"]
        V1 -->|Standardizes| V5["KVCacheLayout"]
    end
    M1 -.-> V1
    M2 -.-> V3
```
*Diagram 2: Memory Subsystem Natural Language to Code Entity Mapping*

Sources: `09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:1-128` [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:1-128]()

---

## 3. Attention Infrastructure & FlashAttention Deep Dive

FlashAttention relies on IO-aware tiling and online softmax to keep intermediate attention scores entirely within SRAM, avoiding costly roundtrips to HBM.

### 3.1 PagedAttention Retirement and Pipeline Evolution
With the advent of complex attention structures like MLA (Multi-head Latent Attention), CSA, HCA, and FlashMLA, traditional PagedAttention faces limitations (e.g., MLA incompatibility, double-pass bandwidth overhead, lack of native FP8 support). Modern engines utilize matrix-absorption and specialized tiled backends.

Sources: `09_inference_system/vllm/module_analysis/flashattention_deep_dive.md:1-160`, `09_inference_system/vllm/module_analysis/pagedattention_retirement.md:1-21`, `09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md:1-193` [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md:1-160] [09_inference_system/vllm/module_analysis/pagedattention_retirement.md:1-21] [09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md:1-193]()

---

## 4. Semantic Router and External Routing

To maximize prefix caching and cluster-level throughput, external routers work alongside vLLM instances.

### 4.1 Routing Strategies
The semantic router analyzes incoming prompt embeddings to route semantically similar queries to vLLM engine replicas that already contain matching prefix blocks in their Radix/KV caches.

Sources: `09_inference_system/vllm/README.md:29-35` [09_inference_system/vllm/README.md:29-35]()

---

# Page: SGLang Scheduler, Overlap Execution and Radix Caching

# SGLang Scheduler, Overlap Execution and Radix Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-01-three-states.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-01-three-states.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-02-l1l2-flow.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-02-l1l2-flow.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-03-lifecycle.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-03-lifecycle.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md](09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md](09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-01-topo.png](09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-01-topo.png)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-02-relay.png](09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-02-relay.png)
- [09_inference_system/sglang/README.md](09_inference_system/sglang/README.md)
- [09_inference_system/sglang/assets/dpa-01-owner.png](09_inference_system/sglang/assets/dpa-01-owner.png)
- [09_inference_system/sglang/assets/dpa-02-merge.png](09_inference_system/sglang/assets/dpa-02-merge.png)
- [09_inference_system/sglang/assets/dpa-03-axes.png](09_inference_system/sglang/assets/dpa-03-axes.png)
- [09_inference_system/sglang/assets/inference-pipeline.html](09_inference_system/sglang/assets/inference-pipeline.html)
- [09_inference_system/sglang/assets/scheduler-visual.gif](09_inference_system/sglang/assets/scheduler-visual.gif)
- [09_inference_system/sglang/assets/scheduler-visual.html](09_inference_system/sglang/assets/scheduler-visual.html)
- [09_inference_system/sglang/assets/swa-branching-before-after.svg](09_inference_system/sglang/assets/swa-branching-before-after.svg)
- [09_inference_system/sglang/assets/swa-branching-insert-tree.svg](09_inference_system/sglang/assets/swa-branching-insert-tree.svg)
- [09_inference_system/sglang/assets/swa-branching-two-boundaries.svg](09_inference_system/sglang/assets/swa-branching-two-boundaries.svg)
- [09_inference_system/sglang/chunked_prefill.md](09_inference_system/sglang/chunked_prefill.md)
- [09_inference_system/sglang/hisparse_deep_dive.md](09_inference_system/sglang/hisparse_deep_dive.md)
- [09_inference_system/sglang/sglang-0.5.16-release.md](09_inference_system/sglang/sglang-0.5.16-release.md)
- [09_inference_system/sglang/sglang-dp-attention-dcp.md](09_inference_system/sglang/sglang-dp-attention-dcp.md)
- [09_inference_system/sglang/sglang-kv-pool-management.md](09_inference_system/sglang/sglang-kv-pool-management.md)
- [09_inference_system/sglang/sglang-overlap-scheduling.md](09_inference_system/sglang/sglang-overlap-scheduling.md)
- [09_inference_system/sglang/sglang-scheduler.md](09_inference_system/sglang/sglang-scheduler.md)
- [09_inference_system/sglang/sglang-swa-branching-point-cache.md](09_inference_system/sglang/sglang-swa-branching-point-cache.md)
- [09_inference_system/sglang/sglang-unified-radix-tree.md](09_inference_system/sglang/sglang-unified-radix-tree.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical breakdown of the SGLang inference engine core runtime subsystems. It details the mechanics of the SGLang scheduler, CPU-GPU overlap execution (`event_loop_overlap`), memory management across the KV pool hierarchy (`UnifiedRadixTree`, `PrefillAdder`, `retract_decode`), and advanced parallelization frameworks such as DP attention and Decode Context Parallelism (DCP), alongside hierarchical caching (`HiCache`) and sparse execution (`HiSparse`).

---

## 1. KV Pool Management and UnifiedRadixTree

SGLang manages GPU HBM allocation for K/V tensors through three collaborating data structures: **KV Pool** (physical storage), **Radix Tree** (logical prefix index), and **ReqToTokenPool** (request view) [09_inference_system/sglang/sglang-kv-pool-management.md:18-21]().

```mermaid
graph TD
    subgraph RadixTreeSpace ["python/sglang/srt/mem_cache/radix_cache.py"]
        RT["UnifiedRadixTree / TreeNode"]
    end
    subgraph ReqPoolSpace ["python/sglang/srt/mem_cache/memory_pool.py"]
        R2T["ReqToTokenPool"]
    end
    subgraph KVPoolSpace ["python/sglang/srt/mem_cache/allocator/base.py"]
        KVP["KV Pool (GPU HBM)"]
    end

    RT -->|"match_prefix (slot indices)"| R2T
    R2T -->|"attention kernel indexing"| KVP
    KVP -->|"cache_finished_req"| RT
```
*Figure 1: Single-directional data flow cycle across Radix Tree, ReqToTokenPool, and KV Pool.*

Sources: `09_inference_system/sglang/sglang-kv-pool-management.md`, `09_inference_system/sglang/sglang-unified-radix-tree.md`

### 1.1 Physical Storage and Logical Indexing
* **KV Pool (`memory_pool.py`)**: A continuously allocated tensor in GPU HBM containing non-per-request physical isolation [09_inference_system/sglang/sglang-kv-pool-management.md:88-91](). It supports MHA, MLA, and PageMajor envelopes [09_inference_system/sglang/sglang-kv-pool-management.md:105-111]().
* **Radix Tree (`radix_cache.py`)**: Organizes slot indices by token sequences (`TreeNode`), supporting path sharing, boundary-splitting without data copying, and `lock_ref` reference counting to protect active tokens from eviction [09_inference_system/sglang/sglang-kv-pool-management.md:114-165]().
* **UnifiedRadixTree (`unified_radix_cache.py`)**: Consolidates distinct trees (`RadixCache`, `MambaRadixCache`, `SWARadixCache`) into a single component-agnostic structure using `COMPONENT_REGISTRY` (`FULL`, `MAMBA`, `SWA`) [09_inference_system/sglang/sglang-unified-radix-tree.md:100-123](). Each component maintains an independent `UnifiedLRUList` [09_inference_system/sglang/sglang-unified-radix-tree.md:139-143]().

Sources: `09_inference_system/sglang/sglang-kv-pool-management.md`, `09_inference_system/sglang/sglang-unified-radix-tree.md`

---

## 2. Scheduler Mechanics, PrefillAdder and Chunked Prefill

The SGLang scheduler coordinates requests via a priority queue favoring Prefill over Decode phases, managed through strict token memory budgets.

### 2.1 Prefill Budget and Admission Control
* **PrefillAdder (`prefill_budget.py`)**: Evaluates token admission constraints using available GPU tokens plus evictable prefix cache memory [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md:41-54]().
* **`remaining_total`**: Computes available capacity by reserving space for prompt lengths, maximum new tokens, and page alignments (`new_token_ratio_tracker.py`) [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md:48-52]().
* **`retract_decode`**: Under acute memory pressure, the scheduler retracts active decode requests, forcing them back to waiting states or preempting them to reclaim HBM block allocations.

Sources: `09_inference_system/sglang/README.md`, `09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md`

---

## 3. Overlap Execution (`event_loop_overlap`)

SGLang utilizes a CPU-GPU dual-pipeline framework to overlap asynchronous CPU request management and scheduling overheads with active GPU forward passes.

```mermaid
graph TD
    subgraph CPUSpace ["CPU Event Loop"]
        EL["event_loop_overlap"] -->| "get_next_batch_to_run" | RQ["result_queue"]
        FM["FutureMap"] -->| "relay input IDs" | GPUSpace
    end
    subgraph GPUSpace ["GPU Execution Pipeline"]
        FW["Model Forward Execution"] -->| "fetch batch inputs" | RQ
    end
```
*Figure 2: Dual-pipeline interaction separating CPU scheduling loops from GPU kernel execution.*

Sources: `09_inference_system/sglang/README.md`

---

## 4. SWA Branching-Point Cache

In hybrid attention topologies (e.g., DeepSeek models combining Full attention and Sliding Window Attention), KV caches maintain separate boundaries. SGLang resolves cache misses introduced by SWA window rollbacks using branching-point caches (`swa_branching_seqlen`) [09_inference_system/sglang/sglang-swa-branching-point-cache.md:11-17]().

```mermaid
graph TD
    subgraph MatchPhase ["Match & Finalize (`swa.py`)"]
        FR["Full Hit Length L"] -->| "page_align" | AP["aligned_seqlen"]
        AP -->|"compare > swa_boundary_len"| BR["swa_branching_seqlen"]
    end
    subgraph InsertPhase ["Cache Insertion (`swa.py`)"]
        BR -->|"prepare_for_caching_req"| IP["InsertParams.swa_branching_seqlen"]
        IP -->|"extend window insert"| TS["Tombstone / SWA Window Cache"]
    end
```
*Figure 3: Derivation of `swa_branching_seqlen` and window insertion workflow.*

Sources: `09_inference_system/sglang/sglang-swa-branching-point-cache.md`

---

## 5. DP Attention and Decode Context Parallelism (DCP)

To manage memory footprints and memory bandwidth constraints for massive MoE and ultra-long context models, SGLang implements two orthogonal parallelism axes [09_inference_system/sglang/sglang-dp-attention-dcp.md:5-17]().

```mermaid
graph TD
    subgraph DPAttention ["dp-attention (`dp_attention.py`)"]
        RReq["Requests Partitioned across DP Ranks"] -->| "Independent Attention" | MoE["Global Token All-Gather / MoE Router"]
    end
    subgraph DCPParallel ["Decode Context Parallelism (`comm.py`)"]
        Seq["Long Sequence Position p"] -->| "Owner Rule: p % c == r" | Shard["Local KV Shard Storage (1/c)"]
        Shard -->| "LSE-weighted Merge" | Out["Log-Sum-Exp Attention Output Synthesis"]
    end
```
*Figure 4: Parallelism axis layout separating DP attention request distribution from DCP sequence partitioning.*

Sources: `09_inference_system/sglang/sglang-dp-attention-dcp.md`, `09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md`

* **dp-attention**: Partitions requests across data-parallel ranks while gathering tokens globally for MoE routing layers, reducing MLA KV replication overheads (`srt/layers/dp_attention.py`, `data_parallel_controller.py`) [09_inference_system/sglang/sglang-dp-attention-dcp.md:15-23]().
* **DCP**: Shards single-request sequence tokens across ranks using an owner-rule mapping (`p % c == r`), widening virtual address spaces (`kernels/ops/memory/virtual_slot.py`) and combining partial attention outputs via log-sum-exp (LSE) reductions (`kernels/ops/attention/dcp_kernels.py`) [09_inference_system/sglang/sglang-dp-attention-dcp.md:29-42]().

Sources: `09_inference_system/sglang/sglang-dp-attention-dcp.md`, `09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md`

---

## 6. HiCache and HiSparse Integration

### 6.1 HiCache Multi-Tiered Storage
`HiCache` (`hiradix_cache.py`) bridges GPU HBM (L1), CPU DRAM (L2), and NVMe or remote storage (L3) [09_inference_system/sglang/README.md:11](). It uses `HiRadixTree` and `page_first` memory layouts to orchestrate zero-copy data migration, backup policies, and `load_back` recovery operations [09_inference_system/sglang/README.md:11]().

Sources: `09_inference_system/sglang/README.md`

### 6.2 HiSparse Selective Loading
`HiSparse` elevates sparse attention selection logic from attention kernels to the system coordinator layer via page-level selective loading (`swap_in_selected_pages`), fused top-k execution (`plan_topk_v2`), and dual-mode index translation (RAGGED/PAGED) [09_inference_system/sglang/README.md:18]().

Sources: `09_inference_system/sglang/README.md`

---

# Page: KV Cache Subsystem

# KV Cache Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_npu_programming/13_finetune/fetch_data.py](02_npu_programming/13_finetune/fetch_data.py)
- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md](09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py](09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

The **KV Cache Subsystem** is a comprehensive knowledge corpus spanning 130 files within the repository (`09_inference_system/kv_cache/`), dedicated to the memory consumption, storage layout, hardware offloading, distributed transfer, compression, reuse, and security of Key-Value caches in large language model (LLM) inference. Because KV cache frequently consumes the majority of accelerator high-bandwidth memory (HBM) during long-context execution [09_inference_system/kv_cache/README.md:1-3](), optimizing its lifecycle is central to modern serving engines like vLLM and SGLang.

This page serves as a high-level parent overview of the sub-system. Detailed technical derivations, code walkthroughs, and architectural blueprints are delegated to the child pages:
- [KV Cache Concepts and Formats](#6.2.1)
- [Offloading, Memory Tiering and PD Transfer](#6.2.2)
- [KV Compression, Reuse and Security](#6.2.3)
- [FAST'26 Storage Research and Programmable Page Cache](#6.2.4)

---

## 1. Core Concepts, Storage Formats, and Execution Mechanics

Understanding the KV cache begins with its physical representation and memory management mechanics. Standard Multi-Head Attention (MHA), Grouped-Query Attention (GQA), Multi-Query Attention (MQA), Multi-head Latent Attention (MLA), and Compressed Sparse Attention (CSA/HCA) dictate vastly different physical shapes and memory footprints per token per layer [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-5](). 

Memory fragmentation is mitigated by **PagedAttention**, which adapts operating system virtual memory paging principles into GPU block tables to drop memory fragmentation rates [09_inference_system/kv_cache/README.md:10-12](). When contexts exceed physical capacity, eviction policies such as Attention Sinks, StreamingLLM, and SnapKV discard low-utility tokens, while RadixAttention and Automatic Prefix Caching (APC) index prefix tokens via Radix Trees to bypass redundant prefill computations [09_inference_system/kv_cache/README.md:24-26]().

```mermaid
graph TD
    Title["Attention Formats and Calculator Code Architecture"]
    Config["Config Dataclass Definition"] --> Attr["09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py:22-32"]
    Standard["Standard MHA/GQA Storage"] --> MHA_Fn["mha_gqa_kv() in kv_cache_calc.py:76-86"]
    MLA["MLA Compressed Latent KV"] --> MLA_Fn["mla_kv() in kv_cache_calc.py:89-100"]
    CSA["CSA / HCA Multi-tier Compression"] --> CSA_Fn["csa_estimate() in kv_cache_calc.py:137-147"]
```
*Sources: `09_inference_system/kv_cache/README.md:1-35`, `09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-125`, `09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py:22-147`*

For in-depth analysis of attention topologies, PagedAttention block tables, RoPE interaction, eviction mechanics, capacity planning, and CUDA Graph execution models, see [KV Cache Concepts and Formats](#6.2.1).

---

## 2. Offloading, Memory Tiering, and Disaggregated Prefill (PD) Transfer

As model contexts scale to millions of tokens, single-node HBM capacity is routinely exhausted, requiring multi-tier memory hierarchies (GPU HBM, Host CPU RAM, NVMe SSD, and Remote Storage) and disaggregated architectures. 

Disaggregated Prefill-Decode (PD) separation decouples compute-bound prefill phases from memory-bound decode phases. Transferring KV states across nodes relies on asynchronous transport engines such as NIXL (leveraging UCX RDMA pull/push protocols), Mooncake, and LMCache [09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md](). The underlying transport interfaces are standardized via abstract base classes in serving frameworks.

```mermaid
graph TD
    Title["Disaggregated KV Transfer Code Architecture"]
    BaseClass["KVConnectorBase_V1 Interface"] --> ImplFile["vllm/distributed/kv_transfer/kv_connector/v1/base.py:21-40"]
    BaseClass --> Methods["start_load_kv() & save_kv_layer()"]
    NixlBackend["NixlPullConnectorWorker"] --> PullLogic["pull_worker.py:301-316"]
    Layerwise["Layer-wise Pipeline Decorator"] --> Wrapper["kv_transfer_utils.py:15-61"]
```
*Sources: `09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:17-91`, `09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md`*

For comprehensive details on layer-wise pipelines, L1-L4 tiering (Strata, NEO, eLLM, DirectKV), NIXL RDMA integration, and Decode Context Parallel (DCP) relay, see [Offloading, Memory Tiering and PD Transfer](#6.2.2).

---

## 3. KV Compression, Cross-Model Reuse, and Cache Security

To further optimize memory efficiency and enable agentic workflows, advanced techniques address cross-model boundaries and compression limits:
- **Quantization and Compression**: Techniques like EchoKV, SALS, and self-indexing compress KV representations into FP8, INT4, or learned latent spaces [09_inference_system/kv_cache/README.md:63-68]().
- **Cross-Model Transfer**: Closing the gap when downstream generation switches models (e.g., passing a 14B KV cache to a 32B model) via linear projection mapping operators [09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md]().
- **Cache Reuse**: Frameworks like KVLink and DroidSpeak enable state sharing across agentic chat boundaries.
- **Security Audits**: Prompt caching vulnerabilities and side-channel leakage vectors such as "Shadow in the Cache" inspect privacy risks in shared prefix infrastructures.

For technical deep dives into KV quantization algorithms, cross-model transfer weight mappers, and prompt caching security audits, see [KV Compression, Reuse and Security](#6.2.3).

---

## 4. FAST'26 Storage Research and Programmable Page Cache

Recent systems research (highlighted at FAST'26) re-architects the storage and caching interface for large language model inference workloads. Key research directions include:
- **Five KV-Storage Scenarios**: Categorizing I/O bottlenecks across multi-tenant serving, checkpoint restoration, and elastic migration.
- **SolidAttention, AITurbo, CacheSlide, and BiDAW**: Novel hardware-software co-designs for accelerating flash-based KV paging and retrieval.
- **Programmable Page Cache (PPC)**: Eliminating guest-kernel page cache inefficiencies by injecting user-defined runtime policies directly into file system page cache management (e.g., openEuler ModelFS integration), reducing model weight and KV swapping latency by up to 79% [09_inference_system/deployment/fast26-programmable-page-cache.md]().

For a complete synthesis of FAST'26 storage papers and programmable page cache implementations, see [FAST'26 Storage Research and Programmable Page Cache](#6.2.4).

---

## Summary Navigation

| Sub-Topic | Child Page Reference | Key Focus Areas |
| :--- | :--- | :--- |
| **Concepts & Formats** | [KV Cache Concepts and Formats](#6.2.1) | MHA/GQA/MLA/CSA-HCA shapes, PagedAttention, RadixAttention, Eviction, CUDA Graph |
| **Tiering & PD Transfer** | [Offloading, Memory Tiering and PD Transfer](#6.2.2) | L1-L4 tiering, LMCache, Mooncake, NIXL RDMA, Layer-wise pipelines, DCP |
| **Compression & Security** | [KV Compression, Reuse and Security](#6.2.3) | Quantization, Cross-model linear mappers, KVLink, Shadow in the Cache audits |
| **Storage Research** | [FAST'26 Storage Research and Programmable Page Cache](#6.2.4) | SolidAttention, AITurbo, CacheSlide, Programmable Page Cache (ModelFS) |

*Sources: `09_inference_system/kv_cache/README.md:1-244`, `09_inference_system/deployment/README.md:40-48`*

---

# Page: KV Cache Concepts and Formats

# KV Cache Concepts and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_npu_programming/13_finetune/fetch_data.py](02_npu_programming/13_finetune/fetch_data.py)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html)
- [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md](09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx](09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py](09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md](09_inference_system/kv_cache/01_concepts/basic/paged_attention.md)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html](09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html)
- [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md](09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md)
- [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md](09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md)
- [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md](09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md)
- [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md](09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md)
- [09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md](09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md)
- [09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md](09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md)
- [09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md](09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md)
- [09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png](09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png)
- [09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md](09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md](09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/claude_prompt_caching.md](09_inference_system/kv_cache/01_concepts/prefix_caching/claude_prompt_caching.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md](09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_verify.py](09_inference_system/kv_cache/01_concepts/prefix_caching/rope_verify.py)
- [09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md](09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md)
- [09_inference_system/parallelism/parallelism_strategies.md](09_inference_system/parallelism/parallelism_strategies.md)
- [09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md](09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md)

</details>



## Purpose and Scope

This document details the core concepts, physical storage formats, memory management strategies, eviction dynamics, and execution graph constraints of the KV Cache subsystem in modern LLM serving engines (such as vLLM and SGLang). It covers attention formats from standard MHA to advanced MLA and CSA/HCA, memory virtualization via PagedAttention, numerical stability constraints driven by Attention Sinks, sparse attention taxomomies, RoPE interaction with prefix caching, and CUDA Graph execution models.

Sources: [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-181](), [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:1-175](), [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-140]()

---

## 1. Attention KV Cache Formats (MHA, MQA, GQA, MLA, CSA/HCA)

The physical footprint of the KV Cache is fundamentally determined by the multi-head attention architecture. 

- **MHA (Multi-Head Attention)**: Allocates a distinct $K$ and $V$ head for every query head ($num\_q\_heads = num\_kv\_heads$). This leads to large memory footprints in long contexts [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:11-36]().
- **GQA (Grouped-Query Attention)**: Groups multiple query heads to share a single $K/V$ head pair (e.g., 8:1 ratio in LLaMA-2 70B), reducing KV Cache size proportionally [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:38-69]().
- **MQA (Multi-Query Attention)**: An extreme variant where all query heads share a single $K/V$ pair [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:71-90]().
- **MLA (Multi-head Latent Attention)**: Utilized in DeepSeek-V2/V3. Instead of storing full high-dimensional $K$ and $V$, MLA compresses them into a shared latent vector (`kv_lora_rank`) and decouples the position-dependent RoPE key (`qk_rope_head_dim`) to be shared across all heads, reducing footprint significantly [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:93-124]().
- **CSA/HCA (Compressed Sparse Attention / Heavily Compressed Attention)**: Introduced in DeepSeek-V4, these alternate per layer to compress both token dimensions and token counts (e.g., c4a 8:1 overlap and c128a 128:1 non-overlap compression), mapping entries via specialized block pools [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:127-181]().

Diagram: Attention Format to Engine Implementation Mapping
```mermaid
graph TD
    A["ModelConfig"] --> B{"Attention Type"}
    B -->|"num_kv_heads == num_q_heads"| C["MHA Backend"]
    B -->|"num_kv_heads < num_q_heads"| D["GQA / MQA Backend"]
    B -->|"kv_lora_rank > 0"| E["DeepseekV2Attention / MLA Backend"]
    B -->|"Compressed Layers"| F["KVCacheGroupSpec / Sparse Attention Indexer"]
    
    C --> G["vllm/model_executor/layers/attention.py"]
    D --> G
    E --> H["vllm/model_executor/layers/fused_attention.py"]
    F --> I["vllm/model_executor/layers/sparse_attn_indexer.py"]
```
Sources: [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-181](), [09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py:22-122]()

---

## 2. Why Only KV and Not Q?

A common question is why Queries ($Q$) are not cached alongside Keys ($K$) and Values ($V$) during generation.

- **Role Separation**: $Q$ represents the active query token ("What am I looking for?"), whereas $K$ and $V$ form the persistent answer library ("What information do I contain?") [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:7-22]().
- **Causal Mask Constraints**: Due to causal masking, a query token $Q_t$ only queries keys up to position $t$. Past queries ($Q_1, Q_2, \dots, Q_{t-1}$) are never queried by subsequent tokens. Caching $Q$ would consume gigabytes of VRAM per request for data that is never read again [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:23-53]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:1-61]()

---

## 3. PagedAttention and GPU Memory Management

Traditional pre-allocation of continuous memory for the maximum possible sequence length leads to severe reservation waste and external fragmentation [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:46-51]().

- **KV Blocks**: PagedAttention divides the KV Cache into fixed-size blocks (e.g., `block_size=16` by default), serving as the minimum allocation granularity [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:73-82]().
- **Block Tables**: Each request maintains a software-managed block table mapping logical block indices to physical GPU memory addresses (`block_table[i] = physical_block_id`) [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:86-107]().
- **Software MMU Execution**: Attention kernels perform dynamic gathering across scattered physical blocks using custom CUDA kernels that act as a software MMU [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:113-125]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:1-175]()

---

## 4. Eviction Policies and Attention Sinks

When GPU memory is exhausted, eviction becomes mandatory. Naive sliding windows fail catastrophically due to **Attention Sinks**.

- **Numerical Instability of Sliding Windows**: Dropping the earliest tokens causes the SoftMax denominator and exponential scaling to collapse, creating a sequence-level perplexity cliff [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:52-84]().
- **Attention Sinks Constraint**: The first few tokens (Attention Sinks) must be permanently retained because all subsequent queries route attention mass to them due to causal mask visibility, stabilizing the numerical distribution [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:75-88]().
- **Informed Eviction Strategies**: 
  - *StreamingLLM*: Retains fixed Sink tokens plus a recent sliding window [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:98-115]().
  - *H2O (Heavy Hitter Oracle)*: Tracks cumulative attention scores to preserve high-scoring Heavy Hitters alongside Sinks and recent windows [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:117-151]().
  - *SnapKV*: Uses prefill-stage attention distributions to pre-select important token blocks [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:154-160]().

Sources: [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:1-160]()

---

## 5. Sparse Attention Taxonomy

Sparse attention methodologies balance memory bandwidth and computation by determining which tokens to read or approximate:

| Decision Timing | Route | Representative Methods |
| :--- | :--- | :--- |
| **Pre-computation** | Fixed Pattern | Sliding Window, Longformer, BigBird [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |
| **Dynamic Selection** | Content-Driven | StreamingLLM, Vegas, NSA/DSA, H2O [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |
| **Approximation via Compression** | Sub-Representation | CSA, HCA, Linformer [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |

A core insight across all sparse attention mechanisms is that *reading less data does not automatically mean storing less data*, because scanning or compressing full history often requires complete physical KV presence in GPU memory [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:116-119]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:1-140]()

---

## 6. Prefix Caching, RoPE, and Position-Aware Reuse

Prefix Caching enables high-efficiency reuse of identical prompt blocks across multiple requests, but Rotary Position Embeddings (RoPE) introduce strict constraints [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:1-7]().

- **Absolute Position Embedding Problem**: RoPE bakes absolute token positions into the numerical values of $K$ vectors (`content-identical != cache-identical`) [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:40-44]().
- **Bypassing Strategies**:
  - *Position-restricted Matching*: vLLM APC uses hash chaining where each block hash incorporates prior block hashes, restricting reuse to identical absolute offset ranges [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:80-90]().
  - *Nope + Re-RoPE*: Store only non-positional parts of $K$ (or use MLA's decoupled latent structure) and re-apply RoPE targeting new positions dynamically upon cache hit [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:91-105]().
  - *Rotary Correction*: Apply a rotation difference matrix $R_{m'-m}$ to already computed $K$ vectors without full re-computation (e.g., LMCache CacheBlend) [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:109-123]().

Sources: [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:1-164]()

---

## 7. Capacity Planning and CUDA Graph Execution

To eliminate CPU kernel launch overheads during generation steps, serving frameworks employ CUDA Graphs, which conflict directly with the dynamic nature of KV Cache block tables [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-5]().

- **Full CUDA Graph**: Treats `block_table` and `slot_mapping` as mutable graph input buffers updated by the CPU before each graph replay [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:44-60](). Requires fixed batch sizes handled via multi-size pre-recording (`cudagraph_capture_sizes`) with padding [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:61-76]().
- **Piecewise CUDA Graph**: Dissects the execution graph at attention boundaries. Operations reading block tables execute outside the graph, while stable tensor projections and FFN layers are captured as subgraphs, avoiding expensive re-captures during dynamic block changes [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:90-110]().

Diagram: Natural Language Space to Code Entity Space: CUDA Graph Execution Dispatch
```mermaid
graph TD
    A["User Request Batch"] --> B{"Batch Type / Dynamic State"}
    B -->|"Uniform Decode Batch"| C["Full CUDA Graph Execution"]
    B -->|"Mixed Prefill / Decode / KV Eviction"| D["Piecewise CUDA Graph Execution"]
    
    C --> E["vllm/worker/model_runner.py (execute_model)"]
    D --> E
    
    E --> F["vllm/v1/worker/gpu_worker.py"]
    F --> G["CudaGraphRunner.capture() / replay()"]
    G --> H["vllm/attention/backends/flash_attn.py"]
```
Sources: [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-140]()

---

# Page: Offloading, Memory Tiering and PD Transfer

# Offloading, Memory Tiering and PD Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/assets/mtier-directkv-zerocopy.svg](09_inference_system/assets/mtier-directkv-zerocopy.svg)
- [09_inference_system/assets/mtier-ellm-elastic-pool.svg](09_inference_system/assets/mtier-ellm-elastic-pool.svg)
- [09_inference_system/assets/mtier-future-unified-namespace.svg](09_inference_system/assets/mtier-future-unified-namespace.svg)
- [09_inference_system/assets/mtier-neo-cpu-attention.svg](09_inference_system/assets/mtier-neo-cpu-attention.svg)
- [09_inference_system/assets/mtier-panorama-four-takes.svg](09_inference_system/assets/mtier-panorama-four-takes.svg)
- [09_inference_system/assets/mtier-strata-io-schedule.svg](09_inference_system/assets/mtier-strata-io-schedule.svg)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md](09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md)
- [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md](09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md)
- [09_inference_system/kv_cache/04_memory_tiering/directkv.md](09_inference_system/kv_cache/04_memory_tiering/directkv.md)
- [09_inference_system/kv_cache/04_memory_tiering/ellm.md](09_inference_system/kv_cache/04_memory_tiering/ellm.md)
- [09_inference_system/kv_cache/04_memory_tiering/memory-tiering-overview.md](09_inference_system/kv_cache/04_memory_tiering/memory-tiering-overview.md)
- [09_inference_system/kv_cache/04_memory_tiering/neo.md](09_inference_system/kv_cache/04_memory_tiering/neo.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/directkv-report.md](09_inference_system/kv_cache/04_memory_tiering/references/directkv-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/ellm-report.md](09_inference_system/kv_cache/04_memory_tiering/references/ellm-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/neo-report.md](09_inference_system/kv_cache/04_memory_tiering/references/neo-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/directkv-osdi26.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/directkv-osdi26.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/ellm-arxiv-2506.15155.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/ellm-arxiv-2506.15155.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/neo-arxiv-2411.01142.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/neo-arxiv-2411.01142.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/strata-osdi26.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/strata-osdi26.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/strata-report.md](09_inference_system/kv_cache/04_memory_tiering/references/strata-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/strata.md](09_inference_system/kv_cache/04_memory_tiering/strata.md)

</details>



## Purpose and Scope

This document covers section 6.2.2 of the AI-fundamentals knowledge base, focusing on advanced GPU memory tiering, offloading mechanisms, disaggregated prefill (PD) architectures, KV transfer protocols, and high-performance caching backends. As large language models scale to hundreds of thousands of context tokens, GPU High Bandwidth Memory (HBM) becomes a bottleneck. This page details four state-of-the-art memory tiering paradigms (**DirectKV**, **NEO**, **eLLM**, and **Strata**), enterprise-grade global KV stores (**Mooncake** and **LMCache**), and disaggregated prefill transfer frameworks (**NIXL**, **DCP relay**, and 4-axis handoff pipelines).

---

## 1. Memory Tiering Microarchitecture & L1-L4 Tiering

When KV cache overflows HBM, traditional systems use swap buffers or layer-by-layer page swapping, introducing severe interconnect latency and pipeline bubbles. Modern architectures break this constraint through zero-copy execution, compute offloading, unified memory abstractions, and GPU-assisted I/O schedulers.

### 1.1 DirectKV: Zero-Copy KV Offloading (OSDI '26)
DirectKV removes the traditional HBM staging buffer (`staging buffer`) entirely, allowing GPU attention kernels to read CPU-resident pinned KV cache directly via high-bandwidth interconnects like NVLink-C2C [09_inference_system/kv_cache/04_memory_tiering/directkv.md:1-17]().

*   **CPU-Aware Tiling**: Reverses the traditional matrix multiplication operand roles. The CPU-side $B$ tile (KV cache) is fetched once and reused across all index blocks, reducing CPU-to-GPU traffic from $O(n^3)$ to $O(n^2)$ [09_inference_system/kv_cache/04_memory_tiering/directkv.md:28-32]().
*   **Warp-Level Pipelining**: Employs three warp groups (`producer`, `consumer`, `storer`) where producers fetch tiles from host memory via TMA (Tensor Memory Accelerator) while consumers compute attention [09_inference_system/kv_cache/04_memory_tiering/directkv.md:36-41]().
*   **Kernel Fusion**: Fuses QKV projection with the attention kernel, keeping generated K/V tensors in Shared Memory (SMEM) to eliminate redundant round-trips to CPU memory [09_inference_system/kv_cache/04_memory_tiering/directkv.md:43-45]().

```mermaid
graph TD
    CPUMem["CPUDRAM_KVcache_Pinned"] -->| "NVLink-C2C Direct Read" | DirectKernel["DirectKV_AttentionKernel"]
    DirectKernel -->| "CPU-aware Tiling & SMEM" | SMEM["GPU_SMEM_Tensors"]
    SMEM -->| "Warp-Level Pipeline" | GPUEngine["GPU_HBM_Computation"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/directkv.md:1-55`*

### 1.2 NEO: Offloading Decoding Attention to CPU (MLSys '25)
NEO targets resource-constrained GPUs (such as T4 or A10G) where KV cache limits the maximum batch size. It observes that decoding attention is memory-bandwidth-bound on both hardware types, but the bandwidth gap between GPUs and host CPUs is much narrower (~3x) than their compute gap (~100x) [09_inference_system/kv_cache/04_memory_tiering/neo.md:1-18]().

*   **Asymmetric Pipelining**: Partitions KV cache into GPU-cache and CPU-cache. Decoding attention computations are delegated to host CPUs (`PACPU`), while linear layers and prefill stay on the GPU [09_inference_system/kv_cache/04_memory_tiering/neo.md:39-49]().
*   **Load-Aware Scheduling**: Every iteration, the scheduler constructs two sub-batches and balances execution times ($T_{ca0} \le T_{l1} + T_{ga0}$) to prevent CPU or GPU starvation [09_inference_system/kv_cache/04_memory_tiering/neo.md:64-95]().

```mermaid
graph TD
    Batch0["Batch_0_GPU_Linear_Prefill"] -->| "Layer-wise Swapping" | PCIeBus["PCIe_NVLink_Bus"]
    Batch1["Batch_1_CPU_DecodingAttn"] -->| "PACPU Execution" | CPURuntime["Host_CPU_Execution"]
    PCIeBank["CPU_Cache_KVStore"] --> Batch1
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/neo.md:1-95`*

### 1.3 eLLM: Elastic Memory Management (DAC '26)
eLLM addresses **space-wise internal fragmentation** caused by isolating activation memory pools (pre-allocated for worst-case contexts like 200K tokens) from KV cache pools [09_inference_system/kv_cache/04_memory_tiering/ellm.md:1-17]().

*   **eTensor Abstraction**: Logical isolation is maintained for KV and activations, but both share a unified physical memory pool [09_inference_system/kv_cache/04_memory_tiering/ellm.md:27-36]().
*   **Inflation and Deflation**: When KV pools exhaust physical blocks, `inflation` reclaims memory from the activation pool via lightweight GC and ownership transfer without data movement [09_inference_system/kv_cache/04_memory_tiering/ellm.md:44-50]().
*   **CPU DRAM Fallback**: Excess KV cache is offloaded to host DRAM during prefill, hiding transfer overhead behind $O(N^2)$ self-attention computations [09_inference_system/kv_cache/04_memory_tiering/ellm.md:52-56]().

```mermaid
graph TD
    KVAllocReq["KV_Allocation_Request"] -->| "Pool Exhausted" | InflationEngine["eLLM_Inflation_Engine"]
    InflationEngine -->| "Memory Reclamation" | ActivationPool["Activation_Memory_Pool"]
    ActivationPool -->| "Ownership Transfer" | UnifiedPool["Unified_Physical_Pool"]
    UnifiedPool -->| "On-demand Remapping" | VMMManager["GPU_VMM_Manager"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/ellm.md:1-55`*

### 1.4 Strata: Hierarchical Context Caching (OSDI '26)
Strata resolves the tension between fine-grained PagedAttention page sizes (1–32 tokens, which underutilize interconnect bandwidth) and large transfer requirements [09_inference_system/kv_cache/04_memory_tiering/strata.md:1-13]().

*   **GPU-Assisted I/O**: Replaces `cudaMemcpyAsync` with custom CUDA kernels (`GPU_assisted_IO_kernel`) utilizing thousands of threads to copy 128-byte chunks, achieving high throughput with minimal SM interference [09_inference_system/kv_cache/04_memory_tiering/strata.md:29-33]().
*   **Layout Transformation**: Translates between host/disk `page-first` layout and GPU `layer-first` layout on the fly during transfer [09_inference_system/kv_cache/04_memory_tiering/strata.md:37-39]().
*   **Cache-Aware Scheduler**: Integrates `delay hit` avoidance via transient nodes, load/compute balancing (`loading_bound`), and bubble-filling decoding batches [09_inference_system/kv_cache/04_memory_tiering/strata.md:41-53]().

```mermaid
graph TD
    HiRadixTree["HiRadixTree_TransientNode"] -->| "Delay Hit Check" | SchedCore["Strata_Scheduler"]
    SchedCore -->| "Load/Compute Ratio" | DeprioList["Deprioritized_Queue"]
    SchedCore -->| "Bundle Hit Match" | GPUKernel["GPU_Assisted_IO_Kernel"]
    GPUKernel -->| "Layer-first to Page-first" | StorageTier["Hierarchical_Storage_Tier"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/strata.md:1-58`*

---

## 2. Backend Storage Architectures: LMCache and Mooncake

### 2.1 Mooncake: KVCache-Centric Disaggregated Architecture
Developed by Moonshot AI for Kimi, Mooncake pools underutilized cluster resources (CPU DRAM, SSD, and NICs) into a centralized global KV cache [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:1-8]().

*   **Conductor Scheduler**: Estimates transfer, queue, and prefill execution times (`T_transfer + T_queue + T_prefill`) to select optimal prefill instances based on prefix matching length [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:64-70]().
*   **Chunked Pipeline Parallel (CPP)**: Splits long-context prefill inputs into large chunks (e.g., >1000 tokens) processed across pipeline stages to maximize Model Floating-Point Utilization (MFU) [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:57-59]().
*   **Mooncake Store**: Uses content-addressed block hashing and LRU eviction policies, achieving global cache hit rates up to 2.36× higher than local DRAM [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:38-44]().

### 2.2 LMCache and Compression Backends
LMCache provides modular backends for cross-instance and hierarchical storage tiering. It integrates streaming compression algorithms like **CacheGen** (reducing KV transmission volume by up to 4.3× with <2% accuracy loss) and manages deduplicated cache blocks across distributed serving nodes [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:35-41]().

---

## 3. Disaggregated Prefill KV Transfer, NIXL, and DCP Relay

In disaggregated prefill/decode (PD) deployments, state handoff efficiency determines overall serving throughput [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:1-18](). The optimization space spans four distinct axes:

```mermaid
graph TD
    PDHandoff["PD_State_Handoff"] --> Axis1["Compression: FP8 / CacheGen"]
    PDHandoff --> Axis2["Overlap: Chunk-wise Pipeline / Metadata First"]
    PDHandoff --> Axis3["Reuse: Cache-aware Routing / Deduplication"]
    PDHandoff --> Axis4["Isolation: Traffic Shaping / GPU Staging Buffers"]
```
*Sources: `09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:19-30`*

*   **Compression Axis**: Quantizes KV to FP8 or utilizes streaming codecs to reduce over-the-wire payload [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:35-40]().
*   **Overlap Axis**: Implements chunk-wise pipelines where each completed prefill chunk (`send_kv_chunk`) is transmitted concurrently with subsequent prefill calculations [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:53-57](). Control-plane metadata flows ahead via separate ZMQ channels to pre-allocate decode-side page tables (`DecodePreallocQueue`) [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:64-66]().
*   **Reuse Axis**: Utilizes cache-aware routers (e.g., `llm-d`, Mooncake Conductor) to match incoming request prefixes with existing remote store states, avoiding redundant transmission [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:71-82]().
*   **Isolation Axis**: Prevents RDMA data transfers from colliding with tensor-parallel all-reduce operations by staging data through dedicated GPU memory buffers [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:90-93]().

---

## 4. Layer-wise Pipelines and Prefetching

Layer-wise pipelines decouple monolithic tensor transfers into asynchronous, per-layer streams. 

### 4.1 Execution Mechanics
1. **Asynchronous Computation and Handoff**: As each transformer layer completes its prefill forward pass, its KV cache block triggers an immediate asynchronous network copy (`cudaMemcpyAsync` or direct RDMA push) [09_inference_system/kv_cache/04_memory_tiering/neo.md:43-45]().
2. **Double-Buffering & Event Synchronization**: CUDA events (`cudaEvent_t`) synchronize layer readiness between the compute stream and the I/O transfer stream, allowing decoding compute cycles to hide memory fetch latency [09_inference_system/kv_cache/04_memory_tiering/strata.md:4-8]().
3. **Prefetching Policy**: Prefetch controllers monitor request queue headers and initiate background retrieval from SSD/DRAM storage tiers prior to the execution window, mitigating initial tail latencies (TTFT) [09_inference_system/kv_cache/04_memory_tiering/strata.md:5-7]().

---

## 5. Summary Table of Tiering Paradigms

| System / Paper | Core Innovation | Primary Interconnect Target | Key Performance Metric |
| :--- | :--- | :--- | :--- |
| **DirectKV** (OSDI '26) | Zero-copy direct read, CPU-aware tiling | NVLink-C2C (900 GB/s) | 43% lower HBM footprint, 1.2× speedup [09_inference_system/kv_cache/04_memory_tiering/directkv.md:7-17]() |
| **NEO** (MLSys '25) | Offload decoding attention to host CPU | PCIe / Host bus | Up to 7.5× peak throughput on T4 [09_inference_system/kv_cache/04_memory_tiering/neo.md:7-9]() |
| **eLLM** (DAC '26) | eTensor unified physical pool, inflation | PCIe / DRAM | 2.32× decoding throughput, 2.5× goodput [09_inference_system/kv_cache/04_memory_tiering/ellm.md:9-78]() |
| **Strata** (OSDI '26) | GPU-assisted I/O, cache-aware scheduler | PCIe 5.0 / NVLink | Up to 5× peak throughput over baseline [09_inference_system/kv_cache/04_memory_tiering/strata.md:9-67]() |

---

## Glossary

*   **eTensor**: eLLM's memory abstraction combining separate logical activations and KV cache into a unified physical pool [09_inference_system/kv_cache/04_memory_tiering/ellm.md:27-33]().
*   **DirectKV**: Zero-copy offloading mechanism eliminating GPU staging buffers for direct CPU KV access [09_inference_system/kv_cache/04_memory_tiering/directkv.md:7-15]().
*   **Conductor**: Mooncake's global KV-aware scheduler calculating cost-based route estimations [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:7-19]().
*   **Delay Hit**: Caching phenomenon where concurrent requests miss on an in-flight object; mitigated via transient nodes [09_inference_system/kv_cache/04_memory_tiering/strata.md:19-45]().
*   **CPP (Chunked Pipeline Parallel)**: Moonshot AI's technique for splitting long prefill inputs across pipeline node groups [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:57-59]().

---

# Page: KV Compression, Reuse and Security

# KV Compression, Reuse and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md](09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md)
- [09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md](09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md)
- [09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md](09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md)
- [09_inference_system/kv_cache/05_kv_security/auditing-prompt-caching.md](09_inference_system/kv_cache/05_kv_security/auditing-prompt-caching.md)
- [09_inference_system/kv_cache/05_kv_security/i-know-what-you-asked.md](09_inference_system/kv_cache/05_kv_security/i-know-what-you-asked.md)
- [09_inference_system/kv_cache/05_kv_security/kv-security-overview.md](09_inference_system/kv_cache/05_kv_security/kv-security-overview.md)
- [09_inference_system/kv_cache/05_kv_security/references/auditing-prompt-caching-report.md](09_inference_system/kv_cache/05_kv_security/references/auditing-prompt-caching-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/i-know-what-you-asked-report.md](09_inference_system/kv_cache/05_kv_security/references/i-know-what-you-asked-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/papers/auditing-prompt-caching-icml25.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/auditing-prompt-caching-icml25.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/papers/i-know-what-you-asked-ndss25.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/i-know-what-you-asked-ndss25.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/papers/shadow-in-the-cache-arxiv-2508.09442.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/shadow-in-the-cache-arxiv-2508.09442.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md](09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/shadow-in-the-cache-report.md](09_inference_system/kv_cache/05_kv_security/references/shadow-in-the-cache-report.md)
- [09_inference_system/kv_cache/05_kv_security/shadow-in-the-cache.md](09_inference_system/kv_cache/05_kv_security/shadow-in-the-cache.md)
- [09_inference_system/kv_cache/06_kv_reuse/droidspeak.md](09_inference_system/kv_cache/06_kv_reuse/droidspeak.md)
- [09_inference_system/kv_cache/06_kv_reuse/kv-reuse-overview.md](09_inference_system/kv_cache/06_kv_reuse/kv-reuse-overview.md)
- [09_inference_system/kv_cache/06_kv_reuse/kvlink.md](09_inference_system/kv_cache/06_kv_reuse/kvlink.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/droidspeak-report.md](09_inference_system/kv_cache/06_kv_reuse/references/droidspeak-report.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md](09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/papers/droidspeak-nsdi26.pdf](09_inference_system/kv_cache/06_kv_reuse/references/papers/droidspeak-nsdi26.pdf)
- [09_inference_system/kv_cache/06_kv_reuse/references/papers/kvlink-arxiv-2502.16002.pdf](09_inference_system/kv_cache/06_kv_reuse/references/papers/kvlink-arxiv-2502.16002.pdf)
- [09_inference_system/kv_cache/07_kv_compression/echokv.md](09_inference_system/kv_cache/07_kv_compression/echokv.md)
- [09_inference_system/kv_cache/07_kv_compression/kv-compression-overview.md](09_inference_system/kv_cache/07_kv_compression/kv-compression-overview.md)
- [09_inference_system/kv_cache/07_kv_compression/references/compression-report.md](09_inference_system/kv_cache/07_kv_compression/references/compression-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md](09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/echokv-arxiv-2603.22910.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/echokv-arxiv-2603.22910.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/sals-arxiv-2510.24273.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/sals-arxiv-2510.24273.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/self-indexing-kvcache-arxiv-2603.14224.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/self-indexing-kvcache-arxiv-2603.14224.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/sals-report.md](09_inference_system/kv_cache/07_kv_compression/references/sals-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md](09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md)
- [09_inference_system/kv_cache/07_kv_compression/sals.md](09_inference_system/kv_cache/07_kv_compression/sals.md)
- [09_inference_system/kv_cache/07_kv_compression/self-indexing.md](09_inference_system/kv_cache/07_kv_compression/self-indexing.md)

</details>



## Purpose and Scope

This page covers advanced KV cache optimization techniques beyond baseline page allocation, focusing on three core pillars:
1. **KV Compression & Quantization**: Advanced compression paradigms including similarity-based reconstruction (EchoKV), pre-RoPE latent space extraction (SALS), self-indexing compressed keys, and granular quantization modes (`KVQuantMode` in vLLM).
2. **Cross-Model Transfer & Reuse**: Inter-model KV transfer pipelines and document/agent-level reuse architectures (KVLink, DroidSpeak).
3. **Cache-Based Security & Privacy**: Side-channel vulnerability analysis, prompt caching auditing, and reconstruction threats like "Shadow in the Cache" and "I Know What You Asked".

---

## 1. Advanced KV Compression: EchoKV, SALS, and Self-Indexing

Modern compression strategies move beyond simple uniform quantization or rigid low-rank approximation (such as Palu or CommonKV) by leveraging structural redundancies in the token, feature, and layer dimensions `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md:1-58]`.

### EchoKV: Similarity-Based Reconstruction
EchoKV bypasses traditional explicit compression-decompression pipelines by dropping non-essential dimensions and training a lightweight linear prediction network per layer `[09_inference_system/kv_cache/07_kv_compression/echokv.md:1-48]`. 
* **Layer Grouping & Global Input**: Layers are partitioned into groups of size $S$. The first layer in each group preserves full cache precision to serve as global context (`C_global`), while subsequent layers retain only the first $m$ flattened dimensions (`C_local`) `[09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md:25-30]`.
* **Two-Stage Training**: Stage 1 minimizes KV-MSE to align feature representations, while Stage 2 optimizes Output MSE (O-MSE) directly against the attention output, bypassing the high memory overhead of QK-KL divergence matrices `[09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md:30-35]`.

### SALS: Latent Space Sparse Attention
SALS addresses the limitation where rotary position embeddings (RoPE) inflate key variance and rank, making post-RoPE low-rank approximations unstable `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:15-25]`.
* **Pre-RoPE Latent Space**: Keys are projected via a shared multi-head joint projection matrix $U_r$ derived from offline calibration corpus data before RoPE is applied `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:28-35]`.
* **Top-$K$ Selection & Fusion**: Attention scoring and token selection occur directly in the low-rank latent space (`q̃` and `k̃`), with full-precision reconstruction restricted strictly to the selected subset using custom Triton fusion kernels `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:35-45]`.

### Self-Indexing KVCache
Self-Indexing unifies compression and sparse retrieval by treating sign-based 1-bit vector quantization codes as direct search indices `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:5-25]`.
* **Sign-Based 1-bit VQ**: Keys are grouped into 4-dimensional sub-vectors along the head dimension, extracting their sign bits $s = \text{sign}(k) \in \{-1, +1\}^4$ and mapping them into a 16-slot codebook `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:25-30]`.
* **LUT-GEMV Kernel**: Queries index pre-computed lookup tables (LUT) directly in the compressed domain, replacing full-precision dot products with lightweight additions and table lookups executed by customized CUDA kernels `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:35-42]`.

```mermaid
title "Natural Language to Code Entities: KV Compression Frameworks"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Similarity-Based Reconstruction (EchoKV)"]
        NL2["Pre-RoPE Latent Projection (SALS)"]
        NL3["Sign-Based 1-bit VQ & Indexing (Self-Indexing)"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CE1["Linear Predictor Weights W_i & O-MSE Loss"]
        CE2["Shared Joint Projection U_r & Triton Fusion Kernel"]
        CE3["Codebook Lookup Table & Custom LUT-GEMV CUDA Kernel"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: `09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md:1-58`, `09_inference_system/kv_cache/07_kv_compression/echokv.md:1-48`, `09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:25-45`, `09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:25-45`

---

## 2. KV Quantization Mechanics and vLLM Integration

Quantization reduces memory footprint by mapping floating-point KV tensors to lower bit-widths, though error propagation through the softmax activation requires careful scale management `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:1-42]`.

### Quantization Granularity Modes
vLLM defines quantization strategies via the `KVQuantMode` enumeration [09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:45-56]:
* **`FP8_PER_TENSOR`**: A single scale factor spans the entire tensor `K_fp8 = K_fp16 / scale`. Easy to implement without custom kernels, but sensitive to outliers `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:58-66]`.
* **`INT8_PER_TOKEN_HEAD` / `FP8_PER_TOKEN_HEAD` / `INT4_PER_TOKEN_HEAD`**: Computes independent scaling factors per token and per KV head (`scale[i][j]`), isolating outlier tokens and preserving attention accuracy at the cost of modest scale metadata storage `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:68-93]`.
* **`NVFP4`**: Hardware-native 4-bit floating point format introduced in Blackwell architectures, utilizing FP8 block-wise scaling across the head dimension for extreme compression `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:95-104]`.

Sources: `09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:1-104`

---

## 3. Cross-Model Transfer and KV Reuse Systems (KVLink, DroidSpeak)

Optimizing inference latency in multi-model or document-heavy serving clusters often relies on reusing precomputed KV caches across requests.

### KVLink: Document-Level Pre-computation and Reuse
* **Positional Re-encoding**: Adjusts cached KV position embeddings to fit new global prompt offset configurations without requiring complete re-prefill `[09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38]`.
* **Link Token Training**: Introduces trainable connector tokens that bridge attention boundaries across disconnected document segments `[09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38]`.

### DroidSpeak & Cross-Model Transfer
* **Multi-Model Prefill Sharing**: Decouples prefill modules from fine-tuned decode variants, allowing disparate models sharing a common base architecture to consume identical prefix cache pools `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:43-52]`.
* **Cross-Model KV Transfer**: Maps key-value tensors across different hidden dimensions or head counts via linear projection matrices during disaggregated prefill-decode transfer.

Sources: `09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md:1-30`, `09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38`, `09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:43-52`

---

## 4. Cache-Based Security and Privacy Attacks

Automatic Prefix Caching (APC) and shared KV memory pools expose multi-tenant inference engines to severe side-channel and reconstruction vulnerabilities.

### Prompt Caching Audits and Side-Channels
* **Timing Oracles**: Cache hit vs. cache miss response latency discrepancies allow malicious tenants to probe whether a specific prefix exists in the global cache pool `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:55-64]`.
* **Auditing Frameworks**: Systematic probing frameworks (such as ICML's *Auditing Prompt Caching*) measure leakage rates and reconstruct private prompt substrings by monitoring token generation trajectories `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-24]`.

### Shadow in the Cache & Data Extraction
* **"Shadow in the Cache" (NDSS)** and **"I Know What You Asked" (NDSS)** demonstrate that cached key-value states can be mathematically inverted or exploited to extract sensitive user inputs, conversational history, or system prompts from shared memory blocks `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-24]`.

```mermaid
title "Natural Language to Code Entities: Security & Reuse Systems"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SEC1["Prompt Caching Timing Side-Channels"]
        SEC2["Cache Inversion & Extraction (Shadow in the Cache)"]
        REV1["Document-Level KV Reuse (KVLink)"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CE_SEC1["PrefixWall / Prefix Caching Match Route (v1/router.py)"]
        CE_SEC2["Cache Block Hash Indexing (RadixTree / hash_cache_block)"]
        CE_REV1["Positional Re-encoding & Link Token Forward Pass"]
    end

    SEC1 --> CE_SEC1
    SEC2 --> CE_SEC2
    REV1 --> CE_REV1
```
Sources: `09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-64`, `09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38`

---

# Page: FAST'26 Storage Research and Programmable Page Cache

# FAST'26 Storage Research and Programmable Page Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/assets/pgc-04-kv-quadrant.png](09_inference_system/assets/pgc-04-kv-quadrant.png)
- [09_inference_system/assets/pgc-05-aiturbo-arch.png](09_inference_system/assets/pgc-05-aiturbo-arch.png)
- [09_inference_system/assets/pgc-06-solidattention.png](09_inference_system/assets/pgc-06-solidattention.png)
- [09_inference_system/assets/pgc-07-bidaw.png](09_inference_system/assets/pgc-07-bidaw.png)
- [09_inference_system/assets/pgc-08-cacheslide.png](09_inference_system/assets/pgc-08-cacheslide.png)
- [09_inference_system/deployment/fast26-programmable-page-cache.md](09_inference_system/deployment/fast26-programmable-page-cache.md)
- [09_inference_system/kv_cache/03_fast26/aiturbo.md](09_inference_system/kv_cache/03_fast26/aiturbo.md)
- [09_inference_system/kv_cache/03_fast26/bidaw.md](09_inference_system/kv_cache/03_fast26/bidaw.md)
- [09_inference_system/kv_cache/03_fast26/cacheslide.md](09_inference_system/kv_cache/03_fast26/cacheslide.md)
- [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md](09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md)
- [09_inference_system/kv_cache/03_fast26/references/aiturbo-report.md](09_inference_system/kv_cache/03_fast26/references/aiturbo-report.md)
- [09_inference_system/kv_cache/03_fast26/references/bidaw-report.md](09_inference_system/kv_cache/03_fast26/references/bidaw-report.md)
- [09_inference_system/kv_cache/03_fast26/references/cacheslide-report.md](09_inference_system/kv_cache/03_fast26/references/cacheslide-report.md)
- [09_inference_system/kv_cache/03_fast26/references/solidattention-report.md](09_inference_system/kv_cache/03_fast26/references/solidattention-report.md)
- [09_inference_system/kv_cache/03_fast26/solidattention.md](09_inference_system/kv_cache/03_fast26/solidattention.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical synthesis of storage research presented at FAST'26 (24th USENIX Conference on File and Storage Technologies) focusing on AI and Large Language Model (LLM) serving workloads. It examines five distinct KV-storage and model-loading scenarios where traditional memory-resident abstractions fail, analyzing the underlying hardware-software conflicts, system architectures, data flows, and code/runtime entities. The scope covers edge computing (SolidAttention), agentic workflows (CacheSlide), interactive multi-round dialog (Bidaw), disaggregated cloud data centers (AITurbo), and MaaS cold-start model loading (Programmable Page Cache / modelFS).

---

## 1. Overview: The Five KV-Storage Scenarios and Quadrant Framework
When LLM infrastructure encounters memory constraints, KV caches and model weights must spill over to secondary storage (SSDs or disaggregated remote nodes). Standard operating system storage stacks and naive caching primitives fail in these scenarios due to a mismatch between fine-grained, dynamic AI access patterns and coarse-grained storage optimization. 

The FAST'26 "AI and LLMs" sessions highlighted that no single solution fits all deployment tiers. Instead, five distinct scenarios address specific systemic friction points across edge devices, autonomous agents, consumer chat services, enterprise cloud infrastructure, and cluster initialization [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:1-24]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PC["AI PC Memory Constrained"]
        Agent["Agentic Workflow"]
        Chat["Interactive Dialog"]
        Cloud["Disaggregated Cloud"]
        MaaS["Model Cold Start"]
    end

    subgraph "Code_Entity_Space"
        SA["SolidAttention: KVConsolidator / SpeculativePrefetcher"]
        CS["CacheSlide: CCPE / WCA / SLIDE"]
        BD["Bidaw: disk-HRRN Scheduler / GhostCache"]
        AT["AITurbo: group_putfile / BilinearWritePlanner"]
        PPC["PPC/modelFS: RFS / CPRT / MAIO"]
    end

    PC --> SA
    Agent --> CS
    Chat --> BD
    Cloud --> AT
    MaaS --> PPC
```
*(Sources: `09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:1-24`())*

---

## 2. SolidAttention: Low-Latency SSD-Based Serving on Memory-Constrained PCs
On edge devices and AI PCs with 8–16 GB of main memory, running a modern LLM (e.g., Llama-3.1-8B) with a 128k context window requires over 16 GB of KV cache alone—exceeding weight footprints by 4x. Naive offloading suffers because dynamic sparse attention produces fine-grained random I/O, whereas SSDs achieve optimal bandwidth only under coarse-grained sequential operations [09_inference_system/kv_cache/03_fast26/solidattention.md:1-17]().

### Core Implementation and Data Flow
SolidAttention resolves this root conflict through three tightly coupled components:
1. **`KV Consolidator`**: Interleaves Key and V vectors at the token granularity (`k/v pair`). At model initialization, projection weights for K and V are pre-concatenated into a unified tensor, executing a single matrix multiplication that directly outputs interleaved layouts. Kernel execution uses a fixed stride (`2H`, where `H` is the hidden dimension) to logically separate tensors without physical rearrangement, incurring ≤2% runtime overhead [09_inference_system/kv_cache/03_fast26/solidattention.md:25-33]().
2. **`Speculative Prefetcher`**: Exploits the empirical observation that adjacent sparse attention iterations share ~81% of block selection choices. It classifies blocks into deterministic initialization/local windows and speculative top-$k$ selected blocks, fetching speculative blocks during attention execution gaps [09_inference_system/kv_cache/03_fast26/solidattention.md:25-36]().
3. **`SSD-aware Scheduler`**: Decomposes attention layers into fine-grained microtasks (`q_proj`, `kv_proj`, `store`, `prefetch`, `select`, `load`), constructs a Direct Acyclic Graph (DAG) for critical-path scheduling, and uses Latest Start Time (LST) prioritization alongside synchronized buffer reuse [09_inference_system/kv_cache/03_fast26/solidattention.md:37-38]().

```mermaid
graph TD
    subgraph "Execution_Pipeline"
        QP["q_proj"] --> SEL["select"]
        SEL --> LD["load_missing_blocks"]
        KVP["kv_proj"] --> ST["store_kv_pair"]
        LD --> ATTN["attention_kernel"]
        ST --> ATTN
    end

    subgraph "Storage_Layer"
        SSD["NVMe_SSD_Storage"] -->|Interleaved_Read| LD
        ST -->|Strided_2H_Write| SSD
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/solidattention.md:13-38`())*

---

## 3. CacheSlide: Cross Position-Aware KV Cache Reuse for Agent Workflows
Agentic workflows (e.g., Reflexion, MemGPT, SWE-Agent) construct multi-turn prompts consisting of system prompts, updated user logs, and fixed tool specifications. While prefix caching works well for static text, agent updates cause **RPDC (Relative-Position-Dependent Caching)**: reusable segments maintain consistent relative ordering, but their absolute token positions drift continuously between turns [09_inference_system/kv_cache/03_fast26/cacheslide.md:1-10]().

### Core Implementation and Data Flow
CacheSlide bypasses Position-Mismatch Key-Value Deviation (PMKD) via three mechanisms integrated into an extended vLLM 0.8.5 runtime:
1. **`CCPE (Chunked Contextual Position Encoding)`**: Replaces absolute RoPE embeddings with CoPE (Contextual Position Encoding) where adjacent tokens share indices, making KV representations robust to position shifts. Adapter-based continued pretraining updates attention weights without altering the base model backbone [09_inference_system/kv_cache/03_fast26/cacheslide.md:29]().
2. **`WCA (Weighted Correction Attention)`**: Rather than recomputing all tokens, Layer 1 performs full prefill, calculates token-level deviation scores, and selects ~12% of tokens with the highest deviation for partial recomputation. Every 4 layers, a CKSim cosine-similarity gate purges converged tokens from the recomputation set [09_inference_system/kv_cache/03_fast26/cacheslide.md:31]().
3. **`SLIDE (Spill-awareness & Intra-layer Decoupling)`**: Decouples layer-level read and write queues to eliminate serialization locks. During eviction pressures, clean pages are spilled first, while dirty pages containing selected correction tokens are coalesced into sequential SSD writes [09_inference_system/kv_cache/03_fast26/cacheslide.md:33]().

```mermaid
graph TD
    subgraph "Agent_Request"
        Prompt["System + Updated + Fixed Segments"] --> CCPE["CCPE Chunking Engine"]
    end
    subgraph "Compute_Engine"
        CCPE --> HashLookup["Hash Map KV Retrieval"]
        HashLookup --> WCA["WCA 12퍼_Token_Correction"]
        WCA --> Gate["CKSim_Gating_Every_4_Layers"]
    end
    subgraph "Storage_Tier"
        Gate --> SLIDE["SLIDE Dirty Page Eviction"]
        SLIDE --> NVMe["SSD Spill Buffer"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/cacheslide.md:25-33`())*

---

## 4. Bidaw: Two-Tier Storage Scheduling for Interactive Dialog
In interactive multi-round dialog systems, storing historical KV caches across a two-tier hierarchy (Host DRAM performance layer + SSD capacity layer) introduces severe tail latency and throughput degradation when computation engines and storage layers operate without mutual awareness [09_inference_system/kv_cache/03_fast26/bidaw.md:1-10]().

### Core Implementation and Data Flow
Bidaw introduces bidirectional computation-storage awareness:
1. **`disk-HRRN Scheduler`**: Separates requests into a `ready` queue (serviced immediately via FCFS) and a `preparing` queue governed by the disk-HRRN response ratio formula (`Response Ratio = 1 + (Wait Time / KV Size)`). Small KV requests are prioritized while preventing starvation of large requests [09_inference_system/kv_cache/03_fast26/bidaw.md:27]().
2. **`Reply-Length Predictive Eviction`**: Utilizes the linguistic insight that longer generated model replies correlate with longer user reading/thinking times (Spearman rank correlation 0.94–0.98). A ghost cache simulates Belady's optimal eviction to estimate hit probabilities across weight-distance buckets, evicting KV caches with the lowest total hit potential [09_inference_system/kv_cache/03_fast26/bidaw.md:29-35]().
3. **`Selective Tensor Caching`**: Evaluates intermediate tensor formats to cache only those with high storage-to-computation cost-efficiency ratios (e.g., tensor format index 6 scoring ~51.0) [09_inference_system/kv_cache/03_fast26/bidaw.md:33]().

```mermaid
graph TD
    subgraph "Computation_Scheduler"
        Req["Incoming Dialog Request"] --> QCheck{"KV in DRAM?"}
        QCheck -- "Yes" --> Ready["Ready Queue (FCFS)"]
        QCheck -- "No" --> Prep["Preparing Queue (disk-HRRN)"]
        Prep --> SSDLoad["Background SSD Prefetch"]
        SSDLoad --> Ready
    end
    subgraph "Storage_Eviction"
        Gen["Model Generation Reply"] --> Len["Reply Length Monitor"]
        Len --> Ghost["Ghost Cache Hit Probability Estimator"]
        Ghost --> Evict["Lowest Potential KV Evicted to SSD"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/bidaw.md:21-36`())*

---

## 5. AITurbo: Grouped I/O API for Disaggregated Cloud Storage
Training checkpoint writes and elastic inference reads saturate disaggregated cloud storage fabrics. Compute fabrics provide high bandwidth (200 Gbps/XPU), whereas storage networks lag (100 Gbps/node). AITURBO bridges this gap by exposing group I/O semantics that allow the storage layer to globally optimize redundant transfers [09_inference_system/kv_cache/03_fast26/aiturbo.md:1-16]().

### Core Implementation and Data Flow
1. **`Grouped I/O API`**: Replaces standard file calls with `group_putfile` and `group_getfile`, accepting a `group=` parameter and returning dual futures (`future_0` for host DRAM staging completion; `future_1` for backend persistence) [09_inference_system/kv_cache/03_fast26/aiturbo.md:17]().
2. **`XPU-Accelerated BLAKE3 & Bilinear Write Planner`**: Computes checksums on XPU hardware (reducing 1 GB hashing time from 35.6 ms on CPU to 7.8 ms) to perform intra-group deduplication. A bilinear programming solver minimizes transfer completion time subject to network constraints, caching plans across job lifecycles [09_inference_system/kv_cache/03_fast26/aiturbo.md:25-29]().
3. **`Compute-Fabric Broadcast Chains`**: For group read requests, redundant blocks are fetched once from storage to a single node and propagated across XPUs via customized, low-latency point-to-point QP connections (15 ms setup) instead of slow NCCL communicators [09_inference_system/kv_cache/03_fast26/aiturbo.md:33-35]().

```mermaid
graph TD
    subgraph "Client_Group_Nodes"
        XPU1["XPU 1"] -->|BLAKE3_Hash| Deduper["Job Controller Dedup"]
        XPU2["XPU 2"] -->|BLAKE3_Hash| Deduper
    end
    subgraph "Host_Staging"
        Deduper --> DRAM["Host DRAM Staging Buffer future_0"]
        DRAM -->|Bilinear Write Plan| StorageBackend["Cloud Storage Backend future_1"]
    end
    subgraph "Read_Broadcast"
        StorageBackend -->|Single Read Copy| NodeA["Node A DRAM"]
        NodeA -->|Compute Fabric QP Chain| NodeB["Node B XPU"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/aiturbo.md:17-35`())*

---

## 6. Programmable Page Cache (PPC / modelFS) for MaaS Cold Starts
Model loading for large models (e.g., DeepSeek-R1-671B, Qwen2.5-72B) consumes up to 70% of startup time because standard Linux page cache prefetchers and LRU eviction policies are blind to model loading access patterns [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:65](), [09_inference_system/deployment/fast26-programmable-page-cache.md:1-19]().

### Core Implementation and Data Flow
The Programmable Page Cache (PPC) architecture, implemented in openEuler as `ModelFS`, decouples policy execution from kernel internals:
1. **`RFS (Routing File System)`**: A VFS-level stacking read-only file system module that intercepts page cache misses without modifying native filesystems. Missing I/O events are propagated non-blocking to user space via UPC (User-space Process Calls) [09_inference_system/deployment/fast26-programmable-page-cache.md:41-45]().
2. **`CPRT (Cache Policy Runtime)`**: A user-space VFS-like runtime framework where dynamic policy libraries (`.so`) handle prefetch and eviction callbacks [09_inference_system/deployment/fast26-programmable-page-cache.md:44]().
3. **`MAIO (Model-Accelerated I/O)`**: Leverages service startup templates to execute three optimization mechanisms:
   - *Interruptible Prefetching*: Maximizes SSD throughput while immediately pausing for non-I/O framework initialization tasks [09_inference_system/deployment/fast26-programmable-page-cache.md:55]().
   - *XPU NUMA Affinity*: Pins loaded pages to the specific NUMA node associated with target accelerator cards [09_inference_system/deployment/fast26-programmable-page-cache.md:58]().
   - *Burn-after-Reading (BAR)*: Immediately evicts weight pages from the page cache once transferred to accelerator memory, preventing memory bloat [09_inference_system/deployment/fast26-programmable-page-cache.md:59]().

```mermaid
graph TD
    subgraph "Kernel_Space"
        App["LLM Serving Inference Engine"] -->|Read / mmap| RFS["RFS Stacking File System"]
        RFS -->|Cache Miss Event| UPC["UPC Non-Blocking Queue"]
    end
    subgraph "User_Space"
        UPC --> CPRT["CPRT Cache Policy Runtime"]
        CPRT --> MAIO["MAIO Strategy Engine"]
        MAIO --> Prefetch["Interruptible Prefetch"]
        MAIO --> Affinity["XPU NUMA Pinning"]
        MAIO --> Evict["Burn-After-Reading Eviction"]
    end
    subgraph "Hardware"
        MAIO --> NVMe["NVMe SSD Storage"]
    end
```
*(Sources: `09_inference_system/deployment/fast26-programmable-page-cache.md:41-59`())*

---

## 7. Synthesis: Eviction Paradigms and Storage-Caching Trade-offs
A cross-cutting analysis of FAST'26 storage research reveals that the efficacy of any KV or model caching system depends directly on the semantic information content of its eviction and prefetch algorithms:

| System | Target Workload | Primary Bottleneck | Core Storage Mechanism | Key Performance Metric |
| :--- | :--- | :--- | :--- | :--- |
| **SolidAttention** | AI PC (Batch=1, 128k Context) | Fine-grained random I/O vs SSD sequential preference | Token-level K/V interleaving + Speculative prefetch | Up to 3.1× speedup; −46% energy |
| **CacheSlide** | Agentic Workflows | Position-drift (RPDC) breaking prefix reuse | CoPE encoding + WCA 12% token correction + SLIDE dirty page management | 3.11–4.3× lower latency; 3.5–5.8× higher QPS |
| **Bidaw** | Interactive Multi-Round Dialog | Computation-storage mutual blindness | disk-HRRN scheduling + reply-length ghost cache eviction | Up to 3.58× lower latency; −57% queue time |
| **AITurbo** | Disaggregated Cloud Training/Serving | Cloud storage bandwidth exhaustion | Grouped I/O API (`group_putfile`) + host DRAM staging + XPU BLAKE3 | Up to 5.9× faster checkpoint writes |
| **PPC / modelFS** | MaaS Model Cold Start | OS kernel page cache blindness to one-off weight reads | RFS stacking filesystem + CPRT runtime + MAIO policies | Up to 79% reduction in loading latency |

*(Sources: `09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:13-22`(), `09_inference_system/deployment/fast26-programmable-page-cache.md:61`())*

---

# Page: Parallelism and Post-KV-Cache Architectures

# Parallelism and Post-KV-Cache Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md](06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_architecture.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_block_visual.html](06_llm_theory_and_fundamentals/llm_basic_concepts/transformer/transformer_block_visual.html)
- [09_inference_system/assets/deepseek-v41-fig2-decode-flops.png](09_inference_system/assets/deepseek-v41-fig2-decode-flops.png)
- [09_inference_system/assets/deepseek-v41-fig3-architecture.png](09_inference_system/assets/deepseek-v41-fig3-architecture.png)
- [09_inference_system/assets/deepseek-v41-fig4-csa2-modes.png](09_inference_system/assets/deepseek-v41-fig4-csa2-modes.png)
- [09_inference_system/assets/deepseek-v41-fig5-hierarchical-indexer.png](09_inference_system/assets/deepseek-v41-fig5-hierarchical-indexer.png)
- [09_inference_system/engram/01-engram-deep-dive.md](09_inference_system/engram/01-engram-deep-dive.md)
- [09_inference_system/engram/README.md](09_inference_system/engram/README.md)
- [09_inference_system/engram/assets/engram-01-axes.png](09_inference_system/engram/assets/engram-01-axes.png)
- [09_inference_system/engram/assets/engram-02-hash.png](09_inference_system/engram/assets/engram-02-hash.png)
- [09_inference_system/engram/assets/engram-03-layouts.png](09_inference_system/engram/assets/engram-03-layouts.png)
- [09_inference_system/engram/assets/engram-04-lpddr.png](09_inference_system/engram/assets/engram-04-lpddr.png)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md](09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx](09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md](09_inference_system/kv_cache/01_concepts/basic/paged_attention.md)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html](09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html)
- [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md](09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md)
- [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md](09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md)
- [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md](09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md)
- [09_inference_system/kv_cache/01_concepts/eviction/key_key_semantic_affinity.md](09_inference_system/kv_cache/01_concepts/eviction/key_key_semantic_affinity.md)
- [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md](09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md)
- [09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md](09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md)
- [09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md](09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md)
- [09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md](09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md)
- [09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png](09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png)
- [09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md](09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md](09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md)
- [09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md](09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md)
- [09_inference_system/kv_cache/02_systems/lmcache/lmcache_storage_overview.md](09_inference_system/kv_cache/02_systems/lmcache/lmcache_storage_overview.md)
- [09_inference_system/kv_cache/02_systems/lmcache/local_cpu_backend.md](09_inference_system/kv_cache/02_systems/lmcache/local_cpu_backend.md)
- [09_inference_system/kv_cache/02_systems/lmcache/local_disk_backend.md](09_inference_system/kv_cache/02_systems/lmcache/local_disk_backend.md)
- [09_inference_system/kv_compression/02-deepseek-v41-flash.md](09_inference_system/kv_compression/02-deepseek-v41-flash.md)
- [09_inference_system/kv_compression/03-multilevel-cache.md](09_inference_system/kv_compression/03-multilevel-cache.md)
- [09_inference_system/kv_compression/README.md](09_inference_system/kv_compression/README.md)
- [09_inference_system/linear_attention/01-kda-mechanism.md](09_inference_system/linear_attention/01-kda-mechanism.md)
- [09_inference_system/linear_attention/02-chunkwise-scheduling.md](09_inference_system/linear_attention/02-chunkwise-scheduling.md)
- [09_inference_system/linear_attention/03-state-semantics.md](09_inference_system/linear_attention/03-state-semantics.md)
- [09_inference_system/linear_attention/README.md](09_inference_system/linear_attention/README.md)
- [09_inference_system/linear_attention/linear-attention-serving.md](09_inference_system/linear_attention/linear-attention-serving.md)
- [09_inference_system/parallelism/README.md](09_inference_system/parallelism/README.md)
- [09_inference_system/parallelism/expert_parallelism_deep_dive.md](09_inference_system/parallelism/expert_parallelism_deep_dive.md)
- [09_inference_system/parallelism/parallelism_strategies.md](09_inference_system/parallelism/parallelism_strategies.md)
- [09_inference_system/parallelism/parallelism_visual.html](09_inference_system/parallelism/parallelism_visual.html)
- [09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md](09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md)
- [09_inference_system/sglang/sglang-kv-cache-dataflow-analysis.md](09_inference_system/sglang/sglang-kv-cache-dataflow-analysis.md)
- [09_inference_system/vllm/module_analysis/pagedattention_retirement.md](09_inference_system/vllm/module_analysis/pagedattention_retirement.md)

</details>



## Purpose and Scope
This page establishes the technical reference for distributed inference parallelism strategies (DP, TP, PP, EP, SP) and post-KV-cache architectures within modern inference engines such as vLLM and SGLang. It covers multi-instance and engine-internal data parallelism, Megatron-style tensor parallelism with MLA KV redundancy, expert parallelism (EP) and expert load balancing (EPLB), linear attention serving, Engram N-gram memory integration, and the DeepSeek V4/V4.1 CSA/HCA compression era including multi-level memory pool management.

---

## 1. Inference Parallelism Strategies: TP, PP, EP, DP, and SP

Distributed inference relies on five fundamental parallelism dimensions to overcome single-device memory and computational bottlenecks: Data Parallelism (DP), Tensor Parallelism (TP), Pipeline Parallelism (PP), Expert Parallelism (EP), and Sequence Parallelism (SP) [09_inference_system/parallelism/parallelism_strategies.md:1-23](). 

Engine-internal data parallelism in vLLM coordinates ranks through explicit metadata synchronization, preventing divergence across ranks [09_inference_system/parallelism/parallelism_strategies.md:56-74](). Tensor parallelism shards weight matrices and KV cache heads across devices within a high-speed NVLink domain, introducing All-Reduce communication overhead [09_inference_system/parallelism/parallelism_strategies.md:77-109]().

```mermaid
graph TD
    sub5 ["Distributed Inference Orchestration"]
    sub5 --> DP["Engine-Internal DP (parallel.py:859)"]
    sub5 --> TP["Tensor Parallelism (parallel_state.py)"]
    sub5 --> PP["Pipeline Parallelism (pipeline_parallel)"]
    sub5 --> EP["Expert Parallelism (parallel_state.py:1894)"]
    
    DP -->|Metadata Sync| Sync["_synchronize_dp_ranks()"]
    TP -->|Shard Weights/KV| Shard["Megatron-style Column/Row Split"]
    EP -->|All-to-All Routing| Dispatch["DeepEP / Dispatch & Combine"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language to Code Entity Space mapping for Distributed Parallelism modules.*

Sources: `09_inference_system/parallelism/parallelism_strategies.md:1-110](), [09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-140]()`

---

## 2. MLA Tensor Parallelism KV Redundancy and Storage Behavior

Multi-head Latent Attention (MLA) compresses KV states into low-rank latent vectors, drastically reducing the memory footprint compared to standard Multi-Head Attention (MHA) or Grouped-Query Attention (GQA) [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:100-107](). Under Tensor Parallelism, standard MHA/GQA requires each TP rank to store its respective shard of KV heads independently. In contrast, MLA architectures concentrate compressed latents such that offloading or persistence layers can avoid redundant multi-rank writes [09_inference_system/parallelism/parallelism_strategies.md:100-109]().

| Model Architecture | TP Storage Behavior | Offload / Persistence File Layout |
| :--- | :--- | :--- |
| Standard MHA/GQA (LLaMA, Qwen) | $N$ ranks store independent shards | `rank_0/block_N.bin` … `rank_N/block_N.bin` [09_inference_system/parallelism/parallelism_strategies.md:100-109]() |
| MLA (DeepSeek V2/V3/V4) | Rank 0 writes compressed latent; remaining ranks broadcast | `block_N.bin` (Single unified file) [09_inference_system/parallelism/parallelism_strategies.md:100-109]() |

Engines manage this optimization via flags such as `save_only_first_rank` (`cache_engine.py:113`) and `is_mla_model` (`hicache_storage.py:335`) [09_inference_system/parallelism/parallelism_strategies.md:100-109]().

Sources: `09_inference_system/parallelism/parallelism_strategies.md:100-109](), [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:100-107]()`

---

## 3. Expert Parallelism, All-to-All Communication, and EPLB

Mixture-of-Experts (MoE) models like DeepSeek-V3 distribute routing experts across an Expert Parallelism (EP) group [09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-50](). Because individual tokens activate only a fraction of total experts, EP avoids duplicating expert weights across all devices [09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-28]().

### 3.1 Token Execution Flow under EP
1. **Router Evaluation**: Local computation determines expert selection logits without inter-GPU communication [09_inference_system/parallelism/expert_parallelism_deep_dive.md:58-67]().
2. **Dispatch All-to-All**: Hidden states are scattered via point-to-point or All-to-All primitives to the devices holding the target experts [09_inference_system/parallelism/expert_parallelism_deep_dive.md:68-72]().
3. **Expert FFN Computation**: Each rank computes local expert feed-forward operations independently [09_inference_system/parallelism/expert_parallelism_deep_dive.md:73-77]().
4. **Combine All-to-All**: Results are gathered back to the originating ranks, followed by router weighted summation [09_inference_system/parallelism/expert_parallelism_deep_dive.md:78-86]().

Sources: `09_inference_system/parallelism/expert_parallelism_deep_dive.md:1-150]()`

---

## 4. Linear Attention Serving and Engram Integration

Linear attention frameworks eliminate standard $O(n^2)$ KV caches by formulating attention as a recurrent or chunkwise linear state update [09_inference_system/linear_attention/README.md:1-19](). Concurrently, architectures incorporating **Engram** decouple dense memory retrieval from parameters via external N-gram hash embedding tables [09_inference_system/kv_compression/README.md:1-16](). 

Engram bypasses standard GPU HBM bottlenecks by placing large N-gram tables directly into host pin memory (e.g., using `memfd_create` and `cudaHostRegister` inside `layers/engram.py:547`), interacting with transformer blocks at designated layer boundaries (`engram_layer_ids = [1, 14]`) [09_inference_system/kv_compression/02-deepseek-v41-flash.md:92-108]().

Sources: `09_inference_system/linear_attention/README.md:1-25](), [09_inference_system/kv_compression/02-deepseek-v41-flash.md:92-108]()`

---

## 5. DeepSeek V4/V4.1 CSA/HCA Compression Era and Multi-Level Cache

The DeepSeek V4 and V4.1-Flash architectures replace conventional full KV caching with Compressed Sparse Attention (CSA) and Heavily Compressed Attention (HCA), reducing global KV footprints significantly [09_inference_system/kv_compression/02-deepseek-v41-flash.md:1-75](). In SGLang's **HiCache** multi-level storage subsystem, this state representation shifts from a single monolithic tensor block to a multi-pool heterogeneous structure managed by assembly and pool registration registries [09_inference_system/kv_compression/03-multilevel-cache.md:1-40]().

```mermaid
graph TD
    sub6 ["HiCache Multi-Level Storage Architecture"]
    sub6 --> Assembler["hybrid_pool_assembler.py:719"]
    sub6 --> StackV4["build_deepseek_v4_hicache_stack"]
    
    Assembler --> Anchor["LogicalHostPool (Anchor Slots)"]
    Assembler --> Sidecar["Compressed Sidecar Pools (C1/C2/C4/C128)"]
    Assembler --> Indexer["Indexer Payload & Scale Buffers"]

    StackV4 -->|V4 Config| Pools7["7 Host Pools (C4/C128 + State Rings)"]
    StackV4 -->|V4.1 Config| Pools8["8 Host Pools (C1/C2 Latents + FP4 Indexers)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Natural Language to Code Entity Space mapping for HiCache Multi-Level Pool Assemblers.*

### 5.1 Seven vs. Eight Pool Architecture Evolution
* **V4 Pools**: Consist of logical anchor slots (`memory_pool_host.py:56`), SWA uncompressed buffers, C4 compressed main KV, C128 compressed main KV, and C4 state rings [09_inference_system/kv_compression/03-multilevel-cache.md:25-34]().
* **V4.1 Pools**: Replaces high ratios with low-ratio compressed latents (`DEEPSEEK_V4_C1`, `DEEPSEEK_V4_C2`) and separates indexer payloads and scales (`_dsv4_low_ratio_entries`, `hybrid_pool_assembler.py:588-664`), eliminating standalone state rings [09_inference_system/kv_compression/03-multilevel-cache.md:63-104]().

Sources: `09_inference_system/kv_compression/03-multilevel-cache.md:1-138](), [09_inference_system/kv_compression/02-deepseek-v41-flash.md:92-108]()`

---

# Page: Model Optimization: Quantization, Speculative Decoding, MTP

# Model Optimization: Quantization, Speculative Decoding, MTP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/performance/ai_latency_pyramid.md](01_hardware_architecture/performance/ai_latency_pyramid.md)
- [01_hardware_architecture/performance/img/ai_latency_pyramid_overview.png](01_hardware_architecture/performance/img/ai_latency_pyramid_overview.png)
- [01_hardware_architecture/superchips/img/gh200_cpu_gpu_connection.png](01_hardware_architecture/superchips/img/gh200_cpu_gpu_connection.png)
- [01_hardware_architecture/superchips/nvidia_gb300.md](01_hardware_architecture/superchips/nvidia_gb300.md)
- [01_hardware_architecture/superchips/nvlink_c2c.md](01_hardware_architecture/superchips/nvlink_c2c.md)
- [09_inference_system/cost_analysis/README.md](09_inference_system/cost_analysis/README.md)
- [09_inference_system/deployment/qwen2_vl_7b_huawei.md](09_inference_system/deployment/qwen2_vl_7b_huawei.md)
- [09_inference_system/deployment/slo_calc_v2.py](09_inference_system/deployment/slo_calc_v2.py)
- [09_inference_system/kv_cache/02_systems/nixl/nixl_introduction.md](09_inference_system/kv_cache/02_systems/nixl/nixl_introduction.md)
- [09_inference_system/memory_calc/README.md](09_inference_system/memory_calc/README.md)
- [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py](09_inference_system/memory_calc/calculate_deepseek_v4_memory.py)
- [09_inference_system/memory_calc/calculate_qwen3_memory.py](09_inference_system/memory_calc/calculate_qwen3_memory.py)
- [09_inference_system/memory_calc/deepseek_v4_pro_config.json](09_inference_system/memory_calc/deepseek_v4_pro_config.json)
- [09_inference_system/memory_calc/memory_analysis.md](09_inference_system/memory_calc/memory_analysis.md)
- [09_inference_system/model_optimization/README.md](09_inference_system/model_optimization/README.md)
- [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md](09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md)
- [09_inference_system/model_optimization/illustrated-speculative-decoding.md](09_inference_system/model_optimization/illustrated-speculative-decoding.md)
- [09_inference_system/model_optimization/inference_quantization.md](09_inference_system/model_optimization/inference_quantization.md)
- [09_inference_system/model_optimization/mtp-multi-token-prediction.md](09_inference_system/model_optimization/mtp-multi-token-prediction.md)
- [09_inference_system/reference_design/README.md](09_inference_system/reference_design/README.md)
- [09_inference_system/sglang/hicache_deep_dive.md](09_inference_system/sglang/hicache_deep_dive.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md](09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md)
- [09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md](09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md)
- [09_inference_system/vllm/routing/router.md](09_inference_system/vllm/routing/router.md)
- [09_inference_system/vllm/routing/semantic_router_deep_dive.md](09_inference_system/vllm/routing/semantic_router_deep_dive.md)

</details>



This page covers the core inference optimization techniques designed to alleviate compute and memory bottlenecks in large language models. The scope spans inference-time quantization (FP8, SmoothQuant, AWQ, GPTQ), the speculative decoding family and vLLM integration, training-embedded Multi-Token Prediction (MTP), block-diffusion drafting via DFlash 1 & 2, and specialized memory footprint calculators for dense models (Qwen3) and non-standard architectures (DeepSeek-V4).

---

## 1. Inference Quantization: Formats, Granularities, and Algorithms

Quantization reduces memory bandwidth pressure and footprint by lowering parameter precision without modifying model topology. Inference quantization involves selecting numerical formats, defining appropriate granularities, and applying weight correction algorithms to combat outlier channels.

### 1.1 FP8 Formats: E4M3 vs. E5M2
Standard FP16 and BF16 formats can be compressed into 8-bit floating-point formats. Two variants exist under the FP8 specification:
- **E4M3** (1 sign, 4 exponent, 3 mantissa bits): Features a maximum representable value of 448 and finer precision. It is the primary format for inference **forward passes, weights, and activations** [09_inference_system/model_optimization/inference_quantization.md:23-35]().
- **E5M2** (1 sign, 5 exponent, 2 mantissa bits): Features a larger dynamic range (max 57,344) but coarser precision. It is primarily used for gradients during **backward passes**, making it less common for pure inference engines [09_inference_system/model_optimization/inference_quantization.md:23-35]().

### 1.2 Granularity Tiers
The scaling factor (`scale`) dictates the floating-point range mapped to discrete quantized levels. Granularity defines how many elements share a single scale:
1. **Per-tensor**: One scale for the entire weight or activation tensor. Simplest, but highly vulnerable to outlier activations [09_inference_system/model_optimization/inference_quantization.md:46-55]().
2. **Per-channel**: One scale per output channel or head, absorbing channel-wise distribution shifts [09_inference_system/model_optimization/inference_quantization.md:46-55]().
3. **Per-token**: One scale per token row in activations, capturing dynamic sequence-level variations [09_inference_system/model_optimization/inference_quantization.md:46-55]().
4. **Per-group**: Quantizes matrix sub-blocks (e.g., groups of 128 elements), offering the highest precision recovery at the cost of additional scale metadata storage [09_inference_system/model_optimization/inference_quantization.md:46-55]().

### 1.3 Quantization Algorithms: SmoothQuant, AWQ, and GPTQ
To address systematic activation outliers that cause clipping errors in low-bit representations:
- **SmoothQuant**: Migrates quantization difficulty from activations to weights by multiplying activations by $s^{-1}$ and weights by $s$, flattening outlier channels mathematically without altering the dot-product result (`Y = (W/s) · (X·s)`) [09_inference_system/model_optimization/inference_quantization.md:83-94]().
- **AWQ (Activation-aware Weight Quantization)**: Identifies structurally significant weight channels (those corresponding to large activation magnitudes) and applies per-channel scaling protection to prevent clipping noise on critical pathways [09_inference_system/model_optimization/inference_quantization.md:96-107]().
- **GPTQ (Generalized Post-Training Quantization)**: Applies second-order Taylor expansion (Optimal Brain Surgeon framework) in blocks to compensate remaining weights column-by-column as each weight is quantized, minimizing global reconstruction error without requiring full network retraining [09_inference_system/model_optimization/inference_quantization.md:111-117]().

```mermaid
graph TD
    Input["Activation & Weight Tensors"] --> AlgSelect{Quantization Algorithm}
    
    AlgSelect -->|SmoothQuant| SQ["Migrate Outliers to Weights<br/>W8A8 per-tensor/per-token"]
    AlgSelect -->|AWQ| AWQ["Per-channel Scaling<br/>Protect Salient Channels (W4A16)"]
    AlgSelect -->|GPTQ| GPTQ["Second-Order Block Compensation<br/>Minimum Least Squares Error"]

    SQ --> Engine[Inference Engine Deployment]
    AWQ --> Engine
    GPTQ --> Engine
```
*Diagram 1: Quantization algorithm selection workflow linking structural mitigation strategies.*

Sources: `09_inference_system/model_optimization/inference_quantization.md`

---

## 2. Speculative Decoding Landscape & Illustrated Mechanics

Speculative decoding bypasses the serial bottleneck of autoregressive generation by pairing a fast, lightweight proposer with a large target model to validate multiple tokens per forward pass [09_inference_system/model_optimization/illustrated-speculative-decoding.md:28-36]().

### 2.1 The Proposer Abstraction in vLLM
In production engines like vLLM V1, speculative execution is decoupled from specific drafting algorithms through a unified `Proposer` interface (`SpecDecodeBaseProposer`). Depending on configuration, candidates are generated through distinct pathways:

```mermaid
graph LR
    subgraph NaturalLanguage["Speculative Methods"]
    NGram["N-gram / Suffix Matching"]
    Medusa["Medusa Multi-Head"]
    Eagle["EAGLE Feature Decoder"]
    DraftModel["External Small Model"]
    MTP["Training-Embedded MTP"]
    end

    subgraph CodeSpace ["vLLM Proposer Module Space"]
    NGramCode["ngram_proposer.py"]
    MedusaCode["medusa_worker.py"]
    EagleCode["eagle_proposer.py"]
    DraftCode["draft_model_runner.py"]
    MTPCode["deepseek_mtp.py"]
    end

    NGram --> NGramCode
    Medusa --> MedusaCode
    Eagle --> EagleCode
    DraftModel --> DraftCode
    MTP --> MTPCode
```
*Diagram 2: Bridging conceptual speculative decoding paradigms to vLLM codebase entities.*

Sources: `09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md`, `09_inference_system/model_optimization/illustrated-speculative-decoding.md`

### 2.2 Acceptance Rate and Performance Model
The efficiency of speculative decoding is governed by the acceptance rate $\alpha = \frac{E[A]}{K}$ (where $E[A]$ is the expected accepted prefix length and $K$ is the draft length) and the runtime overhead ratio $\rho = \frac{t_{\text{small}}}{t_{\text{large}}}$ [09_inference_system/model_optimization/illustrated-speculative-decoding.md:17-21, 32-36](). The relative time per output token is modeled as:

$$\text{Time}_{\text{token}} \approx \frac{1 + \rho K}{\alpha K}$$

If $\alpha K > 1 + \rho K$, speculative decoding delivers net wall-clock acceleration. Rejection sampling ensures that the output token distribution matches the exact probability distribution of the target model.

Sources: `09_inference_system/model_optimization/illustrated-speculative-decoding.md`, `09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md`

---

## 3. MTP (Multi-Token Prediction): Training-Embedded Speculation

Multi-Token Prediction alters the training paradigm by inserting explicit prediction heads into the base architecture, internalizing the drafting capability that external models typically provide [09_inference_system/model_optimization/mtp-multi-token-prediction.md:1-4]().

### 3.1 Cascade Architecture and Loss Formulation
Rather than predicting only $x_{i+1}$, MTP appends $N$ cascaded prediction modules over the final hidden states $h_i$ of the base model [09_inference_system/model_optimization/mtp-multi-token-prediction.md:53-61](). Each MTP block consists of a lightweight Transformer block sharing the primary embedding and output projection matrices, keeping parameter overhead minimal (e.g., ~2% in DeepSeek V3/V4) [09_inference_system/model_optimization/mtp-multi-token-prediction.md:63-75]().

The training objective sums cross-entropy losses equally across all prediction offsets:

$$\mathcal{L}_{\text{MTP}} = \mathcal{L}_{\text{main}} + \sum_{k=1}^{N} \mathcal{L}_{\text{MTP}_k}$$

### 3.2 Self-Speculation and Inference Data Flow
During inference, MTP eliminates the separate draft forward pass via **self-speculation**:
1. The base model processes input tokens and outputs both the primary next-token prediction $t_{T+1}$ and the MTP module's speculation $t_{T+2}$ in a single forward pass [09_inference_system/model_optimization/mtp-multi-token-prediction.md:97-101]().
2. In step $T+1$, the speculated token $t_{T+2}$ is fed directly into the input sequence, allowing attention and FFN layers to process it concurrently [09_inference_system/model_optimization/mtp-multi-token-prediction.md:103-108]().
3. The verification step compares the base model's re-evaluated distribution against the prior MTP prediction. If aligned, both tokens are accepted, doubling throughput for that step without triggering a separate model query [09_inference_system/model_optimization/mtp-multi-token-prediction.md:109-121]().

```mermaid
graph TD
    Input["Input Sequence up to T"] --> BaseModel["Base Model Forward (Single Pass)"]
    
    BaseModel --> MainHead["Main Predictor Head<br/>P(x_{T+1} | x_le T)"]
    BaseModel --> MTPModule["MTP Cascaded Module<br/>P(x_{T+2} | x_le T)"]

    MainHead --> VerifyPass["Combined Batch Verification"]
    MTPModule --> VerifyPass

    VerifyPass --> CheckMatch{Match Confirmed?}
    CheckMatch -->|Yes| AcceptPair["Accept Both Tokens<br/>t_{T+1} and t_{T+2}"]
    CheckMatch -->|No| Rollback["Rollback to Divergence Point<br/>Fallback to Standard Decode"]
```
*Diagram 3: MTP self-speculation and verification control flow.*

Sources: `09_inference_system/model_optimization/mtp-multi-token-prediction.md`

---

## 4. Block-Diffusion Speculative Decoding: DFlash 1 & 2

While MTP embeds prediction heads, standard draft models remain autoregressive. **DFlash** applies block-diffusion to parallelize draft generation, predicting an entire block of tokens in a single forward pass [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:51-54]().

### 4.1 DFlash 1 Architecture
- **Noise Embedding**: Block positions are initialized with mask tokens and encoded using the target model's embedding matrix scaled by `input_embedding_scale` (`dflash/model.py:135-138`) [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:52-67]().
- **Context Injection**: Intermediate hidden states from target layers (selected via `target_layer_ids`, e.g., `dflash/model.py:25-34`) are projected and integrated into the draft model layers as prefix key-value states [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:68-71]().
- **Causal Block Attention**: Draft layers execute internal attention where query tokens attend to both injected context and intra-block tokens with causal masks (`Qwen3DFlashAttention`, `dflash/model.py:340-420`) [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:70-73]().

### 4.2 DFlash 2 Enhancements
DFlash 1 suffered from two structural limitations: **selection margin** (independent token predictions causing repetitions or suboptimal paths) and **suffix decay** (degrading candidate quality towards the end of a block) [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:99-116](). DFlash 2 resolves these via:
1. **Path Selector**: A lightweight low-rank bilinear attention scoring mechanism over top-16 candidate pairs (`S_t(a,b)`), enforcing local coherence without evaluating full vocabulary distributions [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:123-137]().
2. **Dual-Tap Dynamic Convolution**: Adds local convolutions over hidden trajectories to stabilize representation decay across long block spans.

```mermaid
graph LR
    subgraph DFlashCode ["DFlash Source Implementation"]
        Embed["Input Embedding & Scaling<br/>dflash/model.py:135"]
        Extract["Context Feature Extraction<br/>dflash/model.py:37"]
        Attn["Causal Block Attention<br/>dflash/model.py:340"]
        Logits["Parallel Logits Computation<br/>dflash/model.py:599"]
        Reject["Rejection Sampling Validation<br/>dflash/model.py:94"]
    end

    InputTok["Anchor Token + Mask Tokens"] --> Embed
    TargetState["Target Model Intermediate Layers"] --> Extract
    Embed --> Attn
    Extract --> Attn
    Attn --> Logits
    Logits --> Reject
```
*Diagram 4: Mapping DFlash architectural components to source code execution entities.*

Sources: `09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md`

---

## 5. Inference Memory Calculators: Qwen3 and DeepSeek-V4

Accurately estimating memory consumption prevents Out-Of-Memory (OOM) failures caused by KV Cache growth during long autoregressive generation sessions [09_inference_system/memory_calc/memory_analysis.md:1-4, 09_inference_system/memory_calc/README.md:1-5]().

### 5.1 General Dense & GQA Models (Qwen3-0.6B Example)
For standard multi-head or grouped-query attention models, total memory is the sum of static model weights and dynamic KV cache allocations:

$$\text{Memory}_{\text{total}} \approx P \times b_w + 2 \times b_{kv} \times L \times B \times S \times H \times \frac{N_{kv}}{N_{attn}}$$

Where $P$ is total parameters, $b_w$ weight precision bytes, $L$ layer count, $B$ batch size, $S$ sequence length, $H$ hidden size, and $\frac{N_{kv}}{N_{attn}}$ the GQA compression ratio [09_inference_system/memory_calc/memory_analysis.md:21-36, 186-212]().

### 5.2 DeepSeek-V4 Specialized Memory Footprint
Standard GQA formulas underestimate memory consumption for advanced models like DeepSeek-V4 due to non-standard structural features [09_inference_system/memory_calc/README.md:15-19, 09_inference_system/memory_calc/calculate_deepseek_v4_memory.py:7-18]:
- **K=V Sharing**: Eliminates the $2\times$ multiplier for separate key and value tensors [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py:7-8]().
- **Heterogeneous Cross-Token Compression**: Layers are split between compression ratios such as `c4a` ($1/4$) and `c128a` ($1/128$) [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py:8-10]().
- **Indexer Cache**: Additional indices stored exclusively in `c4a` layers [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py:10-11]().
- **Mixture of Experts (MoE)**: 384 routed experts with top-6 activation per token alongside 1 shared expert [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py:11-12]().

| Estimator Script | Target Architecture | Key Parameters Handled |
| :--- | :--- | :--- |
| `calculate_qwen3_memory.py` | Dense / GQA / MHA | $L, H, N_{kv}, N_{attn}$, batch size, sequence length |
| `calculate_deepseek_v4_memory.py` | DeepSeek-V4 Pro/Flash | K=V sharing, inverse RoPE, `c4a`/`c128a` ratios, Indexer Cache, MoE expert counts |

Sources: `09_inference_system/memory_calc/memory_analysis.md`, `09_inference_system/memory_calc/README.md`, `09_inference_system/memory_calc/calculate_deepseek_v4_memory.py`

---

# Page: Deployment, Reference Design and Agent Serving

# Deployment, Reference Design and Agent Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md](05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md)
- [06_llm_theory_and_fundamentals/README.md](06_llm_theory_and_fundamentals/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md](06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md](06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md)
- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/agent_serving/agent-workload-serving.md](09_inference_system/agent_serving/agent-workload-serving.md)
- [09_inference_system/assets/hbf-beta-alpha-landscape.png](09_inference_system/assets/hbf-beta-alpha-landscape.png)
- [09_inference_system/assets/hbf-moe-vs-dense.png](09_inference_system/assets/hbf-moe-vs-dense.png)
- [09_inference_system/assets/hbf-rack-cost-per-token.png](09_inference_system/assets/hbf-rack-cost-per-token.png)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/b300-deployment-and-kv-cache.md](09_inference_system/deployment/b300-deployment-and-kv-cache.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/hbf-vs-hbm.md](09_inference_system/hbf-vs-hbm.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [09_inference_system/kv_compression/01-post-kv-cache-era.md](09_inference_system/kv_compression/01-post-kv-cache-era.md)
- [09_inference_system/reference_design/01-背景与目标.md](09_inference_system/reference_design/01-背景与目标.md)
- [09_inference_system/reference_design/02-集群规模分类与特征分析.md](09_inference_system/reference_design/02-集群规模分类与特征分析.md)
- [09_inference_system/reference_design/03-核心推理优化技术深度解析.md](09_inference_system/reference_design/03-核心推理优化技术深度解析.md)
- [09_inference_system/reference_design/04-不同集群规模的技术选型策略.md](09_inference_system/reference_design/04-不同集群规模的技术选型策略.md)
- [09_inference_system/reference_design/05-性能评估指标体系.md](09_inference_system/reference_design/05-性能评估指标体系.md)
- [09_inference_system/reference_design/06-推理服务架构设计.md](09_inference_system/reference_design/06-推理服务架构设计.md)
- [09_inference_system/reference_design/07-实施建议与最佳实践.md](09_inference_system/reference_design/07-实施建议与最佳实践.md)
- [09_inference_system/reference_design/08-参考资料与延伸阅读.md](09_inference_system/reference_design/08-参考资料与延伸阅读.md)
- [09_inference_system/reference_design/10-多模态推理优化.md](09_inference_system/reference_design/10-多模态推理优化.md)
- [09_inference_system/reference_design/11-边缘推理优化.md](09_inference_system/reference_design/11-边缘推理优化.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This page provides comprehensive technical documentation for production-grade LLM inference deployment, focusing on hardware-specific strategies (NVIDIA B300/H20, Huawei Ascend NPU), precision diagnostics via logprobs, cluster-scale reference architectures, agentic workload adaptation, and memory media economics (HBF vs HBM).

Sources: `09_inference_system/README.md` [09_inference_system/README.md:91-97](), `09_inference_system/deployment/README.md` [09_inference_system/deployment/README.md:1-48]()

---

## 1. B300 and H20 Hardware Deployment Guides

Deploying large-scale models like DeepSeek-V3 MoE or Kimi-K3 requires strict alignment between engine configurations, compiler versions, and hardware targets.

### B300 (Blackwell Ultra, SM103) Deployment Requirements
Deploying on Blackwell-family architectures introduces specific constraints:
- **SM103 Target**: `sm_100a` cubins cannot run directly on B300; builds must target `sm_100f` family or `sm_103a` [09_inference_system/deployment/b300-deployment-and-kv-cache.md:21-24](). CUDA 13 containers are required.
- **INT8 Limitation**: PTX `.kind::i8` target lists do not extend to `sm_103a`, and CUTLASS skips INT8 UMMA [09_inference_system/deployment/b300-deployment-and-kv-cache.md:25-27](). Quantization must use FP8 or NVFP4.
- **Engine Versions**: Supported via vLLM `v0.29.0` and SGLang `v0.5.19-cu130-runtime` [09_inference_system/deployment/b300-deployment-and-kv-cache.md:37-41]().

### H20 Cluster Deployment for DeepSeek-V3
Using vLLM's `KVConnector` framework [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-52]() and NIXL RDMA zero-copy transport (`vllm/distributed/kv_transfer/kv_connector/v1/nixl/`), Prefill and Decode roles are separated to maximize cluster throughput.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Operational Workloads"]
        A["PrefillPhase_ComputeBound"] -->| "NIXL RDMA Pull/Push" | B["DecodePhase_MemoryBound"]
    end
    subgraph CodeEntitySpace["Code Entity Mapping"]
        C["KVConnectorBase_V1<br/>vllm/distributed/kv_transfer/kv_connector/v1/base.py"] -->| "start_load_kv / save_kv_layer" | D["NixlPullConnectorWorker<br/>vllm/distributed/kv_transfer/kv_connector/v1/nixl/pull_worker.py"]
    end
    A -.-> C
    B -.-> D
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Disaggregated KV Transfer.*

Sources: `09_inference_system/deployment/b300-deployment-and-kv-cache.md` [09_inference_system/deployment/b300-deployment-and-kv-cache.md:1-161](), `09_inference_system/deployment/deepseek_v3_h20_vllm_deep_divider.md` [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:1-116]()

---

## 2. DeepSeek and Qwen2-VL on Huawei Ascend NPU

Migrating modern multimodal and MoE workloads to Huawei Ascend infrastructure involves deep software stack integration with MindIE and CANN.

- **DeepSeek on Ascend**: Integrates six core components—`TileLang`, `DeepGEMM`, `DeepEP`, `TileKernels`, `FlashMLA`, and `DeepSelect`—fully bound to the Ascend 950 microarchitecture (`dav-3510`) [09_inference_system/README.md:21-22](). 
- **Qwen2-VL-7B-Instruct**: Deployed on Atlas 800I A2 hardware using MindIE 1.0.0+ and CANN 8.0.RC1+ on OpenEuler 24.03 LTS, handling visual token compression and multi-resolution inputs [09_inference_system/deployment/README.md:16-17]().

Sources: `09_inference_system/README.md` [09_inference_system/README.md:20-22](), `09_inference_system/deployment/README.md` [09_inference_system/deployment/README.md:15-17]()

---

## 3. Logprobs Precision Diagnosis: Noise vs. Bug

When validating inference pipelines (e.g., KV Cache restoration or temporal state loading), engineers frequently encounter minor output divergences. The `logprobs` diagnostic framework uses quantitative metrics to separate floating-point sampling noise from structural bugs [09_inference_system/deployment/logprobs-precision-diagnosis.md:1-41]().

```mermaid
graph TD
    A["OutputDivergenceDetected"] --> B["MeasureTop2Gap<br/>gap = logprob_top1 - logprob_top2"]
    B -->| "gap < 0.3 (Near-Equal)" | C["HighSamplingSensitivity_NoisePossible"]
    B -->| "gap > 0.4 (High Confidence)" | D["SystematicLogitsShift_DataBug"]
    D --> E["MeasureCrossPathDifference<br/>delta > 0.1 nats"]
    E -->| "Uniform Across All Steps" | F["GlobalOffset_PrefillOrStateCorruption"]
    E -->| "Isolated Positions" | G["LocalOffset_KernelOrSparsePathBug"]
```
*Figure 2: Logprobs-based precision diagnosis flowchart for pipeline verification.*

### Key Quantitative Metrics
1. **Gap (`top1 - top2` logprob difference)**: Measures the force required to flip the `argmax` decision. Gaps $> 0.4$ nats eliminate floating-point noise explanations ($\sim 1e-3$ nats scale) [09_inference_system/deployment/logprobs-precision-diagnosis.md:52-61]().
2. **Cross-Path Difference**: Comparing the same token's logprob across two execution paths. Deviations $> 0.1$ nats establish systematic shifts [09_inference_system/deployment/logprobs-precision-diagnosis.md:62-70]().
3. **Global vs. Local Offsets**: Uniform logit shifts across all decode steps indicate prefill-stage KV cache or state corruption, whereas isolated shifts point to execution-path discrepancies [09_inference_system/deployment/logprobs-precision-diagnosis.md:71-82]().

Sources: `09_inference_system/deployment/logprobs-precision-diagnosis.md` [09_inference_system/deployment/logprobs-precision-diagnosis.md:1-122]()

---

## 4. SLO Calculators and Cluster-Scale Reference Design

Deploying models efficiently requires pre-flight verification using theoretical models and scripts like `slo_calc_v2.py` [09_inference_system/deployment/README.md:12-13]() alongside cluster sizing frameworks.

### Cluster Scale Taxonomy and Strategy
- **Small Scale (1–2 nodes / 8–16 GPUs)**: Single-instance Tensor Parallelism (TP) combined with local PagedAttention and Prefix Caching [09_inference_system/reference_design/02-集群规模分类与特征分析.md:1-30]().
- **Medium Scale (4–16 nodes / 32–128 GPUs)**: Distributed Tensor-Data Parallelism, Chunked Prefill, and dynamic load balancing [09_inference_system/reference_design/04-不同集群规模的技术选型策略.md:1-45]().
- **Large Scale (32+ nodes / 256+ GPUs)**: Disaggregated Prefill-Decode (PD) architecture, Expert Parallelism (EP) with EPLB, and hierarchical storage caching (HiCache / Mooncake) [09_inference_system/reference_design/04-不同集群规模的技术选型策略.md:46-90]().

Sources: `09_inference_system/deployment/README.md` [09_inference_system/deployment/README.md:28-36](), `09_inference_system/reference_design/README.md` [09_inference_system/reference_design/README.md:1-10]()

---

## 5. Agent Workload Serving: Shifting Paradigms and Engine Adaptations

Agentic traffic replaces short, stateless chat requests with multi-turn task execution chains lasting minutes, breaking traditional serving assumptions [09_inference_system/agent_serving/agent-workload-serving.md:1-24]().

### Four Broken Assumptions and Engine Adaptations
1. **KV Lifecycle Mismatch**: Active agent sessions idle between tool executions, leading to cache eviction and expensive re-prefill TTFT spikes [09_inference_system/agent_serving/agent-workload-serving.md:33-41](). Engines mitigate this via SGLang's `RadixCache` (`python/sglang/srt/mem_cache/radix_cache.py`) [09_inference_system/agent_serving/agent-workload-serving.md:68-75]() and vLLM's `KVCacheManager` (`vllm/v1/core/kv_cache_manager.py`) [09_inference_system/agent_serving/agent-workload-serving.md:76-78]().
2. **Scheduling Semantic Distortion**: Long agent retries and large prefill chunks cause head-of-line blocking for active decodes. SGLang uses `retract_decode` (`python/sglang/srt/managers/schedule_batch.py`) to reclaim memory dynamically [09_inference_system/agent_serving/agent-workload-serving.md:48-50, 86-89]().
3. **Routing Affinity**: Multi-instance deployments require session affinity to prevent cache misses, managed via prefix-aware routers and distributed indexers [09_inference_system/agent_serving/agent-workload-serving.md:52-53, 95-102]().
4. **Capacity Planning Formulas**: Traditional QPS equations fail under bursty agent trajectories; capacity must account for concurrent sessions, growth rates, and retention probabilities [09_inference_system/agent_serving/agent-workload-serving.md:55-58, 107-115]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Agent Workflow Domain"]
        A["MultiTurnAgentExecution"] -->| "Prompt history & tool outputs" | B["SessionKVRetention_Or_Eviction"]
    end
    subgraph CodeEntitySpace["Serving Engine Implementation"]
        C["RadixCache<br/>python/sglang/srt/mem_cache/radix_cache.py"] -->| "match_prefix / inc_lock_ref" | D["ScheduleBatchRetraction<br/>python/sglang/srt/managers/schedule_batch.py"]
    end
    A -.-> C
    B -.-> D
```
*Figure 3: Mapping Agentic Workload concepts to SGLang internal code modules.*

Sources: `09_inference_system/agent_serving/agent-workload-serving.md` [09_inference_system/agent_serving/agent-workload-serving.md:1-209]()

---

## 6. HBF vs HBM: Storage Economics and Bandwidth Realities

Evaluating memory media for large-scale token generation requires analyzing the trade-off between capacity economics and memory bandwidth [09_inference_system/README.md:16-18]().

- **OXMIQ Coordinate System $(\beta, \alpha)**$: Assesses memory tiers where High Bandwidth Flash (HBF / LPDDR) offers 8–16× lower capacity cost than HBM, but unit bandwidth is only $\sim 1/25$ of HBM [09_inference_system/README.md:16-18]().
- **Bandwidth-Cost Trade-off**: When factored into token generation costs, HBF proves cost-effective only in narrow, low-bandwidth utilization bands; memory-bound decode kernels remain bottlenecked by HBM throughput [09_inference_system/README.md:16-18]().

Sources: `09_inference_system/README.md` [09_inference_system/README.md:16-18](), `09_inference_system/hbf-vs-hbm.md` [09_inference_system/hbf-vs-hbm.md:1-50]()

---

# Page: Cost Analysis and Token Economics

# Cost Analysis and Token Economics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/cost_analysis/coding_plan/assets/dom_pricing_chart.png](09_inference_system/cost_analysis/coding_plan/assets/dom_pricing_chart.png)
- [09_inference_system/cost_analysis/coding_plan/assets/intl_pricing_chart.png](09_inference_system/cost_analysis/coding_plan/assets/intl_pricing_chart.png)
- [09_inference_system/cost_analysis/coding_plan/coding_plan_report.md](09_inference_system/cost_analysis/coding_plan/coding_plan_report.md)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_table.md](09_inference_system/cost_analysis/coding_plan/data/pricing_table.md)
- [09_inference_system/cost_analysis/coding_plan/objective_pricing_comparison.md](09_inference_system/cost_analysis/coding_plan/objective_pricing_comparison.md)
- [09_inference_system/cost_analysis/coding_plan/scripts/generate_objective_comparison.py](09_inference_system/cost_analysis/coding_plan/scripts/generate_objective_comparison.py)
- [09_inference_system/cost_analysis/fetch_pricing.py](09_inference_system/cost_analysis/fetch_pricing.py)
- [09_inference_system/cost_analysis/llm_api_pricing_analysis.md](09_inference_system/cost_analysis/llm_api_pricing_analysis.md)
- [09_inference_system/cost_analysis/openrouter_models_cache.json](09_inference_system/cost_analysis/openrouter_models_cache.json)
- [09_inference_system/reference_design/09-安全性与合规性.md](09_inference_system/reference_design/09-安全性与合规性.md)
- [09_inference_system/vllm/module_analysis/mla_tp_kv_redundancy.md](09_inference_system/vllm/module_analysis/mla_tp_kv_redundancy.md)
- [99_misc/token_factory_talk/.gitignore](99_misc/token_factory_talk/.gitignore)
- [99_misc/token_factory_talk/README.md](99_misc/token_factory_talk/README.md)
- [99_misc/token_factory_talk/cluster-capacity-measurement.md](99_misc/token_factory_talk/cluster-capacity-measurement.md)
- [99_misc/token_factory_talk/outline.md](99_misc/token_factory_talk/outline.md)
- [99_misc/token_factory_talk/references/01-wechat-token-factory-model.md](99_misc/token_factory_talk/references/01-wechat-token-factory-model.md)
- [99_misc/token_factory_talk/references/02-ai-factory-ecosystem.md](99_misc/token_factory_talk/references/02-ai-factory-ecosystem.md)
- [99_misc/token_factory_talk/references/03-business-model-and-finance.md](99_misc/token_factory_talk/references/03-business-model-and-finance.md)
- [99_misc/token_factory_talk/references/04-cost-technology.md](99_misc/token_factory_talk/references/04-cost-technology.md)
- [99_misc/token_factory_talk/references/05-jevons-demand-future.md](99_misc/token_factory_talk/references/05-jevons-demand-future.md)
- [99_misc/token_factory_talk/references/06-listed-companies.md](99_misc/token_factory_talk/references/06-listed-companies.md)
- [99_misc/token_factory_talk/references/07-tokenfactory-whitepaper-2026.md](99_misc/token_factory_talk/references/07-tokenfactory-whitepaper-2026.md)
- [99_misc/token_factory_talk/references/08-hf-open-models-summer-2026.md](99_misc/token_factory_talk/references/08-hf-open-models-summer-2026.md)
- [99_misc/token_factory_talk/references/09-model-price-performance.md](99_misc/token_factory_talk/references/09-model-price-performance.md)
- [99_misc/token_factory_talk/references/10-cluster-capacity-assessment.md](99_misc/token_factory_talk/references/10-cluster-capacity-assessment.md)
- [99_misc/token_factory_talk/references/11-parameter-vs-throughput.md](99_misc/token_factory_talk/references/11-parameter-vs-throughput.md)
- [99_misc/token_factory_talk/references/12-silicon-data-token-index.md](99_misc/token_factory_talk/references/12-silicon-data-token-index.md)
- [99_misc/token_factory_talk/references/silicon-data-token-index-trend.png](99_misc/token_factory_talk/references/silicon-data-token-index-trend.png)
- [99_misc/token_factory_talk/references/silicon-data-token-index-trend.svg](99_misc/token_factory_talk/references/silicon-data-token-index-trend.svg)

</details>



## Purpose and Scope

This page provides a comprehensive technical breakdown of LLM API pricing mechanics, subscription coding-plan comparative economics, and the Token Factory industrial capacity and SLO-goodput framework. It synthesizes real-world API cost structures, automated pricing scrapers, multi-dimensional hardware-software efficiency metrics, and cluster capacity measurement methodologies implemented in the codebase.

Sources: `09_inference_system/cost_analysis/llm_api_pricing_analysis.md:1-110()`, `99_misc/token_factory_talk/cluster-capacity-measurement.md:1-144()`

---

## 1. LLM API Pricing Analysis and Dynamic Scraping

API pricing models for large language models decouple consumption into distinct computational phases: Prefill (Input processing), Decoding (Output generation), and Context Caching (Prompt Caching Read/Write). To track continuous market shifts without manual intervention, the repository implements dynamic pricing scrapers that query aggregator endpoints.

### 1.1 Pricing Dimensions and Data Flow

The cost structure of an LLM API request is governed by four primary dimensions defined in `09_inference_system/cost_analysis/llm_api_pricing_analysis.md`:
1. **Input Unit Price (`Price_Input` / Prefill)**: Charges for processing prompt tokens through attention and feed-forward layers.
2. **Output Unit Price (`Price_Output` / Decoding)**: Charges for autoregressive token generation. Because decoding is memory-bandwidth bound, output token pricing is significantly higher than input pricing.
3. **Cache Read (`input_cache_read`)**: Discounted rate for matching existing KV cache segments via Prefix Caching, reducing Prefill compute overhead by 50% to 90%.
4. **Cache Write (`input_cache_write`)**: Surcharge for initial long-context ingestion and storage persistence in server-side KV memory pools.

```mermaid
graph TD
    A["OpenRouter APIEndpoint /api/v1/models"] -->|HTTP GET| B["fetch_pricing.py"]
    B -->|Regex Model Discovery| C["Regex Parser \\d+\\.\\d+"]
    C -->|Category Mapping| D["CATEGORIES Matrix"]
    D -->|Currency Exchange Rate| E["Normalized Pricing Table CNY/USD per MTokens"]
    E -->|Usage Calculation| F["JSON Usage Accounting / prompt_tokens_details"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Dynamic LLM API Pricing Data Ingestion Pipeline (`fetch_pricing.py`)*

Sources: `09_inference_system/cost_analysis/llm_api_pricing_analysis.md:36-95()`

### 1.2 Representative Model Pricing Matrix

Below is a normalized snapshot of key model tiers derived from aggregator ingestion scripts `[09_inference_system/cost_analysis/llm_api_pricing_analysis.md:56-78]()`:

| Model Tier | API Identifier | Input (¥/M) | Cache Read (¥/M) | Cache Write (¥/M) | Output (¥/M) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GPT Flagship** | `openai/gpt-5.4` | 17.25 | 1.725 | - | 103.50 |
| **Claude Sonnet** | `anthropic/claude-sonnet-4.6` | 20.70 | 2.07 | 25.88 | 103.50 |
| **DeepSeek Chat** | `deepseek/deepseek-chat-v3.1` | 1.04 | - | - | 5.18 |
| **DeepSeek Reasoner** | `deepseek/deepseek-r1-0528` | 3.45 | 2.42 | - | 14.84 |
| **Qwen Max** | `qwen/qwen3-max` | 5.38 | 1.08 | - | 26.91 |
| **Llama 70B** | `meta-llama/llama-3.3-70b-instruct` | 0.69 | - | - | 2.21 |

Sources: `09_inference_system/cost_analysis/llm_api_pricing_analysis.md:56-78()`

---

## 2. Coding-Plan Pricing Scrapers and Comparative Economics

As AI coding assistants transition from developer novelties to core productivity utilities, subscription pricing models (Coding Plans) have fragmented across international and domestic vendors. The repository analyzes these plans via automated normalization scripts `[09_inference_system/cost_analysis/coding_plan/scripts/generate_objective_comparison.py:24-171]()`.

### 2.1 International vs. Domestic Coding Plan Structures

Coding plans incorporate strict operational boundaries beyond raw monthly subscription fees, notably rate-limiting windows and API access restrictions.

| Vendor / Product | Monthly Tier | Currency | Rate Limit / Quota | Ecosystem Restrictions |
| :--- | :--- | :--- | :--- | :--- |
| **GitHub Copilot Pro** | $10 | USD | Variable high-speed requests | Standard IDE integration |
| **Cursor Pro** | $20 | USD | 500 fast requests/month | AI-native IDE |
| **Claude Code Pro** | $20 | USD | Token consumption bounding | CLI terminal native |
| **Kimi Daily Plan** | ¥49 (Activity ¥39) | CNY | **No 5-hour limit window** | General IDE plugins |
| **Zhipu GLM Lite** | ¥49 | CNY | ~15k-20k requests/month | MCP compatible (20+ IDEs) |
| **Volcengine Ark Lite** | ¥40 | CNY | ~18,000 requests/month | **No external API calls allowed** |

Sources: `09_inference_system/cost_analysis/coding_plan/coding_plan_report.md:72-89()`, `09_inference_system/cost_analysis/coding_plan/objective_pricing_comparison.md:11-33()`

### 2.2 Normalization and Comparison Script Architecture

The script `[09_inference_system/cost_analysis/coding_plan/scripts/generate_objective_comparison.py:24-171]()` reads normalized JSON pricing records and compiles structured markdown tables alongside multi-tier grouped bar charts.

```mermaid
graph TD
    A["data/pricing_normalized.json"] -->|JSON Load| B["generate_objective_comparison.py main()"]
    B -->|Filter Currency USD/CNY| C["Categorize Tiers get_tier()"]
    C -->|Markdown Generator| D["objective_pricing_comparison.md"]
    C -->|Matplotlib Grouped Bar Chart| E["assets/intl_pricing_chart.png"]
    C -->|Matplotlib Grouped Bar Chart| F["assets/dom_pricing_chart.png"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Coding Plan Normalization and Chart Generation Pipeline (`generate_objective_comparison.py`)*

Sources: `09_inference_system/cost_analysis/coding_plan/scripts/generate_objective_comparison.py:24-135()`

---

## 3. Token Factory Economics and SLO-Goodput Capacity Framework

The Token Factory perspective models AI inference as a transformation pipeline: **Capital (GPUs) $\rightarrow$ Electricity $\rightarrow$ Tokens** `[99_misc/token_factory_talk/outline.md:12()]`. To evaluate production clusters without falling prey to vanity throughput metrics, the repository establishes an SLO-Goodput capacity framework paired with NVIDIA `AIPerf` benchmarking (`[99_misc/token_factory_talk/cluster-capacity-measurement.md:1-143]()`).

### 3.1 Cost Structure Breakdown

Analysis of cluster operational ledgers (such as 128-node H20 deployments) reveals that hardware depreciation dominates operating expenses, whereas electricity constitutes a minor fraction:
- **Depreciation**: ~60% (Primary cost driver, making throughput utilization paramount)
- **Network & Interconnect**: ~10%
- **Software & Operations**: ~10%
- **Labor & Bandwidth**: ~10%
- **Electricity & Cooling**: ~8%

Sources: `99_misc/token_factory_talk/outline.md:53()`

### 3.2 SLO Goodput and Capacity Measurement

Raw token generation speed is insufficient for capacity planning. The framework mandates measuring **SLO Goodput**, defined as the output token rate of requests that successfully meet stringent latency and error-rate Service Level Objectives `[99_misc/token_factory_talk/cluster-capacity-measurement.md:25-33()]`:

$$\text{SLO Goodput} = \sum \text{Output Tokens of requests where } (\text{Success} = \text{true} \land \text{TTFT} \le \text{Threshold} \land \text{ITL P99} \le 100\text{ms})$$

To determine the maximum deliverable cluster capacity ($\lambda_{\text{slo\_max}}$), operations execute an adaptive three-phase benchmarking workflow using `aiperf` `[99_misc/token_factory_talk/cluster-capacity-measurement.md:108-118()]`:

```mermaid
graph TD
    A["Phase A: Geometric Sweep 0.5 -> 1 -> 2 -> 4 -> 8 rps"] -->|Evaluate PASS/FAIL per tier| B["Phase B: Binary Search bisection refinement"]
    B -->|Locate Critical Arrival Rate \\lambda_slo_max| C["Phase C: Long-term Soak Test 30-60 minutes"]
    C -->|Generate Certified Capacity Report| D["Cluster Daily Upper Bound & $/MTok Under SLO"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Three-Phase Adaptive Capacity Benchmarking Workflow (`aiperf`)*

Sources: `99_misc/token_factory_talk/cluster-capacity-measurement.md:108-118()`

### 3.3 Physical Three-Dimensional Sparse Framework

Cost reduction across model generations is driven by **three-dimensional sparsification** coupled with energy-efficiency boundaries `[99_misc/token_factory_talk/references/04-cost-technology.md:4-38()]`:

1. **Computation Dimension**: Parameter and depth sparsity via Mixture of Experts (MoE), activating only a fraction of total parameters (e.g., DeepSeek V4-Pro activates ~3.06% of weights per token).
2. **Storage Dimension**: KV cache reduction techniques such as Multi-head Latent Attention (MLA), sliding window attention, and KV quantization, reducing memory footprint by up to 90%+.
3. **Communication Dimension**: Mitigating inter-node and inter-card bottlenecks via expert parallelism (EP), Tensor Parallelism (TP) topology awareness, and Prefill-Decode (PD) disaggregation.
4. **Energy Dimension (The Physical Floor)**: Because power consumption and thermal limits cannot be sparsified, performance metrics are anchored on **Tokens/Watt**, dictating data center migration toward high-efficiency liquid cooling and green power sources.

Sources: `99_misc/token_factory_talk/references/04-cost-technology.md:4-38()`

---

# Page: Agentic Systems

# Agentic Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/README.md](08_agentic_system/README.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg)
- [08_agentic_system/agent_course_hub/README.md](08_agentic_system/agent_course_hub/README.md)
- [08_agentic_system/agent_course_hub/agent-course-hub.md](08_agentic_system/agent_course_hub/agent-course-hub.md)
- [08_agentic_system/agent_course_hub/glossary.md](08_agentic_system/agent_course_hub/glossary.md)
- [08_agentic_system/agent_course_hub/learning-roadmap.md](08_agentic_system/agent_course_hub/learning-roadmap.md)
- [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md](08_agentic_system/agent_design/docs/open-code-review-deep-dive.md)
- [08_agentic_system/concepts/12-factor-agents-intro.md](08_agentic_system/concepts/12-factor-agents-intro.md)
- [08_agentic_system/memory/README.md](08_agentic_system/memory/README.md)
- [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md](08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md)
- [08_agentic_system/papers/README.md](08_agentic_system/papers/README.md)

</details>



## Purpose and Scope
This page serves as the high-level parent overview for Section 7: Agentic Systems within the `AI-fundamentals` knowledge base (`08_agentic_system/README.md:1-5`). It covers the architectural blueprint required to transition large language models from passive token generators into autonomous, production-ready software systems. Topics span single-agent design patterns, cognitive loops, long-term memory architectures, enterprise multi-agent frameworks, infrastructure harnesses, and standardized tool protocols (MCP/Skills). 

As a parent routing page, this document provides concise summaries of each core sub-topic and links directly to detailed child pages. For a structured, self-paced learning path, see the [Agent 学习课程 Hub](08_agentic_system/agent_course_hub/README.md) and roadmap (`08_agentic_system/agent_course_hub/learning-roadmap.md:1-10`).

---

## 7.1 Agent Concepts and Design Patterns
Single-agent systems rely on cognitive loops that interweave reasoning, action, and evaluation. Frameworks such as 12-Factor Agents provide cloud-native guidelines treating LLM applications as deterministic software components combined with language steps (`08_agentic_system/concepts/12-factor-agents-intro.md:15-25`). Core design patterns include ReAct (Reason-Act), Plan-and-Solve, Belief-Desire-Intention (BDI) models, and deterministic review pipelines like OpenCodeReview, which bounds non-deterministic agent behavior using structured rule resolution (`08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:55-70`).

For details and deep dives into cognitive architectures, design primitives, and data agent PRDs, see [Agent Concepts and Design Patterns](#7.1).

Title: Natural Language to Code Entity Space: ReAct and Rule-Guided Dispatch
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User Request / PR Diff"] --> B["ReAct Cognitive Loop"]
        B --> C["Deterministic Rule Resolution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C --> D["internal/agent/agent.go:229 Run()"]
        D --> E["internal/config/rules/system_rules.go:254 composedResolver"]
        E --> F["agent.go:490 dispatchSubtasks()"]
    end

    style NaturalLanguageSpace fill:#none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#none,stroke:#333,stroke-width:2px
```
Sources: `08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:60-90`, `08_agentic_system/README.md:20-35`

---

## 7.2 Agent Infrastructure and Harnesses
Agent infrastructure (Harness Engineering) provides the runtime boundaries, execution environments, and plugin architectures that allow LLMs to operate safely in real-world environments like terminals, IDEs, and containers (`08_agentic_system/agent_course_hub/learning-roadmap.md:139-159`). Projects like DeepSeek Harness (`dsh`) implement an "everything is a plugin" design built upon the Cordis runtime, whereas minimal harnesses like Pi provide lightweight, swappable control loops (`08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md:90-95`).

For detailed implementation analyses of OpenHarness, Claude Code sandboxes, and DeepSeek TUI, see [Agent Infrastructure and Harnesses](#7.2).

Sources: `08_agentic_system/README.md:85-93`, `08_agentic_system/agent_course_hub/learning-roadmap.md:140-159`

---

## 7.3 Agent Memory Systems
As conversational scope and task duration expand, static context windows hit physical and financial bottlenecks. Agent memory systems introduce multi-layered storage hierarchies separating short-term session caches, medium-term vector search indices, and long-term knowledge graphs or file-based markdown persistence (`08_agentic_system/memory/README.md:1-40`). Frameworks like MemoryOS, Mem0, and Hermes offer specialized state synchronization and entity extraction engines to manage historical user preferences across sessions (`08_agentic_system/memory/README.md:46-60`).

For comprehensive code examples, benchmark evaluations, and case studies on Claude-Mem, see [Agent Memory Systems](#7.3).

Sources: `08_agentic_system/memory/README.md:1-60`, `08_agentic_system/README.md:64-76`

---

## 7.4 Multi-Agent System Implementation
Enterprise multi-agent systems coordinate specialized agents to tackle complex, domain-specific workloads such as customer support workflows or automated trading agents. These architectures rely on a BDI foundation (`BeliefBase`, `GoalManager`, `PlanExecutor`) integrated with communication buses supporting peer-to-peer, pub/sub, and broadcast messaging (`08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:82-100`). State graphs managed by engines like LangGraph handle state persistence, interruption handling, and execution tracing via LangSmith (`08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:120-140`).

For runnable enterprise codebases, message queue wiring, and pytest suites, see [Multi-Agent System Implementation](#7.4).

Title: Multi-Agent BDI & Message Bus Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UA["User Intent"] --> AM["Agent Manager"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AM -->|Instantiates| BA["multi_agent_system/src/agents/base_agent.py BaseAgent"]
        BA --> BB["BeliefBase"]
        BA --> GM["GoalManager"]
        BA --> PE["PlanExecutor"]
        BA --> MB["MessageBus / MessageRouter"]
        MB --> LG["langgraph StateGraph Workflow Engine"]
    end

    style NaturalLanguageSpace fill:#none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#none,stroke:#333,stroke-width:2px
```
Sources: `08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:82-140`

---

## 7.5 MCP and Agent Skills
Standardized interoperability protocols eliminate fragmented tool integrations. The Model Context Protocol (MCP) provides a uniform client-server specification for exposing external tools and data sources to LLM agents (`08_agentic_system/README.md:77-84`). Complementing MCP, Agent Skills (packaged via `SKILL.md` specifications) bundle domain instructions, executable scripts, and resources into portable, human-readable capability units (`08_agentic_system/agent_course_hub/glossary.md:40-45`).

For demo server implementations, parallel search clients, and skill packaging guides, see [MCP and Agent Skills](#7.5).

Sources: `08_agentic_system/README.md:77-84`, `08_agentic_system/agent_course_hub/glossary.md:40-45`

---

# Page: Agent Concepts and Design Patterns

# Agent Concepts and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/README.md](08_agentic_system/README.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg)
- [08_agentic_system/agent_course_hub/README.md](08_agentic_system/agent_course_hub/README.md)
- [08_agentic_system/agent_course_hub/agent-course-hub.md](08_agentic_system/agent_course_hub/agent-course-hub.md)
- [08_agentic_system/agent_course_hub/glossary.md](08_agentic_system/agent_course_hub/glossary.md)
- [08_agentic_system/agent_course_hub/learning-roadmap.md](08_agentic_system/agent_course_hub/learning-roadmap.md)
- [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md](08_agentic_system/agent_design/docs/open-code-review-deep-dive.md)
- [08_agentic_system/concepts/12-factor-agents-intro.md](08_agentic_system/concepts/12-factor-agents-intro.md)
- [08_agentic_system/concepts/assets/jev-01-hook.png](08_agentic_system/concepts/assets/jev-01-hook.png)
- [08_agentic_system/concepts/assets/jev-02-systems.png](08_agentic_system/concepts/assets/jev-02-systems.png)
- [08_agentic_system/concepts/assets/jev-03-api.png](08_agentic_system/concepts/assets/jev-03-api.png)
- [08_agentic_system/concepts/assets/jev-04-roles.png](08_agentic_system/concepts/assets/jev-04-roles.png)
- [08_agentic_system/concepts/assets/jev-05-confidence.png](08_agentic_system/concepts/assets/jev-05-confidence.png)
- [08_agentic_system/concepts/assets/jev-06-gating.png](08_agentic_system/concepts/assets/jev-06-gating.png)
- [08_agentic_system/concepts/assets/jev-07-cost.png](08_agentic_system/concepts/assets/jev-07-cost.png)
- [08_agentic_system/concepts/jev-seven-charts.md](08_agentic_system/concepts/jev-seven-charts.md)
- [08_agentic_system/memory/README.md](08_agentic_system/memory/README.md)
- [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md](08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md)
- [08_agentic_system/papers/README.md](08_agentic_system/papers/README.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical reference for AI agent concepts, cognitive architectures, and production-grade design patterns. It bridges high-level cognitive theories (such as BDI architectures and ReAct loops) with concrete codebase implementations and engineering frameworks. The scope covers the 12-Factor Agents methodology, multi-turn coreference resolution, context engineering mechanics, the OpenCodeReview deterministic review pipeline, enterprise Data Agents, and low-latency System-One classification models (JEV).

Sources: `08_agentic_system/README.md` [08_agentic_system/README.md:1-32](), `08_agentic_system/agent_course_hub/learning-roadmap.md` [08_agentic_system/agent_course_hub/learning-roadmap.md:1-6]().

---

## 1. 12-Factor Agents and Engineering Principles

The 12-Factor Agents methodology adapts cloud-native principles to LLM application development, shifting the architectural paradigm from treating agents as black-box frameworks to explicit software systems combining deterministic code and discrete LLM steps [08_agentic_system/concepts/12-factor-agents-intro.md:18-21]().

Key architectural tenets include:
- **Natural Language to Tool Calls**: Atomically converting natural language intents into structured parameters rather than attempting to manage unstructured monolithic workflows [08_agentic_system/concepts/12-factor-agents-intro.md:43-47]().
- **Own Your Prompts**: Managing prompts as version-controlled code artifacts rather than relying on framework abstractions [08_agentic_system/concepts/12-factor-agents-intro.md:113-115]().
- **Own Your Context Window**: Explicitly managing context assembly, formatting (e.g., custom XML/YAML structures over standard message dicts), and compression to maximize token efficiency and semantic density [08_agentic_system/concepts/12-factor-agents-intro.md:185-195]().

Sources: `08_agentic_system/concepts/12-factor-agents-intro.md` [08_agentic_system/concepts/12-factor-agents-intro.md:1-266]().

---

## 2. Cognitive Loops and Design Patterns: ReAct, Plan-and-Solve, and BDI

Single-agent and multi-agent systems rely on structured cognitive loops to alternate between reasoning, tool execution, and reflection.

### Cognitive Architectures
- **ReAct (Reasoning + Acting)**: Interleaves thought generation with tool execution. The agent reasons about the current observation, selects a tool, executes it, and observes the outcome in a continuous loop [08_agentic_system/agent_design/docs/react-agent.md:1-30]().
- **Plan-and-Solve**: Forces the model to generate a complete execution plan before stepping through individual tasks, reducing drift in complex multi-step workflows.
- **BDI (Belief-Desire-Intention)**: Implements cognitive autonomy via structured components:
  - `BeliefBase`: Manages environmental knowledge and world state (`src/agents/base_agent.py`) [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:82-99]().
  - `GoalManager`: Handles objective prioritization and intent scheduling.
  - `PlanExecutor`: Manages execution strategies and error recovery pathways.

### Diagram: Cognitive Loop to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["ReasoningAndPlanning"]
        B --> C["ToolExecution"]
        C --> D["ObservationAndReflection"]
    end

    subgraph "CodeEntitySpace"
        E["AgentManager.create_agent()"] --> F["BeliefBase"]
        F --> G["GoalManager"]
        G --> H["PlanExecutor.executeSubtask()"]
        H --> I["MessageBus"]
    end

    A --> E
    B --> F
    C --> H
    D --> I
```
*Figure 1: Mapping natural language cognitive abstractions to concrete Python class symbols in multi-agent and harness systems.*

Sources: `08_agentic_system/README.md` [08_agentic_system/README.md:10-32](), `08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md` [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md:76-180]().

---

## 3. Context Engineering Mechanics

Context engineering treats the context window as a finite working memory resource. Rather than relying on rigid framework abstractions, modern agent systems implement dynamic context assemblers that format historical events into structured XML/YAML blocks [08_agentic_system/concepts/12-factor-agents-intro.md:185-245]().

Key mechanisms include:
- **Event-Driven Thread Formatting**: Converting raw event streams (`slack_message`, `tool_call`, `tool_result`) into typed XML elements to optimize token utilization and structural clarity [08_agentic_system/concepts/12-factor-agents-intro.md:246-264]().
- **Active Context Compression**: Purging redundant intermediate reasoning steps while preserving core execution logs and state anchors, preventing long-horizon context degradation.

Sources: `08_agentic_system/context/context-engineering-principles.md` [08_agentic_system/context/context-engineering-principles.md:1-100](), `08_agentic_system/concepts/12-factor-agents-intro.md` [08_agentic_system/concepts/12-factor-agents-intro.md:183-266]().

---

## 4. OpenCodeReview: Determinism over Non-Determinism in Code Review Pipelines

General-purpose code review agents often suffer from non-determinism, context locality failures, and hallucinated comments. The `open-code-review` architecture (`alibaba/open-code-review`) addresses this by injecting deterministic boundaries outside the LLM reasoning core [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:15-63]().

### Three-Stage Deterministic Pipeline
1. **Rule-Guided Dispatch**:
   - Evaluates a 4-layer priority rule chain (`composedResolver` in `internal/config/rules/system_rules.go`) ranging from CLI arguments to built-in system rules [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:84-110]().
   - Executes a 6-stage file filtering pipeline (`preview.go`) to drop binary files, user-excluded paths, unlisted extensions, test/generated code (`default_exclude_patterns.json`), and oversized diffs [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:111-124]().
   - Dispatches independent file reviews concurrently (`dispatchSubtasks` in `internal/agent/agent.go`) [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:125-139]().
2. **Grounded File Review**:
   - Executes a bounded ReAct loop per file using a restricted set of read/search tools and structured instruction templates (`executeSubtask`).
3. **Independent Reflection**:
   - Runs a dedicated fact-checking task (`REVIEW_FILTER_TASK`) that reviews generated comments strictly against diff evidence to strip falsifiable hallucinations [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:66-78]().

### Diagram: OpenCodeReview Pipeline Execution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawPullRequestDiff"] --> B["RuleGuidedDispatch"]
        B --> C["GroundedFileReview"]
        C --> D["IndependentReflection"]
    end

    subgraph "CodeEntitySpace"
        E["agent.Run()"] --> F["composedResolver"]
        F --> G["preview.go:whyExcluded()"]
        G --> H["agent.dispatchSubtasks()"]
        H --> I["agent.executeSubtask()"]
        I --> J["REVIEW_FILTER_TASK"]
    end

    A --> E
    B --> F
    C --> H
    D --> J
```
*Figure 2: Execution pathway mapping the OpenCodeReview review stages to underlying source file symbols and functions.*

Sources: `08_agentic_system/agent_design/docs/open-code-review-deep-dive.md` [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md:1-334]().

---

## 5. Dialogue State Management and Coreference Resolution

In multi-turn conversational systems and chatbots, resolving pronouns and implicit references is critical before issuing tool calls or querying databases [08_agentic_system/README.md:27](). 

The coreference resolution dialogue subsystem maintains an explicit dialogue state tracker that binds entity mentions across turns. When an ambiguous user query is received (e.g., "deploy that service to staging"), the dialogue manager resolves "that service" against recent session context history prior to downstream parser dispatch.

Sources: `08_agentic_system/README.md` [08_agentic_system/README.md:22-30]().

---

## 6. Enterprise Data Agents Architecture

Data Agents bridge natural language interaction with structured enterprise databases, analytics engines, and reporting tools.

### Key Architectural Layers
- **Capability Grading (L0-L5)**: Ranging from static query generation to autonomous multi-table diagnostic analysis and automated remediation [08_agentic_system/data_agent/data-agent-survey.md:37]().
- **Semantic Modeling & NL2SQL**: Translating natural language questions into validated SQL queries constrained by enterprise semantic dictionaries.
- **Hybrid Query Execution & Cost Guardrails**: Enforcing hard limits on query execution costs, token expenditure, and data access permissions before query submission [08_agentic_system/data_agent/enterprise-data-agent-prd.md:38]().

Sources: `08_agentic_system/README.md` [08_agentic_system/README.md:33-40](), `08_agentic_system/data_agent/data-agent-survey.md` [08_agentic_system/data_agent/data-agent-survey.md:1-50]().

---

## 7. System-One Classification Models: JEV Charts and Low-Latency Decisioning

High-frequency agent control loops (such as browser automation or game execution) require rapid, deterministic decision-making that avoids the latency and overhead of full-scale generation models. TypeSafe's Jev model introduces **System-One Models** for this purpose [08_agentic_system/concepts/jev-seven-charts.md:5-8]().

### Core Characteristics
- **Non-Generative Classification**: Jev does not generate arbitrary text tokens; it operates strictly as a high-speed classifier over pre-defined label sets [08_agentic_system/concepts/jev-seven-charts.md:7-19]().
- **Three Interfaces**:
  - `Choice`: Selects a single option from a provided list, returning the option, probability, and confidence.
  - `Score`: Assigns a graded score based on defined thresholds.
  - `Noul`: Performs binary evaluation returning a true/false probability [08_agentic_system/concepts/jev-seven-charts.md:18-20]().
- **Confidence Metrics and Gating**:
  - Confidence formula: $\text{Confidence} = \frac{3 \times P_{\max} - 1}{2}$ [08_agentic_system/concepts/jev-seven-charts.md:27]().
  - **Three-Tier Gating**: High-confidence outputs execute automatically; medium-confidence outputs escalate to deeper reasoning models (System 2); low-confidence outputs trigger human-in-the-loop intervention [08_agentic_system/concepts/jev-seven-charts.md:29-32]().

Sources: `08_agentic_system/concepts/jev-seven-charts.md` [08_agentic_system/concepts/jev-seven-charts.md:1-44]().

---

# Page: Agent Infrastructure and Harnesses

# Agent Infrastructure and Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/agent_infra/docs/assets/README.md](08_agentic_system/agent_infra/docs/assets/README.md)
- [08_agentic_system/agent_infra/docs/assets/dsec-01-arch.png](08_agentic_system/agent_infra/docs/assets/dsec-01-arch.png)
- [08_agentic_system/agent_infra/docs/assets/dsec-02-phases.png](08_agentic_system/agent_infra/docs/assets/dsec-02-phases.png)
- [08_agentic_system/agent_infra/docs/assets/dsec-03-layers.png](08_agentic_system/agent_infra/docs/assets/dsec-03-layers.png)
- [08_agentic_system/agent_infra/docs/assets/dsec-04-decouple.png](08_agentic_system/agent_infra/docs/assets/dsec-04-decouple.png)
- [08_agentic_system/agent_infra/docs/assets/dsh-01-harness.png](08_agentic_system/agent_infra/docs/assets/dsh-01-harness.png)
- [08_agentic_system/agent_infra/docs/assets/dsh-02-plugin.png](08_agentic_system/agent_infra/docs/assets/dsh-02-plugin.png)
- [08_agentic_system/agent_infra/docs/assets/dsh-03-layers.png](08_agentic_system/agent_infra/docs/assets/dsh-03-layers.png)
- [08_agentic_system/agent_infra/docs/assets/dsh-04-preset.png](08_agentic_system/agent_infra/docs/assets/dsh-04-preset.png)
- [08_agentic_system/agent_infra/docs/assets/dsh-05-ladder.png](08_agentic_system/agent_infra/docs/assets/dsh-05-ladder.png)
- [08_agentic_system/agent_infra/docs/assets/pi-01-core-extensions.png](08_agentic_system/agent_infra/docs/assets/pi-01-core-extensions.png)
- [08_agentic_system/agent_infra/docs/assets/pi-02-three-routes.png](08_agentic_system/agent_infra/docs/assets/pi-02-three-routes.png)
- [08_agentic_system/agent_infra/docs/claude-code-sandbox.md](08_agentic_system/agent_infra/docs/claude-code-sandbox.md)
- [08_agentic_system/agent_infra/docs/deepseek-harness-book-charts.md](08_agentic_system/agent_infra/docs/deepseek-harness-book-charts.md)
- [08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md](08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md)
- [08_agentic_system/agent_infra/docs/deepseek-tui-in-practice.md](08_agentic_system/agent_infra/docs/deepseek-tui-in-practice.md)
- [08_agentic_system/agent_infra/docs/dsec-deep-dive.md](08_agentic_system/agent_infra/docs/dsec-deep-dive.md)
- [08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md](08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md)
- [08_agentic_system/agent_infra/docs/openharness-deep-dive.md](08_agentic_system/agent_infra/docs/openharness-deep-dive.md)
- [08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md](08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md)
- [08_agentic_system/agent_infra/docs/references/dsec-arxiv-2609.22978.pdf](08_agentic_system/agent_infra/docs/references/dsec-arxiv-2609.22978.pdf)
- [08_agentic_system/agent_skills/pdf_translator/README.md](08_agentic_system/agent_skills/pdf_translator/README.md)
- [08_agentic_system/memory/research/case-studies/claude-mem-system-analysis.md](08_agentic_system/memory/research/case-studies/claude-mem-system-analysis.md)
- [08_agentic_system/memory/research/theory/llm-agent-memory-survey.md](08_agentic_system/memory/research/theory/llm-agent-memory-survey.md)
- [08_agentic_system/multi_agent/multi_agent_system/README.md](08_agentic_system/multi_agent/multi_agent_system/README.md)
- [98_llm_programming/Agent_First.md](98_llm_programming/Agent_First.md)
- [98_llm_programming/Harness_Engineering.md](98_llm_programming/Harness_Engineering.md)

</details>



## Purpose and Scope
This document provides a deep technical analysis of agent infrastructure and harness engineering frameworks. It covers the core methodologies of harness design, DeepSeek Harness (`dsh`), DSEC sandbox infrastructure, OpenHarness, OpenClaw Kubernetes operator, Claude Code sandbox isolation via Bubblewrap, Pi-Agent (`pi`), and DeepSeek TUI implementations. The scope encompasses the architectural patterns required to bridge LLM reasoning capabilities with production execution environments.

---

## 1. Harness Engineering Methodology and Agent First Paradigm

Harness engineering addresses the operational entropy introduced by autonomous code agents in large repositories. The methodology rests on three core pillars: context engineering, architectural constraints, and automated garbage collection.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Intent & Specifications"] --> B["Context Engineering"]
    end
    subgraph "Code Entity Space"
    B --> C["System of Record / AGENTS.md"]
    C --> D["packages/coding-agent/src/core/system-prompt.ts"]
    D --> E["packages/agent/src/agent-loop.ts"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Harness Engineering Natural Language to Code Mapping*

Sources: `98_llm_programming/Harness_Engineering.md`, `98_llm_programming/Agent_First.md`, `08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md`

- **Context Engineering**: Treats the code repository as the sole System of Record. Repositories must maintain structural documentation (`AGENTS.md`, `ARCHITECTURE.md`) using progressive disclosure to avoid polluting the limited LLM context window.
- **Architectural Constraints**: Replaces fragile natural language guidelines with deterministic validation mechanisms, such as custom linters and dependency-direction rules enforced in CI pipelines.
- **Agent First Paradigm**: Aligns software architecture with Software 3.0 principles. Systems expose atomic APIs, machine-readable documentation (`llms.txt`), and standardized Model Context Protocol (MCP) endpoints.

Sources: `98_llm_programming/Harness_Engineering.md`, `98_llm_programming/Agent_First.md`

---

## 2. DeepSeek Harness (`dsh`) Architecture and Cordis Base

DeepSeek Harness (`dsh`) relies on [Cordis](https://github.com/cordiverse/cordis) (`vendor/cordis`) to achieve time and space composability. Cordis enables reactive dependency injection, typed event dispatching, and reversible side effects upon plugin teardown.

The agent loop service does not hold a privileged kernel status; it is registered as an ordinary service dependent on six core subsystems (`packages/core/agent-loop/src/index.ts`):

```typescript
export class AgentLoop extends Service implements AgentFactory {
  static inject = ['agents', 'sessions', 'llm', 'tools', 'systemPrompt', 'sessionProjections']
}
```
[packages/core/agent-loop/src/index.ts:359-360]()

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL["User Intent / YAML Preset"] -->|Parsed by| Profile["Profile Layer / web/headless"]
    end
    subgraph "Code Entity Space"
    Profile --> ServiceLayer["packages/core/agent-loop/src/index.ts: AgentLoop Service"]
    ServiceLayer --> Store["vendor/cordis Dependency Tree"]
    Store --> Runtime["Append-only Session Event Log"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: DeepSeek Harness Execution Flow and Cordis Integration*

Sources: `08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md`

- **Preset Configuration**: Agent capabilities are fully defined via YAML configurations (`packages/preset/agent-presets/presets/standard/agent.cordis.yml`), combining personas, bash tools, file tools, and sub-agents.
- **Session Model**: Sessions are modeled as append-only event logs (`docs/architecture.zh.md`). Model-visible context is dynamically projected via `deriveMessages()`.

Sources: `08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md`

---

## 3. DSEC: DeepSeek Elastic Compute Sandbox Infrastructure

DeepSeek Elastic Compute (`DSec`) provides the sandbox infrastructure required for scaling agentic training and rollout validation. 

- **Decoupled Rollout Architecture**: DSec decouples agent environment execution from training gradient calculation, allowing asynchronous sandbox rollouts across thousands of isolated nodes.
- **Resource Pooling and Isolation**: Utilizes lightweight kernel virtualization to bound agent-generated test scripts, preventing resource starvation and privilege escalation during automated trial-and-error loops.

Sources: `08_agentic_system/agent_infra/docs/assets/README.md`, `08_agentic_system/agent_infra/docs/references/dsec-arxiv-2609.22978.pdf`

---

## 4. OpenHarness Architecture and Execution Engine

OpenHarness provides a modular agentic framework organized around ten distinct subsystems. 

- **Query Engine and Context Building**: The engine handles interaction loops and session state. Refactoring analyses show opportunities to consolidate `QueryContext` construction across `submit_message()` and `continue_pending()` methods (`src/openharness/engine/query_engine.py`).
- **Permission Checking and Tool Execution**: Tool validation, input checks, and permission evaluation are decoupled. The `PermissionChecker` (`src/openharness/permissions/checker.py`) processes path-level and command-level constraints.
- **Task Management**: Background task managers (`src/openharness/tasks/manager.py`) coordinate with subprocess execution backends (`src/openharness/swarm/subprocess_backend.py`) for asynchronous agentic workflows.

Sources: `08_agentic_system/agent_infra/docs/openharness-deep-dive.md`

---

## 5. OpenClaw Operator and Cloud-Native Agent Workloads

OpenClaw is a Kubernetes operator designed to manage stateful AI agent instances and their auxiliary sidecars (`openclaw-rocks/openclaw-operator`).

```mermaid
graph TD
    subgraph "Control Plane"
    CR["OpenClawInstance Custom Resource"] -->|Reconcile| Controller["controllerutil.CreateOrUpdate"]
    end
    subgraph "Data Plane"
    Controller --> SS["StatefulSet Controller"]
    SS --> Pod["Pod (demo-agent-0)"]
    Pod --> Main["Agent Container"]
    Pod --> Sidecar["Chromium Sidecar (CDP)"]
    Pod --> Volume["emptyDir Shared Volume"]
    SS --> PVC["PersistentVolumeClaim (PVC)"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: OpenClaw Operator Cloud-Native Workload Topology*

Sources: `08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md`

- **StatefulSet Selection**: OpenClaw provisions `StatefulSet` rather than `Deployment` to guarantee persistent volume claim (`PVC`) stability and network identifier persistence across pod rescheduling, preserving agent session state and browser caches.
- **Server-Side Apply (SSA)**: Uses Kubernetes SSA mechanisms within reconciliation loops to handle multi-manager field ownership without race conditions:
```go
_, err := controllerutil.CreateOrUpdate(ctx, r.Client, obj, func() error {
    desired := resources.BuildDeployment(instance)
    obj.Labels = desired.Labels
    obj.Spec = desired.Spec
    return controllerutil.SetControllerReference(instance, obj, r.Scheme)
})
```
[08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md]()

Sources: `08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md`

---

## 6. Claude Code Sandbox Isolation Mechanism

Claude Code executes unvetted shell commands generated by LLMs by enforcing OS-level isolation using Bubblewrap (`bwrap`) on Linux and WSL2 environments.

```mermaid
graph TD
    subgraph "Application Layer"
    CMD["Shell Command Execution"] --> SC["Shell.ts wrapper"]
    end
    subgraph "Isolation Layer"
    SC --> SM["SandboxManager / sandbox-adapter.ts"]
    SM --> Bwrap["Bubblewrap bwrap Executable"]
    Bwrap --> NS1["Mount Namespace (tmpfs root)"]
    Bwrap --> NS2["User Namespace (UID mapping)"]
    Bwrap --> NS3["Network Namespace (Loopback only)"]
    Bwrap --> Seccomp["Seccomp System Call Filters"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 4: Claude Code Bubblewrap Isolation Architecture*

Sources: `08_agentic_system/agent_infra/docs/claude-code-sandbox.md`

- **Sandbox Adapter Layer**: Encapsulates runtime arguments inside TypeScript adapters:
```typescript
async function wrapWithSandbox(
  command: string,
  binShell?: string,
  customConfig?: Partial<SandboxRuntimeConfig>,
  abortSignal?: AbortSignal,
): Promise<string> {
  if (isSandboxingEnabled()) {
    if (initializationPromise) {
      await initializationPromise;
    } else {
      throw new Error("Sandbox failed to initialize. ");
    }
  }
  return BaseSandboxManager.wrapWithSandbox(
    command,
    binShell,
    customConfig,
    abortSignal,
  );
}
```
[08_agentic_system/agent_infra/docs/claude-code-sandbox.md]()

- **Execution Pipeline**: `Shell.ts` intercepts command dispatching, injects temporary directories with restricted permissions (`0o700`), and invokes the sandbox runtime before spawning node child processes:
```typescript
if (shouldUseSandbox) {
  commandString = await SandboxManager.wrapWithSandbox(
    commandString,
    sandboxBinShell,
    undefined,
    abortSignal,
  );
  try {
    const fs = getFsImplementation();
    await fs.mkdir(sandboxTmpDir, { mode: 0o700 });
  } catch (error) {
    logForDebugging(`Failed to create ${sandboxTmpDir} directory: ${error}`);
  }
}
```
[08_agentic_system/agent_infra/docs/claude-code-sandbox.md]()

Sources: `08_agentic_system/agent_infra/docs/claude-code-sandbox.md`

---

## 7. Pi-Agent (`pi`) Minimal Harness and Ecosystem

Pi (`earendil-works/pi`) implements an ultra-minimalist agent harness emphasizing small prompts and modular TypeScript extensions.

- **Default Tooling**: Out of 8 available tool definitions (`packages/coding-agent/src/core/tools/index.ts`), Pi enables precisely 4 default tools:
```typescript
export const DEFAULT_TOOL_NAMES: readonly string[] = [
  "read",
  "bash",
  "edit",
  "write",
];
```
[08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md]()

- **Prompt Footprint**: The system prompt is dynamically assembled from partitioned sections, totaling approximately 677 tokens, avoiding redundant role-playing preamble in favor of model-intrinsic instruction following.
- **Session Structure**: Sessions are stored as JSONL files containing tree-structured entries (`packages/coding-agent/src/core/session-manager.ts`), supporting memory compaction with embedded prompt checkpoints.

Sources: `08_agentic_system/agent_infra/docs/pi-agent-deep-dive.md`

---

## 8. DeepSeek TUI and Harness Engineering Practices

Terminal User Interface (TUI) implementations provide lightweight operational control surfaces for harness environments.

- **Event Loop Integration**: TUI layers bind directly to underlying harness event streams, rendering execution telemetry, token consumption rates, and file modification diffs in real time.
- **Resilience and State Synchronization**: TUI components handle disconnection recovery by replaying session event logs from local JSONL stores, ensuring uninterrupted oversight during long-running agent tasks.

Sources: `08_agentic_system/agent_infra/docs/deepseek-tui-in-practice.md`, `98_llm_programming/Harness_Engineering.md`

---

# Page: Agent Memory Systems

# Agent Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/memory/langchain/code/README.md](08_agentic_system/memory/langchain/code/README.md)
- [08_agentic_system/memory/langchain/code/basic_memory_examples.py](08_agentic_system/memory/langchain/code/basic_memory_examples.py)
- [08_agentic_system/memory/langchain/code/config.example.py](08_agentic_system/memory/langchain/code/config.example.py)
- [08_agentic_system/memory/langchain/code/langgraph_memory_example.py](08_agentic_system/memory/langchain/code/langgraph_memory_example.py)
- [08_agentic_system/memory/langchain/code/llm_factory.py](08_agentic_system/memory/langchain/code/llm_factory.py)
- [08_agentic_system/memory/langchain/code/main.py](08_agentic_system/memory/langchain/code/main.py)
- [08_agentic_system/memory/langchain/code/requirements.txt](08_agentic_system/memory/langchain/code/requirements.txt)
- [08_agentic_system/memory/langchain/code/smart_customer_service.py](08_agentic_system/memory/langchain/code/smart_customer_service.py)
- [08_agentic_system/memory/langchain/code/tests/test_minimax_provider.py](08_agentic_system/memory/langchain/code/tests/test_minimax_provider.py)
- [08_agentic_system/memory/langchain/code/tests/test_smart_customer_service_security.py](08_agentic_system/memory/langchain/code/tests/test_smart_customer_service_security.py)
- [08_agentic_system/memory/langchain/langchain_memory.md](08_agentic_system/memory/langchain/langchain_memory.md)
- [08_agentic_system/memory/research/case-studies/claude-code-agent-execution-flow.md](08_agentic_system/memory/research/case-studies/claude-code-agent-execution-flow.md)
- [08_agentic_system/memory/research/systems/hermes-agent-memory-management.md](08_agentic_system/memory/research/systems/hermes-agent-memory-management.md)
- [08_agentic_system/memory/research/systems/memoryos-architecture-guide.md](08_agentic_system/memory/research/systems/memoryos-architecture-guide.md)
- [08_agentic_system/memory/research/theory/img/memory-system-dead.png](08_agentic_system/memory/research/theory/img/memory-system-dead.png)
- [08_agentic_system/memory/research/theory/memory-systems-are-dead.md](08_agentic_system/memory/research/theory/memory-systems-are-dead.md)
- [08_agentic_system/multi_agent/multi_agent_system/config.json](08_agentic_system/multi_agent/multi_agent_system/config.json)

</details>



## Purpose and Scope
This document covers the technical design, implementation patterns, and theoretical critiques of memory architectures in AI agents. It details multi-layered memory stacks (short-term, mid-term, long-term, and external providers), concrete LangChain/LangGraph 0.3+ migration paths, state management via checkpointers, and case studies of advanced memory systems including MemoryOS, Mem0, Hermes, and Claude-Mem.

---

## 1. Multi-Tiered Memory Stacks: The Hermes Architecture
Agent memory addresses the core contradiction between stateless LLM inference engines and stateful interactive requirements. The Hermes Agent architecture implements a four-layer memory stack designed around boundedness, curation, and prefix-cache friendliness.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Layer 1: Built-in File Memory"]
        NL2["Layer 2: Session Persistence"]
        NL3["Layer 3: Context Window Management"]
        NL4["Layer 4: External Providers"]
    end

    subgraph "Code Entity Space"
        CE1["MemoryStore (tools/memory_tool.py:100-150)"]
        CE2["SessionDB (hermes_state.py)"]
        CE3["ContextCompressor (agent/context_compressor.py)"]
        CE4["MemoryManager & MemoryProvider (agent/memory_manager.py)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
*Diagram 1: Natural Language to Code Entity Space mapping for the Hermes four-layer memory stack.*

- **Layer 1 (Built-in File Memory)**: Relies on `MEMORY.md` (2,200 char limit) and `USER.md` (1,375 char limit) managed by `MemoryStore` (`[08_agentic_system/memory/research/systems/hermes-agent-memory-management.md:100-120]()`). It maintains a dual-state architecture: a frozen system prompt snapshot for prefix cache stability, and an active mutable state updated via tool calls.
- **Layer 2 (Session Persistence)**: Uses SQLite in WAL mode with FTS5 full-text indexing via `SessionDB` (`[08_agentic_system/memory/research/systems/hermes-agent-memory-management.md:50-57]()`).
- **Layer 3 (Context Window Management)**: Handled by `ContextCompressor` (`[08_agentic_system/memory/research/systems/hermes-agent-memory-management.md:42-48]()`), executing multi-phase compression (tool output pruning, header preservation, token budgeting, LLM summary generation, and user role injection).
- **Layer 4 (External Memory Providers)**: Optional plugin architecture via `MemoryProvider` ABC (`[08_agentic_system/memory/research/systems/hermes-agent-memory-management.md:87-94]()`) supporting providers like Mem0, Honcho, and Supermemory.

Sources: `[08_agentic_system/memory/research/systems/hermes-agent-memory-management.md:1-95]()`

---

## 2. LangChain 0.3+ and LangGraph Memory Implementation

From LangChain 0.3 onwards, legacy classes such as `ConversationBufferMemory`, `ConversationSummaryMemory`, and `ConversationChain` are deprecated in favor of LangGraph state persistence (`[08_agentic_system/memory/langchain/langchain_memory.md:1-12]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        M1["Short-term Memory (STM)"]
        M2["Mid-term Memory (MTM)"]
        M3["Session Isolation"]
    end

    subgraph "Code Entity Space"
        CS1["MessagesState + checkpointer (smart_customer_service.py:76-118)"]
        CS2["trim_messages & summarize_node (smart_customer_service.py:165-200)"]
        CS3["thread_id / SqliteSaver (smart_customer_service.py:137-148)"]
    end

    M1 --> CS1
    M2 --> CS2
    M3 --> CS3
```
*Diagram 2: Natural Language to Code Entity Space mapping for LangGraph state management.*

### Concrete Implementation Patterns
- **`MessagesState`**: The base state primitive containing `messages: List[BaseMessage]` paired with an `add_messages` reducer (`[08_agentic_system/memory/langchain/langchain_memory.md:105-110]()`).
- **Checkpointers**: `MemorySaver` for in-memory execution or `SqliteSaver` (`[08_agentic_system/memory/langchain/code/smart_customer_service.py:131-148]()`) for durable cross-process session state.
- **Windowing & Summarization**: `trim_messages` manages token budgets or recent turns, while `summarize_node` uses `RemoveMessage` to prune obsolete history while retaining semantic summaries (`[08_agentic_system/memory/langchain/langchain_memory.md:139-183]()`).

Sources: `[08_agentic_system/memory/langchain/langchain_memory.md:1-188]`, `[08_agentic_system/memory/langchain/code/smart_customer_service.py:1-150]()`

---

## 3. Advanced Memory Frameworks: MemoryOS, Mem0, and Claude-Mem

Independent memory architectures implement specialized lifecycles across ingestion, organization, retrieval, and injection (`[08_agentic_system/memory/research/theory/memory-systems-are-dead.md:40-81]()`):

| Framework | Ingestion Mechanism | Organization Strategy | Retrieval Architecture | Injection Paradigm |
| :--- | :--- | :--- | :--- | :--- |
| **Mem0** | LLM-driven structured fact extraction | Vector DB (Qdrant/Chroma) + Knowledge Graphs | Semantic similarity search | Direct prompt context concatenation |
| **MemoryOS** | Ring buffers & priority queues | 3-tier memory with hotness-driven promotion | In-process FAISS + disk persistence | Hierarchical state assembly |
| **Supermemory** | Cloud worker interceptors | Dual-track indexes (factual + user preference) | Hybrid search (vector + keyword) | Context-window nudging |
| **Claude-Mem** | Tool execution interception | Hierarchical observation logs | 3-tier progressive disclosure (`search` -> `timeline` -> `get_observations`) | Lazy-loaded attachment blocks |

Sources: `[08_agentic_system/memory/research/theory/memory-systems-are-dead.md:35-95]()`

---

## 4. Architectural Critiques: The Death of Memory "Systems"

As analyzed in `memory-systems-are-dead.md`, independent memory middleware acting as external black boxes faces structural obsolescence due to the **Usurping of Context Assembly Rights** (`[08_agentic_system/memory/research/theory/memory-systems-are-dead.md:20-33]()`).

```text
┌─────────────────────────────────────────────────────────────┐
│               The Context Assembly Dilemma                  │
│                                                             │
│  External Memory Middleware     Agent Framework (Hermes/CC) │
│  ┌────────────────────────┐     ┌─────────────────────────┐ │
│  │ Extracts & stores facts│     │ Maintains internal 4-   │ │
│  │ via independent tools  │ vs  │ layer memory stack &    │ │
│  │                        │     │ owns system prompt root │ │
│  └──────────┬─────────────┘     └────────────▲────────────┘ │
│             │                                │              │
│             └─────── Downgraded to Storage ──┘              │
│                      (Loss of Context Control)              │
└─────────────────────────────────────────────────────────────┘
```

When agent frameworks internalize multi-layered memory stacks (such as Claude Code's tiered Markdown configs and Hermes's built-in file store), external memory systems lose control over context assembly. They are structurally demoted from autonomous "memory systems" to passive storage backends (`[08_agentic_system/memory/research/theory/memory-systems-are-dead.md:25-33]()`).

Sources: `[08_agentic_system/memory/research/theory/memory-systems-are-dead.md:1-120]()`

---

# Page: Multi-Agent System Implementation

# Multi-Agent System Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/README.md](08_agentic_system/README.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg)
- [08_agentic_system/agent_course_hub/README.md](08_agentic_system/agent_course_hub/README.md)
- [08_agentic_system/agent_course_hub/agent-course-hub.md](08_agentic_system/agent_course_hub/agent-course-hub.md)
- [08_agentic_system/agent_course_hub/glossary.md](08_agentic_system/agent_course_hub/glossary.md)
- [08_agentic_system/agent_course_hub/learning-roadmap.md](08_agentic_system/agent_course_hub/learning-roadmap.md)
- [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md](08_agentic_system/agent_design/docs/open-code-review-deep-dive.md)
- [08_agentic_system/concepts/12-factor-agents-intro.md](08_agentic_system/concepts/12-factor-agents-intro.md)
- [08_agentic_system/memory/README.md](08_agentic_system/memory/README.md)
- [08_agentic_system/memory/langchain/code/config.example.py](08_agentic_system/memory/langchain/code/config.example.py)
- [08_agentic_system/memory/langchain/code/llm_factory.py](08_agentic_system/memory/langchain/code/llm_factory.py)
- [08_agentic_system/memory/langchain/code/tests/test_minimax_provider.py](08_agentic_system/memory/langchain/code/tests/test_minimax_provider.py)
- [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md](08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md)
- [08_agentic_system/multi_agent/multi_agent_system/config.json](08_agentic_system/multi_agent/multi_agent_system/config.json)
- [08_agentic_system/multi_agent/multi_agent_system/pytest.ini](08_agentic_system/multi_agent/multi_agent_system/pytest.ini)
- [08_agentic_system/multi_agent/multi_agent_system/requirements.txt](08_agentic_system/multi_agent/multi_agent_system/requirements.txt)
- [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py](08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py)
- [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py](08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py)
- [08_agentic_system/papers/README.md](08_agentic_system/papers/README.md)
- [demos.md](demos.md)

</details>



## Purpose and Scope
This page provides a full technical analysis of the runnable enterprise multi-agent system implemented in `08_agentic_system/multi_agent/multi_agent_system/`. It details the asynchronous message routing architecture (`MessageBus` and `MessageQueue`), the Belief-Desire-Intention (BDI) cognitive agent foundation (`BaseAgent`), the LangGraph-powered workflow engine, enterprise tracing integration, and the pytest verification suite pinned to specific dependency versions.

Sources: `08_agentic_system/multi_agent/multi_agent_system/requirements.txt` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:1-48]

---

## 1. System Entry and Configuration Architecture
The multi-agent system is initialized through `MultiAgentSystem` in `main.py`, which coordinates configuration loading, component wiring, asynchronous event loops, and lifecycle management.

Dependencies are strictly pinned to ensure compatibility across LangChain, LangGraph, FastAPI, and asynchronous testing libraries [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:1-48]:
- **Core Framework**: `langchain==1.3.9`, `langgraph>=1.2.4,<1.3.0`, `langsmith==0.8.18` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:3-5]
- **Web & Async**: `fastapi==0.135.1`, `uvicorn==0.34.0`, `aiohttp==3.14.3` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:12-23]
- **Testing**: `pytest==9.0.3`, `pytest-asyncio==1.4.0` with `asyncio_mode=auto` configuration [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:37-39]

```
Title: System Configuration and Lifecycle Data Flow
```
```mermaid
graph TD
    CFG["config.json"] -->|Loads Configuration| MAS["MultiAgentSystem (main.py)"]
    MAS -->|Initializes| MB["MessageBus (message_bus.py)"]
    MAS -->|Spawns| AG["BaseAgent Subclasses (research_agent.py / analysis_agent.py)"]
    MAS -->|Builds Workflows| WE["EnterpriseWorkflowEngine (langgraph_workflow.py)"]
    MAS -->|Attaches Tracing| TR["EnterpriseTracing (langsmith_integration.py)"]
```
Sources: `08_agentic_system/multi_agent/multi_agent_system/requirements.txt` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:1-48], `08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py` [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:1-61]

---

## 2. MessageBus and Asynchronous MessageQueue
Inter-agent communication relies on an asynchronous event-driven message bus (`MessageBus`) backed by priority-based queues (`MessageQueue`) [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:108-185].

### Key Data Structures and Functions
- `Message`: Dataclass holding `message_id`, `sender_id`, `receiver_id`, `message_type`, `priority`, `content`, `timestamp`, and correlation metadata [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:32-45].
- `MessagePriority`: Enum spanning `LOW` (1) to `CRITICAL` (5) [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:23-29].
- `MessageQueue`: Manages separate `deque` buffers per priority level protected by an `asyncio.Lock` and coordinated via `asyncio.Condition` (`_not_empty`) [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:111-134].
- `MessageBus`: Routes messages between agents, manages subscriptions, tracks history, and logs performance metrics [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:175-211].

```
Title: Natural Language to Code Entity Space: Message Routing
```
```mermaid
graph TD
    NL["NaturalLanguageMessage"] -->|PublishAPI| MB["MessageBus.publish()"]
    MB -->|QueueManagement| MQ["MessageQueue.put()"]
    MQ -->|PrioritySorting| Prio["MessagePriority (LOW to CRITICAL)"]
    Prio -->|AsyncConsumer| Sub["Subscription.matches() & Callback"]
```
Sources: `08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py` [08_agentic_system/multi_agent/multi_agent_system/src/communication/message_bus.py:1-211]

---

## 3. BDI BaseAgent Architecture and Cognitive Loop
Autonomous agents inherit from `BaseAgent`, implementing a Belief-Desire-Intention (BDI) cognitive cycle [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:37-47].

### Key Classes and Methods
- `Belief`: Represents factual or heuristic knowledge with confidence scores [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:21-23].
- `Desire`: Encapsulates goals and targets [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:21-23].
- `Intention`: Manages structured execution plans and step-by-step advancement (`advance_step()`) [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:95-105].
- `BaseAgent.run()`: Orchestrates the perception-deliberation-execution loop. Subclasses (such as `ResearchAgent` and `AnalysisAgent`) must override the abstract `execute()` method [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:37-46, 107-114].

```
Title: Natural Language to Code Entity Space: BDI Cognitive Loop
```
```mermaid
graph TD
    Perception["EnvironmentInput"] -->|UpdateBeliefs| Beliefs["BaseAgent.add_belief()"]
    Beliefs -->|EvaluateGoals| Desires["BaseAgent.add_desire()"]
    Desires -->|SelectPlan| Intentions["BaseAgent.create_intention()"]
    Intentions -->|ExecuteSteps| Exec["BaseAgent.execute()"]
```
Sources: `08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py` [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:21-114]

---

## 4. LangGraph Workflow Engine and Enterprise Tracing
Complex multi-agent pipelines are governed by `EnterpriseWorkflowEngine` built on top of LangGraph (`langgraph>=1.2.4,<1.3.0`) [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:4, test_system.py:27-29].

- `EnhancedAgentState`: Manages strongly typed shared state across graph nodes.
- `EnterpriseTracing`: Integrates with LangSmith (`langsmith==0.8.18`) to provide telemetry, run tracing, and sample collection [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:3-5, test_system.py:30].

```
Title: Workflow Execution and Tracing Flow
```
```mermaid
graph TD
    State["EnhancedAgentState"] -->|GraphTransition| WE["EnterpriseWorkflowEngine"]
    WE -->|NodeExecution| Agent["BaseAgent Subclass"]
    WE -->|TelemetryEmission| TR["EnterpriseTracing (LangSmith)"]
```
Sources: `08_agentic_system/multi_agent/multi_agent_system/requirements.txt` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:1-48], `08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py` [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:27-30]

---

## 5. Pytest Verification Suite
The codebase is validated via a comprehensive pytest suite located in `tests/test_system.py` [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:1-192].

### Test Classes
- `TestBaseAgent`: Validates BDI belief addition, belief updates, desire validation, and intention step-advancement [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:63-114].
- `TestResearchAgent`: Tests web search mocking and research pipeline outputs [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:116-159].
- `TestAnalysisAgent`: Verifies statistical analysis execution [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:160-187].
- `TestMessageBus`: Tests subscription matching, priority queuing, and message dispatching under asynchronous loads [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:188-192].

```
Title: Pytest Test Suite Architecture
```
```mermaid
graph TD
    Runner["pytest==9.0.3"] -->|Config| Ini["pytest.ini (asyncio_mode=auto)"]
    Ini -->|Executes| TestFile["tests/test_system.py"]
    TestFile -->|Validates| BA["TestBaseAgent"]
    TestFile -->|Validates| RA["TestResearchAgent"]
    TestFile -->|Validates| AA["TestAnalysisAgent"]
    TestFile -->|Validates| MB["TestMessageBus"]
```
Sources: `08_agentic_system/multi_agent/multi_agent_system/requirements.txt` [08_agentic_system/multi_agent/multi_agent_system/requirements.txt:37-41], `08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py` [08_agentic_system/multi_agent/multi_agent_system/tests/test_system.py:1-192]

---

# Page: MCP and Agent Skills

# MCP and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08_agentic_system/agent_infra/docs/claude-code-sandbox.md](08_agentic_system/agent_infra/docs/claude-code-sandbox.md)
- [08_agentic_system/agent_infra/docs/deepseek-tui-in-practice.md](08_agentic_system/agent_infra/docs/deepseek-tui-in-practice.md)
- [08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md](08_agentic_system/agent_infra/docs/openclaw-operator-deep-dive.md)
- [08_agentic_system/agent_infra/docs/openharness-deep-dive.md](08_agentic_system/agent_infra/docs/openharness-deep-dive.md)
- [08_agentic_system/agent_skills/pdf_translator/README.md](08_agentic_system/agent_skills/pdf_translator/README.md)
- [08_agentic_system/mcp/mcp_demo/.gitignore](08_agentic_system/mcp/mcp_demo/.gitignore)
- [08_agentic_system/mcp/mcp_demo/README.md](08_agentic_system/mcp/mcp_demo/README.md)
- [08_agentic_system/mcp/mcp_demo/parallel_search_client.py](08_agentic_system/mcp/mcp_demo/parallel_search_client.py)
- [08_agentic_system/mcp/mcp_demo/requirements-parallel.txt](08_agentic_system/mcp/mcp_demo/requirements-parallel.txt)
- [08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py](08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py)
- [08_agentic_system/memory/research/case-studies/claude-mem-system-analysis.md](08_agentic_system/memory/research/case-studies/claude-mem-system-analysis.md)
- [08_agentic_system/memory/research/theory/llm-agent-memory-survey.md](08_agentic_system/memory/research/theory/llm-agent-memory-survey.md)
- [08_agentic_system/multi_agent/multi_agent_system/README.md](08_agentic_system/multi_agent/multi_agent_system/README.md)

</details>



## Purpose and Scope
This section covers Model Context Protocol (MCP) infrastructure, runtime transport mechanics, autonomous client implementations (such as the Parallel Search client and its unit test suite), and the standardization of agent skills packaging via `SKILL.md` and domain-specific execution wrappers like `pdf_translator`.

Sources: `08_agentic_system/mcp/mcp_demo/README.md` [08_agentic_system/mcp/mcp_demo/README.md:1-50]

---

## 1. Model Context Protocol (MCP) Architecture and Transports

The Model Context Protocol establishes a standardized client-server communication channel decoupling large language models from external tools and data sources. The architecture supports three distinct transport topologies:

1. **Stdio Transport**: Local inter-process communication using standard input and output streams, ideal for local debugging and single-machine agent harnesses [08_agentic_system/mcp/mcp_demo/README.md:41-43] (`math_server.py`).
2. **SSE (Server-Sent Events) Transport**: HTTP-based event stream communication suited for cloud-native or remote multi-process deployments (`math_server2.py`) [08_agentic_system/mcp/mcp_demo/README.md:44-46].
3. **Streamable HTTP Transport**: Stateless, anonymous remote protocol interactions used by high-frequency retrieval modules (`parallel_search_client.py`) [08_agentic_system/mcp/mcp_demo/README.md:47-49].

### Diagram: MCP Protocol Mapping (Natural Language to Code Entities)

```mermaid
graph TD
    UserQuery[""NaturalLanguageUserPrompt""] --> LangChainAgent[""LangChain Agent Runtime""]
    LangChainAgent --> ClientSession[""ClientSession (mcp package)""]
    
    subgraph "Transport Layers"
        ClientSession --> StdioTransport[""stdio Transport (math_server.py)""]
        ClientSession --> SSETransport[""SSE Transport (math_server2.py)""]
        ClientSession --> StreamableHTTP[""Streamable HTTP (parallel_search_client.py)""]
    end
    
    StdioTransport --> ToolExec[""Tool Execution Context""]
    SSETransport --> ToolExec
    StreamableHTTP --> ToolExec
```

Sources: `08_agentic_system/mcp/mcp_demo/README.md` [08_agentic_system/mcp/mcp_demo/README.md:1-50]

---

## 2. Parallel Search Client Implementation

The `parallel_search_client.py` module interacts with hosted search endpoints (`https://search.parallel.ai/mcp`) via Streamable HTTP without requiring local API keys or model weights [08_agentic_system/mcp/mcp_demo/parallel_search_client.py:1-16].

### Key Functions and Control Flow

- `run_tool(name, arguments)`: Establishes a 90-second overall timeout context, initializes an `httpx.AsyncClient` with custom user agents, connects through `streamable_http_client()`, and binds to `ClientSession` [08_agentic_system/mcp/mcp_demo/parallel_search_client.py:18-30]. It iteratively discovers available tools handling pagination via `cursor` and invokes `session.call_tool()` [08_agentic_system/mcp/mcp_demo/parallel_search_client.py:31-49].
- `parse_args(argv)`: Implements CLI argument parsing for subcommands (`tools`, `search`, `fetch`), enforcing limits such as a maximum of 20 URLs per fetch request and session ID length bounds [08_agentic_system/mcp/mcp_demo/parallel_search_client.py:52-75].

### Diagram: Parallel Search Execution Flow

```mermaid
graph TD
    CLIInput[""parse_args()""] --> CommandRouter{{"Command Type"}}
    CommandRouter -->|tools| ListTools[""session.list_tools()""]
    CommandRouter -->|search| WebSearch[""session.call_tool('web_search', args)""]
    CommandRouter -->|fetch| WebFetch[""session.call_tool('web_fetch', args)""]
    
    ListTools --> OutputJSON[""Model Dump JSON Output""]
    WebSearch --> CheckError{{"result.isError"}}
    WebFetch --> CheckError
    
    CheckError -->|True| RaiseErr[""Raise RuntimeError""]
    CheckError -->|False| OutputJSON
```

Sources: `08_agentic_system/mcp/mcp_demo/parallel_search_client.py` [08_agentic_system/mcp/mcp_demo/parallel_search_client.py:1-106]

---

## 3. Robust Offline Testing of MCP Clients

The test suite in `tests/test_parallel_search_client.py` validates protocol compliance, error propagation, and anonymous request structures entirely offline using mock HTTP transports [08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py:1-12].

### Key Test Classes

- `ClientTests`: Inherits from `unittest.IsolatedAsyncioTestCase` and mocks `httpx.AsyncClient` with `httpx.MockTransport(respond)` [08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py:15-63]. It intercepts JSON-RPC payloads to verify `initialize`, `tools/list`, and `tools/call` method sequences without touching external networks.
- `ArgumentTests`: Validates CLI constraints, verifying that boundary violations on fetch counts, schema arguments, and session ID length throw `SystemExit` with exit code `2` [08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py:108-124].

Sources: `08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py` [08_agentic_system/mcp/mcp_demo/tests/test_parallel_search_client.py:1-127]

---

## 4. Agent Skills Packaging (`SKILL.md`, `pdf_translator`)

Agent skills extend base models with deterministic workflows, structured domain knowledge, and specialized tooling schemas. In modern agent infrastructures (such as OpenHarness and OpenClaw), skills are packaged using a declarative directory structure centered around `SKILL.md` [08_agentic_system/agent_infra/docs/openharness-deep-dive.md:183-191].

### Structure of a Skill Package

1. **`SKILL.md`**: Contains frontmatter metadata (name, description, required permissions) and Markdown-encoded execution rules that dictate how the agent should handle domain-specific workflows.
2. **Execution Scripts**: Auxiliary executables or translation pipelines (e.g., `pdf_translator`) bundled within the skill directory to perform heavy computation or parsing tasks outside the model's direct token loop.

### Diagram: Skill Invocation Mapping

```mermaid
graph LR
    UserIntent[""NaturalLanguageIntent""] --> AgentHarness[""OpenHarness Engine""]
    AgentHarness --> SkillIndex[""Skill Registry (SKILL.md)""]
    SkillIndex --> MatchCheck{{"Match Skill Context"}}
    MatchCheck -->|Found| LoadInstructions[""Inject Markdown Rules""]
    LoadInstructions --> ExecTool[""Run pdf_translator Pipeline""]
```

Sources: `08_agentic_system/agent_infra/docs/openharness-deep-dive.md` [08_agentic_system/agent_infra/docs/openharness-deep-dive.md:183-191], `08_agentic_system/agent_skills/pdf_translator/README.md` [08_agentic_system/agent_skills/pdf_translator/README.md:1-10]

---

# Page: RAG, Knowledge Graphs and Training

# RAG, Knowledge Graphs and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md](01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md)
- [05_model_training_and_fine_tuning/README.md](05_model_training_and_fine_tuning/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/README.md](05_model_training_and_fine_tuning/ai_ops_design/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md](05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md)
- [05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md](05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md)
- [05_model_training_and_fine_tuning/sft_example/README.md](05_model_training_and_fine_tuning/sft_example/README.md)
- [05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb](05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb)
- [05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md](05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md)
- [07_rag_and_tools/README.md](07_rag_and_tools/README.md)
- [07_rag_and_tools/graph_rag/README.md](07_rag_and_tools/graph_rag/README.md)
- [07_rag_and_tools/graph_rag/graph_rag_learning_guide.md](07_rag_and_tools/graph_rag/graph_rag_learning_guide.md)
- [07_rag_and_tools/knowledge_graph/README.md](07_rag_and_tools/knowledge_graph/README.md)
- [07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md](07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md)
- [07_rag_and_tools/pdf_tools/README.md](07_rag_and_tools/pdf_tools/README.md)
- [07_rag_and_tools/pdf_tools/marker_zh_cn.md](07_rag_and_tools/pdf_tools/marker_zh_cn.md)
- [07_rag_and_tools/pdf_tools/markitdown/README.md](07_rag_and_tools/pdf_tools/markitdown/README.md)
- [07_rag_and_tools/rag_basics/README.md](07_rag_and_tools/rag_basics/README.md)
- [07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md](07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md)
- [07_rag_and_tools/rag_basics/rag_comparison.md](07_rag_and_tools/rag_basics/rag_comparison.md)
- [07_rag_and_tools/synergized_llms_kgs/README.md](07_rag_and_tools/synergized_llms_kgs/README.md)
- [07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md](07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md)
- [07_rag_and_tools/synergized_llms_kgs/demo/README.md](07_rag_and_tools/synergized_llms_kgs/demo/README.md)

</details>



This page provides a high-level overview of retrieval-augmented generation (RAG) tooling, knowledge graph integrations, document parsing engines, model fine-tuning (SFT), and reinforcement learning (RL) alignment [07_rag_and_tools/README.md:1-44, 05_model_training_and_fine_tuning/README.md:1-32](). For detailed guides, code implementations, and execution pipelines, refer to the child pages linked below.

---

## 8.1 RAG Basics, GraphRAG and PDF Tooling

Retrieval-augmented generation bridges the gap between static model weights and external, dynamic domain knowledge. Effective RAG requires robust token chunking, accurate embedding model selection, structured knowledge graph representations (GraphRAG), and high-fidelity document parsing [07_rag_and_tools/README.md:1-37](). 

The ecosystem covers dense/sparse embedding comparisons, Neo4j-backed graph traversal for multi-hop reasoning, an end-to-end anti-fraud LLM+KG demo, and containerized document ingestion tools [07_rag_and_tools/README.md:1-37]().

Title: "RAG and Knowledge Graphs Natural Language to Code Mapping"
```mermaid
graph TD
    A["UserQuery"] --> B["EmbeddingSelection" "07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:1-35"]
    A --> C["GraphTraversal" "07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:1-35"]
    B --> D["MilvusQdrantANN"]
    C --> E["Neo4jDB" "07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:1-50"]
    E --> F["AntiFraudServer" "07_rag_and_tools/synergized_llms_kgs/demo/README.md:54-68"]
```

For comprehensive implementation details, benchmark tables, and hands-on notebooks, see [RAG Basics, GraphRAG and PDF Tooling](#8.1).

Sources:
- `07_rag_and_tools/README.md:1-37`
- `07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:1-35`
- `07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:1-35`
- `07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:1-50`
- `07_rag_and_tools/synergized_llms_kgs/demo/README.md:54-68`

---

## 8.2 Training, SFT and RL Alignment

Open-source foundation models require domain-specific post-training, supervised fine-tuning (SFT), and reinforcement learning (RL) alignment to perform reliably in enterprise production environments [05_model_training_and_fine_tuning/README.md:1-31](). 

This domain spans method guides for adapting models to specialized workloads (such as AIOps and Kubernetes diagnosis), fully executable fine-tuning notebooks using parameter-efficient techniques (LoRA/QLoRA), and systems-level considerations for training-rollout alignment to prevent policy drift between inference engines and training frameworks [05_model_training_and_fine_tuning/README.md:1-31]().

Title: "Model Training and Alignment Natural Language to Code Mapping"
```mermaid
graph TD
    A["BaseModelSelection"] --> B["AIOpsPostTraining" "05_model_training_and_fine_tuning/ai_ops_design/README.md:1-20"]
    B --> C["SFTNotebook" "05_model_training_and_fine_tuning/sft_example/README.md:1-40"]
    C --> D["PEFTLoRAConfig" "05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md:157-168"]
    D --> E["MilesTrainRolloutAlignment" "05_model_training_and_fine_tuning/README.md:29-32"]
```

For step-by-step code execution, benchmark generation frameworks, and numerical case studies, see [Training, SFT and RL Alignment](#8.2).

Sources:
- `05_model_training_and_fine_tuning/README.md:1-32`
- `05_model_training_and_fine_tuning/ai_ops_design/README.md:1-20`
- `05_model_training_and_fine_tuning/sft_example/README.md:1-40`
- `05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md:157-168`

---

# Page: RAG Basics, GraphRAG and PDF Tooling

# RAG Basics, GraphRAG and PDF Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [07_rag_and_tools/README.md](07_rag_and_tools/README.md)
- [07_rag_and_tools/graph_rag/README.md](07_rag_and_tools/graph_rag/README.md)
- [07_rag_and_tools/graph_rag/graph_rag_learning_guide.md](07_rag_and_tools/graph_rag/graph_rag_learning_guide.md)
- [07_rag_and_tools/knowledge_graph/README.md](07_rag_and_tools/knowledge_graph/README.md)
- [07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md](07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md)
- [07_rag_and_tools/pdf_tools/README.md](07_rag_and_tools/pdf_tools/README.md)
- [07_rag_and_tools/pdf_tools/marker_zh_cn.md](07_rag_and_tools/pdf_tools/marker_zh_cn.md)
- [07_rag_and_tools/pdf_tools/markitdown/README.md](07_rag_and_tools/pdf_tools/markitdown/README.md)
- [07_rag_and_tools/rag_basics/README.md](07_rag_and_tools/rag_basics/README.md)
- [07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md](07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md)
- [07_rag_and_tools/rag_basics/rag_comparison.md](07_rag_and_tools/rag_basics/rag_comparison.md)
- [07_rag_and_tools/synergized_llms_kgs/README.md](07_rag_and_tools/synergized_llms_kgs/README.md)
- [07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md](07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md)
- [07_rag_and_tools/synergized_llms_kgs/demo/README.md](07_rag_and_tools/synergized_llms_kgs/demo/README.md)

</details>



This page covers the retrieval-augmented generation (RAG) infrastructure, graph-driven retrieval architectures (GraphRAG), knowledge graph integration, and document intelligence parsing toolchains. It spans Chinese embedding model selection criteria, agentic RAG architectural taxonomies, Neo4j hands-on workflows, and an end-to-end anti-fraud system demonstrating LLM and knowledge graph synergy.

Sources: `07_rag_and_tools/README.md:1-44`()

---

## 1. Chinese Embedding Model Selection & RAG Comparison

Embedding models form the upper bound of RAG recall performance; semantic information lost during vectorization cannot be recovered by downstream reranking or prompt engineering.

### 1.1 Embedding Model Selection Dimensions and C-MTEB

When selecting embedding models for Chinese RAG systems, practitioners must evaluate three primary trade-offs: quality (`ndcg@10` / `recall@k`), cost (latency, VRAM footprint, TCO), and coverage (maximum sequence length, cross-lingual generalization). 

| Evaluation Dimension | Weight | Evaluation Criteria |
| :--- | :--- | :--- |
| **Chinese Adaptability** | 30% | C-MTEB aggregate scores, domain data coverage, tokenizer friendliness |
| **Semantic Expressiveness** | 30% | Vector dimensions, long-text handling, query-document asymmetry |
| **Open-Source Control** | 10% | Licensing terms, local hosting support, community momentum |
| **Inference Performance** | 15% | Single-card QPS, P99 latency, VRAM footprint |
| **Deployment Cost** | 10% | Hardware threshold, operational complexity, quantization/distillation support |
| **Ecosystem Maturity** | 5% | Serving framework compatibility, vector database integration, fine-tuning toolchains |

Sources: `07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:37-51`()

### 1.2 Mainstream Candidate Models

The codebase indexes several production-grade models with distinct structural advantages:

- **BGE Series (BAAI)**: Mainstream open-source benchmark (MIT License). `bge-large-zh-v1.5` (326M parameters, 1024 dimensions, 512 token limit) serves as the default production baseline, while `bge-m3` (568M parameters, 8192 token limit) supports dense, sparse, and multi-vector joint retrieval.
- **Qwen3-Embedding (Alibaba)**: Apache 2.0 licensed family spanning 0.6B, 4B, and 8B parameter variants. Supports Matryoshka Representation Learning (MRL) and excels in multilingual and long-context (up to 32K tokens) retrieval tasks.
- **Conan-Embedding (Tencent BAC)**: High-performing model on the C-MTEB retrieval leaderboard trained via hard negative mining. Note that its current license is **CC BY-NC 4.0 (Non-Commercial)**, restricting production deployments.
- **gte-Qwen2**: Transformer-based embedders built on Qwen2 base models, offering strong semantic comprehension for complex legal and medical text.

Sources: `07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:81-122`()

### 1.3 Agentic RAG Architectural Taxonomies

To overcome static limitations in Naive RAG, agentic RAG architectures incorporate planning, reflection, and multi-agent coordination.

```mermaid
graph TD
    A["UserQuery"] --> B["RouterAgent"]
    B --> C["DenseVectorSearch"]
    B --> D["SparseBM25Search"]
    B --> E["GraphTraversal"]
    C --> F["ReciprocalRankFusion"]
    D --> F
    E --> F
    F --> G["CorrectiveCriticModule"]
    G -->|Valid| H["ResponseSynthesis"]
    G -->|Invalid| B
```
*Diagram: Agentic RAG routing and corrective feedback loop.*

Sources: `07_rag_and_tools/rag_basics/rag_comparison.md:1-16`()

---

## 2. GraphRAG Implementation & Neo4j Hands-On Guide

Traditional vector RAG struggles with multi-hop reasoning, numerical/temporal constraints, and structured schema alignment. GraphRAG addresses this by transforming unstructured text into structured knowledge graphs, allowing LLMs to traverse explicit relational paths.

### 2.1 Text2Graph Extraction Pipeline

Unstructured documents are segmented into chunks and processed by large language models to extract explicit entities and relationships.

```mermaid
graph LR
    A["UnstructuredDocument"] --> B["TextChunking"]
    B --> C["LLMGraphTransformer"]
    C --> D["EntityExtraction"]
    D --> E["Neo4jGraphDatabase"]
```
*Diagram: Text2Graph extraction dataflow.*

Sources: `07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:116-126`()

### 2.2 Neo4j Environment Setup and Data Loading

The repository provides containerized deployment and automated ingestion scripts for Neo4j. The database is initialized via Docker with APOC plugins enabled.

```bash
# Start Neo4j container with APOC plugin enabled
docker run \
    --name neo4j-graphrag \
    -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/password \
    -e NEO4J_PLUGINS='["apoc"]' \
    neo4j:5.18.0
```

To ingest anti-fraud scenario CSV datasets (`customers.csv`, `accounts.csv`, `device_logs.csv`, `transactions.csv`), unique constraints and indexes are established before bulk loading:

```cypher
CREATE CONSTRAINT customer_id_unique IF NOT EXISTS FOR (c:Customer) REQUIRE c.cust_id IS UNIQUE;
CREATE CONSTRAINT account_id_unique IF NOT EXISTS FOR (a:Account) REQUIRE a.account_id IS UNIQUE;
CREATE INDEX device_fp_idx IF NOT EXISTS FOR (d:Device) ON (d.device_fp);
CREATE INDEX ip_addr_idx IF NOT EXISTS FOR (ip:IPAddress) ON (ip.ip_addr);

LOAD CSV WITH HEADERS FROM 'file:///customers.csv' AS row
MERGE (c:Customer {cust_id: row.cust_id})
SET c.name = row.name;
```

Sources: `07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:55-65`(), `07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:53-63`()

Sources for Section 2: `07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:1-248`(), `07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:1-215`()

---

## 3. LLM + KG Synergy: Anti-Fraud System Design & Demo Implementation

The repository implements a complete end-to-end banking anti-fraud system combining deterministic graph rule engines with large language model semantic interpretation.

### 3.1 Dual Enhancement Architecture

1. **LLM-Augmented KG (Construction Phase)**: Extracts entities and implicit relations from unstructured chat logs, device telemetry, and application installation lists to mitigate sparse initial data.
2. **KG-Augmented LLM (Inference Phase)**: Retrieves verified structural subgraphs around suspicious accounts and injects them as bounded context into the LLM prompt, grounding model reasoning and eliminating hallucinations.

Sources: `07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md:46-60`()

### 3.2 Knowledge Graph Schema Definition

The anti-fraud schema is organized into four hierarchical layers:

| Layer | Entity Label | Key Properties | Description |
| :--- | :--- | :--- | :--- |
| **Subject** | `Customer` | `cust_id`, `name`, `risk_level` | Human or corporate customer profile |
| **Asset** | `Account` | `account_id`, `status`, `balance`, `open_date` | Financial holding and transaction nodes |
| **Environment** | `Device` | `device_fp`, `is_emulator`, `os_ver` | Device fingerprint and hardware flags |
| **Environment** | `IPAddress` | `ip_addr`, `region`, `isp` | Network access point indicators |
| **Action** | `Transaction` | `txn_id`, `amount`, `timestamp`, `memo` | Directed financial transfer edges |

Sources: `07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md:65-84`()

### 3.3 End-to-End System Code Entity Bridge

The following diagram maps the logical anti-fraud workflow to concrete code entities, files, and functions within the codebase:

```mermaid
graph TD
    A["SyntheticDataGeneration"] -->|"Calls generate_data.py"| B["CSVDatasetFiles"]
    B -->|"Loaded via load_to_neo4j.py"| C["Neo4jDatabaseContainer"]
    D["FastAPIServerRoute /agent/verdict_llm"] -->|"Invokes server.py"| E["RuleEngineEvaluator verdict.py"]
    E -->|"Extracts Subgraph"| C
    E -->|"Queries LLMAdapter llm_client.py"| F["MoonshotLLMEndpoint"]
    F --> G["StructuredAuditVerdictJSON"]
```
*Diagram: Anti-fraud system mapping to code execution paths.*

Sources: `07_rag_and_tools/synergized_llms_kgs/demo/README.md:1-257`()

Sources for Section 3: `07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md:1-173`(), `07_rag_and_tools/synergized_llms_kgs/demo/README.md:1-257`()

---

## 4. Document Intelligence & PDF Parsing Toolchain

Garbage-in, garbage-out applies directly to RAG pipelines; parsing complex PDFs containing multi-column layouts, mathematical formulas, and tables determines retrieval ceiling limits.

### 4.1 Marker Layout Detection Pipeline

`Marker` converts PDF, EPUB, and MOBI documents into clean Markdown utilizing a six-stage artificial intelligence pipeline:

```mermaid
graph LR
    A["InputDocumentPDF"] --> B["PyMuPDFPreparation"]
    B --> C["OCRMyPDFTextExtraction"]
    C --> D["LayoutLMv3Segmenter"]
    D --> E["ColumnSortDetector"]
    E --> F["NougatFormulaTranslator"]
    F --> G["T5PostProcessor"]
    G --> H["CleanMarkdownOutput"]
```
*Diagram: Marker document AI pipeline.*

Sources: `07_rag_and_tools/pdf_tools/marker_zh_cn.md:35-52`()

### 4.2 PDF Parsing Tool Comparison

| Tool | Primary Strengths | Underlying Models / Engines |
| :--- | :--- | :--- |
| **MinerU** | Excellent Chinese support, formula/table extraction | OpenDataLab layout models, PaddleOCR |
| **Marker** | High-speed English academic paper processing, 10x faster than nougat | LayoutLMv3, Nougat, T5, PyMuPDF |
| **MarkItDown** | Microsoft universal document converter (Office, audio transcription, OCR) | Modular format parsers |

Sources: `07_rag_and_tools/README.md:30-37`(), `07_rag_and_tools/pdf_tools/marker_zh_cn.md:15-34`()

Sources for Section 4: `07_rag_and_tools/pdf_tools/marker_zh_cn.md:1-218`(), `07_rag_and_tools/README.md:30-37`()

---

# Page: Training, SFT and RL Alignment

# Training, SFT and RL Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md](01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md)
- [05_model_training_and_fine_tuning/README.md](05_model_training_and_fine_tuning/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/README.md](05_model_training_and_fine_tuning/ai_ops_design/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md](05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md)
- [05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md](05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md)
- [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md](05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md)
- [05_model_training_and_fine_tuning/sft_example/README.md](05_model_training_and_fine_tuning/sft_example/README.md)
- [05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb](05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb)
- [05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md](05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md)
- [06_llm_theory_and_fundamentals/README.md](06_llm_theory_and_fundamentals/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md](06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md](06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md)
- [09_inference_system/agent_serving/agent-workload-serving.md](09_inference_system/agent_serving/agent-workload-serving.md)
- [09_inference_system/deployment/b300-deployment-and-kv-cache.md](09_inference_system/deployment/b300-deployment-and-kv-cache.md)
- [09_inference_system/hbf-vs-hbm.md](09_inference_system/hbf-vs-hbm.md)
- [09_inference_system/kv_compression/01-post-kv-cache-era.md](09_inference_system/kv_compression/01-post-kv-cache-era.md)

</details>



## Purpose and Scope

This wiki page documents the post-training, Supervised Fine-Tuning (SFT), and Reinforcement Learning (RL) alignment infrastructure maintained in the repository. It bridges base model adaptation with domain-specific execution, covering three major pillars:
1. **SFT Practical Implementation**: Instruction tuning pipelines, PEFT/LoRA parameter configurations, and domain-adapted workflows (e.g., Qwen2-1.5B-Instruct) [05_model_training_and_fine_tuning/sft_example/README.md:1-40]().
2. **AIOps Post-Training and Benchmark Generation Framework**: Methodologies for adapting base models to Kubernetes and IT operations tasks, multi-dimensional capability evaluation frameworks, and automated test-case generation pipelines [05_model_training_and_fine_tuning/ai_ops_design/README.md:1-26]().
3. **RL Training and Rollout Alignment (Miles)**: Resolving precision drift, log-probability divergence, and structural routing discrepancies between SGLang inference rollout engines and training engines (Megatron-LM/FSDP) using true on-policy execution and expert replay [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:7-161]().

---

## 1. Supervised Fine-Tuning (SFT) Practice and Domain Adaptation

General-purpose base models lack domain-specific terminology, formatting constraints, and tool-invocation skills. SFT bridges this gap by aligning instruction responses with human expectations or specialized data schemas.

### 1.1 Training Pipeline Stages and SFT Placement

SFT sits between unsupervised pre-training and reinforcement learning (RLHF), operating on moderately sized curated datasets (10⁴–10⁵ samples) over hours or days [05_model_training_and_fine_tuning/README.md:1-31]().

```mermaid
graph TD
    A["Pre-training"] -->|TB-Scale-Unannotated| B["Supervised-Fine-Tuning"]
    B -->|10_to_10_samples| C["RL-Alignment"]
    C -->|Human-Feedback| D["Production-Deployment"]
    
    subgraph "SFT Implementation Scope"
        B1["DataPreparation"] --> B2["ModelSelection"]
        B2 --> B3["PEFT_LoRA_Config"]
        B3 --> B4["SwanLabMonitoring"]
    end
    
    B --> B1
    B4 --> C
```
*Sources: [05_model_training_and_fine_tuning/README.md:1-31](), [05_model_training_and_fine_tuning/sft_example/README.md:1-60]()*

### 1.2 Qwen2 Instruction Fine-Tuning Architecture

The reference SFT pipeline implements instruction tuning on `Qwen2-1.5B-Instruct` using PEFT (LoRA) and ModelScope datasets (`zh_cls_fudan-news`), monitored via SwanLab [05_model_training_and_fine_tuning/sft_example/README.md:1-40]().

- **Data Preprocessing**: Formats raw text into `instruction`, `input`, and `output` tuples [05_model_training_and_fine_tuning/sft_example/README.md:34]().
- **Parameter-Efficient Fine-Tuning**: Configures LoRA adapters over target attention and MLP projections to operate within single-card consumer/mid-tier GPU constraints (~10 GB VRAM) [05_model_training_and_fine_tuning/sft_example/README.md:9]().
- **Visualization & Verification**: Tracks loss and learning rate curves in real-time through SwanLab before performing inference validation against base model outputs [05_model_training_and_fine_tuning/sft_example/README.md:34-39]().

*Sources: [05_model_training_and_fine_tuning/sft_example/README.md:1-40]()*

---

## 2. AIOps Post-Training and Automated Benchmark Generation Framework

Transforming general models into AIOps domain experts requires structured post-training frameworks, comprehensive evaluation suites, and scalable benchmark generation pipelines [05_model_training_and_fine_tuning/ai_ops_design/README.md:1-26]().

### 2.1 The Training-Evaluation-Generation Feedback Loop

The AIOps framework establishes a continuous refinement cycle spanning post-training methodology, multi-dimensional evaluation, and automated prompt-driven benchmark generation [05_model_training_and_fine_tuning/ai_ops_design/README.md:1-26]().

```mermaid
graph TD
    A["AIOpsPostTraining"] -->|7-Core-Capabilities| B["ModelEvaluationFramework"]
    B -->|7-Component-Dimensions| C["BenchmarkGenerationPipeline"]
    C -->|Prompt-Templates| D["GeneratedTestCases"]
    D -->|Hard-Examples| A
    
    subgraph "Core Entity Mapping"
        A1["aiops_post_training.md"] --> A
        B1["kubernetes_model_evaluation_framework.md"] --> B
        C1["kubernetes_aiops_benchmark_generation_framework.md"] --> C
    end
```
*Sources: [05_model_training_and_fine_tuning/ai_ops_design/README.md:1-26]()*

### 2.2 Core Capabilities and Evaluation Dimensions

- **Post-Training Target Capabilities**: Focuses on seven core operational domains: alert comprehension, root cause analysis (RCA), log parsing, metric anomaly detection, runbook execution, multi-step tool invocation, and safety guardrails [05_model_training_and_fine_tuning/ai_ops_design/README.md:11]().
- **Evaluation Framework (Three-in-One)**: Combines knowledge verification, reasoning assessment, and scenario testing across seven Kubernetes infrastructure dimensions (Control Plane, Pod/Container, Node components, Network, Storage, Automation/Tools, Security/Compliance) [05_model_training_and_fine_tuning/ai_ops_design/README.md:15]().
- **Benchmark Generation**: Employs high-capability generators (GPT-5, DeepSeek) governed by a 5-layer prompt engineering specification (**System, Role, Task, Output Format, Quality Requirements**) to produce realistic YAML configurations, `kubectl describe` outputs, and container logs at scale [05_model_training_and_fine_tuning/ai_ops_design/README.md:19]().

*Sources: [05_model_training_and_fine_tuning/ai_ops_design/README.md:1-26]()*

---

## 3. RL Alignment and True On-Policy Mode: The Miles Architecture

In Reinforcement Learning post-training for large language models, rollouts are generated by inference engines (e.g., SGLang) while gradients are computed by training frameworks (e.g., Megatron-LM or FSDP) [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:1-30](). Numerical and structural discrepancies between these systems cause log-probability drift, leading to policy gradient distortion [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:7-14]().

### 3.1 Sources of Divergence

1. **Precision Paths**: Training typically runs in `BF16` while serving may utilize `FP8` or `FP4`, compounding per-layer numerical discrepancies into divergent log-probabilities [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:27-29]().
2. **Kernel Implementation**: Variances in FlashAttention backends or GEMM instruction selectors between prefill and decode passes break bitwise equivalence [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:30-32]().
3. **Batch-Variant Reductions**: Floating-point addition is non-associative; dynamic batch compositions alter reduction orders [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:32-34]().
4. **MoE Routing Discrepancies**: Top-k gating tie-breaking can route tokens to different Mixture of Experts (MoE) pathways across inference and training engines [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:34-36]().

*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:1-36]()*

### 3.2 Route One: Bitwise True On-Policy Mode (`--true-on-policy-mode`)

The Miles framework implements a strict "true on-policy" execution path that enforces bitwise equal log-probabilities between SGLang rollouts and training forward passes [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:40-47]().

```mermaid
graph TD
    A["SGLangRolloutEngine"] -->|GenerateTokens| B["FlashAttention3Backend"]
    B -->|BitwiseEqualLogProbs| C["FSDPTrainerEngine"]
    C -->|LossHubLosses| D["TrueOnPolicyAssertion"]
    
    subgraph "Code Entities in Miles"
        E["miles/true_on_policy/schema.py"] -->|DefinesContract| B
        F["miles/backends/training_utils/loss_hub/losses.py"] -->|AssertsZeroDiff| D
        G["miles/backends/megatron_utils/arguments.py"] -->|EnforcesFSDPConstraint| C
    end
```
*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:40-99]()*

- **Enforcement Mechanisms**: Both sides leverage FlashAttention 3, batch-invariant operators, deterministic cuBLAS/NCCL settings, and single-pass prefill scoring [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:47-55]().
- **CI Assertions**: The training loop monitors `train/train_rollout_logprob_abs_diff` and evaluates strict equality in CI tests using Python's `==` operator without tolerance [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:56-65]():

```python
# miles/backends/training_utils/log_utils.py:267-302
if args.ci_test and args.true_on_policy_mode and not args.ci_disable_logprobs_checker:
    assert log_dict["log_probs"] == log_dict["rollout_log_probs"], (
        f"CI check failed: true_on_policy_mode is enabled, but log_probs ...")
```
*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:56-65]()*

- **Structural Constraints**: Due to backend dependencies, true on-policy mode currently requires the FSDP training backend (`--train-backend fsdp`) and registered model families such as `QWEN3_DENSE_TRUE_ON_POLICY_V1_SCHEMA` (`miles/true_on_policy/schema.py:26-34`) [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:71-99]().

*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:40-100]()*

### 3.3 Route Two: Unified Quantization Contracts

When bitwise equivalence is infeasible at scale, Miles enforces unified low-precision quantification contracts across checkpoint conversion, trainer forward passes, SGLang rollouts, and online weight exports [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:101-115]().

| Quantization Format | Block Layout | Target Hardware | Maturity |
| :--- | :--- | :--- | :--- |
| **FP8 Block-wise** (DeepSeek style) | 128×128, FP32 scale | Hopper + Blackwell | Production |
| **MXFP8** | 1×32, UE8M0 scale | Blackwell only | Beta |
| **NVFP4 (E2M1)** | 1×16, Two-stage scale (FP8 + FP32) | Blackwell only | Beta |

*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:105-112]()*

- **Quantizer Alignment**: FlashInfer (inference) and TransformerEngine (training) quantizers align to identical bit-level specifications [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:113-116]().
- **Fast-Math Disablement**: Inference-side fast math optimizations are disabled (`FLASHINFER_DISABLE_FP4_QUANT_FAST_MATH=1`) to preserve training-side numerical agreement [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:116-119]().

*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:101-128]()*

### 3.4 Route Three: Structural and Numerical Remediation (R3 & TIS)

In scenarios where numerical discrepancies or routing mismatches cannot be eliminated entirely, Miles applies structural replay and numerical correction [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:129-161]().

- **R3 Expert Routing Replay (`--use-rollout-routing-replay`)**: SGLang records selected MoE experts during rollout (`enable_return_routed_experts` in `miles/backends/sglang_utils/sglang_engine.py:133-136`). The training forward pass consumes these indices via a dual-cursor replay buffer (`miles/utils/replay_base.py:28-41`) to bypass stochastic top-k gating divergence [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:135-152]().
- **Truncated Importance Sampling (TIS)**: Residual numerical deviations that escape structural replay are compensated using truncated importance sampling ratios to bound policy gradient variance [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:153-161]().

*Sources: [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md:129-161]()*

---

# Page: AI-Native Engineering, Courses and Misc

# AI-Native Engineering, Courses and Misc

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10_ai_related_course/README.md](10_ai_related_course/README.md)
- [11_ai_native_everything/README.md](11_ai_native_everything/README.md)
- [11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png](11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png)
- [11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png](11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png)
- [11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png](11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png)
- [11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png](11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png)
- [11_ai_native_everything/vibe_coding/assets/review-05-self-review.png](11_ai_native_everything/vibe_coding/assets/review-05-self-review.png)
- [11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png](11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png)
- [11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md](11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md)
- [99_misc/README.md](99_misc/README.md)
- [99_misc/book-recommendations.md](99_misc/book-recommendations.md)
- [99_misc/v4-release/article.md](99_misc/v4-release/article.md)
- [99_misc/v4-release/img/kvpool-three-states.png](99_misc/v4-release/img/kvpool-three-states.png)
- [99_misc/v4-release/img/repo-portal.png](99_misc/v4-release/img/repo-portal.png)
- [99_misc/v4-release/img/star-history.png](99_misc/v4-release/img/star-history.png)

</details>



## Purpose and Scope

This page serves as the parent overview for AI-native engineering practice materials, teaching courses, and miscellaneous resources within the `AI-fundamentals` knowledge base. It covers the transition of AI from theoretical models to software development workflows, enterprise deployment practices, educational curricula, and repository release artifacts. 

For deep technical dives, comprehensive analyses, and hands-on guides, refer to the child sections linked throughout this page.

Sources: `11_ai_native_everything/README.md:1-6`, `10_ai_related_course/README.md:1-5`, `99_misc/README.md:1-4` [11_ai_native_everything/README.md:1-6](), [10_ai_related_course/README.md:1-5](), [99_misc/README.md:1-4]()

---

## 9.1 Vibe Coding and AI Code Review

AI-native engineering establishes a structured approach to human-AI collaboration across personal workflows, team DevOps processes, and application architectures [11_ai_native_everything/README.md:9-62](). Rather than applying LLMs indiscriminately, the framework introduces the **cost pyramid** (Tool vs. Skill vs. Agent) and mandates that decision-making, risk assumption, and deployment ownership remain with human engineers [11_ai_native_everything/README.md:3-37](). Code review for AI-generated code addresses failure modes such as self-review bias and the negation blindspot through a rigorous three-gates model (mechanical gates, workflow gates, and multi-agent builder-critic pipelines) [11_ai_native_everything/README.md:97-101]().

For details, see [Vibe Coding and AI Code Review](#9.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent & Constraints"] --> VibeCoding["Vibe Coding Session"]
        PeerReview["AI Code Review Request"] --> ThreeGates["Three-Gates Model"]
    end

    subgraph "CodeEntitySpace"
        VibeCoding --> ToolLayer["Tools & MCP Handlers"]
        VibeCoding --> SkillLayer["Skills & SOPs"]
        VibeCoding --> AgentLayer["Agent Runtime"]
        ThreeGates --> MechanicalGate["lint & AST Scripts"]
        ThreeGates --> FlowGate["Self-Review Checklist"]
        ThreeGates --> MultiAgentGate["Builder-Critic Validation"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping AI-Native workflow intents to execution layers and validation gates.*

Sources: `11_ai_native_everything/README.md:1-101` [11_ai_native_everything/README.md:1-101]()

---

## 9.2 Forward Deployed Engineer (FDE)

As foundation models become commoditized, the primary bottleneck shifts to embedding these models into real-world business workflows [11_ai_native_everything/README.md:85-93](). The Forward Deployed Engineer (FDE) role bridges the gap between technology providers and customer business operations, utilizing semantic layers, connectors, and customized skills [11_ai_native_everything/README.md:87-90](). Analysis of 100 enterprise AI landing cases reveals crucial patterns in technical constraint management, cost-benefit accounting, and operational execution [11_ai_native_everything/README.md:92]().

For details, see [Forward Deployed Engineer (FDE)](#9.2).

Sources: `11_ai_native_everything/README.md:85-93` [11_ai_native_everything/README.md:85-93]()

---

## 9.3 Courses: AI Infra, Trae and Multi-Agent Training

The repository provides structured educational curricula covering foundational AI infrastructure, intelligent IDE utilization, and multi-agent development [10_ai_related_course/README.md:1-12](). Key materials include the **Token Factory** lecture series analyzing cost reduction levers across model architectures, hardware, serving engines, and infrastructure [10_ai_related_course/README.md:10-28](); the Trae five-stage programming course [10_ai_related_course/README.md:39-47](); and multi-agent systems training leveraging `LangGraph` and `LangSmith` [10_ai_related_course/README.md:33-38]().

For details, see [Courses: AI Infra, Trae and Multi-Agent Training](#9.3).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CourseCurriculum["Curriculum Objectives"] --> AIInfra["Token Factory Lecture"]
        CourseCurriculum --> TraeCourse["Trae Programming Course"]
        CourseCurriculum --> AgentTraining["Multi-Agent System Training"]
    end

    subgraph "CodeEntitySpace"
        AIInfra --> InfraScript["ai_infra_lecture/入门级/README.md"]
        TraeCourse --> TraeReadme["trae/README.md"]
        AgentTraining --> MultiAgentPath["multi_agent_system/multi_agent_training/README.md"]
        AgentTraining --> LangGraphEngine["LangGraph Workflow Modules"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Curriculum design linking high-level course topics to repository directories and execution modules.*

Sources: `10_ai_related_course/README.md:1-54` [10_ai_related_course/README.md:1-53]()

---

## 9.4 LLM Programming and Misc Resources

The miscellaneous and programming section captures cross-cutting resources, version release logs, and curated literature maps [99_misc/README.md:1-9](). This includes the v4.0 release documentation detailing repository-wide refactoring statistics and architectural evolution [99_misc/v4-release/article.md:1-52](), book recommendations spanning hardware to agent systems [99_misc/README.md:6](), local deployment walkthroughs for models like DeepSeek-R1 [99_misc/README.md:7](), and `Token Factory` talk materials [99_misc/README.md:9]().

For details, see [LLM Programming and Misc Resources](#9.4).

Sources: `99_misc/README.md:1-10`, `99_misc/v4-release/article.md:1-53` [99_misc/README.md:1-9](), [99_misc/v4-release/article.md:1-52]()

---

# Page: Vibe Coding and AI Code Review

# Vibe Coding and AI Code Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11_ai_native_everything/README.md](11_ai_native_everything/README.md)
- [11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png](11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png)
- [11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png](11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png)
- [11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png](11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png)
- [11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png](11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png)
- [11_ai_native_everything/vibe_coding/assets/review-05-self-review.png](11_ai_native_everything/vibe_coding/assets/review-05-self-review.png)
- [11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png](11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png)
- [11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md](11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md)

</details>



## Purpose and Scope
This document covers Section 9.1 of the AI-fundamentals knowledge base, focusing on the intersection of personal AI-native engineering ("Vibe Coding") and rigorous code validation. As generative AI reduces code authoring costs to near zero, human and machine verification shifts from a bottleneck to a critical quality gate. This page details the foundational three-layer framework of AI-native engineering, the mechanics of the three-gates AI code review model, and deep analyses of builder-critic dynamics, negation blindspots, and deterministic review pipelines.

Sources: `11_ai_native_everything/README.md:1-6`, `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:1-11`

---

## 1. AI-Native Overview and the Vibe Coding Paradigm

"AI Native" moves beyond merely embedding a Large Language Model into existing software; it establishes a collaborative engineering model where the human operator defines intent, constraints, and contracts, while autonomous components handle drafting and validation `[11_ai_native_everything/README.md:1-18]()`. 

### The Three-Layer Framework
1. **Vibe Coding (Personal)**: AI acts as a primary collaborator, turning developer intent and contracts into code drafts and automated checks `[11_ai_native_everything/README.md:12-18]()`.
2. **AI Native DevOps (Team)**: Spanning an 8-stage lifecycle (vision, prototyping, domain modeling, OpenSpec specification, implementation/testing, quality acceptance, deployment, evolution) `[11_ai_native_everything/README.md:39-44]()`.
3. **AI Native Application Architecture**: Grouping system capabilities into clear hierarchical tiers `[11_ai_native_everything/README.md:52-56]`.

### The Cost Pyramid & Core Concepts
Engineering decisions across all layers are governed by the **Cost Pyramid**:
- **Tool**: Lowest cost, deterministic I/O, zero hallucination risk `[11_ai_native_everything/README.md:29-37]()`.
- **Skill**: Medium cost, fixed-flow orchestration, minimizing LLM invocation overhead `[11_ai_native_everything/README.md:29-37]()`.
- **Agent**: Highest cost, autonomous reasoning loops, high token cost and hallucination risk `[11_ai_native_everything/README.md:29-37]()`.

Core architectural principle: **Whenever a deterministic Tool can satisfy a requirement, do not invoke an Agent** `[11_ai_native_everything/README.md:37-37]()`.

Sources: `11_ai_native_everything/README.md:9-62`

---

## 2. The Code Review Bottleneck: Signal Distortion and METR Findings

With code generation speeds outstripping human reading capacity, code review becomes the primary engineering bottleneck (often termed "diff tax") `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:13-24]()`. Controlled studies highlight deep perception gaps:

* **The METR Study**: In a controlled trial by independent research organization METR, 16 senior open-source developers tackled 246 tasks. Developers using AI tools believed their efficiency improved by **+20%**, whereas actual measured completion time was **slower by −19%** `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:5-11]()`. 

### Three Distorted Signals in Code Review
1. **Self-Evaluation Distortion (Sunk-Cost Bias)**: An AI model or human reviewing their own code shares contextual blindspots and suffers from sunk-cost attachment to generated output `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:27-30]()`.
2. **Structural Blindspots (The Negation Blindspot)**: LLM-as-a-judge models exhibit systemic biases, notably the **negation blindspot** where compliance constraints formulated as negative rules (e.g., *"Do not query databases directly inside handlers"*) experience significantly higher omission rates than positive rules `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:31-33]()`.
3. **Secondary Statistical Pollution**: Unverified anecdotes (e.g., unverified corporate claims regarding bug omission rates) can skew review pipeline designs if adopted without empirical validation `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:34-36]()`.

Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:5-38`, `11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png`

---

## 3. The Three-Gates AI Code Review Model

To counter signal distortion, robust review architectures enforce a strict **Three-Gates Model** that sequences checks from zero-cost deterministic scripts to isolated multi-agent evaluation `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:37-97]()`.

### Diagram: Three-Gates Code Review Pipeline
```mermaid
graph TD
    A["RawAICommit"] --> B["Gate1MechanicalGate"]
    B -->|"Pass Lint/Ast"| C["Gate2ProcessGate"]
    B -->|"Fail"| X1["RejectCommit"]
    C -->|"Pass 6-Step Review"| D["Gate3MultiAgentGate"]
    C -->|"Fail"| X2["ReturnToBuilder"]
    D -->|"Builder-Critic Pass"| E["MergeToMain"]
    D -->|"Violation Found"| X3["PatchRequired"]

    subgraph "Code Entity Space & Tooling"
    B --> F["hooks/stop_hook.py"]
    B --> G["linters/import_validator.py"]
    C --> H["skills/self_review_skill.md"]
    D --> I["OpenCodeReview/engine.py"]
    end
```
Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:39-97`, `11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png`

### Gate 1: Mechanical Gate (Deterministic Verification)
* **Principle**: *What can be judged by a machine must never be judged by an LLM* `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:39-43]()`.
* **Implementation**: Integrated into environment stop hooks (e.g., Claude Code `Stop` hooks executing syntax checkers, AST parsing, type checks, and import validators) `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:44-51]()`.
* **Role in Negation Blindspots**: Negative architectural constraints are transformed from natural language prompt instructions into deterministic lint rules or architecture tests (`import_validator.py`), converting probabilistic failures into deterministic assertions `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:49-51]()`.

Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:39-51`, `11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png`

### Gate 2: Process Gate (The Six-Step Self-Review Protocol)
For problems requiring semantic evaluation, a disciplined procedural workflow is executed prior to submission:
1. **Scope Bounding**: Limit review scope strictly to changes surfaced by `git status` `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:60-62]()`.
2. **Exhaustive Diff Reading**: Inspect full diffs without sampling `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:63-64]()`.
3. **Mechanical Pre-Check**: Run deterministic validation scripts `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gate.md:65-66]()`.
4. **Failure Family Traversal**: Methodically check distinct defect classes (assertion criteria, silent failures, exception swallowing, interface consistency) `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:67-68]()`.
5. **Empirical Verification**: Verify every assumption via minimal test experiments rather than speculation `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:69-70]()`.
6. **Ternary Conclusion**: Categorize findings strictly as Resolved, Pending, or Invalid `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:71-72]()`.

Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:52-76`, `11_ai_native_everything/vibe_coding/assets/review-05-self-review.png`

### Gate 3: Multi-Agent Gate (Builder-Critic Separation)
* **Context Swap**: Reviewers operate in an isolated execution session, receiving only the formal specification and the `git diff` while stripping away the builder agent's reasoning chains and self-justifications `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:83-86]()`.
* **Role Separation**: The Critic agent outputs either `PASS` or a structured violation list with impact analyses and remediation paths, without directly modifying code `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:87-88]()`.
* **Multi-Lane Orchestration**: Multiple specialized review agents (checking logic errors, API misuse, concurrency safety) run in parallel, with a synthesis layer deduplicating findings `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:89-91]()`.

Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:77-100`, `11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png`

---

## 4. Builder-Critic, Negation Blindspot, and Code-Entity Integration

### Diagram: Natural Language Space to Code Entity Space Integration
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Do not call DB in handlers'"]
        NL2["'Builder-Critic separation'"]
    end

    subgraph "Code Entity Space"
        CE1["linters/import_validator.py"] --> CE2["pytest architecture_test.py"]
        CE3["OpenCodeReview/engine.py"] --> CE4["OpenCodeReview/reflection.py"]
    end

    NL1 -->|"Encoded as Lint Rule"| CE1
    NL2 -->|"Executed via Session Isolation"| CE3
```
Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:49-51`, `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:95-97`

### Information Boundaries and Independent Reflection
To prevent LLM review non-determinism and contextual hallucination, code review frameworks such as `OpenCodeReview` apply bounded exploration and independent reflection stages `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:95-97]()`. 

* **Context Isolation**: `reflection.py` ensures that the verification module only evaluates the `git diff` against explicit comments without receiving full repository roaming permissions, preventing false positives caused by unchecked contextual expansion `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:96-97]()`.
* **Fail-Open Policy**: Review reflection stages operate on a fail-open design, where reflection model invocation errors preserve existing review comments to maintain high recall `[11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:97-97]()`.

Sources: `11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md:93-100`, `11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png`

---

# Page: Forward Deployed Engineer (FDE)

# Forward Deployed Engineer (FDE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11_ai_native_everything/fde/assets/fde-01-industries.png](11_ai_native_everything/fde/assets/fde-01-industries.png)
- [11_ai_native_everything/fde/assets/fde-02-tech.png](11_ai_native_everything/fde/assets/fde-02-tech.png)
- [11_ai_native_everything/fde/fde-100-cases-analysis.md](11_ai_native_everything/fde/fde-100-cases-analysis.md)
- [11_ai_native_everything/fde/fde-ai-landing-guide.md](11_ai_native_everything/fde/fde-ai-landing-guide.md)
- [11_ai_native_everything/fde/forward-deployed-engineer.md](11_ai_native_everything/fde/forward-deployed-engineer.md)
- [11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md](11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md)
- [11_ai_native_everything/fde/references/02-范冰-FDE开源手册.md](11_ai_native_everything/fde/references/02-范冰-FDE开源手册.md)
- [11_ai_native_everything/fde/references/03-Jove-北美AI-Agent公司一线实录.md](11_ai_native_everything/fde/references/03-Jove-北美AI-Agent公司一线实录.md)

</details>



## Purpose and Scope
This page serves as a comprehensive technical and operational guide to the **Forward Deployed Engineer (FDE)** role model, case analyses from 100 enterprise implementations, the AI landing guide methodology, and key insights synthesized from major industry reports (such as Tencent Research Institute and Palantir practices) `[11_ai_native_everything/fde/forward-deployed-engineer.md:1-4]()`. The scope covers the paradigm shift from generalized foundation models to mission-critical business execution, defining how FDEs bridge the gap between abstract LLM capabilities and production-grade enterprise requirements.

---

## 1. The 80/95/99 Paradigm and Cost Realities

### The GenAI Divide and Failure Rates
According to data synthesized from MIT's *The GenAI Divide* and Stanford analytics, while roughly 88% of organizations experiment with generative AI, only single-digit percentages successfully transition applications into core production `[11_ai_native_everything/fde/forward-deployed-engineer.md:9-16]()`. The Tencent Research Institute report categorizes this friction via the **80/95/99 Rule** `[11_ai_native_everything/fde/forward-deployed-engineer.md:15-22]()`:

```mermaid
graph TD
    A["0-80%<br>Foundation Model + Simple Prompt"] --> B["80-95%<br>Prompt Optimization, Rules, and Test Sets"]
    B --> C["95-99%<br>Enterprise Compliance, Risk, & Last Mile"]
    C --> D["99-100%<br>Exponential Costs: Human Safeguards"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: The 80/95/99 Rule across implementation tiers `[11_ai_native_everything/fde/forward-deployed-engineer.md:15-22]()*.*

* **0 to 80%**: Driven by a general-purpose large language model and simple prompts. An experienced engineer can construct a functional prototype in a single day `[11_ai_native_everything/fde/forward-deployed-engineer.md:17-20]()`.
* **80 to 95%**: Addressed via rigorous prompt engineering, deterministic rule injection, data annotation, and custom test-suite development to handle domain-specific jargon and edge cases `[11_ai_native_everything/fde/forward-deployed-engineer.md:20-21]()`.
* **95 to 99%**: The mission-critical final mile where failures trigger regulatory, financial, or safety penalties. FDEs operate specifically within this 80% to 99% bracket `[11_ai_native_everything/fde/forward-deployed-engineer.md:21-24]()`.

### Cost Structure Transformations
AI deployment alters three primary enterprise cost thresholds `[11_ai_native_everything/fde/forward-deployed-engineer.md:113-122]()`:
1. **Industry Knowledge Distillation**: Frontline FDEs directly write helper scripts, configure tools, and build localized test cases rather than waiting for centralized product cycles `[11_ai_native_everything/fde/forward-deployed-engineer.md:117-119]().`
2. **Custom Development**: Shifts from sequential software cycles (requirements, scheduling, dev, test) to rapid semantic abstraction and validation `[11_ai_native_everything/fde/forward-deployed-engineer.md:119-121]()`.
3. **Compound Talent Supply**: Coding assistants bridge execution gaps, allowing generalist problem solvers to interface safely with complex enterprise data layers `[11_ai_native_everything/fde/forward-deployed-engineer.md:121-123]()`.

Sources: `[11_ai_native_everything/fde/forward-deployed-engineer.md:7-123]()`

---

## 2. FDE Role Definition and Organizational Anatomy

### Defining the FDE
Derived from Bob McGrew's seminal architecture at Palantir and OpenAI, an FDE is:
> *"A software engineer stationed in the field to bridge the absolute chasm between what generic products can do and what specific enterprise customers require."* `[11_ai_native_everything/fde/forward-deployed-engineer.md:55-60]()`

### Distinctions from Adjacent Roles
The FDE is distinct from traditional IT roles, as outlined below:

| Dimension | Sales Engineer (SE) / Solution Architect (SA) | Traditional Outsource / Body Shop | Management / IT Consultant | **Forward Deployed Engineer (FDE)** |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Goal** | Win the deal via demos / Design high-level architectures | Billable man-hours and feature coding | Deliver strategic advisory reports | **Win production results and transfer mastery** `[11_ai_native_everything/fde/forward-deployed-engineer.md:65-80]()` |
| **Artifact** | Slide decks, prototype apps | Isolated custom code repositories | PowerPoint roadmaps & recommendations | **Running production code + reusable asset extraction** `[11_ai_native_everything/fde/forward-deployed-engineer.md:69-79]()` |
| **Ownership** | Ends at contract signature | Fades when contractors depart | Relies on client execution | **Owns final-mile SLA stability and rollback readiness** `[11_ai_native_everything/fde/forward-deployed-engineer.md:79-90]()` |

Sources: `[11_ai_native_everything/fde/forward-deployed-engineer.md:51-110](), [11_ai_native_everything/fde/references/02-范冰-FDE开源手册.md:40-56]()`

---

## 3. Echo, Delta, and Dual Distillation

### Echo and Delta Capabilities
FDE operations balance two distinct competencies:
* **Echo**: The inbound listening mechanism (`what to build`). Uncovers true organizational pain points, bypassing superficial feature requests to identify underlying workflow failures `[11_ai_native_everything/fde/forward-deployed-engineer.md:127-130]()`.
* **Delta**: The outbound execution engine (`how to build it`). Rapidly scaffolds prototypes, connects enterprise APIs, and enforces stringent quality, permission, and audit thresholds `[11_ai_native_everything/fde/forward-deployed-engineer.md:130-134]()`.

```mermaid
flowchart LR
    subgraph ClientField ["Client Field Environment"]
        E["Echo: Inbound Discovery<br>(Business Rules & Pain Points)"]
    end

    subgraph FDEngine ["FDE Core Operations"]
        D["Delta: Outbound Execution<br>(Prototypes, APIs, Validation)"]
    end

    subgraph Platform ["Centralized Product & Ontology"]
        O["Ontology Layer:<br>Semantic, Kinetic, Dynamic"]
    end

    E -->|Distill Knowledge| D
    D -->|Push Assets| O
    O -->|Scale Downward| ClientField

    style ClientField fill:none,stroke:#000,stroke-width:1px
    style FDEngine fill:none,stroke:#000,stroke-width:1px
    style Platform fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Dual Distillation and Ontology feedback loops `[11_ai_native_everything/fde/forward-deployed-engineer.md:135-146]()*.*

### Dual Distillation and the Ontology Layer
FDEs operate via a feedback loop known as **Dual Distillation** `[11_ai_native_everything/fde/forward-deployed-engineer.md:135-146]()`:
1. **Client Distillation**: Encapsulates tacit employee operational experience into automated knowledge bases, rule engines, deterministic workflows, and SOPs `[11_ai_native_everything/fde/forward-deployed-engineer.md:138-140]()`.
2. **Vendor Distillation**: Abstracts field discoveries (system interfaces, test harnesses, edge failure patterns) back into core product primitives and industry templates `[11_ai_native_everything/fde/forward-deployed-engineer.md:140-143]()`.

This distillation process relies on an **Ontology Layer** structured across three tiers:
* **Semantic Tier**: Maps raw database schemas and entities to unified business vocabulary `[11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md:75-80]()`.
* **Kinetic Tier**: Encodes actions, permission rules, approval paths, and executable functions `[11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md:80-82]()`.
* **Dynamic Tier**: Manages real-time data streaming pipelines, event logs, and state machines `[11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md:82-84]()`.

Sources: `[11_ai_native_everything/fde/forward-deployed-engineer.md:126-146](), [11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md:65-85]()`

---

## 4. Empirical Case Analysis (100-Case Study Synthesis)

An analysis of Datawhale’s *FDE 100 Cases* highlights practical patterns across enterprise AI deployments:

```mermaid
pie title "Technology Element Distribution in Enterprise AI Deployments"
    "Knowledge Base / RAG" : 9
    "Agent Architecture" : 7
    "OCR & Multimodal" : 7
    "Rules Engine & Deterministic Scripts" : 5
    "RPA Workflows" : 4
    "LLM Fine-Tuning" : 0
```
*Figure 3: Technology element distribution across analyzed case studies `[11_ai_native_everything/fde/fde-100-cases-analysis.md:16-20]()*.*

### Technical Constraints and Methodological Restraints
* **Absence of Fine-Tuning**: Across early implementation scenarios, direct LLM model fine-tuning sits at 0%. FDEs heavily prioritize retrieval-augmented generation (RAG), prompt engineering, and deterministic rule engines over custom model weights `[11_ai_native_everything/fde/fde-100-cases-analysis.md:17-20]()`.
* **Rejection of Multi-Agent Complexity**: Complex multi-agent topologies frequently introduce non-convergent contextual pollution. Pragmatic FDE architectures default to single-core orchestrators wrapped around structured tool schemas `[11_ai_native_everything/fde/fde-100-cases-analysis.md:53-57]()`.
* **Hybrid Execution Loops**: Pure end-to-end black-box generation is systematically bounded. Models structure unstructured data, traditional code handles strict deterministic validations, and human experts retain terminal sign-off authorities `[11_ai_native_everything/fde/fde-100-cases-analysis.md:38-46]()`.

Sources: `[11_ai_native_everything/fde/fde-100-cases-analysis.md:1-118]()`

---

## 5. Implementation Playbook and Field Guide

Based on engineering handbooks such as Fan Kaikai's *FDE: AI Deployment Practical Guide*, successful execution requires adhering to structured deployment checklists `[11_ai_native_everything/fde/fde-ai-landing-guide.md:1-24]()`:

### Avoiding the Five Major Anti-Patterns
1. **The Demo Trap**: Building systems solely optimized for executive approval rather than long-term operational utility `[11_ai_native_everything/fde/fde-ai-landing-guide.md:50-52]()`.
2. **The Data Debt Trap**: Deploying advanced reasoning layers over fragmented, multi-version enterprise silos without unified data definitions `[11_ai_native_everything/fde/fde-ai-landing-guide.md:52-53]()`.
3. **The Workflow Isolation Trap**: Forcing users to interact with disconnected side-car web portals rather than embedding AI directly into existing operational touchpoints `[11_ai_native_everything/fde/fde-ai-landing-guide.md:53-55]()`.
4. **The Trust Collapse**: Allowing an unverified hallucination during early pilot phases to destroy institutional confidence `[11_ai_native_everything/fde/fde-ai-landing-guide.md:55-56]()`.
5. **The Orphaned Ownership Trap**: Abandoning systems after vendor exit without internal capability transfer or assigned maintenance personnel `[11_ai_native_everything/fde/fde-ai-landing-guide.md:56-58]()`.

### Discovery Interview Framework
To elicit genuine pain points from domain experts, FDEs replace traditional questionnaire formats (`"What are your pain points?"`) with behavioral investigations:
* *"Can you walk me through an actual transaction you handled yesterday?"* `[11_ai_native_everything/fde/fde-ai-landing-guide.md:65-68]()`
* *"When was the last time a process broke, and exactly what occurred?"* `[11_ai_native_everything/fde/fde-ai-landing-guide.md:68-69]()`
* *"Do you maintain any local spreadsheet workarounds to track these specific edge cases?"* `[11_ai_native_everything/fde/fde-ai-landing-guide.md:69-71]()`

Uncovering these informal "workplace fossils" (custom Excel macros, shadow scripts) exposes genuine functional friction that can be refactored into production-grade enterprise services `[11_ai_native_everything/fde/fde-ai-landing-guide.md:73-79]()`.

Sources: `[11_ai_native_everything/fde/fde-ai-landing-guide.md:1-112](), [11_ai_native_everything/fde/references/03-Jove-北美AI-Agent公司一线实录.md:30-65]()`

---

Sources: 
* `[11_ai_native_everything/fde/forward-deployed-engineer.md:1-146]()`
* `[11_ai_native_everything/fde/fde-100-cases-analysis.md:1-124]()`
* `[11_ai_native_everything/fde/fde-ai-landing-guide.md:1-112]()`
* `[11_ai_native_everything/fde/references/01-腾讯研究院-FDE模式行业观察与实践.md:1-127]()`
* `[11_ai_native_everything/fde/references/02-范冰-FDE开源手册.md:1-99]()`
* `[11_ai_native_everything/fde/references/03-Jove-北美AI-Agent公司一线实录.md:1-88]()`

---

# Page: Courses: AI Infra, Trae and Multi-Agent Training

# Courses: AI Infra, Trae and Multi-Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10_ai_related_course/README.md](10_ai_related_course/README.md)
- [10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md](10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md)
- [10_ai_related_course/ai_infra_lecture/入门级/README.md](10_ai_related_course/ai_infra_lecture/入门级/README.md)
- [10_ai_related_course/ai_infra_lecture/入门级/Token Factory：AI 推理的成本革命.pptx](10_ai_related_course/ai_infra_lecture/入门级/Token Factory：AI 推理的成本革命.pptx)
- [10_ai_related_course/ai_infra_lecture/入门级/讲稿.md](10_ai_related_course/ai_infra_lecture/入门级/讲稿.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/01-理论基础/01-多智能体系统概论.md](10_ai_related_course/multi_agent_system/multi_agent_training/01-理论基础/01-多智能体系统概论.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/02-LangGraph框架/02-LangGraph深度应用.md](10_ai_related_course/multi_agent_system/multi_agent_training/02-LangGraph框架/02-LangGraph深度应用.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/03-LangSmith监控/03-LangSmith监控平台集成.md](10_ai_related_course/multi_agent_system/multi_agent_training/03-LangSmith监控/03-LangSmith监控平台集成.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/04-企业级架构/04-企业级系统架构设计与实现.md](10_ai_related_course/multi_agent_system/multi_agent_training/04-企业级架构/04-企业级系统架构设计与实现.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/05-应用实践/05-应用实践与部署运维.md](10_ai_related_course/multi_agent_system/multi_agent_training/05-应用实践/05-应用实践与部署运维.md)
- [10_ai_related_course/multi_agent_system/multi_agent_training/README.md](10_ai_related_course/multi_agent_system/multi_agent_training/README.md)
- [10_ai_related_course/trae/README.md](10_ai_related_course/trae/README.md)
- [10_ai_related_course/trae/第一部分-Trae基础入门/第一章-Trae简介与环境配置.md](10_ai_related_course/trae/第一部分-Trae基础入门/第一章-Trae简介与环境配置.md)
- [10_ai_related_course/trae/第一部分-Trae基础入门/第一章：Trae简介与环境配置.pptx](10_ai_related_course/trae/第一部分-Trae基础入门/第一章：Trae简介与环境配置.pptx)
- [10_ai_related_course/trae/第一部分-Trae基础入门/第三章-实战练习-HelloWorld项目.md](10_ai_related_course/trae/第一部分-Trae基础入门/第三章-实战练习-HelloWorld项目.md)
- [10_ai_related_course/trae/第一部分-Trae基础入门/第二章-基础交互模式.md](10_ai_related_course/trae/第一部分-Trae基础入门/第二章-基础交互模式.md)
- [10_ai_related_course/trae/第一部分-Trae基础入门/第四章-第一部分总结与进阶准备.md](10_ai_related_course/trae/第一部分-Trae基础入门/第四章-第一部分总结与进阶准备.md)
- [10_ai_related_course/trae/第三部分-高级应用场景/第九章-AI模型集成与智能应用开发.md](10_ai_related_course/trae/第三部分-高级应用场景/第九章-AI模型集成与智能应用开发.md)
- [10_ai_related_course/trae/第三部分-高级应用场景/第十一章-数据分析与智能可视化.md](10_ai_related_course/trae/第三部分-高级应用场景/第十一章-数据分析与智能可视化.md)
- [10_ai_related_course/trae/第三部分-高级应用场景/第十二章-微服务架构与服务治理.md](10_ai_related_course/trae/第三部分-高级应用场景/第十二章-微服务架构与服务治理.md)
- [10_ai_related_course/trae/第三部分-高级应用场景/第十章-实时通信与消息系统.md](10_ai_related_course/trae/第三部分-高级应用场景/第十章-实时通信与消息系统.md)
- [10_ai_related_course/trae/第二部分-常见编程场景实战/第七章-数据库设计与优化.md](10_ai_related_course/trae/第二部分-常见编程场景实战/第七章-数据库设计与优化.md)
- [10_ai_related_course/trae/第二部分-常见编程场景实战/第八章-安全认证与权限管理.md](10_ai_related_course/trae/第二部分-常见编程场景实战/第八章-安全认证与权限管理.md)
- [10_ai_related_course/trae/第二部分-常见编程场景实战/第六章-高性能后端API开发.md](10_ai_related_course/trae/第二部分-常见编程场景实战/第六章-高性能后端API开发.md)
- [10_ai_related_course/trae/第五部分-综合项目实战/第二十章-部署运维.md](10_ai_related_course/trae/第五部分-综合项目实战/第二十章-部署运维.md)
- [10_ai_related_course/trae/第五部分-综合项目实战/第十七章-项目规划与架构设计.md](10_ai_related_course/trae/第五部分-综合项目实战/第十七章-项目规划与架构设计.md)
- [10_ai_related_course/trae/第五部分-综合项目实战/第十九章-高级功能实现.md](10_ai_related_course/trae/第五部分-综合项目实战/第十九章-高级功能实现.md)
- [10_ai_related_course/trae/第五部分-综合项目实战/第十八章-核心功能开发.md](10_ai_related_course/trae/第五部分-综合项目实战/第十八章-核心功能开发.md)
- [10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十三章-代码质量管理与自动化测试.md](10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十三章-代码质量管理与自动化测试.md)
- [10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十五章-云平台部署与DevOps实践.md](10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十五章-云平台部署与DevOps实践.md)
- [10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十六章-安全最佳实践与性能优化.md](10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十六章-安全最佳实践与性能优化.md)
- [10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十四章-项目管理与团队协作.md](10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十四章-项目管理与团队协作.md)

</details>



## Purpose and Scope
This page documents section 9.3 of the AI-fundamentals repository (`10_ai_related_course/`), providing a complete technical breakdown of the core educational curricula. This includes the "Token Factory" AI Infrastructure technical lecture, the Trae AI-Native IDE five-part programming course, the Multi-Agent system training curriculum, and associated AI coding slide deck resources. The page details the architectural design, core modules, data flows, and curriculum structures across these educational assets.

Sources: `10_ai_related_course/README.md:1-54`

---

## 1. Token Factory: AI Infrastructure Lecture Architecture

The "Token Factory: AI Inference Cost Revolution" lecture is a 90-minute technical session structured around a four-layer leverage model [10_ai_related_course/ai_infra_lecture/入门级/README.md:1-44] [10_ai_related_course/ai_infra_lecture/入门级/讲稿.md:1-72]. The core premise is that all AI infrastructure optimization ultimately targets reducing per-token cost across four distinct system layers: Model Architecture, Hardware, Inference Engine, and Infrastructure/Ecosystem.

### Four-Layer Leverage Model
1. **Model Architecture**: Focuses on reducing computational complexity and memory footprint via Multi-head Latent Attention (`MLA`), Mixture of Experts (`MoE`), Compressed State Attention (`CSA`), Hybrid Compressed Attention (`HCA`), and Kimi Delta Attention (`KDA`) [10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md:104-123].
2. **Hardware**: Maximizes throughput using NVIDIA Blackwell `FP4` precision, `NVLink-C2C` chip-to-chip interconnects, and high-bandwidth `HBM3e` memory [10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md:104-123].
3. **Inference Engine**: Employs software optimizations such as `PagedAttention` (or its modern successors), continuous batching, speculative decoding, and quantization to saturate hardware utilization [10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md:104-123].
4. **Infrastructure and Ecosystem**: Implements Prefill-Decode (`PD`) disaggregation, GPU sharing, and open-source price wars to minimize cluster idle time and operational overhead [10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md:104-123].

### Diagram: Natural Language Space to Code Entity Space (AI Infra Lecture)
```mermaid
graph TD
    NL_TokenCost[""Natural Language: Reducing Per-Token Cost""] --> NL_Model[""Natural Language: Model Architecture Optimization""]
    NL_TokenCost --> NL_Hardware[""Natural Language: Hardware Throughput & NVLink""]
    NL_TokenCost --> NL_Engine[""Natural Language: Inference Engine KV Cache""]
    
    NL_Model --> Code_MLA[""Code Entity: MLA (Multi-head Latent Attention)""]
    NL_Model --> Code_MoE[""Code Entity: MoE (Mixture of Experts Routing)""]
    NL_Hardware --> Code_FP4[""Code Entity: Blackwell FP4 Quantization Engine""]
    NL_Engine --> Code_Cache[""Code Entity: vLLM/SGLang RadixCache & PagedAttention""]

    style NL_TokenCost fill:#fff,stroke:#333,stroke-width:2px
    style Code_MLA fill:#fff,stroke:#333,stroke-width:2px
    style Code_MoE fill:#fff,stroke:#333,stroke-width:2px
    style Code_FP4 fill:#fff,stroke:#333,stroke-width:2px
    style Code_Cache fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `10_ai_related_course/ai_infra_lecture/入门级/README.md:1-44`, `10_ai_related_course/ai_infra_lecture/入门级/AI Infra 课程 PPT 大纲.md:1-122`

---

## 2. Trae Five-Part Programming Course Curriculum

The Trae programming course provides a structured five-part training trajectory moving from foundational AI-native IDE concepts to full-scale enterprise production deployments [10_ai_related_course/README.md:39-48]. 

### Course Structure and Progression
- **Part 1: Trae Basic Intro & Environment**: Focuses on AI-Native IDE design philosophy, `SOLO` mode, `CUE` (Context Understanding Engine) context indexing, `Skills` packaging, and MCP (Model Context Protocol) runtime configurations [10_ai_related_course/trae/第一部分-Trae基础入门/第一章-Trae简介与环境配置.md:1-110].
- **Part 2: Common Programming Scenarios**: Practical modules covering high-performance backend APIs, database design, and security/authentication [10_ai_related_course/README.md:39-48].
- **Part 3: Advanced Applications**: Explores real-time communication, microservice architectures, data analytics, and AI model integration [10_ai_related_course/README.md:39-48].
- **Part 4: Team Collaboration & Best Practices**: Covers Git workflows, Conventional Commits, automated CI/CD pipelines via GitHub Actions, and code quality gates [10_ai_related_course/trae/第四部分-团队协作与最佳实践/第十四章-项目管理与团队协作.md:1-110].
- **Part 5: Comprehensive Project Implementation**: End-to-end development of an intelligent customer service system featuring requirements planning, core feature development (`JWT`, `RBAC`, dialog engines, vector knowledge bases), advanced features (`WebSocket`, sentiment analysis, SLA monitoring), and Kubernetes production deployment [10_ai_related_course/trae/第五部分-综合项目实战/第十七章-项目规划与架构设计.md:1-110] [10_ai_related_course/trae/第五部分-综合项目实战/第十八章-核心功能开发.md:1-120] [10_ai_related_course/trae/第五部分-综合项目实战/第十九章-高级功能实现.md:1-120] [10_ai_related_course/trae/第五部分-综合项目实战/第二十章-部署运维.md:1-120].

### Diagram: Trae Curriculum Workflow
```mermaid
graph TD
    Part1[""Part 1: Trae Basic & CUE Engine""] --> Part2[""Part 2: Common Scenarios & APIs""]
    Part2 --> Part3[""Part 3: Advanced App & Microservices""]
    Part3 --> Part4[""Part 4: Team Collaboration & CI/CD""]
    Part4 --> Part5[""Part 5: Comprehensive Intelligent Customer Service""]
    
    Part5 --> Ch17[""Chapter 17: Architecture & ADR Planning""]
    Ch17 --> Ch18[""Chapter 18: Core Features (JWT/RBAC/Dialog)""]
    Ch18 --> Ch19[""Chapter 19: Advanced Features (WebSocket/SLA)""]
    Ch19 --> Ch20[""Chapter 20: K8s Production Deployment""]

    style Part1 fill:#fff,stroke:#333,stroke-width:2px
    style Part5 fill:#fff,stroke:#333,stroke-width:2px
    style Ch20 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `10_ai_related_course/trae/README.md:1-50`, `10_ai_related_course/trae/第一部分-Trae基础入门/第一章-Trae简介与环境配置.md:1-110`, `10_ai_related_course/trae/第五部分-综合项目实战/第十七章-项目规划与架构设计.md:1-110`

---

## 3. Multi-Agent Training Curriculum and Enterprise Implementation

The multi-agent training curriculum spans a structured 5-day / 40-hour syllabus designed for AI architects and backend engineers [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:1-57]. It bridges theoretical agent paradigms (`BDI` architecture, LLM-driven multi-agent collaboration) with enterprise production execution using `LangGraph` and `LangSmith` [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:1-57].

### 5-Day Curriculum Modules
1. **Module 01: Theoretical Foundations**: Multi-agent system overviews, Belief-Desire-Intention (`BDI`) architecture, and inter-agent communication mechanisms [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:20-40].
2. **Module 02: LangGraph Framework Deep Dive**: Managing state graphs, nodes, conditional edges, and cyclical workflow execution [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:20-40].
3. **Module 03: LangSmith Monitoring Platform**: End-to-end tracing, performance optimization, and token consumption debugging [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:20-40].
4. **Module 04: Enterprise System Architecture**: Designing robust multi-agent topologies, message queues, and database persistence layers [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:20-40].
5. **Module 05: Application Practice & Deployment**: Building production-grade intelligent customer service systems, content creation workflows, and financial analysis agents with Docker and Kubernetes [10_ai_related_course/multi_agent_system/multi_agent_training/README.md:20-40].

### Diagram: Natural Language Space to Code Entity Space (Multi-Agent System)
```mermaid
graph TD
    NL_AgentConcept[""Natural Language: Multi-Agent BDI & Collaboration""] --> NL_Workflow[""Natural Language: State Graph Orchestration""]
    NL_AgentConcept --> NL_Monitor[""Natural Language: Execution Tracing & Auditing""]
    
    NL_Workflow --> Code_LangGraph[""Code Entity: StateGraph & CompiledGraph Classes""]
    NL_Workflow --> Code_BaseAgent[""Code Entity: BaseAgent / MessageBus Queue""]
    NL_Monitor --> Code_LangSmith[""Code Entity: LangSmith Client & Tracer Callbacks""]

    style NL_AgentConcept fill:#fff,stroke:#333,stroke-width:2px
    style Code_LangGraph fill:#fff,stroke:#333,stroke-width:2px
    style Code_BaseAgent fill:#fff,stroke:#333,stroke-width:2px
    style Code_LangSmith fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `10_ai_related_course/README.md:1-54`, `10_ai_related_course/multi_agent_system/multi_agent_training/README.md:1-57`

---

# Page: LLM Programming and Misc Resources

# LLM Programming and Misc Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [98_llm_programming/Agent_First.md](98_llm_programming/Agent_First.md)
- [98_llm_programming/Harness_Engineering.md](98_llm_programming/Harness_Engineering.md)
- [98_llm_programming/java_ai/README.md](98_llm_programming/java_ai/README.md)
- [98_llm_programming/langgraph/README.md](98_llm_programming/langgraph/README.md)
- [98_llm_programming/langgraph/langgraph_intro.md](98_llm_programming/langgraph/langgraph_intro.md)
- [99_misc/README.md](99_misc/README.md)
- [99_misc/book-recommendations.md](99_misc/book-recommendations.md)
- [99_misc/ollama/Dockerfile](99_misc/ollama/Dockerfile)
- [99_misc/ollama/README.md](99_misc/ollama/README.md)
- [99_misc/ollama/benchmark.py](99_misc/ollama/benchmark.py)
- [99_misc/v4-release/article.md](99_misc/v4-release/article.md)
- [99_misc/v4-release/img/kvpool-three-states.png](99_misc/v4-release/img/kvpool-three-states.png)
- [99_misc/v4-release/img/repo-portal.png](99_misc/v4-release/img/repo-portal.png)
- [99_misc/v4-release/img/star-history.png](99_misc/v4-release/img/star-history.png)

</details>



## Purpose and Scope
This page covers section 9.4 of the `AI-fundamentals` repository, focusing on LLM programming paradigms, multi-agent frameworks (`LangGraph`), enterprise Java AI infrastructure (`Spring AI` and `Spring AI Alibaba`), the Agent-First architectural shift, Harness Engineering, Ollama containerized benchmarking, book recommendations, and the v4.0 release architecture. It provides full technical detail on stateful multi-agent state machines, container benchmarking pipelines, and software design principles tailored for LLM-driven development.

---

## 1. Agent-First Software Engineering and Harness Engineering

As software engineering enters the **Software 3.0** era defined by Andrej Karpathy, natural language acts as the programming interface for large language models [98_llm_programming/Agent_First.md:34-40](). The traditional **Mobile First** or **Cloud Native** paradigms are being augmented by **Agent First** architectures, where AI agents act as first-class citizens interacting with systems via semantic APIs, standardized protocols (MCP), and machine-friendly documentation [98_llm_programming/Agent_First.md:27-58]().

Andrew Ng's four core agentic design patterns—**Reflection**, **Tool Use**, **Planning**, and **Multi-Agent Collaboration**—require runtime environments that support iterative loops rather than single-shot inference [98_llm_programming/Agent_First.md:59-74]().

However, running autonomous code agents in large codebases often leads to entropy increase and loss of control unless bounded by **Harness Engineering** [98_llm_programming/Harness_Engineering.md:1-15](). Harness engineering establishes three pillars:
1. **Context Engineering**: Treating the code repository as the sole System of Record (`AGENTS.md`, structured design docs, and progressive disclosure) [98_llm_programming/Harness_Engineering.md:65-121]().
2. **Architectural Constraints**: Utilizing deterministic validation tools (custom linters, structural tests with repair instructions embedded in lint errors) rather than verbose natural language rules [98_llm_programming/Harness_Engineering.md:164-182]().
3. **Garbage Collection**: Continuously combating entropy introduced by agent modifications [98_llm_programming/Harness_Engineering.md:65-70]().

```mermaid
graph TD;
    subgraph "Natural Language Space"
      NL1["User Intent: Customer Service Query"]
      NL2["Agent Reflection & Planning"]
    end
    subgraph "Code Entity Space"
      CE1["TypedDict AgentState"]:::class
      CE2["agent_decision_node()"]:::class
      CE3["tool_node()"]:::class
      CE4["final_node()"]:::class
      CE5["StateGraph compile()"]:::class
    end
    NL1 --> NL2
    NL2 --> CE1
    CE1 --> CE2
    CE2 -.->|tool outcome| CE3
    CE2 -.->|final outcome| CE4
    CE3 --> CE4
    CE4 --> CE5
    classDef class fill:#f2f0ff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Bridging Natural Language Intent to LangGraph Code Entities.*
Sources: `[98_llm_programming/Agent_First.md:1-181]()`, `[98_llm_programming/Harness_Engineering.md:1-182](), [98_llm_programming/langgraph/langgraph_intro.md:1-227]()`

---

## 2. Graph-Based Agent Frameworks: LangGraph Implementation

**LangGraph** combines state machines with graph execution models to manage cyclic workflows and state persistence for multi-agent applications [98_llm_programming/langgraph/langgraph_intro.md:1-11]().

### Core Components and Data Flow
- **`State`**: Defined via `TypedDict` (`AgentState`), holding conversation history (`messages`), decision routing (`agent_outcome`), and tool payloads (`tool_response`) [98_llm_programming/langgraph/langgraph_intro.md:26-30]().
- **`Node`**: Python callable units taking the current `State` and returning state updates [98_llm_programming/langgraph/langgraph_intro.md:26-30]().
- **`Edge`**: Directed or conditional paths (`workflow.add_conditional_edges`) handling branching logic (`if/else` routing) [98_llm_programming/langgraph/langgraph_intro.md:26-34]().

```python
# State Definition in LangGraph
class AgentState(TypedDict):
    messages: List[BaseMessage]
    agent_outcome: str
    tool_response: str
```
*(Reference: `[98_llm_programming/langgraph/langgraph_intro.md:62-70]()`)*

The execution lifecycle compiles a `StateGraph` object, sets entry and finish points, and executes `graph.invoke(init_state)` [98_llm_programming/langgraph/langgraph_intro.md:31-134]().

```mermaid
graph TD;
    Start([__start__]):::first
    agent("agent_decision_node"):::class
    tool("tool_node"):::class
    final("final_node"):::class
    End([__end__]):::last
    Start --> agent
    agent -.->|tool| tool
    agent -.->|final| final
    tool --> final
    final --> End
    classDef default fill:#f2f0ff,line-height:1.2
    classDef first fill-opacity:0
    classDef last fill:#bfb6fc
```
*Diagram 2: LangGraph Execution Topology for Customer Service Agent.*
Sources: `[98_llm_programming/langgraph/langgraph_intro.md:120-189]()`

---

## 3. Enterprise Java AI: Spring AI and Spring AI Alibaba

Enterprise Java ecosystems utilize **Spring AI** to provide unified abstractions across model providers (OpenAI, Azure, Hugging Face) without altering core business logic [98_llm_programming/java_ai/README.md:7-12](). **Spring AI Alibaba** extends this foundation for domestic infrastructure, integrating Tongyi Qianwen (`DashScope`) models with Spring Cloud Alibaba microservice governance [98_llm_programming/java_ai/README.md:15-20]().

Spring AI incorporates five core agentic workflow patterns:
1. **Chain Workflow**: Sequential steps where each step depends on the previous output [98_llm_programming/java_ai/README.md:27-30]().
2. **Parallelization Workflow**: Concurrent independent tasks or perspective aggregation [98_llm_programming/java_ai/README.md:27-31]().
3. **Routing Workflow**: Dispatches inputs to specialized handlers [98_llm_programming/java_ai/README.md:27-32]().
4. **Orchestrator-Workers**: A central orchestrator delegates sub-tasks to workers [98_llm_programming/java_ai/README.md:27-33]().
5. **Evaluator-Optimizer**: Multi-iteration loops generating and refining outputs against evaluation criteria [98_llm_programming/java_ai/README.md:27-34]().

| Pattern | Execution Model | Primary Use Case |
| :--- | :--- | :--- |
| **Chain** | Sequential | Data pipelines, multi-stage extraction |
| **Parallelization** | Concurrent | Multi-source RAG search, ensemble generation |
| **Routing** | Conditional Branching | Intent classification, tier-1 support triage |
| **Orchestrator-Workers** | Hierarchical Dispatch | Complex software engineering tasks, multi-file edits |
| **Evaluator-Optimizer** | Cyclic Iteration | Code generation with test-driven repair loops |

Sources: `[98_llm_programming/java_ai/README.md:1-36]()`

---

## 4. Ollama Benchmarking and Containerized Inference

Containerized local model serving and benchmarking workflows are encapsulated via Ollama Docker integration (`[99_misc/ollama/README.md]`) [99_misc/README.md:8]()].

### Build and Execution Pipeline
```bash
docker build --network=host -t ollama-bench .
docker run --rm --network=host ollama-bench
```
*(Reference: `[99_misc/ollama/README.md:5-13]()`)*

### Performance Profiling Metrics
The benchmark suite evaluates prompt processing latency, token generation speed, and total inference duration across multiple rounds [99_misc/ollama/README.md:15-156](). For instance, benchmark outputs record prompt tokens, token generation counts, and generation throughput:

```text
🚀 运行第 1 轮推理...
📜 提示词 Token 数: 11, 处理耗时: 0.16 秒
📜 生成 Token 数: 881, 生成耗时: 83.77 秒
⏱️  总推理时间: 83.99 秒
⚡ Token 速率: 10.52 tokens/sec
```
*(Reference: `[99_misc/ollama/README.md:21-25]()`)*

Sources: `[99_misc/ollama/README.md:1-156]()`, `[99_misc/README.md:8]()`

---

## 5. Repository Ecosystem & Miscellaneous Resources

The miscellaneous resource catalog (`99_misc/README.md`) indexes major repository milestones, reading maps, and toolkits [99_misc/README.md:1-9]().

### v4.0 Release Architecture
The v4.0 knowledge base release achieved significant restructuring:
- **Numbered Directory Convention**: Ten top-level directories spanning hardware (`01_hardware_architecture`) to AI-native practice (`11_ai_native_everything`) [99_misc/v4-release/article.md:10-14]().
- **Directory Portals**: Every directory features an entry `README.md` containing single-sentence summaries and ordered learning paths [99_misc/v4-release/article.md:10-15]().
- **Quality Gates**: Pre-commit hooks enforce markdown structure checks, link validation, and numbering continuity across the 517 total articles [99_misc/v4-release/article.md:10-17]().

### Reading Map ("From Silicon to Agent")
The book recommendations catalog (`99_misc/book-recommendations.md`) classifies technical literature into stack layers matching the repository layout [99_misc/book-recommendations.md:1-10]():
- **Hardware & Interconnects**: *Computer Architecture: A Quantitative Approach* (Hennessy & Patterson) [99_misc/book-recommendations.md:15-21]().
- **Cluster Ops & Networking**: *Deep Dive into Linux Networking* (Yanfei Zhang), *BPF Performance Tools* (Brendan Gregg) [99_misc/book-recommendations.md:25-30]().
- **Cloud-Native AI**: *Designing Data-Intensive Applications* (Martin Kleppmann), *Enterprise Integration Patterns for Distributed Systems* (Brendan Burns) [99_misc/book-recommendations.md:33-44]().
- **Heterogeneous Programming**: *Professional CUDA C Programming* (John Cheng et al.), *Programming Massively Parallel Processors* (Kirk & Hwu) [99_misc/book-recommendations.md:45-54]().
- **LLM Application & Agents**: *Build a Large Language Model (From Scratch)* (Sebastian Raschka), *Cursor & MCP Quick Start* (Guizhao Huang) [99_misc/book-recommendations.md:55-62]().

Sources: `[99_misc/README.md:1-9]()`, `[99_misc/v4-release/article.md:1-52]()`, `[99_misc/book-recommendations.md:1-78]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [01_hardware_architecture/README.md](01_hardware_architecture/README.md)
- [01_hardware_architecture/ascend/Ascend950_微架构速查.md](01_hardware_architecture/ascend/Ascend950_微架构速查.md)
- [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md](01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md)
- [01_hardware_architecture/pcie/09_cxl_cli_tools.md](01_hardware_architecture/pcie/09_cxl_cli_tools.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [08_agentic_system/README.md](08_agentic_system/README.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap-blog.md)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.png)
- [08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg](08_agentic_system/agent_course_hub/2026-agent-learning-roadmap.svg)
- [08_agentic_system/agent_course_hub/README.md](08_agentic_system/agent_course_hub/README.md)
- [08_agentic_system/agent_course_hub/agent-course-hub.md](08_agentic_system/agent_course_hub/agent-course-hub.md)
- [08_agentic_system/agent_course_hub/glossary.md](08_agentic_system/agent_course_hub/glossary.md)
- [08_agentic_system/agent_course_hub/learning-roadmap.md](08_agentic_system/agent_course_hub/learning-roadmap.md)
- [08_agentic_system/agent_design/docs/open-code-review-deep-dive.md](08_agentic_system/agent_design/docs/open-code-review-deep-dive.md)
- [08_agentic_system/concepts/12-factor-agents-intro.md](08_agentic_system/concepts/12-factor-agents-intro.md)
- [08_agentic_system/memory/README.md](08_agentic_system/memory/README.md)
- [08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md](08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md)
- [08_agentic_system/papers/README.md](08_agentic_system/papers/README.md)
- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md](09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md)
- [09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png](09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png)
- [09_inference_system/deepseek_ascend/img/dsasc02_data_path.png](09_inference_system/deepseek_ascend/img/dsasc02_data_path.png)
- [09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png](09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [99_misc/token_factory_talk/README.md](99_misc/token_factory_talk/README.md)
- [99_misc/token_factory_talk/cluster-capacity-measurement.md](99_misc/token_factory_talk/cluster-capacity-measurement.md)
- [99_misc/token_factory_talk/outline.md](99_misc/token_factory_talk/outline.md)
- [99_misc/token_factory_talk/references/08-hf-open-models-summer-2026.md](99_misc/token_factory_talk/references/08-hf-open-models-summer-2026.md)
- [99_misc/token_factory_talk/references/09-model-price-performance.md](99_misc/token_factory_talk/references/09-model-price-performance.md)
- [99_misc/token_factory_talk/references/10-cluster-capacity-assessment.md](99_misc/token_factory_talk/references/10-cluster-capacity-assessment.md)
- [99_misc/token_factory_talk/references/11-parameter-vs-throughput.md](99_misc/token_factory_talk/references/11-parameter-vs-throughput.md)
- [99_misc/token_factory_talk/references/12-silicon-data-token-index.md](99_misc/token_factory_talk/references/12-silicon-data-token-index.md)
- [99_misc/token_factory_talk/references/silicon-data-token-index-trend.png](99_misc/token_factory_talk/references/silicon-data-token-index-trend.png)
- [99_misc/token_factory_talk/references/silicon-data-token-index-trend.svg](99_misc/token_factory_talk/references/silicon-data-token-index-trend.svg)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



本页为 `ForceInjection/AI-fundamentals` 知识库的统一术语与缩写词典，收录了贯穿全仓硬件架构、GPU 编程、推理系统、云原生平台与智能体（Agent）工程的 30 个核心技术概念。每个条目均提供定义、核心机制、工程代价及对应的代码库/文档指针。

---

## 一、推理与 KV Cache 子系统核心术语

### 1. KV Cache
- **定义**：在大语言模型（LLM）自回归生成阶段，为避免重复计算历史 token 的 Key 和 V 矩阵而缓存的中间状态张量 [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md:1-15]()。
- **技术实现**：随上下文长度线性增长，占用显存巨大（如 70B 模型 128K 上下文约需 320 GB 显存） [09_inference_system/kv_cache/README.md:1-15]()。
- **文件指针**：`09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.md`

### 2. PagedAttention
- **定义**：借鉴操作系统虚拟内存“分页（Paging）”思想设计的 KV Cache 内存管理机制 [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:1-15]()。
- **技术实现**：将显存划分为固定大小的物理 block，通过 block table 映射逻辑连续、物理离散的 KV 块，将显存碎片率从 60%-80% 降至 <4% [09_inference_system/kv_cache/README.md:1-15]()。
- **文件指针**：`09_inference_system/kv_cache/01_concepts/basic/paged_attention.md`

### 3. RadixAttention
- **定义**：SGLang 引入的基于基数树（Radix Tree）自动复用 KV Cache 的调度机制 [09_inference_system/kv_cache/01_concepts/prefix_caching/radix_attention.md:1-20]()。
- **技术实现**：在多轮对话与长 Prompt 场景下，自动匹配前缀 Hash 并复用已计算的 KV 块，将 Prefill 阶段开销压到接近零 [09_inference_system/kv_cache/README.md:20-30]()。
- **文件指针**：`09_inference_system/kv_cache/01_concepts/prefix_caching/radix_attention.md`

### 4. HiCache
- **定义**：SGLang 实现的三级分层缓存系统（L1 GPU显存 - L2 主机内存 - L3 远程存储/磁盘） [09_inference_system/sglang/hicache_deep_dive.md:1-20]()。
- **技术实现**：通过 `HiRadixTree` 元数据拓扑与异步预取/写回策略，打破 GPU 物理显存容量限制 [09_inference_system/sglang/hicache_deep_dive.md:1-30]()。
- **文件指针**：`09_inference_system/sglang/hicache_deep_dive.md`

### 5. PD Disaggregation (Prefill-Decode Disaggregation)
- **定义**：将大模型推理的 Prefill（预填充）阶段与 Decode（解码）阶段拆分到不同计算实例的架构模式 [09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md:1-20]()。
- **技术实现**：通过 Push/Pull、Eager/Pipelined 等传输策略，解决长 Prompt prefill 阻塞短 Decode 延迟抖动的问题 [09_inference_system/kv_cache/README.md:35-45]()。
- **文件指针**：`09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md`

### 6. NIXL
- **定义**：跨节点/跨实例的高性能 KV 传输与通信加速层。
- **技术实现**：在 PD 分离架构中用于优化异构节点间的 KV Cache 零拷贝传输。
- **文件指针**：`09_inference_system/kv_cache/README.md:30-40`

### 7. LMCache
- **定义**：支持多层级存储架构（GPU/CPU/Disk/Remote）的跨实例 KV Cache 共享与重用系统 [09_inference_system/kv_cache/02_systems/lmcache/lmcache_overview.md:1-15]()。
- **技术实现**：通过 `LMCacheConnector` 拦截 vLLM 请求，利用 `StorageManager` 实现分布式状态同步 [09_inference_system/kv_cache/02_systems/lmcache/lmcache_overview.md:10-30]()。
- **文件指针**：`09_inference_system/kv_cache/02_systems/lmcache/README.md`

### 8. Mooncake
- **定义**：面向大模型推理设计的分布式 KV Cache 缓存池与传输系统 [09_inference_system/kv_cache/README.md:25-35]()。
- **技术实现**：结合 RDMA 与混布存储，实现高吞吐、低延迟的 KV 状态交接与全局调度。
- **文件指针**：`09_inference_system/kv_cache/README.md:25-35`

### 9. CSA / HCA (Compressed Sparse Attention / Hybrid Compressed Attention)
- **定义**：稀疏注意力机制与 KV 压缩的演进形态 [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:1-20]()。
- **技术实现**：在 DeepSeek-V4/V4.1 等架构中，将全局 KV 压缩到极低体量，减少显存与带宽开销 [09_inference_system/README.md:5-15]()。
- **文件指针**：`09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md`

Sources: 
- `09_inference_system/kv_cache/README.md`
- `09_inference_system/sglang/hicache_deep_dive.md`

---

## 二、模型架构与优化核心术语

### 10. MLA / MQA / GQA (Multi-head Latent Attention / Multi-Query Attention / Grouped-Query Attention)
- **定义**：注意力机制的演进形态，旨在降低多头注意力（MHA）带来的 KV Cache 显存爆炸问题 [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:1-30]()。
- **技术实现**：GQA 共享 KV 头；MLA（如 DeepSeek V3/V4）通过低秩联合压缩（Latent Space）将 KV 压缩为单一隐向量，大幅减少缓存体积 [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-20]()。
- **文件指针**：`06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md`

### 11. MoE / EPLB (Mixture of Experts / Expert Parallelism Load Balancer)
- **定义**：混合专家模型及其专家并行负载均衡策略 [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:1-15]()。
- **技术实现**：MoE 激活部分子网络以增大参数量；EPLB 动态解决专家热点倾斜问题，保障多卡并行时的通信与计算均衡 [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:10-25]()。
- **文件指针**：`09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md`

### 12. MTP (Multi-Token Prediction)
- **定义**：多 token 预测训练与推理加速机制 [09_inference_system/model_optimization/mtp-multi-token-prediction.md:1-15]()。
- **技术实现**：训练时植入预测多个未来 token 的能力，推理时实现自投机（Self-Speculation），消除独立草稿模型的前向开销 [09_inference_system/model_optimization/mtp-multi-token-prediction.md:10-30]()。
- **文件指针**：`09_inference_system/model_optimization/mtp-multi-token-prediction.md`

### 13. KDA (Kernel Delta Attention)
- **定义**：基于 Delta 规则的线性注意力变体（如 Qwen3-Next 与 Kimi K3 中采用） [09_inference_system/README.md:10-20]()。
- **技术实现**：取消传统 KV Cache，将历史信息压缩为循环状态点（State Tensor），彻底改变推理调度的显存特征 [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:30-50]()。
- **文件指针**：`06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md`

### 14. DSpark
- **定义**：分布式调度与加速框架组件（常见于大规模推理算子集群）。
- **技术实现**：配合底层张量并行与流水线并行，协同处理计算任务分发。
- **文件指针**：`99_misc/token_factory_talk/outline.md:1-15`

Sources:
- `06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md`
- `09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md`

---

## 三、硬件架构、底层计算与互连

### 15. CXL / HDM / CFMWS (Compute Express Link / Host-Managed Device Memory / CXL Fabric Manager)
- **定义**：基于 PCIe 物理层的现代高速互连协议及其内存语义扩展 [01_hardware_architecture/pcie/08_cxl_interconnect_overview.md:1-20]()。
- **技术实现**：实现 CPU 与异构加速器、内存池化设备间的高带宽、低延迟一致性访存 [01_hardware_architecture/pcie/08_cxl_interconnect_overview.md:15-35]()。
- **文件指针**：`01_hardware_architecture/pcie/08_cxl_interconnect_overview.md`

### 16. MTE2 / FixPipe
- **定义**：华为昇腾（如 Ascend 950）微架构中的核心硬件单元 [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md:1-20]()。
- **技术实现**：MTE2 负责高效数据搬运（向量搬运与缓存管理），FixPipe 负责固定功能流水线运算（如激活、量化），达硬件峰值极高利用率 [01_hardware_architecture/ascend/Ascend950_微架构速查.md:1-15]()。
- **文件指针**：`01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md`

### 17. cp.async
- **定义**：NVIDIA CUDA 异步拷贝指令（Async Copy）。
- **技术实现**：允许从 Global Memory 直接异步拷贝数据到 Shared Memory，绕过寄存器中转，隐藏访存延迟。
- **文件指针**：`02_gpu_programming/02_cuda/01_gpu_programming_introduction.md`

### 18. Roofline Model
- **定义**：用于评估计算密集型或访存密集型内核性能上限的理论分析模型 [03_ai_cluster_ops/01_gpu_ops/01_device_query.md:1-15]()。
- **技术实现**：以算力（FLOP/s）和带宽（Byte/s）为边界，定位 kernel 优化瓶颈。
- **文件指针**：`01_hardware_architecture/performance/ai_latency_pyramid.md`

### 19. DCGM (Data Center GPU Manager)
- **定义**：NVIDIA 官方提供的数据中心级 GPU 监控与管理套件 [03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md:1-20]()。
- **技术实现**：支持硬件健康检查、功耗监控、错误诊断（AER/XID）及 Prometheus 指标暴露。
- **文件指针**：`03_ai_cluster_ops/01_gpu_ops/03_nvidia_smi_guide.md`

### 20. HAMi (Heterogeneous AI Manager)
- **定义**：云原生异构算力虚拟化与细粒度共享调度方案 [04_cloud_native_ai_platform/gpu_manager/hami/hmai-gpu-resources-guide.md:1-15]()。
- **技术实现**：在 Kubernetes 中实现 GPU 显存隔离、算力切分（百分比/实例级）及多租户安全共享 [04_cloud_native_ai_platform/gpu_manager/hami/hmai-gpu-resources-guide.md:10-30]()。
- **文件指针**：`04_cloud_native_ai_platform/gpu_manager/hami/hmai-gpu-resources-guide.md`

Sources:
- `01_hardware_architecture/pcie/08_cxl_interconnect_overview.md`
- `01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md`

---

## 四、智能体系统与工程协议

### 21. BDI (Belief-Desire-Intention)
- **定义**：经典的多智能体认知架构模型（信念-愿望-意图） [08_agentic_system/multi_agent/docs/part1_multi_agent_ai_fundamentals.md:1-20]()。
- **技术实现**：指导 Agent 维护环境状态（Belief）、目标设定（Desire）及行动计划（Intention） [08_agentic_system/multi_agent/docs/part1_multi_agent_ai_fundamentals.md:15-35]()。
- **文件指针**：`08_agentic_system/multi_agent/docs/part1_multi_agent_ai_fundamentals.md`

### 22. ReAct (Reasoning and Acting)
- **定义**：大模型交织执行“推理（Thought）与行动（Action）”的经典智能体设计模式 [08_agentic_system/agent_design/docs/react-agent.md:1-20]()。
- **技术实现**：让 LLM 在每一步输出中先思考环境反馈，再决定调用哪个工具或输出最终结论 [08_agentic_system/agent_design/docs/react-agent.md:10-30]()。
- **文件指针**：`08_agentic_system/agent_design/docs/react-agent.md`

### 23. Harness
- **定义**：围绕 LLM 构建的运行时、驾驭环境与沙箱框架（如 DeepSeek Harness、OpenHarness） [08_agentic_system/agent_infra/docs/openharness-deep-dive.md:1-20]()。
- **技术实现**：提供状态管理、工具插件化注入、事件溯源日志与安全边界隔离，让 AI 在真实环境中自主编程或操作 [08_agentic_system/agent_infra/docs/openharness-deep-dive.md:10-30]()。
- **文件指针**：`08_agentic_system/agent_infra/docs/openharness-deep-dive.md`

### 24. MCP (Model Context Protocol)
- **定义**：Anthropic 推出的标准 AI 工具与数据互操作协议 [08_agentic_system/mcp/docs/01_deep_dive_into_mcp_and_the_future_of_ai_tooling.md:1-20]()。
- **技术实现**：通过标准化客户端与服务端通信，解耦大模型与外部数据源/工具的集成复杂度 [08_agentic_system/mcp/docs/01_deep_dive_into_mcp_and_the_future_of_ai_tooling.md:15-35]()。
- **文件指针**：`08_agentic_system/mcp/docs/01_deep_dive_into_mcp_and_the_future_of_ai_tooling.md`

### 25. 12-Factor Agents
- **定义**：借鉴云原生 12 要素原则构建高可靠、可扩展 LLM 应用的架构指南 [08_agentic_system/concepts/12-factor-agents-intro.md:1-15]()。
- **技术实现**：规范配置管理、状态外置、日志追踪、确定性回放等生产级工程边界。
- **文件指针**：`08_agentic_system/concepts/12-factor-agents-intro.md`

### 26. Miles True On-Policy Alignment
- **定义**：大模型对齐（RL Alignment）中的真在线策略训练方法 [08_agentic_system/README.md:1-15]()。
- **技术实现**：确保训练 rollout 与当前模型权重实时同步，避免分布偏移带来的对齐劣化。
- **文件指针**：`08_agentic_system/README.md:1-15`

Sources:
- `08_agentic_system/multi_agent/docs/part1_multi_agent_ai_fundamentals.md`
- `08_agentic_system/agent_design/docs/react-agent.md`
- `08_agentic_system/agent_infra/docs/openharness-deep-dive.md`
- `08_agentic_system/mcp/docs/01_deep_dive_into_mcp_and_the_future_of_ai_tooling.md`

---

## 五、经济学、指标与产能框架

### 27. SLO Goodput
- **定义**：满足服务等级目标（Service Level Objective，如 TTFT < 500ms, ITL < 30ms）的有效 Token 产出速率 [99_misc/token_factory_talk/cluster-capacity-measurement.md:1-15]()。
- **技术实现**：区别于硬件理论峰值，Goodput 是衡量 AI 智算中心真实可用商业产能的核心指标 [99_misc/token_factory_talk/outline.md:20-35]()。
- **文件指针**：`99_misc/token_factory_talk/cluster-capacity-measurement.md`

### 28. Tokens/Watt
- **定义**：每瓦特电力消耗产出的 Token 数量 [99_misc/token_factory_talk/outline.md:10-25]()。
- **技术实现**：AI 工厂时代的核心 KPI，直接决定数据中心的能效比与运营成本上限 [99_misc/token_factory_talk/outline.md:15-30]()。
- **文件指针**：`99_misc/token_factory_talk/outline.md`

### 29. Token Factory (Token 工厂)
- **定义**：将“资本（GPU）→ 电力 → Token”进行规模化转化的现代智算中心经济模型 [99_misc/token_factory_talk/outline.md:1-20]()。
- **技术实现**：以吞吐利用率和 Token 单价为命脉，揭示 AI 推理成本革命背后的摩尔定律与商业逻辑 [99_misc/token_factory_talk/outline.md:10-35]()。
- **文件指针**：`99_misc/token_factory_talk/outline.md`

Sources:
- `99_misc/token_factory_talk/outline.md`
- `99_misc/token_factory_talk/cluster-capacity-measurement.md`

---

## 六、架构实体映射图（Natural Language Space to Code Entity Space）

为帮助读者将自然语言概念与实际代码库中的符号建立精确联系，以下提供两组系统空间到代码实体的映射图解。

### 图解 1：推理系统与 KV Cache 管理组件映射

Title: "Inference-System-Code-Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RadixAttention"]
        B["LMCache Storage"]
        C["vLLM Block Manager"]
    end

    subgraph "CodeEntitySpace"
        D["UnifiedRadixTree"]:::code
        E["LMCacheConnector"]:::code
        F["BlockAllocator"]:::code
    end

    A -->|"ImplementedBy"| D
    B -->|"ManagedBy"| E
    C -->|"AllocatesVia"| F

    classDef code font-family:monospace,stroke:#333;
```

Sources:
- `09_inference_system/kv_cache/01_concepts/prefix_caching/radix_attention.md`
- `09_inference_system/kv_cache/02_systems/lmcache/lmcache_connector.md`

### 图解 2：智能体基础设施与插件架构映射

Title: "Agent-Infra-Code-Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeepSeek Harness"]
        B["BDI Agent Loop"]
        C["MCP Tool Protocol"]
    end

    subgraph "CodeEntitySpace"
        D["CordisRuntime"]:::code
        E["BaseAgent"]:::code
        F["ParallelSearchClient"]:::code
    end

    A -->|"PoweredBy"| D
    B -->|"InstantiatedAs"| E
    C -->|"InteractsVia"| F

    classDef code font-family:monospace,stroke:#333;
```

Sources:
- `08_agentic_system/agent_infra/docs/deepseek-harness-deep-dive.md`
- `08_agentic_system/multi_agent/docs/part2_enterprise_multi_agent_system_implementation.md`