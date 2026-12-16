<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · extra page Pipeline State Objects and Offline PSO Baking · fetched 2026-11-16 -->

# Pipeline State Objects and Offline PSO Baking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100E95004038000/README.md](dm/games/0100E95004038000/README.md)
- [dm/games/0400486024DEC000/bench.tsv](dm/games/0400486024DEC000/bench.tsv)
- [dm/games/0400486024DEC000/pso_manifest.tsv](dm/games/0400486024DEC000/pso_manifest.tsv)
- [dm/gfx/nvn/nvn_pso_skey.h](dm/gfx/nvn/nvn_pso_skey.h)
- [dm/gfx/tests/t_geometry_hazards.m](dm/gfx/tests/t_geometry_hazards.m)
- [dm/gfx/tests/t_logic.m](dm/gfx/tests/t_logic.m)
- [dm/gfx/tests/t_pso_bundle.m](dm/gfx/tests/t_pso_bundle.m)
- [dm/gfx/tests/t_pso_skey.m](dm/gfx/tests/t_pso_skey.m)
- [dm/gfx/tests/t_pso_warm.m](dm/gfx/tests/t_pso_warm.m)
- [dm/gfx/tests/test_dmsh_logic.py](dm/gfx/tests/test_dmsh_logic.py)
- [dm/gfx/tools/dmsh_dryrun.py](dm/gfx/tools/dmsh_dryrun.py)
- [dm/gfx/tools/dmsh_logic.py](dm/gfx/tools/dmsh_logic.py)
- [dm/gfx/tools/dmsh_mtlcache.py](dm/gfx/tools/dmsh_mtlcache.py)
- [dm/gfx/tools/pso_offline.py](dm/gfx/tools/pso_offline.py)
- [dm/tools/tests/test_dmsh_layer_out.py](dm/tools/tests/test_dmsh_layer_out.py)
- [dm/tools/tests/test_pso_offline.py](dm/tools/tests/test_pso_offline.py)
- [dm/tools/tests/test_shader_package_keys.py](dm/tools/tests/test_shader_package_keys.py)
- [dm/tools/tests/test_shader_toolchain_cache.py](dm/tools/tests/test_shader_toolchain_cache.py)

</details>



This page details the offline Pipeline State Object (PSO) baking subsystem, centered around `dm/gfx/tools/pso_offline.py`, which pre-compiles pipeline base templates into Metal 4 pipeline archives (`.mtl4a`) using `metal-tt` [dm/gfx/tools/pso_offline.py:1-20](). This pre-baking mechanism bypasses costly runtime shader compilation stutters on Apple Silicon devices during first launch.

---

## 1. Offline Archive Generation (`pso_offline.py`)

The script `dm/gfx/tools/pso_offline.py` constructs Metal 4 pipeline archives offline on a host Mac [dm/gfx/tools/pso_offline.py:1-4](). It reads shader pairs, validates chain versions, inspects compiled library headers, and drives `metal-tt` to bundle pipeline bases into architecture-specific archives [dm/gfx/tools/pso_offline.py:14-20]().

### Core Functions and Data Flow

- `pair_text(paths)`: Reads and concatenates byte contents from `shader_pairs.tsv` and `pso_pairs.tsv` [dm/gfx/tools/pso_offline.py:56-58]().
- `read_pairs(text)`: Parses byte streams into ordered lists of `(vertex key, pixel key)` tuples while filtering out empty lines, comments, and duplicates [dm/gfx/tools/pso_offline.py:61-68]().
- `stamp(chain, zero, text)`: Generates the host prebuild stamp containing the chain version, depth mode (`near=0` vs `near=-w`), and a truncated SHA-256 digest of the pair list [dm/gfx/tools/pso_offline.py:51-55] (tested in `dm/tools/tests/test_pso_offline.py:53-56]()).
- `functions(path)`: Parses `.metallib` headers to extract entry names and check for declared function constants via `NAME` and `CNST` tags [dm/gfx/tools/pso_offline.py:42-43] (exercised in `dm/tools/tests/test_pso_offline.py:69-87]()).
- `plan(lib_dir, chain, pairs, zero)`: Evaluates shader reflection files (`_b.json`) to determine which pairs qualify for base extraction, leaving unspecializable or edge-case shaders to be compiled dynamically at runtime [dm/gfx/tools/pso_offline.py:87-118]() (tested in `dm/tools/tests/test_pso_offline.py:89-114]()).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shader Pair Files"]
        B["Reflection Files"]
        C["Metal Archival"]
    end

    subgraph "Code Entity Space"
        D["pair_text(paths)"]
        E["read_pairs(text)"]
        F["functions(path)"]
        G["plan(lib_dir, chain, pairs, zero)"]
        H["stamp(chain, zero, text)"]
    end

    A --> D
    D --> E
    E --> G
    B --> F
    F --> G
    G --> H
    H --> I["Metal 4 Archive (.mtl4a)"]

    Sources: dm/gfx/tools/pso_offline.py:42-118, dm/tools/tests/test_pso_offline.py:49-114
```

Sources: [dm/gfx/tools/pso_offline.py:42-118](), [dm/tools/tests/test_pso_offline.py:49-114]()

---

## 2. Shader Pairs, Manifests, and Base Planning

Profiles declare shader pairings via `shader_pairs.tsv` and `pso_pairs.tsv` alongside prewarm seed lists (`pso_manifest.tsv`) [dm/gfx/tools/pso_offline.py:5-7](), [dm/games/0400486024DEC000/pso_manifest.tsv:1-6](). The offline planning phase evaluates these pairs against strict inclusion rules.

### Exclusions and Hybrid Pipelines
A pipeline pair is excluded from offline base generation and deferred to runtime device compilation (`rest_pairs.tsv`) if:
- The reflection corresponds to a mismatched chain version or lacks required metadata [dm/gfx/tools/pso_offline.py:8-10]().
- The vertex shader expects stage inputs but lacks a corresponding vertex pulling library (`_bp`) [dm/gfx/tools/pso_offline.py:8-9]().
- The vertex library writes the render target layer (`render_target_array_index`) [dm/gfx/tools/pso_offline.py:9]().
- The pixel shader reads `primitive_id`, requiring whole-pipeline assembly [dm/gfx/tools/pso_offline.py:9-10]().
- The functions declare function constants, which cannot be statically resolved without device specialization [dm/gfx/tools/pso_offline.py:11-12]().

### Pipeline Key Normalization
Pipeline keys are normalized using `pso_key_norm` [dm/gfx/nvn/nvn_pso_skey.h:27-33]() from `dm/gfx/nvn/nvn_pso_skey.h`, which strips unused blend factors, color masks for unattached targets, and aligns depth-stencil formats [dm/gfx/nvn/nvn_pso_skey.h:23-33]().

Sources: [dm/gfx/tools/pso_offline.py:5-12](), [dm/gfx/nvn/nvn_pso_skey.h:23-33](), [dm/games/0400486024DEC000/pso_manifest.tsv:1-6]()

---

## 3. Serializable Pipeline Keys (`pso_skey`)

Runtime and offline systems coordinate using serialized pipeline keys (`pso_skey`), defined in `dm/gfx/nvn/nvn_pso_skey.h` [dm/gfx/nvn/nvn_pso_skey.h:17-23](). These keys provide stable hexadecimal representations for state objects, prewarm manifests, and cache lookups.

### Key Operations and Validation
- `pso_skey_from()`: Populates a serializable key struct from raw `pso_key` structures and shader stage objects [dm/gfx/nvn/nvn_pso_skey.h:35-44]().
- `pso_skey_hex()`: Serializes a `pso_skey` structure into a fixed-width hexadecimal string [dm/gfx/nvn/nvn_pso_skey.h:46-51]().
- `pso_skey_parse()`: Validates and parses hex strings back into `pso_skey` instances, supporting backward compatibility with older prewarm row formats lacking alpha-test or high-attribute fields [dm/gfx/nvn/nvn_pso_skey.h:53-66]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pipeline State Object"]
        B["Prewarm Manifest Row"]
    end

    subgraph "Code Entity Space"
        C["pso_key struct"]
        D["pso_skey_from()"]
        E["pso_skey_hex()"]
        F["pso_skey_parse()"]
    end

    A --> C
    C --> D
    B --> F
    D --> E
    E --> F
    F --> G["Validated pso_skey"]

    Sources: dm/gfx/nvn/nvn_pso_skey.h:1-77, dm/gfx/tests/t_pso_skey.m:1-98
```

Sources: [dm/gfx/nvn/nvn_pso_skey.h:1-77](), [dm/gfx/tests/t_pso_skey.m:1-98]()

---

## 4. Shader Toolchain Caching and Invalidation (`dmsh_mtlcache.py`)

To prevent stale compilation artifacts from polluting pipeline state object archives, `dm/gfx/tools/dmsh_mtlcache.py` and associated test harnesses (`dm/tools/tests/test_shader_toolchain_cache.py`) manage cache invalidation whenever compiler versions, tool fingerprints, or source flags change [dm/gfx/tools/dmsh_mtlcache.py:1-12](), [dm/tools/tests/test_shader_toolchain_cache.py:1-3]().

### Cache Restoration Guardrails
The build system computes tool fingerprints (`tool_fingerprint`) [dm/tools/tests/test_shader_toolchain_cache.py:46-62]() and shader keys (`shader_key`) [dm/tools/tests/test_shader_toolchain_cache.py:63]() to verify cached `.metallib` outputs before restoration [dm/tools/tests/test_shader_toolchain_cache.py:59-81](). If compiler flags or SDK fingerprints diverge, cached override libraries are rejected, forcing regeneration and ensuring synchronization with the offline PSO baking pipeline [dm/tools/tests/test_shader_toolchain_cache.py:59-81]().

Sources: [dm/gfx/tools/dmsh_mtlcache.py:1-45](), [dm/tools/tests/test_shader_toolchain_cache.py:1-81]()

---

