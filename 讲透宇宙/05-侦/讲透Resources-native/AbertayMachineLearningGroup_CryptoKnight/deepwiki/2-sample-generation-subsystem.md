<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · page 2 Sample Generation Subsystem · fetched 2026-11-16 -->

# Sample Generation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.py](crypto.py)
- [data/config/README.md](data/config/README.md)
- [src/generate.py](src/generate.py)

</details>



The Sample Generation Subsystem is responsible for the automated procedural fabrication of synthetic cryptographic C programs, compiling them into binary variants, and organizing them into training and testing distributions for the deep-learning classifier. Orchestrated primarily through `crypto.py` [crypto.py:92-188]() and executed by the `src/generate.py` module [src/generate.py:41-49](), this subsystem bridges high-level cryptographic specifications with concrete, instrumentable executable code.

For detailed technical breakdowns, refer to the child pages:
- [Procedural Generator (src/generate.py)](#2.1) — Covers the `Application` class, obfuscation modes, noise insertion, and parameter synthesis.
- [Generation Configuration Schema](#2.2) — Covers configuration pools, label mappings, fabrication templates (`data/config/fab`), and RSA certificates (`data/config/certs`).

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Distribution Manager"]
    B["Procedural Generator"]
    C["Fabrication Templates"]
    D["Obfuscation Engine"]
  end
  subgraph "Code Entity Space"
    E["crypto.py:main"]
    F["src/generate.py:Application"]
    G["data/config/fab/"]
    H["src/generate.py:Application.__init__"]
  end
  A --> E
  B --> F
  C --> G
  D --> H
```
Sources: [crypto.py:92-188](), [src/generate.py:41-53]()

---

## 2.1 Procedural Generator (`src/generate.py`)

The core procedural engine is encapsulated in the `Application` class (`src/generate.py`) [src/generate.py:41-49](). It dynamically constructs C source files by embedding cryptographic primitives into structured boilerplates, injecting randomized noise instructions (arithmetic, logic, bitwise shifts, loops, increments, and decrements) [src/generate.py:54-122](), and applying structural obfuscation modes (`normal`, `aggregate`, and `split`) [src/generate.py:49-53](). Key and IV parameters are synthesized based on primitive requirements [src/generate.py:127-155]().

For details, see [Procedural Generator (src/generate.py)](#2.1).

Sources: [src/generate.py:41-155]()

---

## 2.2 Generation Configuration Schema (`data/config`)

The behavior of the generation engine is governed by configuration files stored under `data/config/` [data/config/README.md:1-26](). These files define the available cryptographic algorithms (`data/config/pool`) [crypto.py:18](), classifier class index order (`data/config/labels`) [crypto.py:17](), and GCC compilation flags (`data/config/flags`) [crypto.py:16](). 

Fabrication templates (`data/config/fab`) [data/config/README.md:9-13]() supply required import statements and encryption routines with placeholder tokens like `__key_def__` and `__iv_def__` [src/generate.py:156-173](), while asymmetric configurations leverage PEM public key blobs from `data/config/certs`.

```mermaid
graph TD
  I["crypto.py:main"] --> J["src/generate.py:Generate.create"]
  J --> K["src/generate.py:Application"]
  K --> L["data/config/fab JSON"]
  K --> M["data/config/certs"]
  K --> N["Generated C Source Code"]
  N --> O["Makefile Emission"]
  O --> P["Compiled Binaries .exe"]
```
Sources: [crypto.py:157-169](), [src/generate.py:175-189](), [data/config/README.md:1-26]()

For details, see [Generation Configuration Schema](#2.2).

Sources: [data/config/README.md:1-26](), [crypto.py:16-19]()

---

