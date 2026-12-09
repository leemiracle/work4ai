<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 12 Patterns and Recipes · fetched 2026-11-28 -->

# Patterns and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NNsight_Walkthrough.ipynb](NNsight_Walkthrough.ipynb)
- [docs/patterns/index.md](docs/patterns/index.md)
- [docs/patterns/remote-dataset-sweep.md](docs/patterns/remote-dataset-sweep.md)
- [docs/patterns/remote-training.md](docs/patterns/remote-training.md)

</details>





This page serves as a high-level parent guide for interpretability patterns implemented within NNsight. These recipes leverage core library mechanisms—such as deferred execution, proxy-based interception, and cross-invoke state sharing—to inspect, modify, and analyze neural network behaviors.

For comprehensive code examples, variations, and potential gotchas, refer to the following child pages:
- [Reading Patterns: Logit Lens, Probing, Attention](#12.1) — Logit lens, linear probing, attention pattern extraction, and per-head attention analysis.
- [Intervention Patterns: Patching, Steering, Ablation](#12.2) — Activation patching, ablation, steering vectors, SAE/auxiliary module integration, and multi-prompt comparison.
- [Gradient and Attribution Patterns](#12.3) — Gradient-based attribution and attribution patching workflows.

Sources: [docs/patterns/index.md:9-18](), [src/nnsight/intervention/tracer.py:1-50]()

---

## 12.1 Reading Patterns: Logit Lens, Probing, Attention

Reading patterns allow researchers to extract and interpret internal model states without disrupting forward execution. The **Logit Lens** applies final layer norms and unembedding heads (`lm_head`) to intermediate residual stream states to decode layer-wise prediction trajectories. **Linear Probing** trains classifiers on cached activations to evaluate feature decodability across model depths. **Attention Pattern Extraction** and **Per-Head Analysis** isolate query-key dot products and slice outputs by attention head indices using `.source` and tensor slicing.

For details, see [Reading Patterns: Logit Lens, Probing, Attention](#12.1).

**Natural Language to Code Entity Space: Reading Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Lens[""Logit Lens Layer-wise Decoding""]
        NL_Probe[""Linear Probe Feature Decodability""]
        NL_Head[""Per-Head Attention Extraction""]
    end

    subgraph "CodeEntitySpace"
        CE_LmHead[""model.lm_head""]
        CE_LnF[""model.transformer.ln_f""]
        CE_BlockOutput[""block.output""]
        CE_Source[""module.source""]
    end

    NL_Lens --> CE_BlockOutput
    CE_BlockOutput --> CE_LnF
    CE_LnF --> CE_LmHead
    NL_Probe --> CE_BlockOutput
    NL_Head --> CE_Source
```
Sources: [docs/patterns/logit-lens.md:17-25](), [src/nnsight/intervention/envoy.py:239-245]()

Sources: [docs/patterns/logit-lens.md:9-25](), [docs/patterns/probing.md:11-16]()

---

## 12.2 Intervention Patterns: Patching, Steering, Ablation

Intervention patterns actively modify a model's internal representations to establish causal relationships. **Activation Patching** swaps activations between clean and corrupted runs using cross-invoke synchronization via `tracer.barrier(n)`. **Steering** injects precomputed directional vectors into the residual stream (`+=`) to guide generation. **Ablation** removes functional contributions through zero, mean, or resampling strategies. Furthermore, **Sparse Autoencoders (SAEs)** and auxiliary modules can be mounted dynamically as submodules or called inline with hooks.

For details, see [Intervention Patterns: Patching, Steering, Ablation](#12.2).

**Natural Language to Code Entity Space: Intervention Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Patch[""Activation Patching Causal Mediation""]
        NL_Steer[""Vector Steering ActAdd""]
        NL_Ablate[""Zero and Mean Ablation""]
    end

    subgraph "CodeEntitySpace"
        CE_Barrier[""tracer.barrier(n)""]
        CE_Invoke[""tracer.invoke()""]
        CE_Output[""module.output""]
        CE_Add[""__iadd__ / += operator""]
    end

    NL_Patch --> CE_Invoke
    NL_Patch --> CE_Barrier
    NL_Steer --> CE_Output
    NL_Steer --> CE_Add
    NL_Ablate --> CE_Output
```
Sources: [docs/patterns/index.md:32-41](), [src/nnsight/intervention/tracing/tracer.py:551-560]()

Sources: [docs/patterns/index.md:32-35](), [src/nnsight/intervention/tracing/tracer.py:551-560]()

---

## 12.3 Gradient and Attribution Patterns

Gradient-based techniques rely on backward passes within intervention contexts to compute saliency and feature attribution. By wrapping metrics in `metric.backward()`, NNsight allows access to `.grad` properties on intermediate activations and model parameters during backpropagation. **Attribution Patching** linearizes activation patching effects by multiplying corrupt-run gradients with clean-versus-corrupt activation differences, providing a fast first-order approximation for causal circuits.

For details, see [Gradient and Attribution Patterns](#12.3).

Sources: [docs/patterns/index.md:41]()

---

## 12.4 Remote Patterns: Dataset Sweeps and Training

NNsight supports running complex interpretability workflows remotely on the NDIF platform. This enables scaling analyses to large datasets and models without local resource constraints. Key patterns include **Remote Dataset Sweeps**, where datasets are loaded directly on the server, and only aggregated results are returned, minimizing data transfer. Similarly, **Remote Training** allows for training small components like LoRA adapters or steering vectors entirely on the server, with the optimizer loop and parameter updates occurring remotely, and only the final trained weights being returned to the client. These patterns emphasize minimizing data transfer by performing computations and reductions server-side within a single remote session.

For details, see [Remote Patterns and Sessions](../remote/remote-session.md) and [Remote Backends and Job Lifecycle](../remote/remote-backend.md).

**Natural Language to Code Entity Space: Remote Patterns**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_RemoteSweep[""Remote Dataset Sweep""]
        NL_RemoteTrain[""Remote Parameter Training""]
    end

    subgraph "CodeEntitySpace"
        CE_SessionRemote[""model.session(remote=True)""]
        CE_LoadDataset[""datasets.load_dataset()""]
        CE_NNSightSave[""nnsight.save()""]
        CE_Optimizer[""torch.optim.AdamW()""]
        CE_LoRAClass[""LoRA(torch.nn.Module)""]
        CE_ModuleDevice[""module.device""]
        CE_DetachSave[""adapter.WA.detach().save()""]
    end

    NL_RemoteSweep --> CE_SessionRemote
    NL_RemoteSweep --> CE_LoadDataset
    NL_RemoteSweep --> CE_NNSightSave
    NL_RemoteTrain --> CE_SessionRemote
    NL_RemoteTrain --> CE_LoadDataset
    NL_RemoteTrain --> CE_Optimizer
    NL_RemoteTrain --> CE_LoRAClass
    NL_RemoteTrain --> CE_ModuleDevice
    NL_RemoteTrain --> CE_DetachSave
```
Sources: [docs/patterns/remote-dataset-sweep.md:9-11](), [docs/patterns/remote-dataset-sweep.md:40-41](), [docs/patterns/remote-dataset-sweep.md:81-82](), [docs/patterns/remote-training.md:9-13](), [docs/patterns/remote-training.md:59-60](), [docs/patterns/remote-training.md:90-91](), [src/nnsight/intervention/serialization.py](), [src/nnsight/modeling/mixins/remotable.py]()

---

