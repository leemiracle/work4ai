<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 3 Inference System · fetched 2026-11-19 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



Overview of the `src/yue2` inference package, detailing the `YuE2Pipeline` architecture, supporting modules, and pipeline stages that unify symbolic music composition and acoustic generation [src/yue2/pipeline.py:121]().

For full technical specifications, see the child pages covering [Generation Pipeline and Request Protocol](#3.1), [Model Implementations: AR, NAR and VAE](#3.2), [Tokenization and Symbolic Plans](#3.3), [Performance Backends and Memory](#3.4), and [Artifacts, Storage and Reproducibility](#3.5).

Sources: [src/yue2/pipeline.py:1-147]()

## Pipeline Architecture and Module Map

The `src/yue2` package implements a staged pipeline that orchestrates text prompts, style tags, and optional ABC notation through an Autoregressive (AR) transformer, a non-autoregressive (NAR) flow-matching head, and a VAE latent decoder [src/yue2/pipeline.py:121]().

### System Architecture to Code Entity Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        Style["Style Prompt & Lyrics"]
        ABC["ABC Score Input"]
    end

    subgraph "CodeEntitySpace"
        Req["SongRequest / GenerationConfig\nsrc/yue2/protocol.py"]
        Pipe["YuE2Pipeline\nsrc/yue2/pipeline.py"]
        Tok["YuE2TextTokenizer\nsrc/yue2/tokenizer.py"]
        AR["AR Transformer\nsrc/yue2/modeling_yue2.py"]
        NAR["Flow-Matching NAR Head\nsrc/yue2/nar.py"]
        VAE["Latent VAE Decoder\nsrc/yue2/modeling_vae.py"]
        Fast["Performance Backends\nsrc/yue2/fast.py"]
        Store["Artifact Storage\nsrc/yue2/storage.py"]
    end

    Style --> Req
    ABC --> Req
    Req --> Pipe
    Pipe --> Tok
    Tok --> AR
    AR --> NAR
    NAR --> VAE
    Pipe -.-> Fast
    Pipe -.-> Store
```

Sources: [src/yue2/protocol.py:1-40](), [src/yue2/pipeline.py:1-147]()

### Data Flow and Execution Stages

```mermaid
flowchart LR
    subgraph "ExecutionStages"
        P["SymbolicPlan.save()\nsrc/yue2/pipeline.py:28"]
        S["SemanticResult\nsrc/yue2/pipeline.py:67"]
        R["SongResult\nsrc/yue2/pipeline.py:75"]
    end

    Req["SongRequest"] --> P
    P --> S
    S --> R
```

Sources: [src/yue2/pipeline.py:20-119]()

## Inference Package Modules

The inference package is divided into discrete functional modules managing request validation, tokenization, transformer modeling, decoding backends, and result serialization:

| Module | Core Classes / Functions | Primary Responsibility |
| :--- | :--- | :--- |
| `src/yue2/protocol.py` | `SongRequest`, `GenerationConfig`, `SongResult` | Request schema validation, token prefixes, and special ID constants |
| `src/yue2/pipeline.py` | `YuE2Pipeline`, `SymbolicPlan`, `SongResult` | Staged execution (`plan`, `generate_semantic`, `synthesize`, `decode`) |
| `src/yue2/tokenizer.py` | `YuE2TextTokenizer` | Multimodal text tokenization and codec token offset handling |
| `src/yue2/symbolic.py` | `SymbolicPlan` | ABC notation parsing, intermediate storage, and hash verification |
| `src/yue2/modeling_yue2.py` | `YuE2ForCausalLM` | Autoregressive transformer backbone for structure, melody, and semantics |
| `src/yue2/nar.py` | `YuE2NARModel` | Non-autoregressive flow-matching head for acoustic latent generation |
| `src/yue2/modeling_vae.py` | `YuE2VAE` | Latent audio decoder converting codes to 48 kHz stereo waveforms |
| `src/yue2/fast.py` | `FastBackend`, `vLLMWrapper` | Performance runtimes, vLLM acceleration, CUDA graph capture, and offload |
| `src/yue2/storage.py` | `ModelStorage`, `ArtifactManager` | Weight resolution from Hugging Face/local directories, hash manifests |

Sources: [src/yue2/protocol.py:1-50](), [src/yue2/pipeline.py:1-120](), [src/yue2/tokenizer.py:1-40](), [src/yue2/modeling_yue2.py:1-50](), [src/yue2/nar.py:1-30](), [src/yue2/modeling_vae.py:1-30](), [src/yue2/fast.py:1-40](), [src/yue2/storage.py:1-50]()

## Sub-Topics and Child Pages

### 3.1 Generation Pipeline and Request Protocol
The `YuE2Pipeline` class exposes modular entry points corresponding to pipeline stages: plan generation, semantic generation, synthesis, and VAE decoding [src/yue2/pipeline.py:121](). Requests are structured via `SongRequest` and `GenerationConfig` data classes defined in `protocol.py`, which manage special token IDs, token prefixes, chain-of-thought flags, and configuration constraints [src/yue2/pipeline.py:1-15]().
For details, see [Generation Pipeline and Request Protocol](#3.1).

Sources: [src/yue2/pipeline.py:1-147](), [src/yue2/protocol.py:1-20]()

### 3.2 Model Implementations: AR, NAR and VAE
Music generation combines multiple neural architectures. `modeling_yue2.py` houses the large Autoregressive (AR) transformer responsible for predicting symbolic plans and semantic tokens. `nar.py` implements a non-autoregressive flow-matching head that models acoustic latents via ODE steps. `modeling_vae.py` provides the variational autoencoder decoder, translating latents into high-fidelity stereo waveforms, while sampling loops handle token generation [src/yue2/pipeline.py:10-15]().
For details, see [Model Implementations: AR, NAR and VAE](#3.2).

Sources: [src/yue2/pipeline.py:10-15](), [src/yue2/modeling_yue2.py:1-200](), [src/yue2/nar.py:1-150](), [src/yue2/modeling_vae.py:1-100]()

### 3.3 Tokenization and Symbolic Plans
Text input, lyrics, and symbolic notation are processed by `YuE2TextTokenizer`. ABC notation serves as an editable intermediate symbolic plan managed by `SymbolicPlan`, supporting save/load mechanisms, codec token offset transformations, and SHA-256 hash verification to guarantee reproducibility across edits [src/yue2/pipeline.py:20-64]().
For details, see [Tokenization and Symbolic Plans](#3.3).

Sources: [src/yue2/pipeline.py:20-64](), [src/yue2/tokenizer.py:1-100]()

### 3.4 Performance Backends and Memory
To manage memory budgets and accelerate generation, `fast.py` implements pluggable execution backends including torch eager mode and vLLM integration. It manages CUDA graph captures, weight quantization, AR model offloading between pipeline stages, and real-time progress reporting [src/yue2/pipeline.py:121-147]().
For details, see [Performance Backends and Memory](#3.4).

Sources: [src/yue2/pipeline.py:121-147]()

### 3.5 Artifacts, Storage and Reproducibility
`storage.py` handles model identity resolution, local caching under `models/`, and manifest verification. It tracks input/output artifacts such as `result.json` and `plan.json`, ensuring deterministic seeding and exact-plan reuse across generations [src/yue2/pipeline.py:28-42]().
For details, see [Artifacts, Storage and Reproducibility](#3.5).

Sources: [src/yue2/pipeline.py:28-42](), [src/yue2/storage.py:1-120]()

---

