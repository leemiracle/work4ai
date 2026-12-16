<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 7 Additional Training Methods · fetched 2026-11-13 -->

# Additional Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [tests/experimental/test_gkd_trainer.py](tests/experimental/test_gkd_trainer.py)
- [tests/experimental/test_gold_trainer.py](tests/experimental/test_gold_trainer.py)
- [tests/experimental/test_utils.py](tests/experimental/test_utils.py)
- [tests/test_model_utils.py](tests/test_model_utils.py)
- [trl/experimental/gkd/gkd_config.py](trl/experimental/gkd/gkd_config.py)
- [trl/experimental/gkd/gkd_trainer.py](trl/experimental/gkd/gkd_trainer.py)
- [trl/experimental/gold/gold_config.py](trl/experimental/gold/gold_config.py)
- [trl/experimental/gold/gold_trainer.py](trl/experimental/gold/gold_trainer.py)
- [trl/experimental/utils.py](trl/experimental/utils.py)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)

</details>



This page provides a high-level overview of additional training algorithms and experimental trainers available in TRL beyond the core methods (SFT, DPO, GRPO, and RLOO). TRL organizes these supplementary methods into stable modules under `trl.trainer` and research-stage implementations under `trl.experimental`.

For details on core training methods, see pages [3](), [4](), [5](), and [6]().

---

## Architecture and Trainer Landscape

TRL maintains a clear separation between production-ready stable trainers and experimental research-stage algorithms. The base trainer infrastructure (`_BaseTrainer`) in [trl/trainer/base_trainer.py:63-143]() governs telemetry dispatch, model card generation, and common lifecycle hooks for all algorithms.

**Diagram: Natural Language Space to Code Entity Space for Supplementary Trainers**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        KTO["Kahneman-Tversky Optimization"]
        ORPO["Odds Ratio Preference Optimization"]
        OnlineDPO["Online Direct Preference Optimization"]
        Distill["On-Policy Knowledge Distillation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        KTOTrainer["trl.trainer.kto_trainer.KTOTrainer\n(or trl.experimental.kto)"]
        ORPOTrainer["trl.experimental.orpo.orpo_trainer.ORPOTrainer"]
        OnlineDPOTrainer["trl.experimental.online_dpo.online_dpo_trainer.OnlineDPOTrainer"]
        DistillationTrainer["trl.trainer.distillation_trainer.DistillationTrainer"]
    end

    KTO --> KTOTrainer
    ORPO --> ORPOTrainer
    OnlineDPO --> OnlineDPOTrainer
    Distill --> DistillationTrainer
```

Sources: [trl/trainer/base_trainer.py:37-60](), [trl/trainer/kto_trainer.py:21-36](), [trl/experimental/orpo/orpo_trainer.py:1-40](), [trl/trainer/distillation_trainer.py:1-50]()

---

## 7.1 KTO and Preference Optimization Variants

Preference optimization variants extend alignment beyond standard paired DPO data by leveraging unpaired binary feedback (Kahneman-Tversky Optimization) or integrating preference penalties directly into supervised fine-tuning objectives (ORPO, CPO, A2PO). These methods address limitations in data collection and training stability.

For detailed documentation, configuration parameters, and code examples, see [KTO and Preference Optimization Variants](#7.1).

Sources: [docs/source/_toctree.yml:110-128](), [trl/trainer/kto_trainer.py:21-36]()

---

## 7.2 Online and Multi-Agent Methods

Online and on-policy methods generate completions dynamically during training rather than relying entirely on static datasets. This category includes `OnlineDPOTrainer`, `GKDTrainer`, `IWOPDTrainer`, and related multi-agent or environment-interacting algorithms under `trl.experimental`. These trainers allow models to explore state spaces and learn from self-generated outputs or live reward judges.

For detailed documentation and architectural patterns, see [Online and Multi-Agent Methods](#7.2).

Sources: [docs/source/_toctree.yml:104-128](), [trl/experimental/gkd/gkd_trainer.py:54-110]()

---

## 7.3 Self-Distillation and Experimental Trainers

The research-stage namespace under `trl.experimental/` hosts advanced distillation and self-improvement algorithms, including `SDFTTrainer`, `SDPOTrainer`, `GOLDTrainer`, `GKDTrainer`, and server-based distillation utilities. These implementations explore novel objectives like Generalized Jensen-Shannon Divergence, token-level logit distillation, and cross-tokenizer alignment.

For comprehensive coverage of experimental trainers, see [Self-Distillation and Experimental Trainers](#7.3).

Sources: [docs/source/_toctree.yml:114-132](), [trl/experimental/gold/gold_trainer.py:45-55]()

---

## 7.4 On-Policy Distillation (`DistillationTrainer`)

`DistillationTrainer` is the stable production-grade implementation for knowledge distillation in TRL [trl/trainer/distillation_trainer.py:1-50](). It supports generalized Jensen-Shannon Divergence (JSD) loss, chunked divergence kernels, teacher/student `lm_head` projection, tool suffix handling, and asynchronous distillation variants to compress large foundation models efficiently.

For complete technical specifications, see [On-Policy Distillation (DistillationTrainer)](#7.4).

Sources: [docs/source/_toctree.yml:20-22](), [trl/trainer/distillation_trainer.py:1-50]()

---

**Diagram: Code Hierarchy for Distillation and Preference Methods**

```mermaid
flowchart LR
    subgraph Stable["Stable Namespace"]
        DT["DistillationTrainer\n[trl/trainer/distillation_trainer.py]"]
        KT["KTOTrainer\n[trl/trainer/kto_trainer.py]"]
    end

    subgraph Experimental["Experimental Namespace"]
        GT["GKDTrainer\n[trl/experimental/gkd/gkd_trainer.py]"]
        GOT["GOLDTrainer\n[trl/experimental/gold/gold_trainer.py]"]
        ODT["OnlineDPOTrainer\n[trl/experimental/online_dpo/]"]
    end

    Base["_BaseTrainer\n[trl/trainer/base_trainer.py]"] --> DT
    Base --> KT
    Base --> GT
    Base --> GOT
    Base --> ODT
```

Sources: [trl/trainer/base_trainer.py:63-80](), [trl/experimental/gkd/gkd_trainer.py:54-60](), [trl/experimental/gold/gold_trainer.py:45-55]()

---

