<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 10 Model Artifacts and Planning · fetched 2026-11-19 -->

# Model Artifacts and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tests/terminal/test_own_files.py](tests/terminal/test_own_files.py)
- [tools/gguf_reader.py](tools/gguf_reader.py)
- [tools/test_setup_shard_check.py](tools/test_setup_shard_check.py)

</details>



This section covers how raw GGUF model files are parsed, validated, organized into memory, and budgeted for execution on consumer hardware under tiered offload constraints. Strata avoids external heavy dependencies (such as `ggml`) for artifact ingestion by implementing a dedicated, header-safe GGUF v3 reader and a strict arithmetic memory planner.

For details, see the child pages:
- [GGUF Reader and Dequantization](#10.1)
- [Execution Planner and Weight Layout](#10.2)
- [Packing and Inspection Tools](#10.3)
- [Qwen3.6 Engine and Parity Tooling](#10.4)

---

## 10.1. GGUF Reader and Dequantization

Strata ingests model files via a custom, standalone GGUF v3 parser implemented in `tools/gguf_reader.py` and reflected in `include/strata/artifact/gguf_reader.hpp`. It uses memory mapping and a bounds-checked cursor to safely parse metadata Key-Value pairs, tensor directories, and multi-shard files (`split.*` keys) without relying on external libraries [tools/gguf_reader.py:1-60](). The reader enforces strict shard geometry checks and provides mapping tables for custom quantization formats like PrismML ternary 2-bit encoding (`Q2_0`, 64 elements per block, 18 bytes per block) as well as `IQ2_XS`, `IQ3_XXS`, and trellis types (`TQ2_T`, `TQK6`, `TQK7`) via `BLOCK_GEOMETRY` [tools/gguf_reader.py:42-60]().

For a complete breakdown of GGUF parsing logic, shard splitting, geometry checks, scalar dequantization reference paths, quant formats (`Q2_0`, `IQ2_XS`, `IQ3_XXS`, `NVFP4`, trellis quants), and model family detection, see [GGUF Reader and Dequantization](#10.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw GGUF Model Shards"]
        B["Memory-Mapped Parser"]
        C["Architecture & Geometry Validation"]
        D["Quantization Formats & Trellis Quants"]
    end
    subgraph "Code Entity Space"
        E["GGUFFile"] --> F["tools/gguf_reader.py"]
        F --> G["BLOCK_GEOMETRY"]
        G --> H["TensorInfo"]
        I["tests/terminal/test_own_files.py"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 10.1: Bridging raw GGUF artifact ingestion to `GGUFFile` and validation utilities.*

Sources: `tools/gguf_reader.py:1-60`, `tests/terminal/test_own_files.py:1-50`

---

## 10.2. Execution Planner and Weight Layout

The execution planner computes exact memory allocations for model geometry, balancing dense weights, KV cache, indexer keys, recurrent state, and dynamic expert-cache slots within a fixed hardware VRAM budget. Because expert weights span tens of gigabytes and must reside partially in host RAM or SSD, the planner treats VRAM allocation as a strict arithmetic constraint [include/strata/prefill/prefill.hpp:1-85]().

For details on arithmetic planning formulas, `weights.cpp`, `layout.cpp`, VRAM slot budgeting, CPU-side expert layout, split rules, and resident plan mirrors, see [Execution Planner and Weight Layout](#10.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hardware VRAM Budget"]
        B["Arithmetic Memory Planning"]
        C["Expert Cache Slots & Resident Plan"]
        D["Dense & Quantized Weight Layouts"]
    end
    subgraph "Code Entity Space"
        E["strata::prefill::Prefill"] --> F["include/strata/prefill/prefill.hpp"]
        G["src/prefill/prefill.cpp"] --> H["PrefillStats"]
        I["include/strata/spec/window_rule.hpp"] --> J["WindowRuleIn"]
        K["src/spec/window_rule_test.cpp"] --> L["choose_window"]
    end
    A --> E
    B --> F
    C --> G
    D --> I
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Figure 10.2: Bridging execution planning and window budgeting concepts to core C++ components.*

Sources: `include/strata/prefill/prefill.hpp:1-85`, `src/prefill/prefill.cpp:1-50`, `include/strata/spec/window_rule.hpp:1-40`, `src/spec/window_rule_test.cpp:1-45`

---

## 10.3. Packing and Inspection Tools

Model files undergo offline transformations, packaging, and validation via utilities housed in the `tools/` directory. These scripts and binaries (`strata_pack`, `pack_layer`, `iq_pack`, `mtp_rt/mtp_fetch`, `tokenizer`, `strata_inspect`) prepare indices, compress weights into native binary layouts optimized for GPU streaming, and inspect format integrity [tools/test_setup_shard_check.py:1-40]().

For comprehensive documentation on `strata_pack`, layer serialization, quantization quality bounds, scoping utilities, and local packaging tools, see [Packing and Inspection Tools](#10.3).

Sources: `tools/gguf_reader.py:1-40`, `tools/test_setup_shard_check.py:1-40`

---

## 10.4. Qwen3.6 Engine and Parity Tooling

The Qwen3.6 engine implementation features specialized CUDA kernels (`q36_kernels.cuh`, `q36_engine.cu`) and reference paths (`q36ref.cu`) to support its architecture [src/program/generate.cpp:131-133](). To verify correctness, a suite of parity and comparison tools is provided under `tools/qwen35`, including comparison dumps, KL divergence calculators, multilingual prompt testing, and VRAM refusal probes [CMakeLists.txt:1-30]().

For details on the Qwen3.6 engine, model family detection, and validation harnesses, see [Qwen3.6 Engine and Parity Tooling](#10.4).

Sources: `src/program/generate.cpp:130-135`, `CMakeLists.txt:1-30`

---

