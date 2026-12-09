<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 5 Optional Heavy Backends and Harnesses · fetched 2026-11-28 -->

# Optional Heavy Backends and Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/Dockerfile.ctrlregen](service/Dockerfile.ctrlregen)
- [service/scripts/requirements-ctrlregen.txt](service/scripts/requirements-ctrlregen.txt)
- [service/scripts/requirements-markllm.txt](service/scripts/requirements-markllm.txt)
- [service/scripts/requirements-synthid-scorer.txt](service/scripts/requirements-synthid-scorer.txt)
- [service/scripts/setup_markdiffusion.sh](service/scripts/setup_markdiffusion.sh)
- [service/scripts/setup_markllm.sh](service/scripts/setup_markllm.sh)

</details>



The `watermarks-remover` architecture isolates research-grade, heavy machine learning backends and evaluation harnesses from the core production removal pipeline. These optional dependencies—including specialized text watermark verifiers, generative diffusion purifiers, spectral pixel scoring sidecars, and black-box watermark stealing modules—are license-restricted, computationally expensive, and depend on exact pinned framework versions (`torch`, `transformers`, `diffusers`). They are never bundled into the core distribution images or installed by default. Instead, they are bootstrapped on demand via dedicated shell scripts [service/scripts/setup_markllm.sh:1-133](), containerized in isolated sidecar Dockerfiles [service/Dockerfile.ctrlregen:1-66](), and governed by explicit environment configuration and strict requirements lockfiles [service/scripts/requirements-markllm.txt:1-35]().

```mermaid
graph TD
    sub5["Optional Heavy Backends"]
    sub5 --> synthid["SynthID Scorers (Pixel & Text)"]
    sub5 --> harness["MarkLLM, MarkDiffusion, CtrlRegen"]
    sub5 --> stealer["Watermark Stealing Module (stealer/)"]
    
    synthid -->|"References"| reqsSynth["service/scripts/requirements-synthid-scorer.txt"]
    harness -->|"Bootstrap"| setupMark["service/scripts/setup_markllm.sh"]
    harness -->|"Containerize"| dockerCtrl["service/Dockerfile.ctrlregen"]
    harness -->|"Isolate Pins"| reqsCtrl["service/scripts/requirements-ctrlregen.txt"]

    Sources: service/scripts/requirements-markllm.txt:1-36, service/scripts/requirements-synthid-scorer.txt:1-18, service/scripts/requirements-ctrlregen.txt:1-33, service/scripts/setup_markllm.sh:1-134, service/Dockerfile.ctrlregen:1-67
```

Sources: `service/scripts/requirements-markllm.txt:1-36`, `service/scripts/requirements-synthid-scorer.txt:1-18`, `service/scripts/requirements-ctrlregen.txt:1-33`, `service/scripts/setup_markllm.sh:1-134`, `service/Dockerfile.ctrlregen:1-67`

---

## 5.1 SynthID Scorers (Pixel and Text)

The system supports reverse-engineered SynthID detection for both text and pixel domains via dedicated sidecars and adapters. These rely on specialized spectral codebooks, numerical scoring scripts, and isolated Python environments. Pixel scoring uses strict version pins for scientific libraries to ensure stable array manipulation and frequency domain analysis [service/scripts/requirements-synthid-scorer.txt:1-17](). 

For full technical details on the `score_synthid.py` adapter, exit codes, spectral artifact recovery, `synthid_score_server.py` and `synthid_text_server.py` sidecars, bootstrap scripts (`setup_synthid.sh`/`.ps1`), and `Dockerfile.synthid`, see [SynthID Scorers (Pixel and Text)](#5.1).

Sources: `service/scripts/requirements-synthid-scorer.txt:1-18`

---

## 5.2 MarkLLM, MarkDiffusion, and CtrlRegen

The optional research harnesses provide verification and purification capabilities for generative AI watermarks across text and image domains:
- **MarkLLM**: Implements statistical text watermark detection harnesses (such as KGW and SynthID text variants) through explicit framework locking and sparse-checkout mechanisms [service/scripts/setup_markllm.sh:1-133](), [service/scripts/requirements-markllm.txt:1-35]().
- **MarkDiffusion**: Provides image-watermark evaluation and purification scripts via PyPI or editable checkouts [service/scripts/setup_markdiffusion.sh:1-137]().
- **CtrlRegen**: Implements pixel-domain removal through containerized isolation (`mertizci/noai-watermark`), running under an unprivileged system user (`remover`) with pinned historical ML dependencies (`diffusers==0.27.2`, `transformers==4.37.2`) [service/Dockerfile.ctrlregen:1-66](), [service/scripts/requirements-ctrlregen.txt:1-32]().

```mermaid
graph TD
    NLSpace["User Natural Language Request"] --> SetupScript["setup_markllm.sh / setup_markdiffusion.sh"]
    SetupScript --> SparseClone["Git Sparse Checkout (THU-BPM)"]
    SparseClone --> VenvCreate["Create Isolated .venv"]
    VenvCreate --> TorchInstall["Install Platform-Specific torch"]
    TorchInstall --> ReqInstall["Install Pinned requirements-*.txt"]
    ReqInstall --> CodeExec["Run Detection / Harness Script"]

    Sources: service/scripts/setup_markllm.sh:1-134, service/scripts/setup_markdiffusion.sh:1-138, service/scripts/requirements-markllm.txt:1-36
```

For complete technical specifications, license caveats, and container security profiles, see [MarkLLM, MarkDiffusion, and CtrlRegen](#5.2).

Sources: `service/scripts/requirements-markllm.txt:1-36`, `service/scripts/setup_markllm.sh:1-134`, `service/scripts/setup_markdiffusion.sh:1-138`, `service/Dockerfile.ctrlregen:1-67`, `service/scripts/requirements-ctrlregen.txt:1-33`

---

## 5.3 Watermark Stealing Research Module (stealer/)

The codebase includes an isolated research module (`stealer/`) designed to analyze the robustness of statistical watermarks through black-box querying and parameter estimation. It features corpus generation (`download_prompts.py`), context tokenization counters (`tokens.py`), statistical estimators (`scorer.py`), and a CLI query-build-detect pipeline (`steal.py`). 

For details on the $s^*$ estimator, demote/promote tactics, and responsible research guidelines, see [Watermark Stealing Research Module (stealer/)](#5.3).

Sources: `service/scripts/requirements-markllm.txt:1-36`

---

