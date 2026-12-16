<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · page 4 Agentic Skills · fetched 2026-11-22 -->

# Agentic Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/sop-agentic-ft/.claude-plugin/marketplace.json](agentic/sop-agentic-ft/.claude-plugin/marketplace.json)
- [agentic/sop-agentic-ft/README.md](agentic/sop-agentic-ft/README.md)

</details>



The agentic skills framework in the `sop-monitoring-blueprints` repository bridges natural language user prompts and executable production code. By packaging domain-specific references, prompt workflows, and architectural rules into structured skill bundles—leveraging Claude plugin and marketplace models—developers can autonomously generate, evaluate, fine-tune, and deploy real-time SOP monitoring microservices and pipelines. 

For full technical details, see the child pages:
- [DeepStream SOP Skills (ds-sop-skills)](#4.1)
- [Fine-Tuning Agentic Skills (sop-agentic-ft)](#4.2)
- [VSS Integration Skills (vss-sop-skills)](#4.3)

---

## 4.1. DeepStream SOP Skills (`ds-sop-skills`)

The `ds-sop-skills` package provides the `deepstream-sop` skill, containing a `SKILL.md` workflow definition and an extensive reference library used to generate the NVIDIA DeepStream SOP Inference Microservice [agentic/ds-sop-skills/README.md:1-5](). Guided by `example_sop_prompt.md` and `eval_sop_prompt.md`, the coding agent compiles multi-stage pipelines encompassing GPU-accelerated event boundary detection via Triton CAPI, clip post-processing, Cosmos Reason VLM analysis, and SOP compliance verification [agentic/ds-sop-skills/README.md:10-21]().

For detailed workflows, reference catalog (`skill_01` through `skill_18`), and code generation sequences, see [DeepStream SOP Skills (ds-sop-skills)](#4.1).

```mermaid
graph TD
    sub-title["Natural Language to Code Entity Space: Inference Generation"]
    NL["User Prompt: @example_sop_prompt.md"] --> Agent["Claude / Codex Coding Agent"]
    Agent --> SkillDef["deepstream-sop/SKILL.md"]
    SkillDef --> Refs["Reference Library: skill_01..skill_18"]
    
    Refs --> Code1["SOPProcessManager / SOPVideoProcessor"]
    Refs --> Code2["missing_number_detector.py"]
    Refs --> Code3["ds_3d_action_pipeline.py"]
    
    Code1 --> Out["Generated Microservice: /ds_sop_microservice"]
    Code2 --> Out
    Code3 --> Out
```
Sources: [agentic/ds-sop-skills/README.md:3-62]()

---

## 4.2. Fine-Tuning Agentic Skills (`sop-agentic-ft`)

The `sop-agentic-ft` bundle implements a self-contained Claude plugin marketplace located at `.claude-plugin/marketplace.json` [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:1-12, agentic/sop-agentic-ft/README.md:1-5](). It houses specialized plugins designed to orchestrate data preparation, model training, evaluation, and root-cause analysis loops for both Vision-Language Models and temporal boundary detectors [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:13-120]().

```mermaid
graph TD
    sub-title["Natural Language to Code Entity Space: Fine-Tuning Marketplace"]
    Market["marketplace.json"] --> P1["sop-rca-plugin"]
    Market --> P2["sop-cr-finetuning-plugin"]
    Market --> P3["sop-ddm-finetuning-plugin"]
    Market --> P4["sop-data-augmentation-plugin"]
    Market --> P5["sop-evaluation-plugin"]
    Market --> P6["sop-ft-orchestrate-plugin"]

    P1 --> Mod1["Failure Pattern Analysis"]
    P2 --> Mod2["Cosmos-Reason2 Fine-Tuning"]
    P3 --> Mod3["DDM-Net Temporal Boundary Training"]
    P4 --> Mod4["7-Type QA & GQA Augmentation"]
    P5 --> Mod5["evaluation-ms HTTP Client"]
    P6 --> Mod6["Autonomous Import-to-Deploy Loop"]
```
Sources: [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:1-122](), [agentic/sop-agentic-ft/README.md:1-22]()

For configuration templates, launch scripts (`launch_vllm.sh`), and evaluation hooks, see [Fine-Tuning Agentic Skills (sop-agentic-ft)](#4.2).

---

## 4.3. VSS Integration Skills (`vss-sop-skills`)

The `vss-sop-skills` package coordinates the integration of generated SOP microservices into NVIDIA Video Streaming Sensor (VSS) deployments. It provides lifecycle skills—`vss-sop-build`, `vss-sop-deploy`, and `vss-sop-test`—backed by the `sop-build` helper utility, specialized references, and comprehensive test suites.

For deployment validation, integration scripts, and lifecycle test execution, see [VSS Integration Skills (vss-sop-skills)](#4.3).

---

