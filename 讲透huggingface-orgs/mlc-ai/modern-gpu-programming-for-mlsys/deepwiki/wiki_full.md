# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [appendix/index.md](appendix/index.md)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [index.md](index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)
- [zh/index.md](zh/index.md)

</details>



The **Modern GPU Programming for MLSys** book is a technical guide designed to bridge the gap between high-level machine learning systems and low-level hardware optimization. As AI workloads increasingly rely on a small set of critical kernels (Attention, GEMM, MoE), understanding the architectural nuances of modern accelerators is essential for performance engineering [index.md:3-12](), [zh/index.md:3-7]().

The primary focus of this book is the **NVIDIA Blackwell** architecture (`sm_100a`), specifically targeting its specialized memory hierarchy (TMEM), asynchronous data movement engines (TMA), and advanced execution units (Tensor Cores) [README.md:3-7](), [zh/index.md:14-19]().

### Core Objectives
*   **Hardware Intuition:** Develop a mental model of modern GPU execution, moving beyond simple thread-based programming to warpgroups and CTA clusters [index.md:14-18](), [zh/index.md:5-7]().
*   **TIRx Programming:** Use the **TIRx** (Tensor IR neXt) Python DSL to write real, runnable GPU kernels that stay close to the hardware while maintaining readability [index.md:20-24](), [README.md:7-8]().
*   **SOTA Implementation:** Build state-of-the-art kernels like FlashAttention 4 and optimized GEMMs from scratch using progressive optimization techniques [index.md:33-36](), [zh/index.md:18-19]().

---

### Four-Part Structure

The book is organized into a four-part progression that moves from theoretical hardware understanding to complex kernel implementation.

| Part | Title | Focus |
| :--- | :--- | :--- |
| **I** | **Understanding the GPU** | Hardware execution models, memory hierarchy, Roofline analysis, and specialized engines (TMA, Tensor Cores, TMEM, CLC) [index.md:46-57](). |
| **II** | **TIRx Overview** | Introduction to the TIRx DSL, focusing on Scope, Layout, and Dispatch pillars [index.md:61-66](), [chapter_intro_tirx/index.md:34-39](). |
| **III** | **GEMM: Tiled to SOTA** | Step-by-step optimization of Matrix Multiplication using pipelining, persistent scheduling, and clusters [index.md:69-75](). |
| **IV** | **Flash Attention 4** | Implementation of high-performance attention kernels including online softmax and GQA [index.md:78-82](). |

**Sources:** [index.md:30-43](), [README.md:16-28](), [zh/index.md:14-20]()

---

### System Architecture and Code Mapping

The following diagram illustrates how the conceptual layers of the book map to specific entities within the codebase and the documentation structure.

**Figure 1: Knowledge Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Hardware_Understanding"]
        B["Programming_Model"]
        C["Kernel_Optimization"]
    end

    subgraph "Code_and_Documentation_Space"
        A --> HW["chapter_background/"]
        A --> TMA_DOC["chapter_tma/"]
        A --> TC_DOC["chapter_tensor_cores/"]
        
        B --> TIRX["tvm.tirx"]
        B --> DSL["@T.prim_func"]
        B --> LAYOUT["TileLayout"]
        
        C --> GEMM_DIR["chapter_gemm_basics/"]
        C --> FA4_DIR["chapter_flash_attention/"]
    end

    HW --- B
    TIRX --- C
```
**Sources:** [index.md:45-92](), [README.md:49-53](), [zh/index.md:22-69](), [chapter_intro_tirx/index.md:73-78]()

---

### Hardware Focus: Blackwell (sm_100a)

Unlike generic CUDA programming guides, this book focuses on the specific capabilities of the Blackwell generation. This includes hardware-accelerated work stealing via **Cluster Launch Control (CLC)** and the **tcgen05** instruction family for Tensor Memory (TMEM) operations [index.md:52-57](), [README.md:5-7](), [chapter_intro_tirx/index.md:122-123]().

**Figure 2: Blackwell-Specific Data Pipeline**
```mermaid
graph LR
    subgraph "Memory_Hierarchy"
        GMEM["Global_Memory_GMEM"]
        SMEM["Shared_Memory_SMEM"]
        TMEM["Tensor_Memory_TMEM"]
        RF["Register_File_RF"]
    end

    subgraph "Hardware_Engines"
        TMA["TMA_Engine"]
        TC["Tensor_Cores_tcgen05"]
    end

    GMEM -- "TMA_Load" --> SMEM
    SMEM -- "Tx.gemm_async" --> TMEM
    TMEM -- "Tx.wg.copy_async" --> RF
    RF -- "Tx.copy" --> GMEM
```
**Sources:** [index.md:46-57](), [README.md:3-7](), [zh/index.md:16-19](), [chapter_intro_tirx/index.md:52-57]()

---

### Navigation and Setup

To begin working with the material, you must configure a Blackwell-compatible environment and understand the documentation build system.

*   **[Getting Started: Setup and Build](#1.1):** Detailed instructions on installing `apache-tvm` (which contains the `tvm.tirx` compiler) and PyTorch. It also covers building the Sphinx-based documentation locally using `sphinx-build` [README.md:30-67](), [chapter_intro_tirx/index.md:12-28]().
*   **[Book Structure and Navigation](#1.2):** An explanation of the `toctree` layout, the use of MyST Markdown for technical content, and the integration of interactive reference material [index.md:45-92](), [appendix/index.md:1-16]().

**Sources:** [README.md:30-80](), [appendix/index.md:1-16](), [index.md:45-92]()

---

# Page: Getting Started: Setup and Build

# Getting Started: Setup and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_deploy.yaml](.github/workflows/build_deploy.yaml)
- [conf.py](conf.py)
- [img/mma_m16n8k16_fragment.svg](img/mma_m16n8k16_fragment.svg)
- [img/mma_m16n8k16_fragment_en.svg](img/mma_m16n8k16_fragment_en.svg)
- [img/scripts/README.md](img/scripts/README.md)
- [img/scripts/gen_mma_m16n8k16_fragment.py](img/scripts/gen_mma_m16n8k16_fragment.py)
- [requirements-docs.txt](requirements-docs.txt)
- [static/chinese-search.js](static/chinese-search.js)
- [static/demo-embed-zh-20260627.js](static/demo-embed-zh-20260627.js)
- [static/demo-embed.js](static/demo-embed.js)
- [zh/README.md](zh/README.md)
- [zh/_extra/demo_zh/cta_cluster.html](zh/_extra/demo_zh/cta_cluster.html)
- [zh/conf.py](zh/conf.py)

</details>



This page provides the technical requirements and procedures for setting up the development environment, building the documentation locally, and executing the kernels on Blackwell-class hardware. It also details the CI/CD pipeline used for automated deployment.

## Dependency Installation

The project relies on two primary ecosystems: **Apache TVM** for the TIRx compiler and **PyTorch** for tensor management and reference verification.

### Core Requirements
*   **Apache TVM**: The TIRx compiler is distributed as part of the `tvm.tirx` module within the Apache TVM package.
*   **PyTorch**: Required for generating input tensors and performing correctness checks against reference implementations.
*   **Python**: Version 3.12 is used in the CI pipeline for building the documentation [.github/workflows/build_deploy.yaml:23-23]().

### Installation Steps
To install the documentation dependencies for local building:
```bash
pip install -r requirements-docs.txt
```
[requirements-docs.txt:1-7]()

### Documentation Dependencies
The documentation build system uses the following key packages:
| Dependency | Purpose |
| :--- | :--- |
| `sphinx` | Core documentation generator (>=7, <9) [requirements-docs.txt:3-3]() |
| `myst-parser` | Markdown (MyST) support (>=4, <5) [requirements-docs.txt:4-4]() |
| `sphinx-book-theme` | The visual theme for the book (>=1.1) [requirements-docs.txt:5-5]() |
| `sphinx-copybutton` | Adds "copy" buttons to code blocks [requirements-docs.txt:6-6]() |
| `jieba` | Chinese word segmentation for search [requirements-docs.txt:7-7]() |
| `matplotlib` / `numpy` | Required for generating architectural diagrams [img/scripts/README.md:23-23]() |

**Sources:** [requirements-docs.txt:1-7](), [.github/workflows/build_deploy.yaml:21-29](), [img/scripts/README.md:1-25]()

---

## Building the Documentation

The book is authored using **MyST-Parser** (Markdown) and **reStructuredText**, orchestrated by **Sphinx** with the `sphinx-book-theme` [conf.py:1-15]().

### Local Build Process
The project supports both English and Chinese editions.

1.  **Build English Edition**:
    The build command generates HTML output in the `_build/html` directory.
    ```bash
    sphinx-build -b html . _build/html
    ```
    [conf.py:3-3]()

2.  **Build Chinese Edition**:
    The Chinese content is located in the `zh/` directory and is built into a subfolder of the main site.
    ```bash
    sphinx-build -b html zh _build/html/zh
    ```
    [zh/conf.py:2-2](), [zh/README.md:8-8]()

### Sphinx Configuration Highlights
The configuration in `conf.py` and `zh/conf.py` manages the assembly of the book:
*   **Extensions**: Includes `myst_parser` for Markdown support and `sphinx_copybutton` [conf.py:12-12]().
*   **Excluded Patterns**: Sphinx ignores build artifacts, internal scripts (like `img/scripts`), and specific metadata files to prevent rendering warnings [conf.py:28-40]().
*   **Interactive Demos**: Self-contained HTML/JS demos in `_extra/` are copied verbatim to the site root via `html_extra_path` [conf.py:50-50]().
*   **Language Switcher**: A custom `add_language_switch_button` function adds a toggle in the header to switch between English and Chinese versions [conf.py:72-102](), [zh/conf.py:57-87]().

### Build System Component Map
The following diagram maps the documentation build entities to their respective roles in the codebase.

**Documentation Assembly Flow**
```mermaid
graph TD
    subgraph "SourceSpace"
        A["index.md (root_doc)"] --> B["conf.py (SphinxConfig)"]
        C["_extra/ (html_extra_path)"] --> B
        D["static/ (html_static_path)"] --> B
        E["zh/ (Chinese Source)"] --> F["zh/conf.py"]
    end

    subgraph "CodeEntitySpace"
        B -- "myst_enable_extensions" --> G["MyST Rendering"]
        B -- "add_language_switch_button" --> H["Header UI"]
        F -- "html_js_files" --> I["chinese-search.js"]
    end

    subgraph "OutputSpace"
        G --> J["_build/html/index.html"]
        I --> K["_build/html/zh/search.html"]
    end
```
**Sources:** [conf.py:1-102](), [zh/conf.py:1-87](), [static/chinese-search.js:1-41]()

---

## Running Kernels on Blackwell GPU

Execution of the kernels requires specific hardware and software configurations due to the use of `sm_100a` (Blackwell) specific instructions like `tcgen05` and TMA.

### Hardware Prerequisites
*   **GPU**: Blackwell-class hardware (e.g., B200) is required for the specialized engines.
*   **Compute Capability**: The kernels target `sm_100a`.

### Diagram Generation
The repository includes scripts to generate architectural diagrams using `matplotlib` and `numpy`. These are located in `img/scripts/`.

**Diagram Generation Workflow**
```mermaid
graph LR
    subgraph "ScriptSpace"
        S1["gen_mma_m16n8k16_fragment.py"]
        S2["gen_flash_attention_pipeline.py"]
        S3["gen_tmem_layout.py"]
    end

    subgraph "CodeEntitySpace"
        S1 -- "generate(lang='en')" --> O1["mma_m16n8k16_fragment_en.svg"]
        S1 -- "generate(lang='zh')" --> O2["mma_m16n8k16_fragment.svg"]
    end

    subgraph "AssetSpace"
        O1 --> IMG["img/ folder"]
        O2 --> IMG
    end
```

Example command to generate MMA layout diagrams:
```bash
cd img/scripts
python gen_mma_m16n8k16_fragment.py
```
[img/scripts/gen_mma_m16n8k16_fragment.py:1-180]()

**Sources:** [img/scripts/README.md:1-25](), [img/scripts/gen_mma_m16n8k16_fragment.py:1-180]()

---

## CI/CD Deployment Pipeline

The project utilizes GitHub Actions for automated building and deployment to GitHub Pages.

### Pipeline Architecture
The workflow is defined in `.github/workflows/build_deploy.yaml`. It triggers on pushes to the `main` branch, pull requests, or manual dispatch [.github/workflows/build_deploy.yaml:4-9]().

**Deployment Data Flow**
```mermaid
graph LR
    subgraph "GitHubAction:BuildAndDeploy"
        Trigger["Push to main"] --> Setup["actions/setup-python@v5"]
        Setup --> Install["pip install -r requirements-docs.txt"]
        Install --> BuildEn["sphinx-build (English)"]
        BuildEn --> BuildZh["sphinx-build (Chinese)"]
        BuildZh --> Deploy["peaceiris/actions-gh-pages@v4"]
    end

    subgraph "DeploymentTarget"
        Deploy -- "GITHUB_TOKEN" --> Site["gh-pages branch"]
    end
```

### Key Workflow Steps
1.  **Environment Setup**: Uses `ubuntu-latest` and Python 3.12 with pip caching enabled via `requirements-docs.txt` [.github/workflows/build_deploy.yaml:17-25]().
2.  **Strict Build**: The build step uses the `-W` flag to treat warnings as errors and `--keep-going` to report all issues before failing [.github/workflows/build_deploy.yaml:31-34]().
3.  **Multilingual Support**: The pipeline builds the English version at the root and the Chinese version in the `zh/` subdirectory [.github/workflows/build_deploy.yaml:30-34]().
4.  **Deployment**: Upon a successful build on the `main` branch, the `_build/html` directory is pushed to the `gh-pages` branch [.github/workflows/build_deploy.yaml:42-50]().

**Sources:** [.github/workflows/build_deploy.yaml:1-50](), [zh/README.md:1-9]()

---

# Page: Book Structure and Navigation

# Book Structure and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/index.md](appendix/index.md)
- [conf.py](conf.py)
- [img/scripts/README.md](img/scripts/README.md)
- [index.md](index.md)
- [static/tirx-layout-demo/index.html](static/tirx-layout-demo/index.html)
- [static/tirx-layout-demo/layout-demo.js](static/tirx-layout-demo/layout-demo.js)
- [zh/_extra/demo_zh/tirx_dispatch.html](zh/_extra/demo_zh/tirx_dispatch.html)
- [zh/conf.py](zh/conf.py)

</details>



This page describes the organizational framework of the "Modern GPU Programming For MLSys" book. It details the four-part pedagogical progression, the technical implementation of the documentation using Sphinx and MyST, and the integration of interactive components for visualizing complex GPU hardware behaviors.

## Four-Part Organization

The book is structured to move from theoretical hardware understanding to the implementation of state-of-the-art (SOTA) machine learning kernels using the TIRx programming model [index.md:14-20]().

| Part | Title | Focus | Key Topics |
| :--- | :--- | :--- | :--- |
| **I** | **Understanding the GPU** | Hardware Intuition | TMA, Tensor Cores, TMEM, Async Barriers, CLC [index.md:32-35]() |
| **II** | **TIRx Overview** | Programming Model | Python DSL, Layout API, Scopes, and Dispatch [index.md:36-37]() |
| **III** | **GEMM: Tiled to SOTA** | Optimization Journey | Pipelining, Persistence, Warp Specialization [index.md:38-39]() |
| **IV** | **Flash Attention 4** | End-to-End Kernel | Softmax rescaling, Causal masking, GQA [index.md:40-41]() |
| **Ref** | **Reference** | Technical Deep-dives | TIRx Language Spec, Compiler Internals, Debugging [index.md:42-43]() |

### Content Flow and Dependencies
The progression is designed such that Part I builds the "mental model" required to understand the abstractions introduced in Part II [index.md:14-16](). Parts III and IV serve as the practical application of these concepts, scaling from simple tiled GEMMs to complex asynchronous pipelines [index.md:17-19]().

**Sources:** [index.md:1-43](), [appendix/index.md:1-16]()

---

## Technical Implementation: Sphinx & MyST

The documentation is built using **Sphinx** with the **MyST-Parser** extension, allowing the use of Markdown as the primary source format while retaining the power of reStructuredText's `toctree` and cross-referencing capabilities [conf.py:12-15]().

### Build Configuration
The system uses the `sphinx_book_theme` to provide a sidebar-driven navigation experience [conf.py:43]().

*   **Root Document**: Defined as `index` (which maps to `index.md`) [conf.py:16]().
*   **Extensions**: Includes `myst_parser` for Markdown and `sphinx_copybutton` for code snippets [conf.py:12]().
*   **Math Support**: Enabled via `dollarmath` and `amsmath` extensions in `myst_enable_extensions` [conf.py:18-23]().
*   **Exclusion Patterns**: The build system explicitly ignores non-content files such as `README.md`, internal scripts in `img/scripts`, and the `zh` directory when building the English edition [conf.py:28-40]().

### Data Flow: From Markdown to Static Site
The following diagram illustrates how the Sphinx configuration assembles various source components into the final documentation.

**Documentation Assembly Pipeline**
```mermaid
graph TD
    subgraph Sources ["Source Files (.md)"]
        IDX["index.md (Root)"]
        P1["chapter_background/index.md"]
        P2["chapter_intro_tirx/index.md"]
        APP["appendix/index.md"]
    end

    subgraph Config ["Sphinx Engine (conf.py)"]
        MYST["myst_parser"]
        TOCTREE["Toctree Manager"]
        EXTRA["html_extra_path (_extra/)"]
    end

    subgraph Output ["_build/html/"]
        HTML["Static HTML Pages"]
        JS_CSS["demo-embed.js / demo-embed.css"]
        SLIDES["Interactive Slides"]
    end

    IDX --> TOCTREE
    P1 --> MYST
    P2 --> MYST
    APP --> MYST
    MYST --> HTML
    TOCTREE --> HTML
    EXTRA --> SLIDES
```
**Sources:** [conf.py:1-70](), [zh/conf.py:1-55]()

---

## Navigation and Toctree Layout

The `index.md` file acts as the central hub, utilizing multiple `toctree` directives to categorize the book's content [index.md:45-92]().

### Toctree Structure
1.  **Part I (Understanding the GPU)**: Focuses on hardware components like `chapter_tma` and `chapter_tmem` [index.md:45-58]().
2.  **Part II (TIRx Overview)**: Covers `chapter_intro_tirx` and `chapter_tirx_layout_api` [index.md:60-66]().
3.  **Part III & IV**: Detailed optimization walkthroughs for GEMM and Flash Attention [index.md:68-82]().
4.  **Reference Materials**: Contains `tirx_guide/language_reference`, `tirx_guide/arch`, and `appendix/debugging_warp_specialized` [index.md:84-92]().

**Sources:** [index.md:45-92](), [conf.py:53-69]()

---

## Interactive Slide Demos (`_extra/`)

To explain complex asynchronous behaviors—such as TMA transaction lifecycles or warp-specialized scheduling—the book incorporates interactive slide demos [conf.py:48-50]().

### Implementation Detail
*   **Storage**: These demos are self-contained HTML/CSS/JS files (e.g., `tirx_dispatch.html`) located in the `_extra/` directory [conf.py:50](), [zh/_extra/demo_zh/tirx_dispatch.html:1-6]() or `static/tirx-layout-demo/index.html` [static/tirx-layout-demo/index.html:1-29]().
*   **Embedding**: During the build, Sphinx copies the contents of `_extra/` verbatim to the site root using the `html_extra_path` setting [conf.py:50]().
*   **Integration**: Pages embed these demos using `<iframe>` tags, supported by global assets `demo-embed.js` and `demo-embed.css` [conf.py:51-52]().

### Mapping Code Entities to Navigation
The following diagram maps specific codebase directories and configuration symbols to the navigation structure they generate.

**Code-to-Navigation Mapping**
```mermaid
graph LR
    subgraph Codebase ["Filesystem Entities"]
        DIR_P1["chapter_tma/"]
        DIR_P2["chapter_intro_tirx/"]
        DIR_EXTRA["_extra/"]
        CONF["conf.py"]
    end

    subgraph Nav ["Wiki/Book Navigation"]
        LINK_P1["Part I: TMA Section"]
        LINK_P2["Part II: TIRx Primer"]
        IFRAME["demo-viewport"]
    end

    DIR_P1 -- "referenced in index.md toctree" --> LINK_P1
    DIR_P2 -- "referenced in index.md toctree" --> LINK_P2
    DIR_EXTRA -- "html_extra_path" --> IFRAME
    CONF -- "root_doc = index" --> INDEX["index.md"]
```
**Sources:** [conf.py:16-52](), [index.md:45-92](), [static/tirx-layout-demo/layout-demo.js:35-48]()

---

## Reference Section and Debugging

The Reference section provides deep technical details and troubleshooting guides for advanced kernel development [index.md:42-43]().

*   **TIRx Language Reference**: Comprehensive documentation of TIRx syntax and hardware intrinsics [index.md:89]().
*   **Compiler Internals**: Details on the `tirx_guide/arch` which explains the lowering pipeline from Python to CUDA [index.md:90]().
*   **Warp-Specialized Debugging**: A specialized guide for diagnosing hangs, race conditions, and illegal memory accesses in `sm_100a` kernels [index.md:91](), [appendix/index.md:10]().
*   **Diagram Generation**: Documentation on the `img/scripts/` utility suite for regenerating the visual assets used in the book [img/scripts/README.md:1-21]().

**Sources:** [index.md:84-92](), [appendix/index.md:1-16](), [img/scripts/README.md:1-25]()

---

# Page: Part I: Understanding the GPU

# Part I: Understanding the GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/sm_architecture.html](_extra/demo/sm_architecture.html)
- [chapter_background/index.md](chapter_background/index.md)
- [chapter_performance/index.md](chapter_performance/index.md)
- [zh/chapter_background/index.md](zh/chapter_background/index.md)
- [zh/chapter_performance/index.md](zh/chapter_performance/index.md)

</details>



This section provides a technical overview of the GPU hardware architecture, focusing on the Blackwell (`sm_100a`) generation. It establishes the foundational concepts of how threads are organized, how memory is tiered, and how specialized hardware engines like the **Tensor Memory Accelerator (TMA)** and **Tensor Cores** interact to achieve high-performance execution.

The following chapters transition from high-level execution models to the specific mechanics of data movement and arithmetic throughput.

## [GPU Execution and Memory Model](#2.1)

The GPU execution model is defined by a nested thread hierarchy and a multi-tiered memory system. Cooperation between threads occurs at different scales, from SIMT execution within a warp to distributed shared memory across a CTA cluster.

*   **Thread Hierarchy**: Threads are grouped into **Warps** (32 threads), **Warpgroups** (128 threads/4 warps), **CTAs** (thread blocks), and **Clusters** [chapter_background/index.md:31-57]().
*   **Memory Spaces**: Data flows through a hierarchy of Global Memory (GMEM), Shared Memory (SMEM), the new Blackwell **Tensor Memory (TMEM)**, and Registers (RF) [chapter_background/index.md:73-83]().
*   **Data Pipeline**: A standard GEMM pipeline stages data as `GMEM → SMEM → TMEM → RF → GMEM` [chapter_background/index.md:112-117]().

For details, see [GPU Execution and Memory Model](#2.1).

## [Performance Model: Roofline and Optimization Ladder](#2.2)

Performance is bounded by the **Roofline Model**, which identifies whether a kernel is limited by memory bandwidth or compute throughput based on its **Arithmetic Intensity** (FLOPs per byte) [chapter_performance/index.md:21-39]().

*   **Ridge Point**: The intersection where a kernel transitions from memory-bound to compute-bound. On B200, this is approximately 250 FLOP/byte [chapter_performance/index.md:69-75]().
*   **Optimization Ladder**: Strategies for improvement depend on the bottleneck. Memory-bound kernels focus on fusion, tiling, and smaller dtypes, while compute-bound kernels focus on Tensor Core utilization, **Warp Specialization**, and engine overlap [chapter_performance/index.md:115-127]().

For details, see [Performance Model: Roofline and Optimization Ladder](#2.2).

## [Data Layout: Shape-Stride Model and Swizzling](#2.3)

Efficient hardware access requires mapping logical tensor coordinates to physical memory addresses. This is managed through a formal **Shape-Stride** notation `S[(shape):(strides)]` and layout composition.

*   **Named Axes**: Layouts use hardware-specific axes like `@laneid`, `@warpid`, and `@TLane`/`@TCol` for TMEM mapping.
*   **Swizzling**: To avoid bank conflicts in SMEM, layouts apply XOR-based swizzle atoms (32B, 64B, or 128B).
*   **TMA Descriptors**: Multi-dimensional tensor layouts are encoded into hardware descriptors to enable the TMA to calculate addresses autonomously.

For details, see [Data Layout: Shape-Stride Model and Swizzling](#2.3).

## [Layout Generations: Ampere, Hopper, and Blackwell](#2.4)

The interface between memory and Tensor Cores has evolved significantly across generations, shifting from software-managed register fragments to hardware-managed memory descriptors.

*   **Ampere**: Uses `mma.sync` with registers; data is moved via `ldmatrix`.
*   **Hopper**: Introduced `wgmma` which reads operands directly from SMEM using descriptors.
*   **Blackwell**: Introduces `tcgen05`, moving accumulators from registers to **TMEM**, reducing register pressure and enabling block-scaled arithmetic with SFA/SFB metadata [chapter_background/index.md:80-83]().

For details, see [Layout Generations: Ampere, Hopper, and Blackwell](#2.4).

## [TMA: Tensor Memory Accelerator](#2.5)

The TMA is a dedicated hardware engine that handles multi-dimensional data movement between GMEM and SMEM/TMEM asynchronously [chapter_background/index.md:87-92]().

*   **Asynchronous Lifecycle**: Movement is decoupled from the SM; a single thread launches a copy and the hardware updates progress via **mbarriers** [chapter_background/index.md:114]().
*   **Features**: Supports 3D/4D addressing, automatic padding, and **multicast** to multiple CTAs in a cluster [chapter_background/index.md:96]().

For details, see [TMA: Tensor Memory Accelerator](#2.5).

## [Tensor Cores and TMEM](#2.6)

Blackwell's `tcgen05` engine introduces a fundamental shift by using **Tensor Memory (TMEM)** as a dedicated 2D scratchpad for MMA accumulators [chapter_background/index.md:80-83]().

*   **TMEM Management**: Unlike registers, TMEM must be explicitly allocated and freed by the kernel [chapter_background/index.md:89]().
*   **Cooperative Access**: TMEM reads are warpgroup-distributed, where 128 threads cooperate (4 warps x 32 lanes) to move tile fragments into registers for the epilogue [chapter_background/index.md:91]().

For details, see [Tensor Cores and TMEM](#2.6).

## [Asynchronous Barriers and CLC Scheduling](#2.7)

Synchronization in modern kernels is asynchronous and non-blocking. **mbarriers** track the completion of data movement and compute phases [chapter_background/index.md:114-115]().

*   **mbarrier Mechanics**: Uses arrival counts and transaction counts (`expect_tx`) to synchronize TMA loads.
*   **Cluster Launch Control (CLC)**: Provides hardware-accelerated scheduling and work-stealing across a CTA cluster, enabling persistent kernel patterns.

For details, see [Asynchronous Barriers and CLC Scheduling](#2.7).

### Hardware-to-Code Mapping

The following diagrams map physical hardware components to the TIRx abstractions and PTX-level instructions used in the codebase.

**Hardware to TIRx Mapping**
```mermaid
graph TD
    subgraph "Hardware Engines"
        TMA["TMA Engine"]
        TC["Tensor Core (tcgen05)"]
        SM["SM (Streaming Multiprocessor)"]
    end

    subgraph "Memory Entities"
        GMEM["Global Memory (HBM)"]
        SMEM["Shared Memory (T.SMEMPool)"]
        TMEM["Tensor Memory (T.TMEMPool)"]
        RF["Registers (T.alloc_buffer)"]
    end

    subgraph "TIRx / PTX Entities"
        TMA_DESC["T.cuda.L2Prefetch / TMA Desc"]
        WGMMA["Tx.gemm_async / tcgen05.mma"]
        MBAR["T.ptx.mbarrier_arrive / expect_tx"]
    end

    GMEM -- "Async Load" --> TMA
    TMA -- "Populate" --> SMEM
    SMEM -- "Descriptor" --> TC
    TC -- "Accumulate" --> TMEM
    TMEM -- "Distributed Load" --> RF
    
    TMA_DESC -. "Controls" .-> TMA
    WGMMA -. "Dispatches to" .-> TC
    MBAR -. "Synchronizes" .-> TMA
```

**GEMM Pipeline Synchronization**
```mermaid
graph LR
    subgraph "TMA Producer Role"
        P_LOAD["T.ptx.cp_async_bulk_tensor"]
    end

    subgraph "MMA Consumer Role"
        C_MMA["T.ptx.tcgen05_mma"]
    end

    subgraph "Barriers"
        T2M["tma2mma (TMABar)"]
        M2T["mma2tma (TCGen05Bar)"]
    end

    P_LOAD -- "mbarrier.arrive.expect_tx" --> T2M
    T2M -- "mbarrier.wait" --> C_MMA
    C_MMA -- "tcgen05.commit" --> M2T
    M2T -- "mbarrier.wait" --> P_LOAD
```

**Sources:**
- [chapter_background/index.md:31-62]()
- [chapter_background/index.md:73-98]()
- [chapter_background/index.md:112-117]()
- [chapter_performance/index.md:21-39]()
- [chapter_performance/index.md:69-75]()
- [chapter_performance/index.md:115-127]()

---

# Page: GPU Execution and Memory Model

# GPU Execution and Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/sm_architecture.html](_extra/demo/sm_architecture.html)
- [_extra/demo/thread_register.html](_extra/demo/thread_register.html)
- [_extra/demo/tile_distributed.html](_extra/demo/tile_distributed.html)
- [chapter_background/index.md](chapter_background/index.md)
- [zh/_extra/demo_zh/thread_hierarchy.html](zh/_extra/demo_zh/thread_hierarchy.html)
- [zh/_extra/demo_zh/thread_register.html](zh/_extra/demo_zh/thread_register.html)
- [zh/chapter_background/index.md](zh/chapter_background/index.md)

</details>



This page describes the hardware execution hierarchy and memory architecture of modern GPUs, with a focus on the Blackwell (`sm_100a`) architecture. High-performance kernels are designed as pipelines that stage data through these hierarchies to keep specialized compute engines saturated.

## The Execution Hierarchy

A GPU organizes thousands of threads into a nested hierarchy to facilitate cooperation at different scales. Each level of the hierarchy provides specific synchronization and data-sharing capabilities.

| Level | Size | Description |
| :--- | :--- | :--- |
| **Thread** | 1 | The scalar unit of execution with its own registers and program counter [chapter_background/index.md:43-44](). |
| **Warp** | 32 Threads | Executes in SIMT (*Single Instruction, Multiple Threads*) fashion. Lanes issue the same instruction but can be masked [chapter_background/index.md:45-47](). |
| **Warpgroup** | 128 Threads | Four consecutive warps. This is the unit for `wgmma` and Blackwell `tcgen05` TMEM access [chapter_background/index.md:48-50](). |
| **CTA** | Varies | *Cooperative Thread Array* (Thread Block). Runs on a single SM and owns private SMEM [chapter_background/index.md:51-54](). |
| **Cluster** | 1-16 CTAs | A group of cooperating CTAs that can synchronize and access each other's SMEM via DSMEM [chapter_background/index.md:55-57](). |

### Thread Hierarchy and Code Entities
The following diagram maps the logical execution hierarchy to the scopes and identifiers used in the TIRx programming model.

**Execution Hierarchy Mapping**
```mermaid
graph TD
    subgraph "Grid_Scope" ["Grid (Global Launch)"]
        direction TB
        subgraph "Cluster_Scope" ["Cluster (Distributed SMEM)"]
            direction TB
            subgraph "CTA_Scope" ["CTA (Thread Block)"]
                direction TB
                subgraph "WG_Scope" ["Warpgroup (wgmma / TMEM scope)"]
                    direction TB
                    subgraph "Warp_Scope" ["Warp (SIMT unit)"]
                        "Thread_Entity" ["Thread (Lane ID)"]
                    end
                end
            end
        end
    end

    %% Mapping to Code Entities
    "Tx.cluster" -.-> "Cluster_Scope"
    "Tx.cta" -.-> "CTA_Scope"
    "Tx.wg" -.-> "WG_Scope"
    "lane_id" ["threadIdx.x % 32"] -.-> "Thread_Entity"
    
    style "Grid_Scope" stroke-dasharray: 5 5
```
Sources: [chapter_background/index.md:31-65](), [zh/chapter_background/index.md:26-44]()

## Memory Spaces

Modern GPUs use a tiered memory hierarchy to balance capacity and latency. A kernel's performance is often determined by how efficiently it moves data through these spaces.

*   **Global Memory (GMEM):** Large-capacity HBM shared by all SMs. Used for persistent tensor storage [chapter_background/index.md:75]().
*   **Shared Memory (SMEM):** Low-latency scratchpad private to a CTA. Blackwell B200 provides up to 228 KB per SM [chapter_background/index.md:76]().
*   **Distributed Shared Memory (DSMEM):** Capability for CTAs within a cluster to read/write SMEM on other SMs without GMEM round-trips [chapter_background/index.md:93-99]().
*   **Tensor Memory (TMEM):** A new 2D scratchpad on Blackwell (128 lanes × up to 512 columns) used for `tcgen05` MMA accumulators [chapter_background/index.md:80-87]().
*   **Register File (RF):** Per-thread fast storage for scalars and tile fragments [chapter_background/index.md:78]().

Sources: [chapter_background/index.md:67-92](), [zh/chapter_background/index.md:47-63]()

### Distributed Shared Memory (DSMEM)
In a Cluster, CTAs can access each other's SMEM directly. This is critical for cooperative MMA and multicast operations.

**Cluster Memory Access (DSMEM)**
```mermaid
graph TD
    subgraph "SM_0" ["SM 0 (CTA 0)"]
        "SMEM_0" ["SMEM 0"]
        "TC_0" ["Tensor Core 0"]
    end
    subgraph "SM_1" ["SM 1 (CTA 1)"]
        "SMEM_1" ["SMEM 1"]
        "TC_1" ["Tensor Core 1"]
    end

    "SMEM_0" <--> "DSMEM_Bus" ["DSMEM Path"]
    "SMEM_1" <--> "DSMEM_Bus"
    "TC_0" -- "Cooperative Read" --> "SMEM_1"
    "TC_1" -- "Cooperative Read" --> "SMEM_0"
```
Sources: [chapter_background/index.md:93-101](), [zh/chapter_background/index.md:64-84]()

## The GEMM Data Pipeline

The canonical data flow for a high-performance GEMM on Blackwell involves staging data through every memory space. Unlike previous architectures where accumulators lived in registers, Blackwell uses TMEM to free up the register file for epilogue logic.

**GEMM Data Flow Path**
```mermaid
graph LR
    subgraph "Engines" ["Hardware Engines"]
        "TMA_Engine" ["TMA Engine"]
        "Tensor_Core" ["tcgen05 Tensor Core"]
        "CUDA_Core" ["CUDA Core (ALU)"]
    end

    "GMEM_In" ["GMEM (Input)"] -- "TMA load" --> "SMEM_Tile" ["SMEM (Tile)"]
    "SMEM_Tile" -- "tcgen05 MMA" --> "TMEM_Acc" ["TMEM (Accumulator)"]
    "TMEM_Acc" -- "tcgen05.ld" --> "RF_Epilogue" ["Register File (RF)"]
    "RF_Epilogue" -- "thread write" --> "SMEM_Out" ["SMEM (Output)"]
    "SMEM_Out" -- "TMA store" --> "GMEM_Out" ["GMEM (Result)"]

    %% Link to Engines
    "TMA_Engine" -.-> "GMEM_In"
    "TMA_Engine" -.-> "GMEM_Out"
    "Tensor_Core" -.-> "TMEM_Acc"
    "CUDA_Core" -.-> "RF_Epilogue"
```
Sources: [chapter_background/index.md:101-117](), [zh/chapter_background/index.md:99-120]()

### Specialized Hardware Engines

1.  **TMA (Tensor Memory Accelerator):** A hardware engine that handles asynchronous data movement between GMEM and SMEM. It is launched by a single thread but manages the transfer of entire tiles [chapter_background/index.md:59-60, 114]().
2.  **Tensor Cores (`tcgen05`):** Specialized units for matrix-multiply-accumulate (MMA). In Blackwell, these engines read operands from SMEM and write results directly to TMEM [chapter_background/index.md:82-83, 115]().
3.  **CUDA Cores:** General-purpose SIMT ALU responsible for address calculation, control flow, and elementwise operations in the epilogue [chapter_background/index.md:89]().

### TMEM Management
TMEM is CTA-scoped but must be explicitly managed by the programmer. It is accessed by the `tcgen05` instruction family:
*   **MMA:** Accumulates results into TMEM [chapter_background/index.md:82]().
*   **ld/st:** Moves data between TMEM and registers. These are **warpgroup-level** operations; when reading a 128-lane accumulator, each of the four warps in a warpgroup loads its own 32-lane window [chapter_background/index.md:90-91]().
*   **Allocation:** Kernel code must explicitly allocate and free TMEM space [chapter_background/index.md:89]().

Sources: [chapter_background/index.md:80-92](), [zh/chapter_background/index.md:58-63]()

---

# Page: Performance Model: Roofline and Optimization Ladder

# Performance Model: Roofline and Optimization Ladder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_performance/index.md](chapter_performance/index.md)
- [img/gemm_perf.png](img/gemm_perf.png)
- [img/memory_dataflow.png](img/memory_dataflow.png)
- [zh/chapter_performance/index.md](zh/chapter_performance/index.md)

</details>



The performance of a GPU kernel is bounded by the hardware's physical limits. The Roofline model provides a framework to determine whether a kernel is limited by memory bandwidth or compute throughput. This classification dictates the "Optimization Ladder"—the sequence of hardware features and programming techniques required to push a kernel toward the hardware ceiling.

## The Roofline Model

From a performance-analysis perspective, a kernel's execution time is dominated by two activities: moving data and performing arithmetic [chapter_performance/index.md:22-23](). The Roofline model defines an upper bound on attainable performance based on these two constraints [chapter_performance/index.md:29-34]().

### Arithmetic Intensity and the Ridge Point

The fundamental metric in the roofline model is **Arithmetic Intensity (AI)**, defined as the ratio of useful floating-point operations (FLOPs) to the number of bytes moved from a specific memory level (typically HBM) [chapter_performance/index.md:36-41]().

$$
\text{attainable performance} \le \min(\text{peak compute throughput}, \text{memory bandwidth} \times \text{arithmetic intensity})
$$

The **Ridge Point** is the arithmetic intensity where the compute limit and memory limit meet [chapter_performance/index.md:63-67](). For an NVIDIA B200 GPU (assuming ~2 PFLOP/s Tensor Core throughput and ~8 TB/s HBM bandwidth), the ridge point is approximately 250 FLOP/byte [chapter_performance/index.md:69-81]().

| Workload Type | Arithmetic Intensity | Classification | Primary Bottleneck |
| :--- | :--- | :--- | :--- |
| **Elementwise/Reduction** | Low (e.g., GELU, RMSNorm) | Memory-bound | HBM Bandwidth [zh/chapter_performance/index.md:94-96]() |
| **Large GEMM** | High (grows with $N$) | Compute-bound | Tensor Core Throughput [zh/chapter_performance/index.md:99-101]() |
| **Attention** | Variable (depends on $L, d$) | Hybrid | Materialization of Score Matrix [zh/chapter_performance/index.md:112-114]() |

Sources: [chapter_performance/index.md:22-92](), [zh/chapter_performance/index.md:18-114]()

## The Optimization Ladder

To reach the roofline ceiling, developers follow an optimization ladder. Each rung represents a transition from naive implementations to hardware-specialized patterns that address specific bottlenecks.

### 1. Increasing Arithmetic Intensity (Memory-Bound)
For kernels left of the ridge point, optimization focuses on reducing HBM traffic:
*   **Operator Fusion:** Combining producers and consumers (e.g., GEMM + Epilogue) to keep intermediate results in SMEM or TMEM [zh/chapter_performance/index.md:124-129]().
*   **Tiling (Blocking):** Breaking large matrices into tiles to increase data reuse. For a GEMM with tile size $B$, the AI scales roughly as $B/s$ (where $s$ is bytes per element) [zh/chapter_performance/index.md:131-151]().
*   **Smaller Dtypes:** Moving from FP16 to FP8 or FP4 reduces data movement and increases the FLOPs performed per byte [zh/chapter_performance/index.md:181-182]().

### 2. Overlapping and Pipelining (Compute-Bound)
For kernels right of the ridge point, the focus shifts to keeping the Tensor Cores saturated:
*   **TMA (Tensor Memory Accelerator):** Moving from thread-based copies to TMA-backed paths allows hardware to manage bulk data movement [zh/chapter_performance/index.md:198-199]().
*   **Software Pipelining:** Using multi-stage ring buffers (`PIPE_DEPTH`) to prefetch data for future iterations while the current iteration computes [zh/chapter_performance/index.md:200-200]().
*   **Warp Specialization:** Splitting warps into dedicated roles (TMA Producer, MMA Consumer, Writeback) to remove serial bottlenecks within a warpgroup [zh/chapter_performance/index.md:200-200]().

### 3. Advanced Scaling
*   **CTA Clusters:** Joining multiple CTAs into a cluster to share operands across SMEM via distributed shared memory (DSMEM) [zh/chapter_performance/index.md:203-204]().
*   **Multi-Consumer Execution:** Reusing staged tiles across multiple MMA consumers to further increase compute density [zh/chapter_performance/index.md:203-204]().

Sources: [zh/chapter_performance/index.md:121-204]()

## Implementation Mapping: Code Entities

The optimization journey is implemented through specific TIRx primitives and hardware-backed abstractions.

### Hardware Engine to Code Entity Mapping
The following diagram illustrates how high-level optimization concepts map to the `modern-gpu-programming-for-mlsys` implementation.

```mermaid
graph TD
    subgraph "Hardware Engines (B200)"
        TMA_ENG["TMA Engine"]
        TC_ENG["Tensor Cores (tcgen05)"]
        MBAR_ENG["Asynchronous Barriers"]
    end

    subgraph "TIRx Dispatch & Synchronization"
        COPY["Tx.copy_async / Tx.cta.copy"]
        GEMM["Tx.gemm_async / tcgen05.mma"]
        BAR["Tx.mbarrier / TMABar / TCGen05Bar"]
    end

    subgraph "Kernel Optimization Ladder"
        V4["hgemm_v4: TMA Async"]
        V5["hgemm_v5: Pipelining"]
        V7["hgemm_v7: Warp Specialization"]
    end

    V4 -->|Uses| COPY
    V4 -->|Uses| TMA_ENG
    
    V5 -->|Uses| BAR
    V5 -->|Uses| MBAR_ENG
    
    V7 -->|Uses| GEMM
    V7 -->|Uses| TC_ENG

    BAR -.->|"Synchronizes"| COPY
    BAR -.->|"Synchronizes"| GEMM
```
Sources: [zh/chapter_performance/index.md:198-204](), [chapter_performance/index.md:192-203]()

## GEMM Optimization Journey Performance

The impact of climbing the ladder is measurable. The transition from thread-copy baselines to specialized asynchronous kernels on Blackwell (B200) hardware shows orders of magnitude improvement.

### Performance Gains by Step (M=N=K=4096, FP16)

| Step | Optimization Technique | Description |
| :--- | :--- | :--- |
| **Step 3** | Sync Tiled | Thread-based copies, no overlap [zh/chapter_performance/index.md:198-199]() |
| **Step 4** | TMA | Offloading GMEM->SMEM to TMA engine [zh/chapter_performance/index.md:198-199]() |
| **Step 7** | Warp Spec | Concurrent Producer/Consumer roles [zh/chapter_performance/index.md:200-200]() |
| **Step 8** | 2-CTA Cluster | Cooperative MMA across SMs [zh/chapter_performance/index.md:203-204]() |
| **Step 9** | Multi-Cons. | Tile reuse with multiple consumers [zh/chapter_performance/index.md:203-204]() |

### Data Flow Pipeline (Warp-Specialized)
The specialized roles in Step 7 utilize barriers to coordinate the data flow between hardware engines.

```mermaid
graph LR
    subgraph "Producer (TMA Warp)"
        TMA_LOAD["TMA Load (A/B Tiles)"]
    end

    subgraph "Consumer (MMA Warpgroup)"
        MMA_COMP["tcgen05 MMA"]
    end

    subgraph "Writeback (Epilogue)"
        STORE["TMA Store (C Tile)"]
    end

    TMA_LOAD -->|tma2mma: Ready| MMA_COMP
    MMA_COMP -->|mma2tma: Release| TMA_LOAD
    MMA_COMP -->|mma2ld: Ready| STORE
    STORE -->|ld2mma: Release| MMA_COMP
```
Sources: [zh/chapter_performance/index.md:200-204](), [chapter_performance/index.md:200-203]()

---

# Page: Data Layout: Shape-Stride Model and Swizzling

# Data Layout: Shape-Stride Model and Swizzling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/swizzle_atom_general.html](_extra/demo/swizzle_atom_general.html)
- [_extra/demo/tiled_layout.html](_extra/demo/tiled_layout.html)
- [chapter_data_layout/index.md](chapter_data_layout/index.md)
- [img/async-warpgroup-smem-layout-128B-k.png](img/async-warpgroup-smem-layout-128B-k.png)
- [zh/_extra/demo_zh/swizzle_128B.html](zh/_extra/demo_zh/swizzle_128B.html)
- [zh/_extra/demo_zh/swizzle_8x8.html](zh/_extra/demo_zh/swizzle_8x8.html)
- [zh/_extra/demo_zh/swizzle_atom_general.html](zh/_extra/demo_zh/swizzle_atom_general.html)
- [zh/_extra/demo_zh/tile_distributed.html](zh/_extra/demo_zh/tile_distributed.html)
- [zh/_extra/demo_zh/tiled_layout.html](zh/_extra/demo_zh/tiled_layout.html)
- [zh/chapter_data_layout/index.md](zh/chapter_data_layout/index.md)

</details>



In modern GPU programming, a **data layout** is the mapping between a tensor's logical indices and its physical location in memory or hardware registers. This mapping is critical for performance: it determines memory coalescing, shared memory (SMEM) bank conflicts, and compatibility with hardware acceleration engines like Tensor Cores and the Tensor Memory Accelerator (TMA) [chapter_data_layout/index.md:7-22]().

## The Shape-Stride Model: S[(shape):(strides)]

The foundation of the TIRx layout system is the **Shape-Stride Model**. A layout is defined by a shape and a matching set of strides, written as `S[(shape) : (strides)]`. The physical address of a logical index is calculated as the dot product of the index and the strides [chapter_data_layout/index.md:31-39]().

### Named Axes and Hardware Mapping
To describe data spread across the GPU hierarchy, the notation uses **named axes**. Each stride coefficient carries a tag indicating the hardware resource it targets [chapter_data_layout/index.md:144-172](). These axes are defined in the TIRx runtime and layout parser [static/tirx-layout-demo/layout-demo.js:37-41]().

| Axis Tag | Hardware Resource | Description |
| :--- | :--- | :--- |
| `@m` | Linear Memory | Offset into Global (GMEM) or Shared (SMEM) memory. |
| `@laneid` | Warp Lane | The thread index within a warp (0-31). |
| `@reg` | Register | Offset into a thread's local register file (fragment slot). |
| `@warpid` | Warp Index | The index of the warp within a CTA or warpgroup. |
| `@TLane` | TMEM Lane | Row coordinate (0-127) in Blackwell Tensor Memory. |
| `@TCol` | TMEM Column | Column coordinate (0-511) in Blackwell Tensor Memory. |
| `@gpuid` | GPU / Cluster | Index of the CTA within a cluster or the GPU in a system. |

### Replication and Offset: R[n:stride] and O[offset:stride]
*   **Replication `R[n:stride]`**: Represents data logically shared across `n` physical units. In Blackwell block-scaled MMA, scale factors (SF) are stored once in TMEM but broadcast to multiple warps [zh/chapter_data_layout/index.md:209-226]().
*   **Offset `O[offset:stride]`**: Represents a fixed translation in physical space, such as shifting data to a specific GPU in a mesh or a specific bank offset [zh/_extra/demo_zh/tile_distributed.html:142-147]().

### Hierarchical Tiling
Tiling is expressed by splitting a logical index into outer and inner coordinates. For example, an $8 \times 8$ matrix divided into $2 \times 4$ tiles results in a 4D shape `(4, 2, 2, 4)` where $c_0, c_2$ are tile indices and $c_1, c_3$ are intra-tile indices [chapter_data_layout/index.md:104-117]().

**Sources:** [chapter_data_layout/index.md:7-172](), [static/tirx-layout-demo/layout-demo.js:37-48](), [zh/chapter_data_layout/index.md:209-226](), [zh/_extra/demo_zh/tile_distributed.html:187-191]()

---

## Swizzling and Bank Conflicts

Shared memory is organized into 32 banks, each 4 bytes wide. A **bank conflict** occurs when threads in a warp access different addresses within the same bank, serializing the hardware request. **Swizzling** uses XOR-based address remapping to distribute accesses across banks [zh/chapter_data_layout/index.md:9]().

### Swizzle Atoms
A swizzle atom is the basic contiguous memory region where a swizzle pattern is applied [zh/_extra/demo_zh/swizzle_atom_general.html:85](). The choice of atom size depends on the data type and access pattern:
*   **128B Swizzle**: Maps `physical_sector = logical_sector XOR row`. This is the standard for 128-byte (32-bank) coalesced access [zh/_extra/demo_zh/swizzle_128B.html:98]().
*   **64B/32B Swizzle**: Used for smaller tiles. For 64B, the formula is `swizzled_col = logical_col XOR (row // 2)` [zh/_extra/demo_zh/swizzle_atom_general.html:153]().
*   **Interleaved (16B)**: Used for specific hardware layouts where XOR swizzling is not applied [zh/_extra/demo_zh/swizzle_atom_general.html:94]().

**Diagram: Logical to Physical Bank Mapping (Swizzle XOR)**
```mermaid
graph TD
    subgraph "Logical_Space"
        A["Logical_Indices_(i, j)"]
    end

    subgraph "TIRx_Layout_Entities"
        B["TileLayout_S[(shape):(strides)]"]
        C["SwizzleLayout_(XOR_Mask)"]
        D["ComposeLayout"]
    end

    subgraph "Physical_Hardware_Axes"
        E["@m_(SMEM/GMEM_Address)"]
        F["@laneid_/_@reg_(Register_File)"]
        G["@TLane_/_@TCol_(TMEM)"]
    end

    A --> B
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [zh/chapter_data_layout/index.md:7-18](), [zh/_extra/demo_zh/swizzle_atom_general.html:150-155](), [zh/_extra/demo_zh/swizzle_128B.html:136-142]()

---

## TMA Descriptors and Layout Composition

The **Tensor Memory Accelerator (TMA)** requires a `CUtensorMap` descriptor to manage asynchronous transfers. This descriptor must be configured with the correct dimensionality and hardware swizzle mode to match the SMEM layout [zh/_extra/demo_zh/swizzle_atom_general.html:91-95]().

### ComposeLayout
`ComposeLayout` is a structural tool used to merge multiple layout transformations. For instance, it can compose a logical-to-physical tiling layout with a physical-to-swizzled memory layout. During the `tirx_pipeline` lowering, the `LayoutApplier` pass resolves these compositions into final PTX index arithmetic [static/tirx-layout-demo/layout-demo.js:24-27]().

### Key Entities in Code
| Entity | Location | Description |
| :--- | :--- | :--- |
| `TileLayout` | [static/tirx-layout-demo/layout-demo.js:26]() | Handles `S/R/O` notation and unflattening logic. |
| `SwizzleLayout` | [static/tirx-layout-demo/layout-demo.js:146]() | Implements bitwise XOR logic for bank distribution. |
| `ComposeLayout` | [static/tirx-layout-demo/layout-demo.js:25]() | Orchestrates the pipeline of layout transformations. |
| `AXIS_ORDER` | [static/tirx-layout-demo/layout-demo.js:37]() | Defines the precedence and identity of hardware tags like `@warpid`. |

**Diagram: Code Entity Relationship for Layouts**
```mermaid
graph LR
    subgraph "Python_Frontend"
        TL["TileLayout_(S/R/O)"]
        SL["SwizzleLayout"]
    end

    subgraph "Compiler_Internal_Logic"
        CL["ComposeLayout"]
        LA["LayoutApplier"]
    end

    subgraph "Hardware_Descriptor"
        TMA["TMA_Descriptor_(CUtensorMap)"]
    end

    TL --> CL
    SL --> CL
    CL -- "tirx_pipeline" --> LA
    LA --> TMA
```

**Sources:** [static/tirx-layout-demo/layout-demo.js:24-48](), [zh/_extra/demo_zh/swizzle_atom_general.html:91-100](), [zh/_extra/demo_zh/tiled_layout.html:23-24]()

---

# Page: Layout Generations: Ampere, Hopper, and Blackwell

# Layout Generations: Ampere, Hopper, and Blackwell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_layout_generations/index.md](chapter_layout_generations/index.md)
- [img/mma_m16n8k16_fragment.svg](img/mma_m16n8k16_fragment.svg)
- [img/mma_m16n8k16_fragment_en.svg](img/mma_m16n8k16_fragment_en.svg)
- [img/scripts/gen_mma_m16n8k16_fragment.py](img/scripts/gen_mma_m16n8k16_fragment.py)
- [img/scripts/gen_smem_descriptor.py](img/scripts/gen_smem_descriptor.py)
- [img/wgmma_descriptor_kmajor.svg](img/wgmma_descriptor_kmajor.svg)
- [requirements-docs.txt](requirements-docs.txt)
- [static/chinese-search.js](static/chinese-search.js)
- [zh/chapter_layout_generations/index.md](zh/chapter_layout_generations/index.md)

</details>



Across the Ampere, Hopper, and Blackwell architectures, the Tensor Core performs the fundamental operation $D = A \times B + C$. However, the hardware contract for how operands are delivered to the engine and where the results are stored has evolved significantly. This page details the transition from register-based fragments in Ampere to descriptor-based shared memory (SMEM) access in Hopper, and finally to TMEM-centric accumulation and block-scaling in Blackwell.

## Evolution of the Tensor Core Data Path

The high-level data path has shifted from software-managed register shuffling to hardware-accelerated memory descriptors.

| Generation | Instruction Family | A/B Source | Accumulator (C/D) Location | Key Feature |
| :--- | :--- | :--- | :--- | :--- |
| **Ampere** | `mma.sync` | Registers (RF) | Registers (RF) | `ldmatrix` for RF layout |
| **Hopper** | `wgmma` | SMEM (via Descriptor) | Registers (RF) | Warpgroup-level async MMA |
| **Blackwell** | `tcgen05` | SMEM (via Descriptor) | TMEM | TMEM accumulators & Block-scaling |

Sources: [chapter_layout_generations/index.md:7-10](), [chapter_layout_generations/index.md:12-16]()

## Ampere: Register Fragments and `ldmatrix`

In Ampere, Tensor Cores consume operands from per-thread register fragments. The 32 lanes of a warp must hold specific elements of the $A$, $B$, and $C$ tiles before the `mma.sync` instruction is issued [chapter_layout_generations/index.md:32-34]().

### The Register Fragment Layout
For a standard `mma.m16n8k16` operation with `fp16` inputs, the layout is defined by how matrix indices $(m, n)$ map to `laneid` and register indices.
*   **Accumulator (C/D):** Each lane owns four `fp32` values. For lane $l$, define $g=l//4$ and $t=l\%4$. The lane holds elements $(g, 2t), (g, 2t+1), (g+8, 2t), (g+8, 2t+1)$ [chapter_layout_generations/index.md:54-78]().
*   **`ldmatrix`:** This instruction acts as the bridge between SMEM and RF. It is a warp-collective load that rearranges 8x8 tiles from SMEM into the distributed register fragment required by the Tensor Core [chapter_layout_generations/index.md:145-155]().

### Ampere Data Flow
Title: "Ampere MMA Data Pipeline"
```mermaid
graph LR
    subgraph "SMEM"["Shared Memory"]
        TileA["Tile A (Swizzled)"]
        TileB["Tile B (Swizzled)"]
    end
    subgraph "WarpRegisters"["Warp Registers (RF)"]
        FragA["Reg Fragment A"]
        FragB["Reg Fragment B"]
        Acc["Accumulator C/D"]
    end
    
    TileA -- "ldmatrix.x4" --> FragA
    TileB -- "ldmatrix.x2" --> FragB
    FragA & FragB -- "mma.sync" --> Acc
    Acc -- "Ordinary Store" --> TileA
```
Sources: [chapter_layout_generations/index.md:36-42](), [chapter_layout_generations/index.md:88-90](), [chapter_layout_generations/index.md:147-153]()

## Hopper: Warpgroup MMA (`wgmma`)

Hopper introduced the `wgmma.mma_async` instruction, which significantly reduces register pressure by allowing the Tensor Core to read operands directly from SMEM [chapter_layout_generations/index.md:8-8]().

### Matrix Descriptors
Instead of loading data into registers, the programmer constructs a **Matrix Descriptor**. This 64-bit value encodes the SMEM base address, the layout (row-major or column-major), and the swizzle mode (128B, 64B, or 32B) [chapter_layout_generations/index.md:193-198](). The hardware uses this descriptor to fetch data asynchronously during the MMA operation.

### Hopper Data Flow
Title: "Hopper WGMMA Descriptor Path"
```mermaid
graph TD
    subgraph "SMEM"["Shared Memory"]
        DescA["matrix_descriptor A"]
        DescB["matrix_descriptor B"]
        DataA["A Data (Swizzled)"]
        DataB["B Data (Swizzled)"]
    end
    subgraph "TensorCoreEngine"["Tensor Core Engine"]
        MMA["wgmma.mma_async"]
    end
    subgraph "Registers"["Registers (RF)"]
        RF_Acc["Accumulator Fragment"]
    end

    DescA -. "points to" .-> DataA
    DescB -. "points to" .-> DataB
    DataA & DataB -- "Direct SMEM Read" --> MMA
    MMA --> RF_Acc
```
Sources: [chapter_layout_generations/index.md:184-191](), [chapter_layout_generations/index.md:193-204]()

## Blackwell: TMEM and `tcgen05`

Blackwell (sm_100a) evolves the `wgmma` concept into the `tcgen05` instruction family. The most critical change is moving the accumulator from registers into a dedicated memory space called **TMEM** (Tensor Memory) [chapter_layout_generations/index.md:9-9]().

### TMEM Accumulation
In Blackwell, the $C$ and $D$ matrices reside in TMEM, which is organized as a 2D grid of `TLane` and `TCol`. This allows for much larger tile sizes and deeper pipelining without exhausting the Register File [chapter_layout_generations/index.md:20-22]().

### `cta_group` and Layout Variations
The `tcgen05.mma` instruction behavior changes based on the `cta_group` size. This allows for cooperative MMA across multiple SMs.
*   **Block-Scaled MMA:** Blackwell supports block-scaled formats (e.g., E4M3 with scale factors). These require additional scale factor operands (`SFA` and `SFB`) which also live in TMEM [chapter_layout_generations/index.md:9-9]().

### Blackwell Data Path: Code to Hardware Mapping
The following diagram bridges the `tcgen05` code entities to the physical data flow.

Title: "Blackwell tcgen05 Code-to-Hardware Mapping"
```mermaid
graph LR
    subgraph "SMEM_Source"["SMEM (Source)"]
        BufA["T.alloc_buffer(..., scope='shared')"]
        BufB["T.alloc_buffer(..., scope='shared')"]
        DescA["smem_desc_a"]
        DescB["smem_desc_b"]
    end

    subgraph "TMEM_Dest"["TMEM (Destination)"]
        BufC["T.alloc_buffer(..., scope='tmem')"]
        TAddr["tmem_address"]
    end

    subgraph "MMA_Instr"["Instruction: tcgen05.mma"]
        MMA_Exec["tcgen05.mma.cta_group::1"]
    end

    BufA -- "via Desc" --> MMA_Exec
    BufB -- "via Desc" --> MMA_Exec
    MMA_Exec -- "updates" --> BufC
    TAddr -- "indexes" --> BufC
    DescA -- "encodes" --> BufA
    DescB -- "encodes" --> BufB
```
Sources: [chapter_layout_generations/index.md:9-10](), [img/scripts/gen_smem_descriptor.py:1-8]()

### SMEM Descriptor Atom Layout
As shown in `img/scripts/gen_smem_descriptor.py`, Hopper and Blackwell SMEM descriptors interpret memory as a grid of "atoms". For K-major swizzled layouts, each atom is a contiguous 8 x 128 B (1 KB) block [img/scripts/gen_smem_descriptor.py:5-8]().

| Descriptor Field | Purpose |
| :--- | :--- |
| `start_address` | The base address in SMEM (shifted by 4 bits) [img/scripts/gen_smem_descriptor.py:64-65]() |
| `ldo` | Leading dimension byte offset (fixed encoding 1 for K-major swizzle) [img/scripts/gen_smem_descriptor.py:68-69]() |
| `sdo` | Stride dimension byte offset; advances between eight-row groups [img/scripts/gen_smem_descriptor.py:71-75]() |

Sources: [img/scripts/gen_smem_descriptor.py:1-9](), [img/wgmma_descriptor_kmajor.svg:81-87]()

---

# Page: TMA: Tensor Memory Accelerator

# TMA: Tensor Memory Accelerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/tiling_constraint.html](_extra/demo/tiling_constraint.html)
- [_extra/demo/tma_3d.html](_extra/demo/tma_3d.html)
- [_extra/demo/tma_intro.html](_extra/demo/tma_intro.html)
- [chapter_tma/index.md](chapter_tma/index.md)
- [img/scripts/gen_tmem_grid.py](img/scripts/gen_tmem_grid.py)
- [img/tma_sync_flow.svg](img/tma_sync_flow.svg)
- [img/tma_sync_flow_zh.svg](img/tma_sync_flow_zh.svg)
- [zh/_extra/demo_zh/tiling_constraint.html](zh/_extra/demo_zh/tiling_constraint.html)
- [zh/_extra/demo_zh/tma_3d.html](zh/_extra/demo_zh/tma_3d.html)
- [zh/_extra/demo_zh/tma_intro.html](zh/_extra/demo_zh/tma_intro.html)
- [zh/chapter_tma/index.md](zh/chapter_tma/index.md)

</details>



The Tensor Memory Accelerator (TMA) is a specialized hardware engine introduced in the NVIDIA Hopper and Blackwell architectures designed to perform asynchronous multidimensional tensor copies between Global Memory (GMEM) and Shared Memory (SMEM) [[chapter_tma/index.md:7-11]](). By offloading address arithmetic and data movement from the CUDA cores to a dedicated engine, TMA enables high-efficiency data pipelines required for modern LLM kernels like GEMM and FlashAttention [[chapter_tma/index.md:12-16]]().

## TMA Architecture and Concepts

TMA replaces manual thread-based copy loops with a hardware-driven approach. In traditional kernels, every thread must calculate addresses and execute `ld.global` and `st.shared` instructions, consuming register file space and instruction issue bandwidth [[chapter_tma/index.md:14-15]](). With TMA, a single "elected" thread issues a descriptor to the hardware, which then manages the entire rectangular tile transfer [[chapter_tma/index.md:30-34]]().

### Tensor-Map Descriptors
The behavior of the TMA engine is governed by a **tensor-map descriptor**. This 128-byte opaque structure resides in global memory or constant memory and encodes:
*   **Global Tensor Geometry:** Shape and strides of the source/destination tensor in GMEM [[chapter_tma/index.md:30-32]]().
*   **Tile Shape:** The dimensions of the sub-tile being moved (the "box") [[chapter_tma/index.md:30-32]]().
*   **Data Type:** Element size (e.g., `fp16`, `bf16`, `fp8`) [[chapter_tma/index.md:30-32]]().
*   **Swizzle Mode:** The bank-interleaving pattern to be applied as data enters SMEM [[chapter_tma/index.md:30-32]]().

### 3D TMA and Swizzling
While logical tiles are often 2D, TMA supports **3D addressing** `(group, row, col)` to facilitate tiling into swizzle atoms (typically 128-byte segments) [[chapter_tma/index.md:52-68]]().
*   **Swizzle Modes:** TMA can automatically permute addresses during the load (e.g., `physical_sector = col XOR row`) to ensure the data lands in a layout optimized for Tensor Core consumption, avoiding bank conflicts [[chapter_tma/index.md:40-46]]().
*   **128-Byte Constraint:** `SWIZZLE_128B` uses an 8 row by 128-byte repeating unit called a swizzle atom [[chapter_tma/index.md:52-53]](). If a row exceeds 128 bytes (e.g., 256 bytes for 128 `fp16` elements), it must be reshaped into a 3D view `(group=2, row=16, col=64)` to satisfy hardware atom limits [[chapter_tma/index.md:52-60]]().
*   **Row Layout Impact:** Choosing a 128-byte group layout vs. a 256-byte row stride affects how bank sectors are utilized. A 128-byte group stride ensures that 8 consecutive rows access 8 different bank sectors, avoiding the 2-way conflicts inherent in 256-byte strides [[zh/chapter_tma/index.md:88-106]]().

**Sources:** [[chapter_tma/index.md:7-82]](), [[zh/chapter_tma/index.md:51-106]]()

## Asynchronous Load Lifecycle

TMA loads use an asynchronous completion model mediated by `mbarrier` objects. This allows the GPU to overlap memory latency with computation.

### The Load Pipeline
1.  **Issue:** A single thread calls `cp.async.bulk.tensor.2d` (or 3d) with the tensor-map and destination SMEM pointer [[chapter_tma/index.md:34-35]]().
2.  **Expect-TX:** The thread arrives at an `mbarrier` using `mbarrier.arrive.expect_tx`, informing the barrier how many bytes the TMA engine will eventually contribute [[img/tma_sync_flow.svg:61-67]]().
3.  **Hardware Transfer:** The TMA engine pulls data from GMEM, applies swizzling, and writes to SMEM [[img/tma_sync_flow.svg:71-76]]().
4.  **Completion:** Upon finishing the transfer, the TMA engine automatically performs a `complete-tx` arrival on the `mbarrier`, decrementing the pending byte count [[img/tma_sync_flow.svg:77-79]]().
5.  **Wait:** Consumer threads (e.g., the Warpgroup executing MMA) call `try_wait` on the barrier to ensure data is ready before consumption [[img/tma_sync_flow.svg:83-90]]().

### TMA Async Load Synchronization Flow
The interaction between the issuing thread, the TMA hardware, and the synchronization barriers is visualized below:

```mermaid
sequenceDiagram
    participant T as ["Issuing Thread"]
    participant HW as ["TMA Engine"]
    participant B as ["mbarrier"]
    participant C as ["Consumer (MMA)"]

    Note over T: Issue TMA Loads
    T->>HW: "cp.async.bulk.tensor.3d (A)"
    T->>HW: "cp.async.bulk.tensor.3d (B)"
    
    Note over T: Register Bytes
    T->>B: "mbarrier.arrive.expect_tx(4096)"
    
    Note over HW: GMEM to SMEM Transfer
    HW->>B: "complete-tx(4096)"
    
    Note over C: Wait for Data
    C->>B: "mbarrier.try_wait(phase)"
    B-->>C: "phase complete"
    
    Note over C: Execute Compute
    C->>C: "tcgen05.mma"
```
**Sources:** [[img/tma_sync_flow.svg:1-100]](), [[chapter_tma/index.md:7-11]](), [[zh/chapter_tma/index.md:131-145]]()

## Asynchronous Store Lifecycle

TMA stores (SMEM to GMEM) operate differently from loads. Instead of `mbarrier` byte-tracking, they use **Commit Groups** and **Wait Groups** to manage buffer reuse [[chapter_tma/index.md:9-10]]().

1.  **Issue:** Threads issue store commands to the TMA engine.
2.  **Commit:** The `cp.async.bulk.commit_group` instruction marks a boundary for a set of issued stores [[zh/chapter_tma/index.md:9-10]]().
3.  **Wait:** The `cp.async.bulk.wait_group N` instruction blocks the thread until all but the last `N` commit groups have completed [[zh/chapter_tma/index.md:9-10]]().

This mechanism ensures that the source SMEM buffer is not overwritten until the TMA engine has finished reading it for the GMEM write-back.

**Sources:** [[chapter_tma/index.md:9-11]](), [[zh/chapter_tma/index.md:9-10]]()

## Implementation and Layout Mapping

In the TIRx DSL and underlying hardware, TMA behavior is defined by the relationship between memory descriptors and swizzle patterns.

| Entity | Role |
| :--- | :--- |
| `CU_TENSOR_MAP_SWIZZLE_128B` | Descriptor flag for 128-byte bank interleaving [[chapter_tma/index.md:142-144]](). |
| `complete-tx` | Hardware signal from TMA to `mbarrier` upon data arrival [[chapter_tma/index.md:9-10]](). |
| `TLane` / `TCol` | 2D address space axes used in TMEM, which TMA stores eventually target [[img/scripts/gen_tmem_grid.py:63-72]](). |
| `SwizzleLayout` | Software layout defining XOR parameters for TMA generation [[chapter_tma/index.md:48-49]](). |

### System Mapping: Hardware to Code Entities
This diagram maps hardware concepts to their corresponding identifiers in the codebase and PTX instructions.

```mermaid
graph TD
    subgraph "Hardware Engine"
        TMA_ENG["TMA Engine"]
        MBAR_HW["mbarrier Hardware"]
    end

    subgraph "Code Entities & Instructions"
        T_MAP["tensor_map (Descriptor)"]
        CP_ASYNC["cp.async.bulk.tensor"]
        EXPECT_TX["mbarrier.arrive.expect_tx"]
        SWIZ_L["SwizzleLayout"]
        COMMIT["cp.async.bulk.commit_group"]
        WAIT_G["cp.async.bulk.wait_group"]
    end

    CP_ASYNC -->|Dispatched to| TMA_ENG
    T_MAP -->|Configures| TMA_ENG
    SWIZ_L -->|Defines Swizzle Mode in| T_MAP
    EXPECT_TX -->|Sets pending bytes in| MBAR_HW
    TMA_ENG -->|Signals complete-tx to| MBAR_HW
    COMMIT -->|Marks Store boundary| TMA_ENG
    WAIT_G -->|Blocks for buffer reuse| TMA_ENG
```

**Sources:** [[chapter_tma/index.md:30-55]](), [[img/tma_sync_flow.svg:50-98]](), [[img/scripts/gen_tmem_grid.py:1-79]](), [[zh/chapter_tma/index.md:9-10]]()

---

# Page: Tensor Cores and TMEM

# Tensor Cores and TMEM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/tcgen05_intro.html](_extra/demo/tcgen05_intro.html)
- [_extra/demo/tirx_dispatch.html](_extra/demo/tirx_dispatch.html)
- [chapter_tensor_cores/index.md](chapter_tensor_cores/index.md)
- [chapter_tmem/index.md](chapter_tmem/index.md)
- [img/mma_cg1_m64.svg](img/mma_cg1_m64.svg)
- [img/scripts/gen_mma_layouts.py](img/scripts/gen_mma_layouts.py)
- [img/scripts/gen_tcgen05_ldst.py](img/scripts/gen_tcgen05_ldst.py)
- [img/tcgen05_ldst.svg](img/tcgen05_ldst.svg)
- [img/tcgen05_ldst_lane_register_volume_en.svg](img/tcgen05_ldst_lane_register_volume_en.svg)
- [img/tmem_layout_v3_zh.svg](img/tmem_layout_v3_zh.svg)
- [zh/_extra/demo_zh/tcgen05_intro.html](zh/_extra/demo_zh/tcgen05_intro.html)
- [zh/chapter_tensor_cores/index.md](zh/chapter_tensor_cores/index.md)
- [zh/chapter_tmem/index.md](zh/chapter_tmem/index.md)

</details>



## Overview
The `tcgen05` instruction family represents the Blackwell architecture's evolution of the Tensor Core. Unlike previous generations (Ampere and Hopper) where the accumulator was stored in register fragments, Blackwell introduces **Tensor Memory (TMEM)** as a dedicated 2D scratchpad for accumulation [chapter_tensor_cores/index.md:100-104](). This architectural shift decouples the accumulator size from the thread register budget, enabling larger tile sizes and higher throughput [chapter_tensor_cores/index.md:102-108]().

### Key Concepts
*   **tcgen05**: The instruction family for Blackwell Tensor Core operations (`mma`, `ld`, `st`, `cp`) [chapter_tensor_cores/index.md:7-9]().
*   **TMEM**: A 2D addressable memory space (128 Lane rows × 512 Col columns) scoped to the CTA [chapter_tmem/index.md:7-9]().
*   **cta_group**: A configuration determining if one (`cta_group::1`) or two (`cta_group::2`) CTAs cooperate on a single MMA operation [chapter_tensor_cores/index.md:8-8]().
*   **Asynchronous Execution**: MMA operations are committed by an elected thread and tracked via `mbarriers` and commit groups [chapter_tensor_cores/index.md:84-90]().

Sources: [chapter_tensor_cores/index.md:7-14](), [chapter_tmem/index.md:7-16]()

---

## TMEM: A 2D Address Space
TMEM is addressed using **Lane** and **Column** coordinates [chapter_tmem/index.md:7-7](). In TIRx, these hardware axes are mapped to `TLane` and `TCol` [chapter_tmem/index.md:14-14](). Each CTA has 128 positions along the Lane dimension and up to 512 positions along the Column dimension; every `(Lane, Column)` cell is 32 bits [chapter_tmem/index.md:16-16]().

| Feature | Specification |
| :--- | :--- |
| **Rows (TLane)** | 128 hardware Lane rows [chapter_tmem/index.md:16-16]() |
| **Columns (TCol)** | Up to 512 32-bit columns [chapter_tmem/index.md:16-16]() |
| **Allocation Unit** | Columns (32, 64, 128, 256, or 512) [chapter_tmem/index.md:24-24]() |
| **Scope** | CTA-local [chapter_tmem/index.md:16-16]() |

### Data Movement Paths
Data moves between TMEM and other memory spaces through dedicated asynchronous instructions:

1.  **`tcgen05.ld`**: Loads data from TMEM into registers (typically for the epilogue) [chapter_tmem/index.md:101-101]().
2.  **`tcgen05.st`**: Stores register data into TMEM [chapter_tmem/index.md:101-101]().
3.  **`tcgen05.cp`**: Bulk copy from Shared Memory (SMEM) to TMEM (often used for scale factors) [chapter_tensor_cores/index.md:9-9]().

### TMEM Access Windows
While TMEM belongs to the CTA, `tcgen05.ld` and `tcgen05.st` restrict each warp to a specific window of 32 Lanes within a warpgroup [chapter_tmem/index.md:88-95](). All four warps can access every TMEM column, but only within their assigned Lane window [chapter_tmem/index.md:97-97]().

| Warp ID in Warpgroup | Accessible TMEM Lanes |
| :--- | :--- |
| Warp 0 | 0-31 |
| Warp 1 | 32-63 |
| Warp 2 | 64-95 |
| Warp 3 | 96-127 |

Sources: [chapter_tmem/index.md:14-20](), [chapter_tmem/index.md:88-97](), [chapter_tensor_cores/index.md:7-9]()

---

## The `tcgen05.mma` Instruction
The MMA instruction in Blackwell features **single-thread semantics**. One elected thread issues the instruction, and the hardware launches the full tile-level operation [chapter_tensor_cores/index.md:50-51]().

### Cooperation Modes: `cta_group::1` vs `cta_group::2`
*   **`cta_group::1` (M=128)**: Direct mapping. Row $m$ of the output tile maps to TMEM Lane $m$, and the N dimension expands along TMEM columns [chapter_tensor_cores/index.md:122-126]().
*   **`cta_group::1` (M=64)**: Uses Layout F. 64 rows are mapped to 128 lanes in groups of 16, leaving alternating 16-lane bands empty for potential lane-alignment offsets [chapter_tensor_cores/index.md:130-153]().
*   **`cta_group::2`**: Two CTAs (a CTA pair) cooperate. The instruction is issued by one thread in the pair, but both CTAs' TMEM resources are utilized [chapter_tensor_cores/index.md:112-116]().
    *   **Layout A (M=256)**: M dimension is split across the pair (128 rows each) [img/scripts/gen_mma_layouts.py:153-161]().
    *   **Layout B (M=128)**: M dimension is split (64 rows each), with N folded into lanes [img/scripts/gen_mma_layouts.py:163-172]().

### Block-Scaled MMA (mxfp8 / nvfp4)
Block-scaled MMA requires Scale Factors (SFA and SFB) to be stored in TMEM [chapter_tensor_cores/index.md:9-9](). These are moved from SMEM to TMEM via `tcgen05.cp` [chapter_tensor_cores/index.md:9-9]().
*   **SFA**: Split by M across the CTA pair [img/scripts/gen_mma_layouts.py:4-5]().
*   **SFB**: Replicated (full N) per CTA [img/scripts/gen_mma_layouts.py:4-5]().

**MMA Data Flow Architecture**
```mermaid
graph TD
    subgraph SMEM ["Shared Memory (SMEM)"]
        A_tile["Operand A (a-desc)"]
        B_tile["Operand B (b-desc)"]
        SF_data["Scale Factors (SFA/SFB)"]
    end

    subgraph TMEM ["Tensor Memory (TMEM)"]
        ACC["Accumulator (d-tmem)"]
        SF_staged["Staged SF (tcgen05.cp)"]
    end

    subgraph TC ["Tensor Core Engine"]
        MMA_op["tcgen05.mma"]
    end

    A_tile --> MMA_op
    B_tile --> MMA_op
    SF_data -- "tcgen05.cp" --> SF_staged
    SF_staged --> MMA_op
    MMA_op -- "Accumulate" --> ACC
    ACC -- "tcgen05.ld" --> RF["Register File (Epilogue)"]
```
*Sources: [chapter_tensor_cores/index.md:52-71](), [chapter_tensor_cores/index.md:7-9](), [chapter_tmem/index.md:158-158](), [img/scripts/gen_mma_layouts.py:1-9]()*

---

## Lifecycle: Allocation to Epilogue

### 1. Allocation Lifecycle
TMEM is allocated dynamically along the Column dimension [chapter_tmem/index.md:24-24](). A later allocation cannot request more columns than an earlier one within the same CTA [chapter_tmem/index.md:61-68](). For `cta_group::2`, one warp on each side of the CTA pair must execute the allocation collective [chapter_tmem/index.md:82-84]().

```python
# TIRx TMEM Allocation Pattern
if warp_id == 0:
    # Allocated address is stored in SMEM slot
    T.ptx.tcgen05.alloc(T.address_of(tmem_addr), n_cols=256, cta_group=1)
# ... use TMEM ...
if warp_id == 0:
    # Relinquish permit before dealloc
    T.ptx.tcgen05.relinquish_alloc_permit(cta_group=1)
    T.ptx.tcgen05.dealloc(tmem_addr[0], n_cols=256, cta_group=1)
```
*Sources: [chapter_tmem/index.md:33-37](), [chapter_tmem/index.md:73-78]()*

### 2. Execution and Synchronization
`tcgen05.mma` is asynchronous. After issuing one or more MMAs, the thread executes `tcgen05.commit` to link the operations to an `mbarrier` [chapter_tensor_cores/index.md:84-90](). Before reading results, a `tcgen05.fence::after_thread_sync` is required to order the completion signal before the subsequent TMEM access [chapter_tensor_cores/index.md:92-98]().

### 3. Epilogue Path
The epilogue uses `tcgen05.ld` to bring results into registers. Data volume is controlled by `.shape` (lanes) and `.num` (repeat factor) [chapter_tmem/index.md:107-109](). For example, `.16x128b.x4` moves 512 bits per lane (16 lanes × 4 groups × 4 cells), resulting in 8 registers per thread [chapter_tmem/index.md:112-130]().

**Code Entity Mapping: TMEM Lifecycle**
```mermaid
sequenceDiagram
    participant K as Kernel (Warp 0)
    participant T as TMEM Controller
    participant TC as Tensor Core
    participant B as mbarrier

    K->>T: tcgen05.alloc (n_cols=256)
    Note over K, T: [chapter_tmem/index.md:34]
    K->>TC: tcgen05.mma (a-desc, b-desc, d-tmem)
    K->>TC: tcgen05.commit
    Note over K, TC: [chapter_tensor_cores/index.md:87]
    TC-->>B: Signal completion
    K->>B: mbarrier.wait
    K->>K: tcgen05.fence::after_thread_sync
    K->>T: tcgen05.ld (TMEM -> Registers)
    Note over K, T: [chapter_tmem/index.md:112]
    K->>K: tcgen05.wait::ld()
    K->>T: tcgen05.dealloc
    K->>T: tcgen05.relinquish_alloc_permit
```
*Sources: [chapter_tmem/index.md:23-42](), [chapter_tensor_cores/index.md:84-98](), [chapter_tmem/index.md:70-78]()*

---

## Summary of `tcgen05` Instructions

| Instruction | Source | Destination | Purpose |
| :--- | :--- | :--- | :--- |
| `mma` | SMEM (A, B) | TMEM (C) | Matrix Multiply Accumulate [chapter_tensor_cores/index.md:7-7]() |
| `ld` | TMEM | Registers | Move accumulator to registers for epilogue [chapter_tmem/index.md:101-101]() |
| `st` | Registers | TMEM | Move register data to TMEM [chapter_tmem/index.md:101-101]() |
| `cp` | SMEM | TMEM | Bulk move scale factors/data [chapter_tensor_cores/index.md:9-9]() |
| `alloc` / `dealloc` | N/A | TMEM | Manage TMEM column resources [chapter_tmem/index.md:7-7]() |
| `commit` | N/A | `mbarrier` | Track completion of async TC operations [chapter_tensor_cores/index.md:87-90]() |

Sources: [chapter_tensor_cores/index.md:52-71](), [chapter_tmem/index.md:7-10](), [chapter_tmem/index.md:23-25]()

---

# Page: Asynchronous Barriers and CLC Scheduling

# Asynchronous Barriers and CLC Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_extra/demo/mbarrier_mechanism.html](_extra/demo/mbarrier_mechanism.html)
- [_extra/demo/mbarrier_tma_timeline.html](_extra/demo/mbarrier_tma_timeline.html)
- [_extra/demo/phase_tracking.html](_extra/demo/phase_tracking.html)
- [chapter_async_barriers/index.md](chapter_async_barriers/index.md)
- [chapter_clc/index.md](chapter_clc/index.md)
- [img/mbarrier_stage_reuse_v2_zh.svg](img/mbarrier_stage_reuse_v2_zh.svg)
- [zh/_extra/demo_zh/mbarrier_mechanism.html](zh/_extra/demo_zh/mbarrier_mechanism.html)
- [zh/_extra/demo_zh/mbarrier_tma_timeline.html](zh/_extra/demo_zh/mbarrier_tma_timeline.html)
- [zh/_extra/demo_zh/phase_tracking.html](zh/_extra/demo_zh/phase_tracking.html)
- [zh/chapter_async_barriers/index.md](zh/chapter_async_barriers/index.md)
- [zh/chapter_clc/index.md](zh/chapter_clc/index.md)

</details>



This page details the hardware-accelerated synchronization and scheduling mechanisms in the Blackwell architecture (`sm_100a`). It covers the `mbarrier` mechanics used for asynchronous data movement, the integration of Tensor Core (`tcgen05`) completion signals, and Cluster Launch Control (CLC) for hardware-accelerated work stealing in persistent kernels.

## Asynchronous Coordination: mbarriers

Asynchronous engines like the Tensor Memory Accelerator (TMA) and the Tensor Core operate independently of the main thread execution. Issuing an instruction only submits work to the hardware; it does not guarantee completion. The `mbarrier` (memory barrier) serves as the explicit completion signal for these asynchronous handoffs [chapter_async_barriers/index.md:7-16]().

### mbarrier Mechanics
An `mbarrier` is a synchronization object stored in shared memory (SMEM). Its internal encoding is opaque, but its behavior is governed by three primary fields [chapter_async_barriers/index.md:20-22]():

| Field | Role |
| :--- | :--- |
| **Arrival Counter** | Tracks how many producers (threads or hardware) are still missing for the current phase [chapter_async_barriers/index.md:20-20](). |
| **tx-count** | Tracks the number of bytes still in flight for asynchronous TMA transfers [chapter_async_barriers/index.md:20-21](). |
| **Phase Bit** | A boolean (parity) that flips between 0 and 1 when the barrier completes a round, allowing reuse across iterations [chapter_async_barriers/index.md:20-20](). |

A phase is considered complete only when both `pending arrival count == 0` and `tx-count == 0` [chapter_async_barriers/index.md:38-41]().

### Arrival Paths
Different hardware engines arrive at the barrier through specialized mechanisms:

*   **TMA Load**: The thread issues `mbarrier.arrive.expect_tx(bytes)`. This decrements the arrival counter and increments the `tx-count`. As the TMA hardware completes the transfer, it automatically decrements the `tx-count` via `complete-tx` [chapter_async_barriers/index.md:34-36]().
*   **Tensor Core**: Issuing `tcgen05.mma` does not update a barrier. The kernel must use `tcgen05.commit...mbarrier::arrive` to associate a barrier arrival with the completion of a group of MMA operations [chapter_async_barriers/index.md:45-45]().
*   **Standard Thread**: A thread can execute `mbarrier.arrive` to signal it has finished writing to or reading from a shared buffer [chapter_async_barriers/index.md:47-47]().

### TMA Synchronization Flow
The following diagram maps the logical data flow of a TMA load to the specific PTX/TIRx synchronization entities.

**TMA to MMA Synchronization Lifecycle**
```mermaid
sequenceDiagram
    participant T as "Elected Thread (Generic Proxy)"
    participant TMA as "TMA Engine (Async Proxy)"
    participant MB as "mbarrier Object (SMEM)"
    participant TC as "tcgen05 Tensor Core"

    Note over T: T.ptx.mbarrier.init(count)
    T->>TMA: "cp_async_bulk_tensor_2d_global_to_shared"
    T->>MB: "mbarrier.arrive.expect_tx(bytes)"
    
    Note over TMA: HW Data Transfer
    TMA-->>MB: "complete-tx (HW Signal)"
    
    Note over T: T.ptx.mbarrier.try_wait(phase)
    MB-->>T: "Phase Complete (Pending=0, TX=0)"
    
    Note over T: Data Ready in SMEM
    T->>TC: "tcgen05.mma (Consumer)"
```
Sources: [chapter_async_barriers/index.md:34-51](), [zh/chapter_async_barriers/index.md:34-51]()

---

## Cluster Launch Control (CLC)

Cluster Launch Control (CLC) is a Blackwell-specific hardware mechanism for dynamic work scheduling. It allows running CTA clusters to "steal" coordinates from the launch queue, mitigating the "tail effect" of static persistent schedulers [chapter_clc/index.md:8-18]().

### Hardware Work Stealing
In a CLC-enabled kernel, the launch grid covers the entire output space (e.g., 100 tiles). However, only a subset of clusters may start immediately. As a resident cluster (worker) finishes its tile, it asks the hardware to cancel a pending cluster and take over its `blockIdx` coordinate [chapter_clc/index.md:37-41]().

### CLC Instruction Set
CLC requests are asynchronous and use `mbarrier` for completion notification:

1.  **`clusterlaunchcontrol.try_cancel.async`**: Initiates a cancellation request. Results (16 bytes) are written to SMEM via the async proxy [chapter_clc/index.md:52-57]().
2.  **`clusterlaunchcontrol.query_cancel.is_canceled`**: Returns a predicate. If `true`, a new coordinate was successfully stolen [chapter_clc/index.md:62-65]().
3.  **`clusterlaunchcontrol.query_cancel.get_first_ctaid`**: Retrieves the stolen `(x, y, z)` grid coordinate [chapter_clc/index.md:68-71]().

### Overlapping Latency
To maximize performance, workers overlap the scheduling request for the *next* tile with the computation of the *current* tile [chapter_clc/index.md:79-88]().

**CLC Entity Mapping and Control Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TRY["clusterlaunchcontrol.try_cancel.async"]
        WAIT["T.ptx.mbarrier.try_wait"]
        IS_C["clusterlaunchcontrol.query_cancel.is_canceled"]
        GET["clusterlaunchcontrol.query_cancel.get_first_ctaid"]
    end

    subgraph "Execution Timeline"
        START["Get Initial blockIdx"] --> REQ["Issue Next Tile Request (TRY)"]
        REQ --> COMP["Compute Current Tile (MMA)"]
        COMP --> SYNC["Sync Response (WAIT)"]
        SYNC --> CHECK{"Work Stolen? (IS_C)"}
        CHECK -- "Yes" --> UPDATE["Update Tile (GET)"]
        UPDATE --> REQ
        CHECK -- "No" --> EXIT["Exit Kernel"]
    end

    TRY -.-> |"Async Write"| RESP["16B SMEM Response"]
    WAIT -.-> |"Checks Completion"| RESP
    IS_C -.-> |"Reads Result"| RESP
```
Sources: [chapter_clc/index.md:49-75](), [chapter_clc/index.md:81-103]()

---

## Pipelined Synchronization Patterns

High-performance kernels use a ring buffer (circular buffer) of SMEM stages, requiring robust phase management.

### Full/Empty Barrier Protocol
A common pattern for SMEM stage reuse involves a pair of barriers per stage [zh/chapter_async_barriers/index.md:112-114]():
*   **`full[stage]`**: Producer (TMA) arrives when data is ready; Consumer (MMA) waits before reading [zh/chapter_async_barriers/index.md:112-116]().
*   **`empty[stage]`**: Consumer arrives when buffer is no longer needed; Producer waits before overwriting [zh/chapter_async_barriers/index.md:112-116]().

### Phase Tracking
Because barriers are reused, the kernel must maintain a local `phase_tma` parity bit. The bit flips only after the software has traversed the entire circular buffer (e.g., after stage 1 in a 2-stage pipeline) [chapter_async_barriers/index.md:67-75]().

| Iteration | Stage | Phase Waited On | Barrier State Post-Wait | Local `phase_tma` |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 0 | 0 | Phase 1 | 0 |
| 1 | 1 | 0 | Phase 1 | 1 (Flip) |
| 2 | 0 | 1 | Phase 0 | 1 |
| 3 | 1 | 1 | Phase 0 | 0 (Flip) |

Sources: [chapter_async_barriers/index.md:70-85](), [zh/chapter_async_barriers/index.md:65-90]()

Sources:
- `chapter_async_barriers/index.md:7-85`
- `chapter_clc/index.md:8-103`
- `zh/chapter_async_barriers/index.md:7-119`
- `zh/chapter_clc/index.md:8-103`
- `img/mbarrier_stage_reuse_v2_zh.svg:1-106`

---

# Page: Part II: TIRx Programming Model

# Part II: TIRx Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)
- [zh/index.md](zh/index.md)

</details>



TIRx (Tensor IR neXt) is a Python-based Domain Specific Language (DSL) designed for authoring high-performance GPU kernels at the IR level. While it exposes low-level hardware entities like threads, shared memory (SMEM), tensor memory (TMEM), and asynchronous barriers, it does so through a structured IR that the compiler can lower, optimize, and schedule.

The central philosophy of TIRx is to lift critical architectural decisions—which were previously hidden in address arithmetic or PTX intrinsics—into explicit first-class citizens of the language.

## The Three Pillars of TIRx

Every tile operation in a TIRx kernel is defined by three design pillars: **Scope**, **Layout**, and **Dispatch**.

| Pillar | Responsibility | Code Entity Example |
| :--- | :--- | :--- |
| **Scope** | Defines which threads participate in an operation (e.g., a single CTA or a Warpgroup). | `Tx.cta`, `Tx.wg` |
| **Layout** | Defines how data is mapped from logical coordinates to physical memory addresses. | `TileLayout`, `SwizzleLayout` |
| **Dispatch** | Selects the hardware execution unit or instruction set for the operation. | `"tcgen05"`, `"tma"` |

### TIRx System Architecture

The following diagram illustrates how the TIRx DSL components interact to define a kernel and how they are processed by the compiler.

**TIRx Programming and Lowering Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Algorithm Specification"]
        B["Hardware Mapping"]
    end

    subgraph "Code Entity Space (TIRx DSL)"
        C["@T.prim_func"] --> D["T.device_entry()"]
        D --> E["Memory Pools (T.SMEMPool, T.TMEMPool)"]
        E --> F["Tile Primitives (Tx.gemm_async, Tx.copy_async)"]
        F --> G["Layout Objects (TileLayout, SwizzleLayout)"]
    end

    subgraph "Compiler Internals (tirx_pipeline)"
        H["LowerTIRx Pass"]
        I["LayoutApplier"]
        J["TilePrimitiveDispatch"]
        K["SplitHostDevice"]
    end

    G -.-> I
    F -.-> J
    C --> H
    H --> I
    I --> J
    J --> K
```
**Sources:** [chapter_intro_tirx/index.md:34-40](), [chapter_intro_tirx/index.md:95-101](), [chapter_intro_tirx/index.md:110-116]()

---

## 3.1 TIRx Primer: Scope, Layout, and Dispatch
The primer introduces the foundational syntax of TIRx using a `hgemm_v1` walkthrough—a minimal single-MMA GEMM kernel. It demonstrates how to use the `@T.prim_func` decorator and `T.device_entry()` to define the kernel entry point [chapter_intro_tirx/index.md:81-101]().

Key concepts covered include:
*   **Execution Scopes**: Using `Tx.cta` for Cooperative Thread Array operations and `Tx.wg` for warpgroup-level operations [chapter_intro_tirx/index.md:138-158]().
*   **Tile Primitives**: High-level operations like `Tx.gemm_async` and `Tx.copy_async` that abstract away the underlying loop nests and hardware-specific instructions [chapter_intro_tirx/index.md:59-68]().
*   **Hardware Synchronization**: Managing asynchronous state with `T.ptx.mbarrier` and `T.ptx.elect_sync` [chapter_intro_tirx/index.md:121-144]().

For details, see [TIRx Primer: Scope, Layout, and Dispatch](#3.1).

**Sources:** [chapter_intro_tirx/index.md:34-51](), [chapter_intro_tirx/index.md:109-170]()

---

## 3.2 TIRx Layout API
Layouts in TIRx decouple the logical view of a tensor from its physical storage. This is critical for avoiding bank conflicts and meeting the strict alignment requirements of Blackwell's `tcgen05` and TMA engines.

*   **TileLayout**: Uses `S[...]` (Shard) and `R[...]` (Replication) notation to map logical axes to hardware axes like `TLane` and `TCol` [chapter_intro_tirx/index.md:130]().
*   **Swizzling**: Implements XOR-based swizzling patterns (e.g., `SwizzleMode.SWIZZLE_128B_ATOM`) to optimize shared memory access [chapter_intro_tirx/index.md:76-93]().
*   **Composition**: `ComposeLayout` allows nesting layouts to represent hierarchical tiling.

For details, see [TIRx Layout API: TileLayout, SwizzleLayout, and ComposeLayout](#3.2).

**Sources:** [chapter_intro_tirx/index.md:76-77](), [chapter_intro_tirx/index.md:92-93](), [chapter_intro_tirx/index.md:130]()

---

## 3.3 TIRx Language Reference
The language reference provides a comprehensive guide to the TIRx DSL's syntax and built-in functions. It serves as the manual for:
*   **Buffer Declarations**: Managing memory across different scopes (`T.alloc_buffer`, `T.decl_buffer`) and pools (`T.SMEMPool`, `T.TMEMPool`) [chapter_intro_tirx/index.md:110-130]().
*   **Hardware Intrinsics**: Direct access to Blackwell-specific PTX instructions via `T.ptx.tcgen05.*` and `T.ptx.mbarrier.*` namespaces [chapter_intro_tirx/index.md:121-168]().
*   **Thread Identification**: APIs like `T.cta_id`, `T.warpgroup_id`, and `T.lane_id` to expose the thread hierarchy [chapter_intro_tirx/index.md:81-82]().

For details, see [TIRx Language Reference](#3.3).

**Sources:** [chapter_intro_tirx/index.md:73-78](), [chapter_intro_tirx/index.md:109-170]()

---

## 3.4 TIRx Compiler Internals
The TIRx compiler transforms the high-level DSL into optimized PTX. This section explores the `tirx_pipeline`, a sequence of passes used during compilation [chapter_intro_tirx/index.md:177-190]().

*   **Lowering Pipeline**: How the compiler initiates the transformation using `tir_pipeline="tirx"`.
*   **Dispatch Logic**: How the `dispatch` attribute in primitives like `Tx.gemm_async(..., dispatch="tcgen05")` guides the hardware instruction selection [chapter_intro_tirx/index.md:145-148]().
*   **Verification**: How kernels are compiled and verified against PyTorch reference implementations [chapter_intro_tirx/index.md:189-204]().

For details, see [TIRx Compiler Internals: Lowering Pipeline](#3.4).

**Sources:** [chapter_intro_tirx/index.md:177-205]()

### Mapping TIRx Primitives to Hardware
The following table shows how high-level TIRx entities map to the physical hardware described in Part I.

| TIRx Entity | Hardware Resource | Role |
| :--- | :--- | :--- |
| `T.SMEMPool` | Shared Memory (SMEM) | Staging area for tiles [chapter_intro_tirx/index.md:110](). |
| `tmem` scope | Tensor Memory (TMEM) | Accumulator storage for `tcgen05` [chapter_intro_tirx/index.md:128-131](). |
| `Tx.gemm_async` | Tensor Cores | High-throughput matrix math [chapter_intro_tirx/index.md:145-148](). |
| `mma_shared_layout` | TMA / SMEM | Optimized memory layouts for TMA hardware [chapter_intro_tirx/index.md:92-93](). |
| `T.ptx.mbarrier` | Asynchronous Barriers | Synchronizing producers and consumers [chapter_intro_tirx/index.md:121](). |

**Sources:** [chapter_intro_tirx/index.md:30-40](), [chapter_intro_tirx/index.md:110-151]()

---

# Page: TIRx Primer: Scope, Layout, and Dispatch

# TIRx Primer: Scope, Layout, and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_extra/demo/tirx_dispatch.html](_extra/demo/tirx_dispatch.html)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [chapter_tmem/index.md](chapter_tmem/index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)

</details>



This page introduces **TIRx (Tensor IR neXt)**, a Python DSL for authoring high-performance GPU kernels. Unlike raw CUDA or PTX, TIRx structures kernel development around three core pillars: **Scope**, **Layout**, and **Dispatch**. By lifting these decisions into the IR, TIRx allows the compiler to reason about hardware resources while providing the developer with direct control over Blackwell-specific features like `tcgen05` and TMA.

### The Three Pillars of TIRx

| Pillar | Description | Code Entities |
| :--- | :--- | :--- |
| **Scope** | Defines which threads execute an operation (e.g., a single thread, a warpgroup, or the entire CTA). | `Tx.cta`, `Tx.wg`, `T.warpgroup_id`, `T.lane_id` |
| **Layout** | Defines how a logical tile maps to memory, lanes, or registers using shape-stride notation. | `TileLayout`, `S[...]`, `mma_shared_layout`, `SwizzleLayout` |
| **Dispatch** | Selects the hardware execution path for a tile operation (e.g., Blackwell Tensor Cores vs. TMA). | `dispatch="tcgen05"`, `Tx.gemm_async`, `Tx.copy_async` |

Sources: [chapter_intro_tirx/index.md:34-40](), [zh/chapter_intro_tirx/index.md:34-40](), [_extra/demo/tirx_dispatch.html:100-104]()

---

### The `@T.prim_func` and Entry Points

A TIRx kernel is defined using the `@T.prim_func` decorator. This marks a Python function as a TIR (Tensor Intermediate Representation) function that can be lowered by the TVM compiler.

- **`T.device_entry()`**: This intrinsic marks the start of the device-side code. It is mandatory for kernels intended for GPU execution [chapter_intro_tirx/index.md:101-101]().
- **Thread Indices**: TIRx provides structured access to the GPU hierarchy. Functions like `T.cta_id`, `T.warpgroup_id`, `T.warp_id_in_wg`, and `T.lane_id` are used to bind hardware coordinates to IR variables [chapter_intro_tirx/index.md:104-107]().

#### Kernel Definition Structure
The following diagram illustrates how a TIRx kernel maps DSL constructs to the hardware execution model.

**TIRx to Hardware Mapping**
```mermaid
graph TD
    subgraph "DSL_Space_(@T.prim_func)"
        A["T.Buffer_(Global)"] --> B["T.SMEMPool_(Shared)"]
        B --> C["T.decl_buffer_(TMEM)"]
        D["T.cta_id_/_T.warpgroup_id_/_T.lane_id"]
    end

    subgraph "Hardware_Space_(Blackwell)"
        E["HBM_/_GMEM"]
        F["SM_Shared_Memory_(SMEM)"]
        G["TMEM_(Tensor_Memory)"]
        H["SM_Execution_Units_(Warps/Lanes)"]
    end

    A -.->|"Maps_to"| E
    B -.->|"Allocates_in"| F
    C -.->|"Points_to"| G
    D -.->|"Identifies"| H
```
Sources: [chapter_intro_tirx/index.md:95-131](), [zh/chapter_intro_tirx/index.md:95-131]()

---

### Execution Scopes and Tile Primitives

TIRx uses **Scopes** to manage thread cooperation. Instead of manual loops and index math, developers use **Tile Primitives** that operate on entire tiles of data within a specific scope.

#### Common Scopes
- **`Tx.cta`**: Operations performed cooperatively by all threads in a Cooperative Thread Array (CTA). For example, `Tx.cta.copy` uses all threads in the block to move data from GMEM to SMEM [chapter_intro_tirx/index.md:138-139]().
- **`Tx.wg`**: Operations restricted to a specific warpgroup (128 threads). `Tx.wg.copy_async` is typically used for warpgroup-level TMEM access [chapter_intro_tirx/index.md:158-158]().
- **Elected Execution**: For asynchronous dispatch (like `tcgen05` MMA), often only a single "elected" thread issues the instruction to the hardware unit using `T.ptx.elect_sync()` [chapter_intro_tirx/index.md:144-145]().

#### Tile Primitives
| Primitive | Purpose | Dispatch Options |
| :--- | :--- | :--- |
| `Tx.gemm_async` | Issues a Matrix-Multiply-Accumulate operation. | `tcgen05` |
| `Tx.copy_async` | Issues an asynchronous memory copy. | `tma`, `tcgen05` |
| `Tx.cta.copy` | Synchronous cooperative copy using all CTA threads. | Synchronous |
| `Tx.cast` | Performs element-wise type conversion on a tile. | Vectorized |

Sources: [chapter_intro_tirx/index.md:138-162](), [zh/chapter_intro_tirx/index.md:138-162](), [_extra/demo/tirx_dispatch.html:82-97]()

---

### Memory Allocation: SMEM and TMEM

TIRx provides explicit management of the Blackwell memory hierarchy.

1.  **SMEM Allocation**: Managed via `T.SMEMPool`. This allows for manual memory layout and aliasing within shared memory. The `pool.commit()` call finalizes the allocation block [chapter_intro_tirx/index.md:110-116]().
2.  **TMEM Allocation**: Managed via `T.ptx.tcgen05.alloc`. Unlike SMEM, TMEM is a specialized 2D memory for Tensor Cores. The base address is typically stored in a 32-bit SMEM slot [chapter_tmem/index.md:29-39]().
3.  **Barriers**: Asynchronous operations are tracked using `mbarrier` objects initialized in SMEM [chapter_intro_tirx/index.md:121-121]().

**Memory Allocation and Initialization Flow**
```mermaid
sequenceDiagram
    participant K as "Kernel (@T.prim_func)"
    participant S as "SMEMPool"
    participant T as "TMEM (tcgen05)"
    participant B as "mbarrier"

    K->>S: "pool.alloc(BLK_M, BLK_K)"
    K->>S: "pool.commit()"
    Note over K, S: "Finalizes SMEM offsets"
    K->>B: "T.ptx.mbarrier.init(mma_bar, 1)"
    K->>T: "T.ptx.tcgen05.alloc(tmem_addr, n_cols=512)"
    Note over K, T: "Synchronize via T.cuda.cta_sync()"
```
Sources: [chapter_intro_tirx/index.md:110-127](), [chapter_tmem/index.md:29-41]()

---

### Walkthrough: `hgemm_v1` (Single-Tile GEMM)

The `hgemm_v1` kernel serves as the baseline for the TIRx programming model. It computes a single $128 \times 128$ output tile using a sequential data path.

#### Data Path Stages
1.  **Load**: All threads in the CTA cooperatively copy $A$ and $B$ tiles from GMEM to SMEM using `Tx.cta.copy` [chapter_intro_tirx/index.md:138-139]().
2.  **Compute**: A single elected thread issues `Tx.gemm_async` with `dispatch="tcgen05"`. The kernel then issues `tcgen05.commit` to the `mbarrier` [chapter_intro_tirx/index.md:144-149]().
3.  **Wait**: The CTA waits on the `mbarrier` using `T.ptx.mbarrier.try_wait` for the Tensor Cores to finish the computation [chapter_intro_tirx/index.md:151-151]().
4.  **Writeback (Epilogue)**: A warpgroup reads the result from TMEM into registers (RF) using `Tx.wg.copy_async`, performs a type cast (e.g., `float32` to `float16`), and stores the result to GMEM [chapter_intro_tirx/index.md:158-162]().

**hgemm_v1 Execution Pipeline**
```mermaid
graph LR
    subgraph "Load_Stage"
        L1["GMEM_A/B"] -->|"Tx.cta.copy"| L2["SMEM_A/B"]
    end
    subgraph "Compute_Stage"
        L2 -->|"Tx.gemm_async_(tcgen05)"| C1["Tensor_Core_Engine"]
        C1 -->|"Accumulate"| C2["TMEM_(128x512)"]
    end
    subgraph "Writeback_Stage"
        C2 -->|"Tx.wg.copy_async"| W1["Registers_(RF)"]
        W1 -->|"Tx.cast_&_Tx.copy"| W2["GMEM_D"]
    end
    L2 -.->|"cta_sync"| C1
    C1 -.->|"mbarrier.wait"| W1
```
Sources: [chapter_intro_tirx/index.md:52-68](), [chapter_intro_tirx/index.md:138-162]()

### Key Code Entities in `hgemm_v1`
- **`mma_shared_layout`**: A helper to create layouts compatible with the Tensor Memory Accelerator, including swizzling modes like `SWIZZLE_128B_ATOM` [chapter_intro_tirx/index.md:92-93]().
- **`T.ptx.elect_sync()`**: A Blackwell intrinsic that returns true for exactly one thread in the calling scope, used to avoid redundant instruction issue [chapter_intro_tirx/index.md:144-144]().
- **`T.decl_buffer(..., scope="tmem")`**: Declares a buffer that points to the specialized Tensor Memory, requiring a `TileLayout` with `TLane` and `TCol` axes [chapter_intro_tirx/index.md:128-131]().
- **`T.alloc_local`**: Allocates register-backed storage for thread-local data during the epilogue [chapter_intro_tirx/index.md:154-155]().
- **`tcgen05.relinquish_alloc_permit`**: Declares that the CTA will make no further TMEM allocations, allowing the hardware to reclaim resources [chapter_tmem/index.md:74-78]().

Sources: [chapter_intro_tirx/index.md:76-78](), [chapter_intro_tirx/index.md:128-131](), [chapter_tmem/index.md:73-78]()

---

# Page: TIRx Layout API: TileLayout, SwizzleLayout, and ComposeLayout

# TIRx Layout API: TileLayout, SwizzleLayout, and ComposeLayout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tirx_layout_api/index.md](chapter_tirx_layout_api/index.md)
- [static/tirx-layout-demo/index.html](static/tirx-layout-demo/index.html)
- [static/tirx-layout-demo/layout-demo.js](static/tirx-layout-demo/layout-demo.js)
- [zh/_extra/demo_zh/tirx_dispatch.html](zh/_extra/demo_zh/tirx_dispatch.html)
- [zh/chapter_tirx_layout_api/index.md](zh/chapter_tirx_layout_api/index.md)

</details>



The TIRx layout API translates the formal layout notation used in GPU programming into compiler objects. These objects—`TileLayout`, `SwizzleLayout`, and `ComposeLayout`—define how a tensor's logical indices map to physical hardware locations, such as Shared Memory (SMEM), Tensor Memory (TMEM), or registers [chapter_tirx_layout_api/index.md:7-12]().

By attaching a layout to a buffer during allocation or declaration, the physical placement of data is defined once and reused by the compiler for all subsequent tile operations [chapter_tirx_layout_api:22-30]().

## Core Layout Objects

The TIRx layout model is built on primary classes found in the `tvm.tirx.layout` module [chapter_tirx_layout_api:34-52]().

| Class | Purpose |
| :--- | :--- |
| `TileLayout` | Describes affine placement over named hardware axes using shard (`S`), replica (`R`), and offsets [chapter_tirx_layout_api:7-8](). |
| `SwizzleLayout` | Describes XOR-based address remapping in shared memory [chapter_tirx_layout_api:9-9](). |
| `ComposeLayout` | Combines multiple layouts, typically stacking a swizzle on top of a tile layout [chapter_tirx_layout_api:9-10](). |

### Layout Construction and Named Axes
A `TileLayout` is constructed using the `S[...]` (shard) and `R[...]` (replica) syntax. Shards partition logical indices, while replicas copy data to multiple physical coordinates [chapter_tirx_layout_api:97-117]().

**Named Axes** allow the layout to target specific hardware resources [chapter_tirx_layout_api:193-206]():
*   `bx`, `by`, `bz`: CTA coordinates in the grid.
*   `cbx`, `cby`, `cbz`: CTA coordinates in a cluster.
*   `tx`: Thread index within a CTA.
*   `warpid`, `laneid`: Warp index and lane index (0-31).
*   `wgid`, `tid_in_wg`, `wid_in_wg`: Warpgroup ID, thread index in warpgroup, and warp index in warpgroup.
*   `m`: Ordinary linear memory (default; physical location depends on buffer scope).
*   `TLane` / `TCol`: TMEM 2D coordinates.

### Entity Mapping: Notation to Code
The following diagram illustrates how the conceptual notation maps to specific TIRx code entities.

**Notation to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Notation Space"
        N_S["S[shape:strides]"]
        N_R["R[shape:strides]"]
        N_Axis["@TLane, @laneid, @TCol, etc."]
    end

    subgraph "Code Entity Space (tvm.tirx.layout)"
        C_TL["TileLayout"]
        C_S["S (Shard Spec)"]
        C_R["R (Replica Spec)"]
        C_Axis["Axis Tags (TLane, laneid, m, TCol)"]
    end

    N_S --> C_S
    N_R --> C_R
    N_Axis --> C_Axis
    C_S --> C_TL
    C_R --> C_TL
```
Sources: [chapter_tirx_layout_api/index.md:7-12](), [chapter_tirx_layout_api/index.md:34-52](), [chapter_tirx_layout_api/index.md:193-206](), [static/tirx-layout-demo/layout-demo.js:37-41]()

---

## TileLayout Implementation

A `TileLayout` maps a logical coordinate to one or more physical coordinates. Internally, each iterator is a triple: `(extent, stride, axis)` [chapter_tirx_layout_api:118-125]().

### Shard, Replica, and Offset
The mapping logic follows three components [chapter_tirx_layout_api:162-168]():
1.  **Shard (S):** Maps logical indices to base physical coordinates. For example, `S[(8, 2, 4, 2) : (4@laneid, 1@warpid, 1@laneid, 1)]` splits a 4D logical tile into specific lane and warp axes [chapter_tirx_layout_api:54-60]().
2.  **Replica (R):** Describes additional physical copies. `R[2 : 4@warpid]` places two copies separated by 4 warps [chapter_tirx_layout_api:132-144]().
3.  **Offset:** A constant shift applied to all results, e.g., `5@warpid` moves the entire layout by 5 warps [chapter_tirx_layout_api:147-159]().

### The `layout.apply()` Method
The `apply()` method calculates the base physical coordinate `D(x) + O`. While `TileLayout` tracks replicas in `layout.replica`, `apply()` typically returns the base coordinate dictionary for a specific logical index [chapter_tirx_layout_api:208-257]().

**Data Flow: Logical Index to Physical Coordinate**
```mermaid
graph LR
    LogIdx["Logical Index (x0, x1, ...)"] --> Flatten["Row-Major Flattening"]
    Flatten --> Unflatten["Unflatten by Shard Extents"]
    Unflatten --> Stride["Apply Strides & Axes"]
    Stride --> Offset["Add Fixed Offset"]
    Offset --> FinalCoords["Physical Coord Dictionary"]

    subgraph "Hardware Axes"
        FinalCoords --> TLane["TLane"]
        FinalCoords --> TCol["TCol"]
        FinalCoords --> Mem["m (Linear)"]
        FinalCoords --> LaneID["laneid"]
    end
```
Sources: [chapter_tirx_layout_api/index.md:97-117](), [chapter_tirx_layout_api/index.md:208-257](), [static/tirx-layout-demo/layout-demo.js:25-26]()

---

## SwizzleLayout and ComposeLayout

### SwizzleLayout
`SwizzleLayout` implements XOR-based address transformation, primarily for Shared Memory to prevent bank conflicts. The parameters define the bitwise XOR logic applied to the linear address `@m` [chapter_tirx_layout_api:9]().

### ComposeLayout
`ComposeLayout` stacks transformations. A common pattern is applying a `SwizzleLayout` to the output of a `TileLayout` that maps to the linear `@m` axis. This allows complex logical-to-physical mappings while maintaining hardware-friendly memory access patterns [chapter_tirx_layout_api:9-10](). The JS implementation of `ComposeLayout` handles parameters like `per_element`, `swizzle_len`, and `atom_len` [static/tirx-layout-demo/layout-demo.js:164-171]().

---

## Convenience Constructors

TIRx provides specialized constructors for common hardware patterns [chapter_tirx_layout_api:46-49]().

| Constructor | Description |
| :--- | :--- |
| `tmem_datapath_layout` | Simplifies construction of TMEM layouts for A/B operands or D-registers [chapter_tirx_layout_api:47-47](). |
| `tcgen05_atom_layout` | Defines the layout for a single Tensor Core `tcgen05` hardware atom [chapter_tirx_layout_api:46-46](). |
| `wg_local_layout` | Constructs layouts for data local to a warpgroup, typically for register-backed buffers [chapter_tirx_layout_api:48-48](). |

### Example: TMEM and Local Register Layouts
*   **TMEM Accumulator:** `TileLayout(S[(128, 512) : (1@TLane, 1@TCol)])` [zh/_extra/demo_zh/tirx_dispatch.html:79-81]().
*   **SMEM Swizzled Layout:** Created using `mma_shared_layout(a_type, SwizzleMode.SWIZZLE_128B_ATOM, (BLK_M, BLK_K))` [zh/_extra/demo_zh/tirx_dispatch.html:68-68]().

Sources: [chapter_tirx_layout_api/index.md:46-49](), [zh/_extra/demo_zh/tirx_dispatch.html:68-81]()

---

## Buffer Attachment

Layouts are bound to buffers to automate physical addressing. Once attached, TIRx primitives use the layout metadata to generate correct instructions [chapter_tirx_layout_api:22-30]().

```python
# Allocation in SMEM Pool with layout
Asmem = pool.alloc((BLK_M, BLK_K), a_type, layout=A_layout)

# Buffer declaration with explicit TMEM scope and layout
tmem = T.decl_buffer(
    (128, 512), "float32", scope="tmem", 
    allocated_addr=tmem_addr[0],
    layout=TileLayout(S[(128, 512) : (1@TLane, 1@TCol)])
)
```

Sources: [zh/_extra/demo_zh/tirx_dispatch.html:77-81](), [chapter_tirx_layout_api/index.md:25-27]()

---

# Page: TIRx Language Reference

# TIRx Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tirx_guide/language_reference/cuda/buffers.rst](tirx_guide/language_reference/cuda/buffers.rst)
- [tirx_guide/language_reference/cuda/control_flow.rst](tirx_guide/language_reference/cuda/control_flow.rst)
- [tirx_guide/language_reference/cuda/data_types.rst](tirx_guide/language_reference/cuda/data_types.rst)
- [tirx_guide/language_reference/cuda/parser_utils.rst](tirx_guide/language_reference/cuda/parser_utils.rst)
- [tirx_guide/language_reference/cuda/threads_sync.rst](tirx_guide/language_reference/cuda/threads_sync.rst)
- [zh/tirx_guide/language_reference/cuda/buffers.rst](zh/tirx_guide/language_reference/cuda/buffers.rst)
- [zh/tirx_guide/language_reference/cuda/control_flow.rst](zh/tirx_guide/language_reference/cuda/control_flow.rst)
- [zh/tirx_guide/language_reference/cuda/data_types.rst](zh/tirx_guide/language_reference/cuda/data_types.rst)
- [zh/tirx_guide/language_reference/cuda/parser_utils.rst](zh/tirx_guide/language_reference/cuda/parser_utils.rst)
- [zh/tirx_guide/language_reference/cuda/threads_sync.rst](zh/tirx_guide/language_reference/cuda/threads_sync.rst)
- [zh/tirx_guide/language_reference/index.rst](zh/tirx_guide/language_reference/index.rst)

</details>



This page provides a technical reference for authoring kernels in TIRx (Tensor IR neXt), the Python-based Domain Specific Language (DSL) for high-performance GPU programming. It covers the core primitives for memory management, buffer declaration, control flow, and hardware-specific intrinsics.

## Data Types and Expressions

Every TIRx expression has an underlying **dtype** (bit representation) and a high-level **type** (e.g., scalar vs. pointer).

### PrimExpr dtypes
The `.dtype` of a `PrimExpr` represents the element type. Supported types include `float32`, `float16`, `bfloat16`, `int32`, `uint8`, `bool`, and Blackwell-specific low-precision types like `float8_e4m3fn` or `float4_e2m1fn` [zh/tirx_guide/language_reference/cuda/data_types.rst:26-30]().

Vector dtypes (e.g., `float32x4`) are supported for 16-byte vectorized loads and stores using `vload` and `vstore`. These map directly to CUDA vector types like `float4` [zh/tirx_guide/language_reference/cuda/data_types.rst:67-71]().

### Pointers and Handles
Buffers are backed by `handle` dtypes. In the TIRx type system, pointers are represented as `PointerType(PrimType(dtype), scope)` [zh/tirx_guide/language_reference/cuda/data_types.rst:93-97](). Buffer `data` pointers are **immutable** `Expr` projections. To back a buffer with a pointer **expression** (like a PTX `mapa` result), the typed pointer expression must be passed to `T.decl_buffer`. Assigning a pointer to an unannotated name creates an immutable `Bind` [zh/tirx_guide/language_reference/cuda/data_types.rst:102-127]().

**Sources:** [zh/tirx_guide/language_reference/cuda/data_types.rst:21-127](), [tirx_guide/language_reference/cuda/data_types.rst:21-127]()

---

## Memory Scopes and Buffer Declarations

In TIRx, buffers are metadata objects describing data access. A buffer consists of a data pointer (`Var` or `Expr`), a `dtype`, a `shape`, and a `layout` (physical mapping) [zh/tirx_guide/language_reference/cuda/buffers.rst:40-58]().

### Buffer Declaration APIs

1.  **`T.alloc_buffer`**: Allocates new storage in the specified memory scope and returns the `Buffer` value (a `Var` of `BufferType`) [zh/tirx_guide/language_reference/cuda/buffers.rst:31-33]().
2.  **`T.decl_buffer`**: Declares a **view** over an existing pointer `data`. Used for aliasing, reinterpreting storage, or creating sub-regions of a memory pool [zh/tirx_guide/language_reference/cuda/buffers.rst:35-38]().

### Memory Scopes

| Scope | Memory Space | Shorthand |
| :--- | :--- | :--- |
| `"global"` | Device Global Memory (HBM) | Default [zh/tirx_guide/language_reference/cuda/buffers.rst:78]() |
| `"shared"` | Static Shared Memory (`__shared__`) | `T.alloc_shared` [zh/tirx_guide/language_reference/cuda/buffers.rst:79-81]() |
| `"shared.dyn"` | Dynamic Shared Memory (Launch-time) | (via arena allocation) [zh/tirx_guide/language_reference/cuda/buffers.rst:82-84]() |
| `"local"` | Per-thread Registers | `T.alloc_local` [zh/tirx_guide/language_reference/cuda/buffers.rst:85-87]() |
| `"tmem"` | Blackwell Tensor Memory | (via `allocated_addr`) [zh/tirx_guide/language_reference/cuda/buffers.rst:88-90]() |

### Buffer Indexing and Layouts
Indexing a buffer `A[i, j]` resolves to an address calculation based on metadata:
`addr(buffer[coord]) = buffer.data + elem_offset + layout.apply(*coord, shape=shape)["m"]` [zh/tirx_guide/language_reference/cuda/buffers.rst:100-104]().

**Entity Relationship: Buffer Metadata to Hardware Address**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Logical Access A[i, j]"]
        B["Physical Address Calculation"]
    end

    subgraph "Code Entity Space"
        T_MB["T.match_buffer / T.alloc_buffer"]
        TL["TileLayout (S[(shape):(strides)])"]
        EO["elem_offset / byte_offset"]
        VAR["Buffer.data (Expr)"]
        
        T_MB --> TL
        T_MB --> EO
        T_MB --> VAR
        
        A --> T_MB
        TL --> B
        EO --> B
        VAR --> B
    end
```
Sources: [zh/tirx_guide/language_reference/cuda/buffers.rst:21-129](), [tirx_guide/language_reference/cuda/buffers.rst:21-126]()

---

## Memory Pools: SMEM and TMEM

### Dynamic Shared Memory (SMEM)
A kernel is restricted to one dynamic shared memory arena (`scope="shared.dyn"`). TIRx uses `T.decl_buffer` with `elem_offset` to create multiple views into this single arena allocated via `T.alloc_buffer` [zh/tirx_guide/language_reference/cuda/buffers.rst:174-183]().

### Tensor Memory (TMEM)
TMEM is Blackwell's specialized 2D-addressable memory. Buffers in `scope="tmem"` are declared using `allocated_addr` to carry pre-assigned addresses for the `tcgen05` engine [zh/tirx_guide/language_reference/cuda/buffers.rst:61-63]().

---

## Control Flow and Scalars

### Control Flow Primitives
*   **`if/else`**: Lowers to CUDA `if/else`. For non-divergent value selection in expressions, `T.if_then_else(cond, a, b)` lowers to ternary expressions [zh/tirx_guide/language_reference/cuda/control_flow.rst:27-56]().
*   **`T.serial(n)`**: Standard sequential loop [zh/tirx_guide/language_reference/cuda/control_flow.rst:81-81]().
*   **`T.unroll(n)`**: Fully unrolls the loop into consecutive statements in the IR [zh/tirx_guide/language_reference/cuda/control_flow.rst:82-82]().
*   **`T.vectorized(n)`**: Generates vectorized loop structures [zh/tirx_guide/language_reference/cuda/control_flow.rst:83-83]().
*   **`while`**: Lowers to `while(1)` with a `break`. Requires a mutable scalar (declared as a 1-element register buffer) for counters [zh/tirx_guide/language_reference/cuda/control_flow.rst:104-125]().

### Parser Utilities (Meta-Programming)
*   **`T.meta_var(x)`**: Inlines a Python value into the IR at parse-time [zh/tirx_guide/language_reference/cuda/parser_utils.rst:28-32]().
*   **`@T.inline`**: Defines a Python function that is inlined into the TIRx IR at every call site [zh/tirx_guide/language_reference/cuda/parser_utils.rst:43-53]().
*   **`@T.meta_class`**: Allows organizing buffers and state into Python classes that exist only during parsing to avoid passing many separate locals [zh/tirx_guide/language_reference/cuda/parser_utils.rst:58-75]().
*   **`T.constexpr`**: Marks a compile-time kernel parameter specialized by `@T.jit` [zh/tirx_guide/language_reference/cuda/parser_utils.rst:77-81]().

---

## Hardware Intrinsics (CUDA and PTX)

TIRx provides direct access to backend intrinsics via `T.cuda.*` and `T.ptx.*`.

### Synchronization and Barriers
*   **`T.cuda.cta_sync()`**: Standard block barrier (`__syncthreads`) [zh/tirx_guide/language_reference/cuda/threads_sync.rst:33-33]().
*   **`T.ptx.mbarrier`**: Family of intrinsics for asynchronous completion tracking. Requires manual phase tracking (`phase ^= 1`) when reused in loops [zh/tirx_guide/language_reference/cuda/threads_sync.rst:77-83]().
*   **`T.ptx.elect_sync()`**: Elects one active lane in a warp. Often paired with `if warp_id == 0:` to narrow down to exactly one thread per CTA [zh/tirx_guide/language_reference/cuda/threads_sync.rst:84-90]().
*   **`T.cuda.warpgroup_sync(id)`**: Synchronizes threads of a specific warpgroup using hardware named barriers (0-15) [zh/tirx_guide/language_reference/cuda/threads_sync.rst:90-97]().

### Data Movement and MMA
*   **`T.tvm_warp_shuffle_xor`**: Lowers to `__shfl_xor_sync` for warp-level data exchange [zh/tirx_guide/language_reference/cuda/threads_sync.rst:55-63]().
*   **`T.ptx.fence`**: Memory ordering fences. `proxy_async("shared::cta")` ensures thread writes to SMEM are visible to TMA/MMA proxies [zh/tirx_guide/language_reference/cuda/threads_sync.rst:108-113]().
*   **`T.cuda.func_call`**: Inlines raw CUDA C++ source code string into the generated kernel [zh/tirx_guide/language_reference/cuda/threads_sync.rst:118-135]().

**Data Flow: Global Memory to Tensor Core**

```mermaid
graph LR
    subgraph "Memory Hierarchy"
        GMEM["Global Memory (HBM)"]
        SMEM["Shared Memory (SRAM)"]
        TMEM["Tensor Memory (TMEM)"]
    end

    subgraph "TIRx Dispatch / Intrinsics"
        TMA["T.ptx.cp_async.bulk.tensor"]
        LD["T.ptx.tcgen05.ld"]
        MMA["T.ptx.tcgen05.mma"]
    end

    GMEM -- "TMA Dispatch" --> TMA
    TMA --> SMEM
    SMEM -- "tcgen05.ld" --> LD
    LD --> TMEM
    TMEM -- "tcgen05.mma" --> MMA
```
Sources: [zh/tirx_guide/language_reference/cuda/buffers.rst:88-90](), [zh/tirx_guide/language_reference/cuda/threads_sync.rst:65-68]()

**Sources:**
- `zh/tirx_guide/language_reference/cuda/data_types.rst:21-128`
- `zh/tirx_guide/language_reference/cuda/buffers.rst:21-201`
- `zh/tirx_guide/language_reference/cuda/control_flow.rst:21-126`
- `zh/tirx_guide/language_reference/cuda/threads_sync.rst:21-142`
- `zh/tirx_guide/language_reference/cuda/parser_utils.rst:21-82`
- `tirx_guide/language_reference/cuda/data_types.rst:21-128`
- `tirx_guide/language_reference/cuda/buffers.rst:18-180`
- `tirx_guide/language_reference/cuda/control_flow.rst:18-127`
- `tirx_guide/language_reference/cuda/threads_sync.rst:18-144`
- `tirx_guide/language_reference/cuda/parser_utils.rst:18-82`

---

# Page: TIRx Compiler Internals: Lowering Pipeline

# TIRx Compiler Internals: Lowering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tirx_guide/arch/index.rst](tirx_guide/arch/index.rst)
- [tirx_guide/arch/lowering_pipeline.rst](tirx_guide/arch/lowering_pipeline.rst)
- [zh/tirx_guide/arch/index.rst](zh/tirx_guide/arch/index.rst)
- [zh/tirx_guide/arch/lowering_pipeline.rst](zh/tirx_guide/arch/lowering_pipeline.rst)

</details>



The TIRx compiler transforms high-level Python DSL (TIRx) into executable CUDA/PTX code optimized for the Blackwell `sm_100a` architecture. This transformation is governed by the `tirx_pipeline`, a sequence of 19 IR transformation passes that bridge the gap between abstract tile primitives and hardware-specific instructions [tirx_guide/arch/lowering_pipeline.rst:21-26]().

## The `tirx_pipeline` Sequence

Calling `tvm.compile(mod, target, tir_pipeline="tirx")` triggers the module-level pipeline [tirx_guide/arch/lowering_pipeline.rst:21-22](). It is responsible for lowering tile primitives, resolving `TileLayout` into physical addresses, and splitting the IR into **host** and **device** functions [tirx_guide/arch/lowering_pipeline.rst:34-39]().

### Pass Execution Order
The `tirx_pipeline` (defined in `python/tvm/tirx/compilation_pipeline.py`) executes the following key passes in order [tirx_guide/arch/lowering_pipeline.rst:28-30](), [tirx_guide/arch/lowering_pipeline.rst:69-160]():

| # | Category | Pass | Role |
| :--- | :--- | :--- | :--- |
| 1 | TIRx lowering | `LowerTIRx` | Core lowering: Dispatches primitives and applies layouts [tirx_guide/arch/lowering_pipeline.rst:74-76](). |
| 4 | TIR normalization | `LowerTIRxOpaque` | Converts thread-binding loops and normalizes loop pragmas [tirx_guide/arch/lowering_pipeline.rst:88-90](). |
| 5 | TIR normalization | `FlattenBuffer` | Flattens multi-dimensional `BufferLoad/Store` to 1D [tirx_guide/arch/lowering_pipeline.rst:93-95](). |
| 8 | Loop lowering | `VectorizeLoop` | Rewrites `T.vectorized` loops into vector instructions [tirx_guide/arch/lowering_pipeline.rst:107-109](). |
| 9 | Loop lowering | `UnrollLoop` | Unrolls `T.unroll` and small constant loops [tirx_guide/arch/lowering_pipeline.rst:112-114](). |
| 15 | Validation & ABI | `SplitHostDevice` | Splits the kernel into host launcher and device `__global__` [tirx_guide/arch/lowering_pipeline.rst:140-142](). |
| 17 | Validation & ABI | `MakePackedAPI` | Wraps host function for the TVM Packed-Function ABI [tirx_guide/arch/lowering_pipeline.rst:150-151](). |

### Diagram: Lowering Pipeline Architecture

This diagram illustrates how the `tirx_pipeline` processes a `PrimFunc` from the Python DSL through the internal compiler passes to final source generation [tirx_guide/arch/lowering_pipeline.rst:43-54]().

```mermaid
graph TD
    subgraph "Frontend"
        A["authored TIRx (T.prim_func)"] -- "tvm.compile" --> B["BindTarget"]
    end

    subgraph "tirx_pipeline (19 Passes)"
        B --> C["LowerTIRx"]
        C --> D["... Normalization & Legalization ..."]
        D --> E["SplitHostDevice"]
        E --> F["MakePackedAPI"]
    end

    subgraph "Finalization"
        F --> G["host finalization (LowerTVMBuiltin, LowerIntrin)"]
        F --> H["device finalization (LowerWarpMemory, LowerIntrin)"]
        G --> I["C/LLVM CodeGen"]
        H --> J["CUDA/PTX CodeGen"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
```
Sources: [tirx_guide/arch/lowering_pipeline.rst:43-54](), [tirx_guide/arch/lowering_pipeline.rst:164-171]()

---

## Core Lowering Logic: `LowerTIRx`

The `LowerTIRx` pass (implemented in `src/tirx/transform/lower_tirx.cc`) is a `Sequential` pass consisting of two internal components [tirx_guide/arch/lowering_pipeline.rst:172-183]():

### 1. TilePrimitiveDispatch
This component performs "Instruction Selection" for tile-level operations [tirx_guide/arch/lowering_pipeline.rst:185-188]().
*   **Dispatch Selection**: Based on backend capabilities, it replaces `TilePrimitiveCall` nodes (like `copy`, `gemm`, or `reduction`) with concrete implementations [tirx_guide/arch/lowering_pipeline.rst:185-187]().
*   **Hardware Mapping**: It transforms abstract execution scopes (like `T.cta_id` or `T.thread_id`) into kernel launch parameters and thread bindings [tirx_guide/arch/lowering_pipeline.rst:187-188]().

### 2. LowerTIRxCleanup (LayoutApplier)
This component resolves logical coordinates into physical memory indices [tirx_guide/arch/lowering_pipeline.rst:189-190]().
*   **Address Calculation**: It applies the supported logical layouts to buffer accesses, enabling subsequent passes to handle concrete index expressions [tirx_guide/arch/lowering_pipeline.rst:189-190]().
*   **Normalization**: Once logical layouts are lowered, the pass ensures thread-binding loops are prepared for `LowerTIRxOpaque` and `FlattenBuffer` [tirx_guide/arch/lowering_pipeline.rst:191-195]().

### Diagram: TIRx Entity Mapping

This diagram maps the high-level TIRx language entities to their corresponding internal lowering mechanisms in `lower_tirx.cc`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["'Who executes?'"]
        L1["'Where is data?'"]
        D1["'Which hardware path?'"]
    end

    subgraph "Code Entity Space"
        S2["T.cta_id / T.thread_id"]
        L2["TIRx Buffer Layouts"]
        D2["TilePrimitiveCall (gemm, copy)"]
    end

    subgraph "Compiler Internal Space"
        S3["TilePrimitiveDispatch -> T.launch_thread"]
        L3["LowerTIRxCleanup -> Index Arithmetic"]
        D3["TilePrimitiveDispatch -> Backend Implementation"]
    end

    S1 --> S2 --> S3
    L1 --> L2 --> L3
    D1 --> D2 --> D3
```
Sources: [tirx_guide/arch/lowering_pipeline.rst:158-163](), [tirx_guide/arch/lowering_pipeline.rst:185-190]()

---

## Host vs. Device Function Split

The `SplitHostDevice` pass separates the single TIR module into two distinct paths [tirx_guide/arch/lowering_pipeline.rst:140-142]():
1.  **Host Path**: The CPU-side launcher prepares arguments and invokes the kernel using the packed-function ABI via `MakePackedAPI` [tirx_guide/arch/lowering_pipeline.rst:150-151](), [tirx_guide/arch/lowering_pipeline.rst:203-205]().
2.  **Device Path**: The GPU-side kernel contains the actual computation logic. It undergoes `LowerWarpMemory` to convert warp-scoped buffers to shuffles before final CUDA generation [tirx_guide/arch/lowering_pipeline.rst:169-171](), [tirx_guide/arch/lowering_pipeline.rst:205-207]().

---

## Inspecting Intermediate IR Stages

Developers can manually run passes to inspect the IR at different stages of the lowering pipeline [tirx_guide/arch/lowering_pipeline.rst:210-213]().

```python
# Example: Inspecting a scale kernel's lowering
# 1. Start with authored TIRx using T.cta_id and T.thread_id
# 2. After LowerTIRx, observe T.launch_thread bindings:
with T.launch_thread("blockIdx.x", 4) as bx:
    tx = T.launch_thread("threadIdx.x", 256)
    B[bx * 256 + tx] = A[bx * 256 + tx] * T.float32(2.0)

# 3. View final generated CUDA code via inspect_source()
# This shows the split host launcher and the __global__ kernel
```
Sources: [tirx_guide/arch/lowering_pipeline.rst:192-201](), [tirx_guide/arch/lowering_pipeline.rst:210-213]()

### Inspection Summary Table

| Stage | What to check | Reference |
| :--- | :--- | :--- |
| **Pre-Lowering** | Abstract thread IDs (`T.cta_id`) and tile primitives. | [tirx_guide/arch/lowering_pipeline.rst:179-191]() |
| **Post-LowerTIRx** | Physical thread bindings (`launch_thread`) and index math. | [tirx_guide/arch/lowering_pipeline.rst:192-201]() |
| **Post-Split** | Separation of host launcher and device kernel. | [tirx_guide/arch/lowering_pipeline.rst:203-207]() |
| **Final CUDA** | Target-specific intrinsics and memory management. | [tirx_guide/arch/lowering_pipeline.rst:164-171]() |

Sources: [tirx_guide/arch/lowering_pipeline.rst:161-213]()

---

# Page: Part III: GEMM — Tiled to SOTA

# Part III: GEMM — Tiled to SOTA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/gemm_perf.png](img/gemm_perf.png)
- [zh/index.md](zh/index.md)

</details>



This section documents the nine-step evolution of a General Matrix Multiply (GEMM) kernel on Blackwell GPUs using the TIRx programming model. The journey begins with a basic single-tile implementation and incrementally incorporates hardware-specific optimizations—including TMA asynchronous copies, software pipelining, warp specialization, and CTA clusters—to reach state-of-the-art (SOTA) performance.

## Optimization Journey Overview

The optimization path is structured to isolate specific hardware features and programming patterns. Each version builds upon the previous one, maintaining the same data layout contracts while changing the **Scope** (who does the work), the **Dispatch** (which engine does the work), or the **Scheduling** (when the work happens).

### The Blackwell GEMM Data Path
The fundamental data path remains constant across all versions, moving tiles through the memory hierarchy to leverage specialized compute engines. The Blackwell architecture specifically utilizes `TMEM` (Tensor Memory) as the primary accumulator space for `tcgen05` instructions.

```mermaid
graph LR
    subgraph "Global Memory (GMEM)"
        A_gmem["A Tile"]
        B_gmem["B Tile"]
        D_gmem["D Result"]
    end

    subgraph "Shared Memory (SMEM)"
        A_smem["A_smem"]
        B_smem["B_smem"]
    end

    subgraph "Tensor Memory (TMEM)"
        Acc["TMEM Accumulator"]
    end

    subgraph "Registers (RF)"
        Regs["Fragment"]
    end

    A_gmem -- "TMA / Tx.copy" --> A_smem
    B_gmem -- "TMA / Tx.copy" --> B_smem
    A_smem -- "tcgen05.mma" --> Acc
    B_smem -- "tcgen05.mma" --> Acc
    Acc -- "tcgen05.st" --> Regs
    Regs -- "STG" --> D_gmem

    style Acc stroke-width:4px
```
**Sources:** [chapter_gemm_basics/index.md:39-47](), [chapter_gemm_basics/index.md:74-81]()

### The Optimization Ladder
The performance of these kernels is evaluated against the **Roofline Model**, which defines the hardware limits based on memory bandwidth and peak compute throughput [chapter_performance/index.md:21-34](). The optimization ladder tracks the transition from memory-bound baselines to compute-bound SOTA kernels [chapter_performance/index.md:186-200]().

```mermaid
graph TD
    V1["hgemm_v1-v3: Tiled Baseline"] --> V4["hgemm_v4: TMA Async"]
    V4 --> V5["hgemm_v5: Pipelining"]
    V5 --> V6["hgemm_v6: Persistent Kernel"]
    V6 --> V7["hgemm_v7: Warp Specialization"]
    V7 --> V8["hgemm_v8: CTA Clusters"]
    V8 --> V9["hgemm_v9: Multi-Consumer"]

    subgraph "Memory-Bound"
        V1
    end

    subgraph "Compute-Bound Transition"
        V4
        V5
        V6
    end

    subgraph "SOTA Throughput"
        V7
        V8
        V9
    end
```
**Sources:** [chapter_performance/index.md:190-200](), [chapter_gemm_advanced/index.md:8-18](), [zh/index.md:18-18]()

---

## [GEMM Basics: hgemm_v1, v2, v3](#4.1)

The first stage focuses on correctness and the basic mechanics of the `tcgen05` (Blackwell Tensor Core) engine.

*   **hgemm_v1 (Single Tile):** Establishes the baseline by computing a single $128 \times 128$ output tile. It introduces `T.SMEMPool` for shared memory management and `tcgen05.alloc` for TMEM residency [chapter_gemm_basics/index.md:63-80]().
*   **hgemm_v2 (K-Loop):** Adds accumulation across the K-dimension. It utilizes `mbarrier` phase tracking to synchronize the sequential load-then-compute steps within a loop [chapter_gemm_basics/index.md:8-9]().
*   **hgemm_v3 (Spatial Tiling):** Scales the kernel to full matrices by distributing tiles across a 2D grid of CTAs (Thread Block Clusters) [chapter_gemm_basics/index.md:16-18]().

For implementation details on memory allocation and the epilogue data path, see [GEMM Basics: hgemm_v1, v2, v3](#4.1).

**Sources:** [chapter_gemm_basics/index.md:1-20](), [chapter_gemm_basics/index.md:63-81]()

---

## [Async GEMM: hgemm_v4, v5, v6](#4.2)

This stage focuses on overlapping data movement with computation to hide latency.

*   **hgemm_v4 (TMA Async):** Replaces synchronous `Tx.copy` with the Tensor Memory Accelerator (TMA). One thread issues a descriptor-based command, and hardware handles the transfer, signaled by `mbarrier.arrive.expect_tx` [chapter_gemm_async/index.md:17-45]().
*   **hgemm_v5 (Software Pipelining):** Introduces a multi-stage SMEM ring buffer (defined by `PIPE_DEPTH`). This allows the TMA to load the "next" K-tile while the Tensor Cores compute on the "current" tile [chapter_gemm_async/index.md:8-14]().
*   **hgemm_v6 (Persistent Kernels):** Moves away from the 1-CTA-per-tile model. It uses `ClusterPersistentScheduler2D` to keep CTAs alive, fetching new tile IDs from a global counter to improve L2 cache locality and reduce launch overhead [chapter_gemm_async/index.md:8-14]().

For details on TMA descriptors and pipelining logic, see [Async GEMM: hgemm_v4, v5, v6](#4.2).

**Sources:** [chapter_gemm_async/index.md:1-15](), [chapter_gemm_async/index.md:17-47]()

---

## [Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer](#4.3)

The final stage maximizes hardware utilization through specialized roles and cross-CTA cooperation.

*   **hgemm_v7 (Warp Specialization):** Splits a single warpgroup into dedicated roles: **TMA Producer** (loading data), **MMA Consumer** (Tensor Core math), and **Writeback** (epilogue). These roles communicate via four named barriers: `tma2mma`, `mma2tma`, `mma2ld`, and `ld2mma` [chapter_gemm_advanced/index.md:24-32](), [chapter_gemm_advanced/index.md:68-77]().
*   **hgemm_v8 (CTA Clusters):** Joins two CTAs into a cluster to compute a larger $256 \times 256$ tile. This enables Distributed Shared Memory (DSMEM) access, where one CTA can read operands directly from the other's SMEM [chapter_gemm_advanced/index.md:16-20]().
*   **hgemm_v9 (Multi-Consumer):** Scales compute density by adding a second MMA consumer warpgroup, allowing a single staged tile to feed multiple math engines simultaneously [chapter_gemm_advanced/index.md:16-18]().

### Warp Specialization Entity Map
The following diagram maps the high-level roles to the specific code entities and synchronization primitives used in the warp-specialized pipeline of `hgemm_v7`.

```mermaid
graph TD
    subgraph "Warpgroup 1 (Compute)"
        W3["Warp 3: TMA Producer Role"]
        W0["Warp 0: MMA Consumer Role"]
    end

    subgraph "Warpgroup 0 (Epilogue)"
        WB["Warps 0-3: Writeback Role"]
    end

    W3 -- "tma2mma (TMABarrier)" --> W0
    W0 -- "mma2tma (TCGen05Barrier)" --> W3
    W0 -- "mma2ld (TCGen05Barrier)" --> WB
    WB -- "ld2mma (MBarrier)" --> W0

    style W3 stroke-dasharray: 5 5
    style W0 stroke-width:2px
    style WB stroke-width:2px
```

For details on cluster-wide layouts and multi-consumer scaling, see [Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer](#4.3).

**Sources:** [chapter_gemm_advanced/index.md:24-32](), [chapter_gemm_advanced/index.md:49-77](), [zh/index.md:18-18]()

---

# Page: GEMM Basics: hgemm_v1, v2, v3

# GEMM Basics: hgemm_v1, v2, v3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_gemm_async/index.md](chapter_gemm_async/index.md)
- [chapter_gemm_basics/index.md](chapter_gemm_basics/index.md)
- [img/pipe_depth2.png](img/pipe_depth2.png)
- [zh/chapter_gemm_basics/index.md](zh/chapter_gemm_basics/index.md)

</details>



This page covers the foundational steps of building a tiled GEMM kernel using TIRx. It follows an optimization journey starting from a single-tile baseline (`hgemm_v1`), adding K-loop accumulation with asynchronous phase tracking (`hgemm_v2`), and finally scaling to a full matrix via spatial tiling across a 2D CTA grid (`hgemm_v3`).

## Overview of the GEMM Data Path

A Blackwell GEMM kernel is organized around moving tiles between memory levels and computing on them using Tensor Cores. The baseline data path follows a fixed chain:
1.  **GMEM to SMEM**: Operand tiles ($A$ and $B$) are loaded from Global Memory into Shared Memory.
2.  **SMEM to TMEM**: The `tcgen05.mma` instruction consumes SMEM operands and writes accumulation results to Tensor Memory (TMEM).
3.  **TMEM to GMEM**: The epilogue reads TMEM results into registers (RF) for potential activation/casting before storing the final result $D$ to GMEM.

Sources: `[chapter_gemm_basics/index.md:37-48]()`

## Step 1: Sequential Single-Tile GEMM (hgemm_v1)

The `hgemm_v1` kernel computes a single $128 \times 128$ output tile with $K=64$. This version is strictly sequential and exercises the hardware path exactly once without loops `[chapter_gemm_basics/index.md:59-62]()`.

### Implementation Details
*   **Memory Allocation**: Uses `T.SMEMPool` for operand tiles and `T.ptx.tcgen05.alloc` for TMEM residency `[chapter_gemm_basics/index.md:85-92]()`. The kernel also allocates an `mbarrier` in SMEM to track the asynchronous MMA completion `[chapter_gemm_basics/index.md:87]()`.
*   **Synchronous Load**: All 128 threads in the warpgroup cooperatively copy $A$ and $B$ from GMEM to SMEM using `Tx.cta.copy`. This is a synchronous operation in `v1` where threads wait for the copy to finish via `T.cuda.cta_sync()` before proceeding `[chapter_gemm_basics/index.md:103-108]()`.
*   **MMA Dispatch**: A single "elected" thread (via `T.ptx.elect_sync()`) issues the `Tx.gemm_async` command `[chapter_gemm_basics/index.md:113-116]()`. This is followed by `T.ptx.tcgen05.commit` to group the MMA instructions and an `mbarrier.try_wait` to ensure the Tensor Core hardware has finished the computation before the epilogue starts `[chapter_gemm_basics/index.md:117-119]()`.
*   **Epilogue**: Data is read from TMEM into registers using `Tx.wg.copy_async`, ensuring visibility with `T.ptx.tcgen05.wait.ld()`. Finally, it is cast from `fp32` to `fp16` and written to GMEM `[chapter_gemm_basics/index.md:135-142]()`.

### hgemm_v1 Dataflow Diagram
The following diagram maps the TIRx entities to the physical hardware data path.

"hgemm_v1 Data Path Mapping"
```mermaid
graph LR
    subgraph "Global Memory (GMEM)"
        A_gmem["Buffer A (M, K)"]
        B_gmem["Buffer B (N, K)"]
        D_gmem["Buffer D (M, N)"]
    end

    subgraph "Shared Memory (SMEM)"
        A_smem["T.SMEMPool: Asmem"]
        B_smem["T.SMEMPool: Bsmem"]
        MB["mbarrier: mma_bar"]
    end

    subgraph "Tensor Memory (TMEM)"
        C_tmem["T.TMEMPool: tmem"]
    end

    subgraph "Registers (RF)"
        D_reg["T.alloc_local: Dreg"]
    end

    A_gmem -- "Tx.cta.copy" --> A_smem
    B_gmem -- "Tx.cta.copy" --> B_smem
    A_smem -- "tcgen05.mma" --> C_tmem
    B_smem -- "tcgen05.mma" --> C_tmem
    C_tmem -- "Tx.wg.copy_async" --> D_reg
    D_reg -- "Tx.copy (Global Store)" --> D_gmem

    style A_smem stroke-dasharray: 5 5
    style B_smem stroke-dasharray: 5 5
```
Sources: `[chapter_gemm_basics/index.md:85-142]()`, `[zh/chapter_gemm_basics/index.md:82-143]()`

---

## Step 2: K-Loop Accumulation (hgemm_v2)

`hgemm_v2` introduces a loop over the $K$ dimension, allowing the kernel to process matrices where $K > 64$. This requires accumulating partial products in TMEM and managing synchronization across loop iterations.

### mbarrier Phase Tracking
Because the MMA operations are asynchronous, the kernel must ensure that the SMEM operands for iteration $k$ are not overwritten by iteration $k+1$ until the Tensor Core has finished reading them.
*   **`T.ptx.tcgen05.commit`**: Marks the end of a group of MMA instructions issued by the elected thread `[zh/chapter_gemm_basics/index.md:117]()`.
*   **`mbarrier.try_wait`**: The warpgroup waits on the barrier to ensure the hardware has cleared the previous "commit group" before proceeding to the next load. This wait uses a `phase_mma` bit to track completion across loop iterations `[zh/chapter_gemm_basics/index.md:119-128]()`.

### Accumulation Logic
The TMEM accumulator is initialized once. Inside the loop, `Tx.gemm_async` performs $C = C + A \times B^\top$. The `tcgen05` hardware handles the accumulation in-place within TMEM. The first iteration uses `accum=False` to initialize the accumulator, while subsequent iterations use `accum=True` `[zh/chapter_gemm_basics/index.md:130-131]()`.

Sources: `[chapter_gemm_basics/index.md:135-168]()`, `[zh/chapter_gemm_basics/index.md:7-9]()`

---

## Step 3: Spatial Tiling (hgemm_v3)

`hgemm_v3` scales the single-tile logic to a full 2D grid of CTAs. Each CTA is responsible for one $128 \times 128$ tile of the output matrix $D$.

### 2D CTA Grid Mapping
The kernel uses the CTA's coordinates in the grid to calculate the offsets for GMEM access:
*   **`T.cta_id`**: Used to determine the `bx` and `by` coordinates, which define which $M$-tile and $N$-tile the current CTA is processing `[chapter_gemm_async/index.md:105]()`.
*   **Tiling Strategy**: The matrix is divided into blocks of $BLK\_M \times BLK\_N$. The kernel calculates `m_st = bx * BLK_M` and `n_st = by * BLK_N` to identify the starting row and column for each CTA `[zh/chapter_gemm_basics/index.md:80-81]()`.

### hgemm_v3 Execution Flow
"Spatial Tiling and Loop Logic"
```mermaid
flowchart TD
    Start["T.device_entry()"] --> Grid["Calculate CTA Offset: T.cta_id -> bx, by"]
    Grid --> Alloc["Allocate SMEM & TMEM (T.SMEMPool, T.ptx.tcgen05.alloc)"]
    Alloc --> KLoopStart{"K-Loop (k=0 to K/BLK_K)"}
    
    subgraph "Inner Loop (Iteration k)"
        Load["Cooperative Tx.cta.copy (GMEM -> SMEM)"]
        Sync["T.cuda.cta_sync()"]
        MMA["T.ptx.elect_sync -> Tx.gemm_async"]
        Commit["T.ptx.tcgen05.commit"]
        Wait["T.ptx.mbarrier.try_wait (Phase Tracking)"]
    end
    
    KLoopStart --> Load
    Load --> Sync
    Sync --> MMA
    MMA --> Commit
    Commit --> Wait
    Wait --> NextK{"More K?"}
    NextK -- Yes --> KLoopStart
    
    NextK -- No --> Epilogue["TMEM -> RF (Tx.wg.copy_async) -> GMEM (Tx.copy)"]
    Epilogue --> Dealloc["T.ptx.tcgen05.dealloc"]
    Dealloc --> End["Finish"]
```
Sources: `[chapter_gemm_basics/index.md:175-205]()`, `[zh/chapter_gemm_basics/index.md:110-143]()`

---

## Key Hardware Components and Layouts

### TMEM Allocation and Layout
Blackwell's `tcgen05` engine requires specific layouts in TMEM. For a standard $128 \times 128$ tile (using `cta_group=1`), the layout maps rows to hardware lanes.
*   **TMEM Addressing**: TMEM is organized as a 2D space of `TLane` and `TCol`.
*   **Allocation**: `T.ptx.tcgen05.alloc` provides a 32-bit base address for the allocated TMEM region. This address is used by MMA and load/store instructions `[zh/chapter_gemm_basics/index.md:86-87]()`.

### Epilogue Data Path
The epilogue is the final stage where the high-precision accumulator in TMEM is moved back to GMEM.
1.  **TMEM to RF**: `Tx.wg.copy_async(Dreg_wg[:, :], tmem[:, :BLK_N])` moves data from the 2D TMEM structure into a warpgroup-wide register view `[zh/chapter_gemm_basics/index.md:138]()`.
2.  **Type Conversion**: `Tx.cast(Dreg_f16[:], Dreg[:])` performs the `f32` (TMEM) to `f16` (GMEM) casting in registers `[zh/chapter_gemm_basics/index.md:140]()`.
3.  **RF to GMEM**: `Tx.copy(D[m_thr, n_st : n_st + BLK_N], Dreg_f16[:])` writes the results from registers to the output buffer $D$ `[zh/chapter_gemm_basics/index.md:142]()`.

Sources: `[zh/chapter_gemm_basics/index.md:132-143]()`, `[chapter_gemm_basics/index.md:121-127]()`

---

# Page: Async GEMM: hgemm_v4, v5, v6

# Async GEMM: hgemm_v4, v5, v6

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_gemm_async/index.md](chapter_gemm_async/index.md)
- [chapter_gemm_basics/index.md](chapter_gemm_basics/index.md)
- [img/mbarrier_stage_reuse_v2.svg](img/mbarrier_stage_reuse_v2.svg)
- [img/pipe_depth2.png](img/pipe_depth2.png)
- [zh/chapter_gemm_basics/index.md](zh/chapter_gemm_basics/index.md)

</details>



This section details the transition from synchronous, thread-driven GEMM to asynchronous, hardware-accelerated pipelines. We cover the integration of the Tensor Memory Accelerator (TMA) for data movement (v4), the implementation of software pipelining using ring buffers (v5), and the move to persistent kernels with hardware-accelerated work-stealing (v6).

## Step 4: TMA Async Load (hgemm_v4)

The primary goal of `hgemm_v4` is to offload the GMEM to SMEM data movement from the CTA threads to the dedicated TMA hardware. In previous versions, all 128 threads in the warpgroup spent instruction cycles calculating addresses and issuing load/store instructions [chapter_gemm_basics/index.md:100-106](). In `hgemm_v4`, a single elected thread issues a TMA command, allowing the TMA engine to handle address generation, coalescing, and swizzling independently [chapter_gemm_async/index.md:19-24]().

### TMA Issue and Synchronization Pattern
TMA operations are asynchronous and require explicit synchronization via `mbarrier` objects. The lifecycle follows a specific protocol:
1.  **Election**: Exactly one thread (typically `tid == 0`) is chosen to issue the command [chapter_gemm_async/index.md:39-42](). Note that `elect_sync()` is avoided here because it elects one lane *per warp*, which would result in four threads attempting to announce the same transaction to the barrier [chapter_gemm_async/index.md:47-48]().
2.  **Expect-TX**: The elected thread announces the expected byte count to the `mbarrier` using `T.ptx.mbarrier.arrive.expect_tx` [chapter_gemm_async/index.md:43-43]().
3.  **Wait**: The warpgroup waits for the `mbarrier` to reach the "ready" state (phase bit flip) before consuming data in SMEM using `T.ptx.mbarrier.try_wait` [chapter_gemm_async/index.md:44-44]().

### TMA Synchronization Flow
The following diagram illustrates the handshake between the elected thread, the TMA engine, and the mbarrier.

**TMA Load Handshake (v4)**
```mermaid
sequenceDiagram
    participant T0 as "Elected Thread (tid=0)"
    participant TMA as "TMA Engine"
    participant Bar as "mbarrier (tma_bar)"
    participant WG as "Warpgroup (MMA)"

    T0->>TMA: "Tx.copy_async(dispatch='tma_auto')"
    T0->>Bar: "mbarrier.arrive.expect_tx(byte_count)"
    Note over TMA: "Hardware transfers data GMEM -> SMEM"
    TMA-->>Bar: "Complete-TX (Signals completion)"
    WG->>Bar: "mbarrier.try_wait(phase)"
    Note over WG: "Wait until TMA completes"
    Bar-->>WG: "Release"
    Note over WG: "Execute MMA"
```
Sources: [chapter_gemm_async/index.md:39-61]()

## Step 5: Software Pipelining (hgemm_v5)

While `hgemm_v4` uses faster hardware for copies, it still executes loads and math sequentially. `hgemm_v5` introduces software pipelining with a `PIPE_DEPTH` (typically 2) to overlap these operations [chapter_gemm_async/index.md:8-9](). This requires double-buffering SMEM so that the TMA can load the *next* K-tile while the Tensor Cores process the *current* K-tile [chapter_gemm_async/index.md:14-14]().

### Ring Buffers and Barrier Arrays
To manage multiple in-flight tiles, SMEM buffers and mbarriers are organized as arrays indexed by a `stage` variable. The protocol uses a full/empty pattern to ensure the producer (TMA) does not overwrite data still being used by the consumer (MMA) [img/mbarrier_stage_reuse_v2.svg:2-3]().

*   **Wait for Empty**: Producer waits for the `empty` barrier to ensure the previous consumer has released the stage [img/mbarrier_stage_reuse_v2.svg:30-37]().
*   **Wait for Full**: Consumer waits for the `full` barrier to ensure TMA has finished writing the tile [img/mbarrier_stage_reuse_v2.svg:50-57]().

### The Pipelined K-Loop
The loop structure is split into a **prologue** (filling the first stage) and a **main loop** that performs MMA on stage `i` while issuing a TMA load for stage `i+1`.

**Pipelined Data Flow (PIPE_DEPTH=2)**
```mermaid
graph LR
    subgraph "Iteration K"
        MMA_K["tcgen05.mma (Stage 0)"]
    end
    subgraph "Iteration K+1"
        TMA_K1["TMA Load (Stage 1)"]
    end
    
    TMA_K1 -.->|"Fills"| Buf1["SMEM Buffer[1]"]
    MMA_K ---|"Reads"| Buf0["SMEM Buffer[0]"]
    
    style MMA_K stroke-width:2px
    style TMA_K1 stroke-width:2px
```
Sources: [chapter_gemm_async/index.md:8-15](), [img/pipe_depth2.png:1-10](), [img/mbarrier_stage_reuse_v2.svg:88-96]()

## Step 6: Persistent Kernels (hgemm_v6)

`hgemm_v6` shifts from a standard 1-to-1 mapping of CTAs to grid tiles to a **persistent kernel** model. In this model, a fixed number of CTAs (matching the GPU's SM count) are launched once and stay resident, pulling work from a global tile scheduler until the GEMM is complete [chapter_gemm_async/index.md:9-10]().

### ClusterPersistentScheduler2D
The kernel utilizes `ClusterPersistentScheduler2D` to manage tile distribution. This scheduler provides several advantages:
1.  **Amortized Setup**: CTA initialization (e.g., mbarrier initialization, TMEM allocation) happens once per SM rather than once per tile [chapter_gemm_async/index.md:14-15]().
2.  **L2 Locality**: Tiles are scheduled in a "raster" or locality-aware order to maximize L2 cache hits for operands that are shared between adjacent tiles [chapter_gemm_async/index.md:9-10]().

### Implementation Mapping
The kernel replaces the standard `m` and `n` block indices (derived from `blockIdx`) with values obtained from the scheduler's `get_next_tile` method.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Scheduler** | `ClusterPersistentScheduler2D` | Tracks global progress and assigns (m, n) tiles to CTAs. |
| **Work Loop** | `while scheduler.get_next_tile(...)` | Persistent loop that keeps CTA alive until all tiles are processed. |
| **TMA Desc** | `T.ptx.tma_descriptor` | Offset within the loop for each new tile based on scheduler coordinates. |

**Persistent Kernel Control Flow**
```mermaid
flowchart TD
    Start["Launch Persistent CTAs (Grid Size = SM Count)"] --> Init["Initialize TMEM / MBarriers"]
    Init --> GetTile["ClusterPersistentScheduler2D::get_next_tile()"]
    GetTile -- "Tile Available" --> Prologue["TMA Load (Prologue)"]
    Prologue --> MainLoop["Pipelined K-Loop (MMA + TMA)"]
    MainLoop --> Epilogue["Writeback to GMEM"]
    Epilogue --> GetTile
    GetTile -- "No More Tiles" --> Dealloc["Deallocate TMEM / Exit"]
```
Sources: [chapter_gemm_async/index.md:14-15](), [chapter_gemm_basics/index.md:51-51]()

## Performance Summary

| Version | Mechanism | Key Optimization |
| :--- | :--- | :--- |
| **v4** | TMA Async | Offloads address math/copy to hardware; reduces thread copy instructions [chapter_gemm_async/index.md:49-50](). |
| **v5** | Pipelining | Overlaps TMA data movement with Tensor Core math using double-buffering [chapter_gemm_async/index.md:8-9](). |
| **v6** | Persistent | Amortizes CTA overhead and improves L2 cache locality via intelligent scheduling [chapter_gemm_async/index.md:9-10](). |

Sources: [chapter_gemm_async/index.md:7-15](), [chapter_gemm_basics/index.md:47-52]()

---

# Page: Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer

# Advanced GEMM: Warp Specialization, CTA Clusters, Multi-Consumer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_gemm_advanced/index.md](chapter_gemm_advanced/index.md)
- [img/scripts/gen_warp_specialization_timeline.py](img/scripts/gen_warp_specialization_timeline.py)
- [img/warp_specialization_timeline.png](img/warp_specialization_timeline.png)
- [zh/chapter_gemm_advanced/index.md](zh/chapter_gemm_advanced/index.md)
- [zh/chapter_gemm_async/index.md](zh/chapter_gemm_async/index.md)

</details>



This page covers the final evolutionary steps of the GEMM optimization journey. It transitions from a single-warpgroup pipeline to a warp-specialized architecture, leverages CTA clusters for cross-SM data sharing, and implements multi-consumer scaling to maximize compute density on Blackwell/Hopper architectures.

## Step 7: Warp Specialization + Pipeline

The primary bottleneck in previous iterations was the sequential execution of Load, MMA, and Writeback within a single warpgroup. Warp specialization breaks this by assigning dedicated warps to specific roles, allowing the TMA engine, Tensor Cores, and GMEM writeback path to operate concurrently.

### From Sequential to Concurrent
In a specialized model, the TMA producer prefetches the next tile while the MMA consumer computes the current one. This handoff is managed by a software pipeline with a ring buffer of SMEM stages. The `mma2tma` release signals jump a stage because the ring buffer has two slots (when `PIPE_DEPTH=2`), meaning MMA Compute `k=0` releases the buffer for TMA Load `k=2` [chapter_gemm_advanced/index.md:46-47]().

**Warp Roles:**
With `WG_NUMBER=2`, the kernel uses two warpgroups and assigns roles as follows:

| Actor | Location | Job |
|-------|----------|-----|
| **TMA Producer** | Warpgroup 1, warp 3 | Continuously loads A and B tiles via TMA [chapter_gemm_advanced/index.md:54-54]() |
| **MMA Consumer** | Warpgroup 1, warp 0 | Runs MMA as soon as data is ready [chapter_gemm_advanced/index.md:55-55]() |
| **Writeback** | Warpgroup 0 (all warps) | Reads TMEM results, writes to GMEM [chapter_gemm_advanced/index.md:56-56]() |

### Synchronization with Named Barriers
Four named barriers coordinate the data flow between these concurrent actors. The barrier type depends on how its producer reports completion: `TMABar` uses hardware-based byte counting for TMA loads, while `TCGen05Bar` is updated by the `tcgen05.commit()` instruction when MMA completes [chapter_gemm_advanced/index.md:69-70]().

| Barrier | Type | Direction | Meaning |
|---------|------|-----------|---------|
| `tma2mma` | `TMABar` | TMA -> MMA | "SMEM data is ready" [chapter_gemm_advanced/index.md:64-64]() |
| `mma2tma` | `TCGen05Bar` | MMA -> TMA | "SMEM buffer can be reused" [chapter_gemm_advanced/index.md:65-65]() |
| `mma2ld` | `TCGen05Bar` | MMA -> Writeback | "TMEM results are ready" [chapter_gemm_advanced/index.md:66-66]() |
| `ld2mma` | `MBarrier` | Writeback -> MMA | "TMEM is free for next tile" [chapter_gemm_advanced/index.md:67-67]() |

The `PipelineState` class [chapter_gemm_advanced/index.md:75-76]() is used to manage the phase bits and stage indices for these barriers automatically, preventing off-by-one errors and deadlocks [chapter_gemm_advanced/index.md:75-82]().

### Warp Specialization Architecture
The following diagram illustrates how the kernel dispatches work based on warp and warpgroup IDs and how the named barriers link the execution units.

**Warp Role Assignment and Barrier Flow**
```mermaid
graph TD
    subgraph "CTA_Execution"
        subgraph "Warpgroup_1"
            P["TMA_Producer_Warp_3"]
            C["MMA_Consumer_Warp_0"]
        end
        subgraph "Warpgroup_0"
            W["Writeback_All_Warps"]
        end
    end

    GMEM_IN[("GMEM_A_B")] -->|TMA_Load| P
    P -->|"tma2mma_TMABar"| C
    C -->|"mma2tma_TCGen05Bar"| P
    C -->|"mma2ld_TCGen05Bar"| W
    W -->|"ld2mma_MBarrier"| C
    W -->|TMA_Store| GMEM_OUT[("GMEM_D")]

    style P stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style W stroke-dasharray: 5 5
```
Sources: [chapter_gemm_advanced/index.md:50-73](), [img/scripts/gen_warp_specialization_timeline.py:32-43]()

---

## Step 8: CTA Clusters and Cross-SM Communication

Step 8 introduces **CTA Clusters**, typically sized at `CLUSTER_N=2`. This allows two CTAs (running on different SMs) to cooperate on a larger output tile [chapter_gemm_advanced/index.md:8-8]().

### Distributed Shared Memory (DSMEM)
The key hardware feature is the ability for one CTA to access the SMEM of another CTA within the same cluster via the high-speed NoC.
* **TMA Multicast:** The TMA unit can load a single tile from GMEM and multicast it to the SMEM of both CTAs in the cluster, reducing redundant HBM reads.
* **Cluster Barrier Updates:** Completion signals use a `cta_mask=3` (binary `11`) to update corresponding barriers in both CTAs of the cluster [chapter_gemm_advanced/index.md:71-71]().

### Cluster MMA Coordination
In a cluster GEMM, the MMA consumer in one SM might need data residing in the remote SM's shared memory. The `tcgen05.mma` instruction facilitates this by referencing SMEM descriptors that point to remote addresses.

**Cluster Data Flow**
```mermaid
graph LR
    subgraph "Cluster_2_CTAs"
        subgraph "CTA_0_SM_0"
            SMEM0["SMEM_Stage_Local"]
            MMA0["MMA_Consumer_0"]
        end
        subgraph "CTA_1_SM_1"
            SMEM1["SMEM_Stage_Remote"]
            MMA1["MMA_Consumer_1"]
        end
    end

    GMEM[(GMEM)] -->|TMA_Multicast| SMEM0
    GMEM -->|TMA_Multicast| SMEM1

    SMEM0 --> MMA0
    SMEM1 -.->|Cross_SM_Access| MMA0
    SMEM1 --> MMA1
    SMEM0 -.->|Cross_SM_Access| MMA1
```
Sources: [chapter_gemm_advanced/index.md:8-9](), [chapter_gemm_advanced/index.md:71-71]()

---

## Step 9: Multi-Consumer Scaling

Step 9 adds a second MMA consumer so that two groups of A blocks share the same staged B tile [chapter_gemm_advanced/index.md:9-9](). This is designed for scenarios where compute requirements outpace data movement, matching cuBLAS reference performance [chapter_gemm_advanced/index.md:9-9]().

### Chunked Epilogue and Synchronization
With multiple consumers, the output tile grows. To prevent synchronization conflicts, the epilogue uses distinct named barriers for each warpgroup.
1. Each writeback warpgroup uses `warpgroup_sync(wg_id + 10)` to ensure threads within that specific group have finished their local SMEM operations [chapter_gemm_advanced/index.md:105-105]().
2. The `ld2mma` barrier ensures that the Writeback role has finished reading a TMEM region before the MMA consumer overwrites it with the next K-iteration's results [chapter_gemm_advanced/index.md:67-67]().

### Code-to-System Mapping
The following table and diagram map TIRx code entities to the hardware roles and synchronization primitives they implement.

**TIRx Role Mapping**
| TIRx Entity | Hardware Role / Logic | Primary Instruction/Engine |
|-------------|-----------------------|---------------------------|
| `T.device_entry` | Kernel Entry | Cluster Launch Control (CLC) [chapter_gemm_async/index.md:104-104]() |
| `T.warpgroup_id` | Role Assignment | Branching by ID [chapter_gemm_advanced/index.md:50-57]() |
| `Tx.copy_async` | Producer | TMA (Tensor Memory Accelerator) [chapter_gemm_async/index.md:41-42]() |
| `Tx.gemm_async` | Consumer | `tcgen05` (Tensor Core) [chapter_gemm_async/index.md:163-164]() |
| `warpgroup_sync` | Writeback Sync | Named Barrier `bar.sync` [chapter_gemm_advanced/index.md:98-98]() |

**Entity Relationship Diagram**
```mermaid
erDiagram
    "T.prim_func" ||--|{ "Warpgroup" : contains
    "Warpgroup" ||--|{ "Warp" : contains
    "Warp" ||--|| "Role" : assumes_via_branching
    "Role" {
        string name "TMA_Producer_or_MMA_Consumer"
        string dispatch "TMA_or_tcgen05"
    }
    "Role" ||--|{ "Barrier" : synchronizes_via
    "Barrier" {
        string name "tma2mma_mma2tma_mma2ld_ld2mma"
        string type "TMABar_TCGen05Bar_MBarrier"
    }
```
Sources: [chapter_gemm_advanced/index.md:50-70](), [chapter_gemm_advanced/index.md:95-101]()

---

## Summary of Optimization Ladder

The progression through Advanced GEMM stages represents a shift from thread-local work to system-wide cooperation:
1. **v7 (Warp Specialization):** Overlaps Load, Compute, and Store within one SM using specialized roles and 4 barriers [chapter_gemm_advanced/index.md:7-7]().
2. **v8 (CTA Clusters):** Enables cooperative MMA across two CTAs with cross-SM SMEM access [chapter_gemm_advanced/index.md:8-8]().
3. **v9 (Multi-Consumer):** Saturates Tensor Cores by sharing B tiles across multiple A-block consumers [chapter_gemm_advanced/index.md:9-9]().

Sources: [chapter_gemm_advanced/index.md:7-10]()

---

# Page: Part IV: Flash Attention 4

# Part IV: Flash Attention 4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [img/flash_attention_pipeline_v2.png](img/flash_attention_pipeline_v2.png)
- [img/flash_attention_pipeline_v2_zh.svg](img/flash_attention_pipeline_v2_zh.svg)
- [img/scripts/gen_flash_attention_pipeline.py](img/scripts/gen_flash_attention_pipeline.py)
- [img/scripts/gen_tmem_layout.py](img/scripts/gen_tmem_layout.py)
- [img/tmem_layout_v3.png](img/tmem_layout_v3.png)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)

</details>



This section provides a high-level overview of the Flash Attention 4 (FA4) implementation. While previous chapters focused on the fundamental building blocks of General Matrix Multiplication (GEMM), Flash Attention introduces a more complex pipeline where two Matrix-Multiply-Accumulate (MMA) operations are interleaved with online softmax and rescaling logic [chapter_flash_attention/index.md:7-9]().

The FA4 kernel leverages the hardware primitives of the Blackwell architecture—specifically the Tensor Memory Accelerator (TMA), `tcgen05` Tensor Cores, and TMEM—to manage a streaming algorithm that never materializes the full attention score matrix in global memory [chapter_flash_attention/index.md:18-20]().

## The FA4 Pipeline: Score, Softmax, and Value

Unlike a standard GEMM which repeats a single MMA operation, Flash Attention 4 executes a two-phase MMA pipeline per iteration of the $K$ and $V$ blocks. This pipeline is designed to compute the attention formula $O = \text{softmax}(QK^{\top} / \sqrt{d})V$ while maintaining numerical stability through online softmax [chapter_flash_attention/index.md:12-16]().

The data flow for a single tile follows this path:
1.  **Load Phase**: $Q$, $K$, and $V$ tiles are loaded from GMEM to SMEM via TMA [chapter_flash_attention/index.md:20]().
2.  **Score MMA (QKᵀ MMA)**: $Q$ and $K$ are multiplied to produce the score tile $S = QK^\top$ in TMEM [chapter_flash_attention/index.md:20]().
3.  **Softmax Phase**: CUDA cores turn the score tile $S$ into the unnormalized attention-weight tile $P$ in TMEM. This involves `exp2` and row-wise reductions [chapter_flash_attention/index.md:20]().
4.  **Value MMA (PV MMA)**: The unnormalized weight tile $P$ (in TMEM) and the $V$ tile (in SMEM) are multiplied to update the output accumulator $O$ in TMEM [chapter_flash_attention/index.md:20]().

For a detailed breakdown of the three-stage producer-consumer pipeline and the synchronization barriers used to manage it, see **[FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization](#5.1)**.

### Tile-Primitive Mapping
The following diagram maps the logical stages of the Flash Attention algorithm to the specific TIRx primitives and hardware engines used in the implementation.

**Diagram: Algorithm to Hardware Mapping**
```mermaid
graph TD
    subgraph ["Global Memory (GMEM)"]
        Q_GMEM["Q Tile"]
        K_GMEM["K Tile"]
        V_GMEM["V Tile"]
    end

    subgraph ["Shared Memory (SMEM)"]
        Q_SMEM["Q_tile_smem"]
        K_SMEM["K_tile_smem"]
        V_SMEM["V_tile_smem"]
    end

    subgraph ["Tensor Memory (TMEM)"]
        S_TMEM["Score Tile (S)"]
        P_TMEM["Numerator Tile (P)"]
        O_TMEM["Output Accumulator (O)"]
    end

    Q_GMEM -- "Tx.copy_async(dispatch='tma')" --> Q_SMEM
    K_GMEM -- "Tx.copy_async(dispatch='tma')" --> K_SMEM
    V_GMEM -- "Tx.copy_async(dispatch='tma')" --> V_SMEM

    Q_SMEM & K_SMEM -- "tcgen05.mma (QK MMA)" --> S_TMEM
    S_TMEM -- "tcgen05.ld (TMEM to RF)" --> RF["Registers (Softmax Logic)"]
    RF -- "tcgen05.st (RF to TMEM)" --> P_TMEM
    P_TMEM & V_SMEM -- "tcgen05.mma (PV MMA)" --> O_TMEM
```
Sources: [chapter_flash_attention/index.md:18-22](), [img/scripts/gen_flash_attention_pipeline.py:106-116]()

## Key Features and Optimizations

Flash Attention 4 incorporates several advanced features to ensure high throughput and support for modern transformer architectures:

*   **Online Softmax and Conditional Rescaling**: The kernel maintains running `row_max`, `row_sum`, and `O` states. FA4 introduces **conditional rescaling**: it only rescales the accumulated $O$ if the gap between the old reference and new maximum (`delta`) exceeds a threshold (typically 8), reducing TMEM traffic [chapter_flash_attention/index.md:54-76]().
*   **TMEM Aliasing**: To save space, the kernel aliases different regions of TMEM. For example, `P0` (fp16) aliases physical columns of `S0` (fp32) [img/scripts/gen_tmem_layout.py:78-98]().
*   **Causal Masking**: The kernel supports causal masking by applying masks during the softmax phase, ensuring tokens only attend to preceding tokens [chapter_flash_attention/index.md:118-120]().
*   **Grouped Query Attention (GQA)**: The kernel supports GQA where multiple query heads share the same $K/V$ tiles [chapter_flash_attention/index.md:18-19]().
*   **Role Assignment**: The implementation uses a specialized warpgroup configuration (e.g., WG3 for TMA, WG0/1 for Softmax, WG2 for Correction) to maximize pipeline overlap [img/scripts/gen_flash_attention_pipeline.py:94-101]().

For details on these features, including the scheduling logic and masking implementation, see **[FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling](#5.2)**.

## Role-Based Execution Model

The FA4 kernel is "warp-specialized," meaning different warpgroups within a CTA perform different tasks. This allows the kernel to overlap the heavy compute of the Tensor Cores with the memory movement of the TMA and the scalar/vector work of the CUDA cores.

**Diagram: Warpgroup Role Assignment and Timeline**
```mermaid
graph TD
    subgraph ["WG3: TMA Unit"]
        TMA_L["TMA Load (Q, K, V)"]
        TMA_S["TMA Store (O)"]
    end

    subgraph ["WG0 & WG1: Softmax Units"]
        S_MATH["Softmax (S to P)"]
    end

    subgraph ["WG2: Correction & Epilogue"]
        O_SCALE["Rescale O (if needed)"]
        O_NORM["Normalize O (O/row_sum)"]
    end

    TMA_L -- "SMEM Ready" --> MMA["MMA Warp (QK & PV MMA)"]
    MMA -- "S Ready" --> S_MATH
    S_MATH -- "P Ready" --> MMA
    MMA -- "O Update" --> O_SCALE
    O_NORM -- "O Final" --> TMA_S
```
Sources: [chapter_flash_attention/index.md:20-22](), [img/scripts/gen_flash_attention_pipeline.py:94-101]()

## Child Pages
- **[FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization](#5.1)**: Deep dive into the three-stage pipeline, the 96+32 column TMEM split for overlapping $S$ and $P$ tiles, and the specific use of `TMABar`, `TCGen05Bar`, and `MBarrier`.
- **[FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling](#5.2)**: Technical details on the online softmax correction math, the `mask_r2p` implementation for causal masks, and how `FlashAttentionLinearScheduler` balances work across the GPU.

---

# Page: FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization

# FA4 Architecture: Pipeline, TMEM Aliasing, and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [img/flash_attention_main_handoff.png](img/flash_attention_main_handoff.png)
- [img/flash_attention_main_handoff_zh.svg](img/flash_attention_main_handoff_zh.svg)
- [img/scripts/gen_flash_attention_barrier_flow.py](img/scripts/gen_flash_attention_barrier_flow.py)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)

</details>



The Flash Attention 4 (FA4) kernel implementation leverages the asynchronous hardware features of the Blackwell (sm_100a) architecture to overlap memory movement, Tensor Core compute, and CUDA core softmax operations. Unlike a standard GEMM, FA4 must manage a two-stage MMA pipeline (Score MMA and Value MMA) with online softmax rescaling interleaved between them [chapter_flash_attention/index.md:7-13]().

## 1. The Three-Stage Producer-Consumer Pipeline

The FA4 kernel organizes its work into a pipelined structure where different warpgroups (WGs) assume specialized roles. For each iteration of the $K/V$ loop, a tile of data flows through three distinct stages of processing.

### Pipeline Roles and Stages
1.  **TMA Producer (WG3)**: Responsible for issuing asynchronous TMA loads for $Q$, $K$, and $V$ tiles from Global Memory (GMEM) to Shared Memory (SMEM) [chapter_flash_attention/index.md:18-20]().
2.  **MMA Consumer (WG3 Warp 0)**: Issues `tcgen05.mma` instructions. It computes the score matrix $S = QK^T$ (QKᵀ MMA) and the attention output $O = PV$ (PV MMA) [chapter_flash_attention/index.md:20-21]().
3.  **Softmax/Correction (WG0, WG1, WG2)**: These warpgroups execute the online softmax algorithm on CUDA cores. WG0 and WG1 read $S$ from TMEM, compute exponentials and row-sums, and write the normalized $P$ back to TMEM for the Value MMA [chapter_flash_attention/index.md:20-22](). WG2 handles the rescaling of the running output accumulator $O$ in TMEM when a new row maximum is encountered [chapter_flash_attention/index.md:90-98]().

### Pipeline Execution Flow
The following diagram illustrates the temporal overlap of these operations. The MMA warp interleaves PV MMA for the current $V$ with QKᵀ MMA for the next $K$ to hide latency [img/scripts/gen_flash_attention_barrier_flow.py:105-112]().

**Flash Attention 4 Pipeline Timeline**
```mermaid
graph LR
    subgraph "WG3_Warp1_TMA" ["WG3 Warp 1: TMA"]
        T1["load_Q/K/V"] --> T2["load_K/V_next"]
    end

    subgraph "WG3_Warp0_MMA" ["WG3 Warp 0: MMA"]
        M1["QK_MMA_Q*K"] -- "tcgen05.mma" --> M2["PV_MMA_P*V"]
    end

    subgraph "WG0_WG1_Softmax" ["WG0/WG1: Softmax"]
        S1["TMEM_Load_S"] -- "tcgen05.ld" --> S2["Compute_P_exp"]
        S2 -- "tcgen05.st" --> S3["TMEM_Store_P"]
    end

    subgraph "WG2_Correction" ["WG2: Correction"]
        C1["TMEM_Load_O"] --> C2["O_rescale"]
        C2 --> C3["TMEM_Store_O"]
    end

    T1 -. "q_load/kv_load.full" .-> M1
    M1 -. "TCGen05Bar" .-> S1
    S3 -. "p_ready.full" .-> M2
    M2 -. "TCGen05Bar" .-> C1
```
*Sources: [chapter_flash_attention/index.md:20-22](), [img/scripts/gen_flash_attention_barrier_flow.py:101-136]()*

## 2. TMEM Layout and Aliasing

TMEM (Tensor Memory) serves as the primary high-bandwidth exchange point between the Tensor Cores and the CUDA cores. To maximize memory efficiency, FA4 uses **TMEM Aliasing**, where the same physical TMEM region is viewed through different layouts and data types (fp32 vs fp16).

### TMEM Regions
- **S_region (Score)**: Stores the result of $QK^T$. It is written in fp32 by the Tensor Cores to maintain precision for the subsequent row-max and exponential calculations [chapter_flash_attention/index.md:20-21]().
- **P_region (Probabilities)**: Stores the unnormalized attention weights $P$. This is written back to TMEM as fp16 by WG0/WG1 to be used as a source operand for the PV MMA [chapter_flash_attention/index.md:20-21]().
- **O_region (Output)**: The running accumulator for the attention output, stored in fp32 to prevent precision loss during repeated rescaling operations [chapter_flash_attention/index.md:54-56]().

### 96+32 Column Split
The TMEM allocation for a query block is split into a 96-column section and a 32-column section. This split allows the kernel to overlap the processing of $P$ and $O$. Specifically, the PV MMA can begin on the first 96 columns while the last 32 columns are still being prepared by the softmax/rescale units [img/scripts/gen_flash_attention_barrier_flow.py:154-155]().

**TMEM Aliasing and Entity Mapping**
```mermaid
classDiagram
    class TMEM_Allocation {
        +S_region_fp32
        +P_region_fp16
        +O_region_fp32
    }
    class tcgen05_mma {
        +writes_to_S_region()
        +accumulates_in_O_region()
    }
    class Softmax_Compute {
        +tcgen05_ld_S()
        +tcgen05_st_P()
    }
    class Rescale_Unit {
        +tcgen05_ld_O()
        +tcgen05_st_O()
    }

    tcgen05_mma --> TMEM_Allocation : "QK MMA writes S"
    TMEM_Allocation --> Softmax_Compute : "WG0/1 Read S"
    Softmax_Compute --> TMEM_Allocation : "WG0/1 Write P"
    TMEM_Allocation --> tcgen05_mma : "PV MMA reads P"
    TMEM_Allocation --> Rescale_Unit : "WG2 Read/Write O"
```
*Sources: [chapter_flash_attention/index.md:20-22](), [img/scripts/gen_flash_attention_barrier_flow.py:117-128]()*

## 3. Synchronization and Barriers

FA4 uses three distinct types of asynchronous barriers to coordinate the complex data dependencies between TMA, Tensor Cores, and CUDA cores.

| Barrier Type | Purpose | Implementation |
| :--- | :--- | :--- |
| **TMABar** | Signals that $Q$, $K$, or $V$ tiles have arrived in SMEM from GMEM. | `mbarrier.arrive.expect_tx` [img/scripts/gen_flash_attention_barrier_flow.py:108-109]() |
| **TCGen05Bar** | Coordinates TMEM access between Tensor Cores (`tcgen05.mma`) and CUDA cores (`tcgen05.ld/st`). | `tcgen05.wait` / `tcgen05.commit` [chapter_flash_attention/index.md:20-22]() |
| **MBarrier** | Protects specific SMEM slots (e.g., for softmax scale factors) between warpgroups. | `p_o_rescale` / `p_ready_2` [img/scripts/gen_flash_attention_barrier_flow.py:123-132]() |

### Data Flow Synchronization
1.  **QKᵀ MMA**: Waits on `q_load.full` and `kv_load.full` (for $Q$ and $K$ in SMEM) [img/scripts/gen_flash_attention_barrier_flow.py:103-109]().
2.  **Softmax Read**: Waits on the Tensor Core to commit the $S$ matrix to TMEM [chapter_flash_attention/index.md:20-22]().
3.  **PV MMA**: Waits on `kv_load.full` (for $V$ in SMEM) and `p_o_rescale` (for $P$ and rescaled $O$ in TMEM) [img/scripts/gen_flash_attention_barrier_flow.py:117-123]().

**Hardware Synchronization Entity Map**
```mermaid
graph TD
    subgraph "Hardware_Engines" ["Hardware Engines"]
        TMA["TMA Engine"]
        TC["Tensor Core (tcgen05)"]
        CC["CUDA Cores (WG0-WG2)"]
    end

    subgraph "Synchronization_Primitives" ["Synchronization Primitives"]
        TB["q_load / kv_load (mbarrier)"]
        TCB["TCGen05Bar (commit/wait)"]
        SCB["p_o_rescale (mbarrier)"]
    end

    TMA -- "Signals SMEM ready" --> TB
    TB -- "Gates QK MMA" --> TC
    TC -- "Signals S in TMEM" --> TCB
    TCB -- "Gates Softmax Load" --> CC
    CC -- "Signals P in TMEM" --> TCB
    CC -- "Signals Scale ready" --> SCB
    SCB -- "Gates PV MMA" --> TC
    TCB -- "Gates PV MMA" --> TC
```
*Sources: [chapter_flash_attention/index.md:18-22](), [img/scripts/gen_flash_attention_barrier_flow.py:101-132]()*

## 4. Column Splitting for Overlap

To maintain high occupancy and hide latency, the kernel utilizes a 128-column TMEM tile but processes it in a staggered fashion [img/scripts/gen_flash_attention_barrier_flow.py:154-155]().

- **K_SPLIT (64 or 96 columns)**: The PV MMA is issued in two sub-steps. The first sub-MMA consumes columns `0:K_SPLIT` of $P$ and $V$. This allows the MMA warp to start work as soon as the regime-tuned prefix of $P$ is ready [img/scripts/gen_flash_attention_barrier_flow.py:117-123]().
- **Remaining Columns (K_SPLIT:128)**: The second sub-MMA waits for the remaining $P$ chunks. Because the entire $V$ tile was already proven ready by `kv_load.full`, the second phase only gates on `p_ready_2` [img/scripts/gen_flash_attention_barrier_flow.py:126-132]().

This split is critical for preventing the "softmax bottleneck" where Tensor Cores would otherwise sit idle while CUDA cores process the row reductions [chapter_flash_attention/index.md:159-161]().

*Sources: [chapter_flash_attention/index.md:159-165](), [img/scripts/gen_flash_attention_barrier_flow.py:113-136]()*

---

# Page: FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling

# FA4 Features: Online Softmax, Causal Masking, GQA, and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [img/flash_attention_softmax_correction.png](img/flash_attention_softmax_correction.png)
- [img/flash_attention_softmax_correction_zh.svg](img/flash_attention_softmax_correction_zh.svg)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)

</details>



Flash Attention 4 (FA4) extends the basic tiled attention mechanism with specialized features for modern LLM workloads on Blackwell GPUs. This page details the implementation of online softmax for streaming updates with conditional rescaling, causal masking, Grouped Query Attention (GQA), and scheduling strategies.

## Online Softmax and Conditional Rescaling

Because the full score matrix $S$ is too large to materialize in SMEM (e.g., at $seq=4096$, $S$ is ~64 MB in fp32), FA4 uses an online softmax algorithm [chapter_flash_attention/index.md:7-7](). This approach streams $K$ and $V$ blocks and maintains three per-row running states: `row_max` ($r_i$), `row_sum` ($\ell_i$), and the output accumulator $O_i$ [chapter_flash_attention/index.md:54-54]().

### The Conditional Rescale Mechanism
In standard online softmax, the running state is rescaled whenever a larger score is encountered. FA4 introduces **conditional rescaling** to reduce TMEM traffic. It calculates a signed gap $\delta = (r_{\mathrm{old}} - r_c) \alpha$ in the base-2 exponent domain [chapter_flash_attention/index.md:70-72]().

1.  **Threshold Logic**: FA4 uses a threshold $\tau = 8$. If $-\delta \le 8$, the kernel retains the old reference $r_{\mathrm{old}}$ and avoids rescaling the output $O$ in TMEM [chapter_flash_attention/index.md:75-76]().
2.  **Rescale Trigger**: If $-\delta > 8$, the gap is too large. The kernel adopts the new candidate reference, calculates `acc_scale = exp2(delta)`, and rescales the existing `row_sum` and $O$ [chapter_flash_attention/index.md:102-102]().
3.  **Hardware Acceleration**: The computation is split between the hardware `exp2` instruction and an FMA-based polynomial approximation to maximize throughput [chapter_flash_attention/index.md:9-9]().

### Softmax and Value MMA Data Flow
The online softmax process is a multi-stage pipeline involving TMEM and registers. The score tile $S$ is written to TMEM by the Score MMA (QKᵀ), read into registers by **Warpgroup 2** for `exp2` and reduction, and then the unnormalized weight tile $P$ is written back to TMEM [chapter_flash_attention/index.md:20-20]().

**Softmax Rescale Data Path**
```mermaid
graph TD
    subgraph ["TMEM (Tile Storage)"]
        S_TILE["Score Tile S (QKᵀ)"]
        P_TILE["Weight Tile P (fp16)"]
        O_ACC["Output Accumulator O (fp32)"]
    end

    subgraph ["Warpgroup 2 (Softmax Role)"]
        REG_S["RF: S -> P (exp2 + scale)"]
        REG_CORR["RF: O * acc_scale (Correction)"]
    end

    S_TILE -- "tcgen05.ld" --> REG_S
    REG_S -- "TMEM Store" --> P_TILE
    O_ACC -- "tcgen05.ld" --> REG_CORR
    REG_CORR -- "tcgen05.st (Conditional)" --> O_ACC
    P_TILE -- "tcgen05.mma (PV MMA)" --> O_ACC
```
Sources: [chapter_flash_attention/index.md:20-22](), [chapter_flash_attention/index.md:58-90]()

## Causal Masking

Causal masking ensures that a query at position $i$ only attends to keys at positions $j \le i$. In FA4, this is handled during the Score MMA and Softmax phases.

*   **Logic**: If $j > i$, the score $s_{ij}$ is effectively treated as $-\infty$ [chapter_flash_attention/index.md:118-119]().
*   **Safe Handling**: If a row has no valid scores (all masked), `row_max` becomes `-inf`. To prevent `NaN` during subtraction, a `row_max_safe` value of 0 is used when the reference is `-inf`, ensuring the resulting $P$ and $O$ contributions are 0 [chapter_flash_attention/index.md:135-137]().

## Grouped Query Attention (GQA)

GQA improves performance by sharing $K$ and $V$ heads across multiple $Q$ heads. 

*   **TMEM Packing**: FA4 utilizes the Blackwell `tcgen05` and TMEM architecture to keep $K$ and $V$ tiles in SMEM/TMEM while iterating through the grouped $Q$ heads.
*   **Memory Efficiency**: By loading $K$ and $V$ once for a group of queries, the kernel significantly reduces GMEM bandwidth pressure, which is often the bottleneck in long-sequence attention [chapter_flash_attention/index.md:12-16]().

## Scheduling and Load Balancing

FA4 utilizes persistent kernels and specialized schedulers to map the attention workload to the CTA grid.

### FlashAttentionLinearScheduler
This scheduler maps Query blocks to CTAs in a linear fashion across the $(Batch \times Heads \times Q\_Blocks)$ space. It is simple but can lead to load imbalance in causal attention where different Query blocks have different numbers of $K/V$ blocks to process.

### FlashAttentionLPTScheduler (Longest Processing Time)
The `LPTScheduler` is designed to mitigate the "triangular" load imbalance of causal masking. Queries at the end of a sequence process many more $K/V$ blocks than queries at the start. The scheduler reorders work assignment to ensure that CTAs with the heaviest loads are started early or balanced with lighter tasks, maximizing GPU utilization.

**System Entity Mapping: Scheduler to Role Assignment**
```mermaid
graph LR
    subgraph ["Host-Side (TIRx/Python)"]
        SCHED["FlashAttentionLPTScheduler"]
        TMA_DESC["TMA Descriptors (Q, K, V)"]
    end

    subgraph ["Device-Side (Warp-Specialized CTA)"]
        WG0["WG0: TMA Producer (Load Tiles)"]
        WG1["WG1: QKᵀ MMA (tcgen05)"]
        WG2["WG2: Online Softmax (RF/TMEM)"]
        WG3["WG3: PV MMA (tcgen05)"]
    end

    SCHED -- "Compute (Batch, Head, Q_idx)" --> WG0
    TMA_DESC -- "TMA Load GMEM -> SMEM" --> WG0
    WG0 -- "Signal (TMABar)" --> WG1
    WG1 -- "Signal (TCGen05Bar)" --> WG2
    WG2 -- "Signal (Softmax_Done)" --> WG3
```
Sources: [chapter_flash_attention/index.md:12-22](), [chapter_flash_attention/index.md:115-148]()

## Feature Implementation Summary

| Feature | Mechanism | Implementation Detail |
| :--- | :--- | :--- |
| **Online Softmax** | Running stats in TMEM | Maintains `row_max`, `row_sum`, and $O$ per row [chapter_flash_attention/index.md:54-54](). |
| **Conditional Rescale**| Threshold $\tau=8$ | Skips $O$ rescaling if $\Delta$ reference is small [chapter_flash_attention/index.md:75-76](). |
| **Causal Masking** | Index Comparison | Masked positions set to $-\infty$ before `exp2` [chapter_flash_attention/index.md:118-119](). |
| **Exponential Path** | Hybrid Evaluation | Hardware `exp2` + FMA software path for throughput [chapter_flash_attention/index.md:9-9](). |

Sources: [chapter_flash_attention/index.md:7-22](), [chapter_flash_attention/index.md:107-153]()

---

# Page: Reference: TIRx API and Debugging

# Reference: TIRx API and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/index.md](appendix/index.md)
- [index.md](index.md)
- [zh/appendix/index.md](zh/appendix/index.md)

</details>



This section provides technical reference material for the TIRx language, compiler architecture, and debugging methodologies for advanced Blackwell kernels. While Parts I–IV of this book focus on the conceptual and progressive implementation of kernels, this reference section serves as a deep-dive resource for language syntax, lowering passes, and troubleshooting asynchronous execution.

## Reference Overview

The reference material is organized into the following areas:

*   **TIRx Language Reference**: A complete guide to the Python DSL for kernel authoring, including buffer declarations (`T.alloc_buffer`), memory scopes (SMEM, TMEM), and hardware-specific intrinsics. For details, see the [TIRx Language Reference](#3.3).
*   **Compiler Internals**: An exploration of the `tirx_pipeline` and how high-level tile primitives are lowered into optimized CUDA/PTX via passes like `LowerTIRx` and `LayoutApplier`. For details, see [TIRx Compiler Internals: Lowering Pipeline](#3.4).
*   **Debugging Warp-Specialized Kernels**: A guide to diagnosing common failure modes in `sm_100a` kernels, such as deadlocks, race conditions, and TMEM management errors. For details, see [Debugging Warp-Specialized Kernels](#6.1).
*   **Diagram Generation**: Documentation on the internal utility suite in `img/scripts/` used to visualize memory layouts, MMA patterns, and synchronization flows. For details, see [Diagram Generation Scripts](#6.2).

### System Mapping: From TIRx to Hardware

The following diagram maps high-level TIRx entities to their corresponding hardware targets and generated CUDA code patterns.

**TIRx Entity Mapping**
```mermaid
graph TD
    subgraph "TIRx DSL Space"
        A["T.alloc_buffer(..., scope='tmem')"]
        B["Tx.gemm_async(..., dispatch='tcgen05')"]
        C["Tx.copy_async(..., dispatch='tma')"]
        D["Tx.wg.wait()"]
    end

    subgraph "Generated CUDA / PTX"
        A1["tcgen05_alloc / tcgen05_dealloc"]
        B1["tcgen05.mma.cta_group::1"]
        C1["cp.async.bulk.tensor"]
        D1["mbarrier.wait_bit"]
    end

    subgraph "Hardware Entity"
        A2["TMEM (Tensor Memory)"]
        B2["Tensor Core (sm_100a)"]
        C2["TMA (Tensor Memory Accelerator)"]
        D2["Async Barrier Unit"]
    end

    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
```
Sources: [appendix/index.md:8-10](), [zh/appendix/index.md:8-10]()

---

## [6.1] Debugging Warp-Specialized Kernels {#6.1}

Debugging asynchronous kernels on Blackwell (`sm_100a`) requires a shift from traditional thread-local debugging to role-based verification. Failures in these kernels—ranging from GEMM Step 7-9 to Flash Attention—usually reduce to broken handoffs between roles (Producer, Consumer, Writeback).

### Common Failure Modes
*   **Deadlocks**: Often caused by uninitialized barriers, incorrect arrival counts, or a collective operation (like `cta_sync()`) being hidden inside a role-specific branch.
*   **Illegal Memory Access**: Typically results from TMA descriptors pointing to invalid GMEM addresses or TMEM deallocation occurring before a consumer has finished its read.
*   **Race Conditions**: Usually a result of stale barrier phases or reusing SMEM/TMEM storage before the producer has made writes visible via a fence or drain.

### The Worksheet Method
To diagnose a failing kernel, developers should construct a worksheet mapping **Roles** (which threads issue what), **Storage** (live location of tiles), **Handoff** (signals and phases), and **Lifetime** (when storage is safe to reuse).

**Warp-Specialization Control Flow**
```mermaid
graph TD
    subgraph "Initialization"
        Init["threadIdx.x < 1: mbarrier_init"]
        Alloc["warp_id == 0: tcgen05_alloc"]
    end

    subgraph "Execution Roles (Parallel)"
        P["TMA Producer (WG1, Warp 3)"]
        C["MMA Consumer (WG1, Warp 0)"]
        W["Writeback (WG0)"]
    end

    subgraph "Cleanup"
        Sync["cta_sync()"]
        Dealloc["tcgen05_dealloc"]
    end

    Init --> Alloc
    Alloc --> P
    Alloc --> C
    Alloc --> W
    P --> Sync
    C --> Sync
    W --> Sync
    Sync --> Dealloc
```
Sources: [appendix/index.md:10](), [zh/appendix/index.md:10]()

For a detailed guide on troubleshooting these stages and using `inspect_source("cuda")` to verify generated role guards, see the full [Debugging Warp-Specialized Kernels](#6.1) child page.

---

## [6.2] Diagram Generation Scripts {#6.2}

The codebase includes a utility suite in `img/scripts/` used to generate the visual documentation for this book. These scripts bridge the gap between abstract layouts and hardware reality.

### Utility Capabilities
*   **Memory Layouts**: Visualizing swizzle atoms (128B/64B/32B) and identifying bank conflicts in SMEM.
*   **MMA Patterns**: Mapping how TMEM accumulators are partitioned across warps and warpgroups for `tcgen05` instructions.
*   **Synchronization Timelines**: Generating Gantt-style charts for warp-specialized pipelines, showing TMA load, MMA execution, and Writeback overlap.
*   **TMA Descriptors**: Visualizing the mapping from N-dimensional tensors to the 1D GMEM address space using the shape-stride model.

For instructions on running these scripts and interpreting their outputs for kernel optimization, see the [Diagram Generation Scripts](#6.2) child page.

Sources: [appendix/index.md:4-10](), [zh/appendix/index.md:4-10]()

---

# Page: Debugging Warp-Specialized Kernels

# Debugging Warp-Specialized Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix/debugging_warp_specialized.md](appendix/debugging_warp_specialized.md)
- [zh/appendix/debugging_warp_specialized.md](zh/appendix/debugging_warp_specialized.md)
- [zh/appendix/index.md](zh/appendix/index.md)

</details>



This page provides a technical guide for diagnosing and resolving failures in asynchronous, warp-specialized kernels targeting the Blackwell (`sm_100a`) architecture. These kernels, particularly those in GEMM Steps 7-9 and Flash Attention 4, involve complex handoffs between TMA producers, Tensor Core (`tcgen05`) consumers, and writeback roles.

## Overview and Prerequisites

Warp-specialized kernels achieve high performance by overlapping memory movement, compute, and epilogue operations. However, this concurrency introduces failure modes such as deadlocks, race conditions, and memory corruption.

Before debugging the kernel logic, verify the runtime environment:
1.  **Hardware:** Ensure the GPU is Blackwell-class (`sm_100a`).
2.  **Software:** Verify the TVM version and Python environment [appendix/debugging_warp_specialized.md:12-17]().
3.  **Correctness:** Always run with the smallest possible shape that reproduces the failure before analyzing performance [appendix/debugging_warp_specialized.md:21-21]().

**Sources:** [appendix/debugging_warp_specialized.md:4-18]()

## The Warp-Specialized Lifecycle

Debugging begins by mapping the high-level TIRx roles to the generated CUDA entities. A valid kernel must follow a strict initialization and cleanup sequence.

### Initialization and Cleanup Rules
*   **Barrier Initialization:** Must occur at the top level, guarded by a single thread (usually `threadIdx.x < 1`), and before any role-based branching [appendix/debugging_warp_specialized.md:102-108]().
*   **TMEM Management:** `tcgen05_alloc` and `tcgen05_dealloc` must be issued by a specific warp (e.g., `wg_id == 0 && warp_id == 0`). Crucially, all lanes of the issuing warp must participate; do not use a lane guard [appendix/debugging_warp_specialized.md:110-112](), [appendix/debugging_warp_specialized.md:122-122]().
*   **Synchronization:** A `cta_sync()` is required after the main loop and before deallocation to ensure all roles have completed their work [appendix/debugging_warp_specialized.md:121-122]().

### Skeleton Mapping: TIRx to CUDA
The following diagram bridges TIRx abstractions to their generated CUDA counterparts used for inspection via `inspect_source("cuda")`.

**Diagram: TIRx to CUDA Entity Mapping**
```mermaid
graph TD
    subgraph "TIRx_DSL_Space" ["TIRx DSL Space"]
        T_WG["Tx.wg_id"]
        T_WARP["Tx.warp_id"]
        T_LANE["Tx.lane_id"]
        T_ELECT["Tx.elect_sync()"]
        T_INIT["Tx.mbarrier.init()"]
    end

    subgraph "CUDA_Source_Space" ["CUDA Source Space (sm_100a)"]
        C_WG["(warp_id_in_cta >> 2)"]
        C_WARP["(warp_id_in_cta & 3)"]
        C_LANE["(threadIdx.x % 32)"]
        C_ELECT["tvm_builtin_elect_one_sync_op()"]
        C_INIT["if (threadIdx.x < 1) { mbarrier_init(...) }"]
    end

    T_WG --> C_WG
    T_WARP --> C_WARP
    T_LANE --> C_LANE
    T_ELECT --> C_ELECT
    T_INIT --> C_INIT
```
**Sources:** [appendix/debugging_warp_specialized.md:75-86](), [appendix/debugging_warp_specialized.md:101-108]()

## Debugging Workflow

When a kernel fails, follow this structured diagnosis path:

1.  **Inspect Source:** Use `inspect_source("cuda")` to save the generated code [appendix/debugging_warp_specialized.md:66-73]().
2.  **Worksheet Verification:** Create a worksheet mapping Roles, Storage, Handoffs, and Lifetimes [appendix/debugging_warp_specialized.md:32-40]().
3.  **Search for Patterns:** Scan the CUDA source for illegal nesting (e.g., a `cta_sync()` inside a `wg_id` branch) [appendix/debugging_warp_specialized.md:95-95]().

### Common Failure Modes

| Symptom | Likely Cause | Verification |
| :--- | :--- | :--- |
| **Deadlock** | Barrier phase mismatch or incorrect arrival count. | Check `mbarrier_init` count vs. `mbarrier.arrive` calls [appendix/debugging_warp_specialized.md:166-172](). |
| **Race Condition** | Storage reused before producer visibility. | Verify `mbarrier.wait` occurs before reading SMEM/TMEM [appendix/debugging_warp_specialized.md:39-47](). |
| **Memory Corruption** | Missing `tcgen05.commit` or TMA store drain. | Ensure `tcgen05.commit` is called before the writeback barrier arrival [appendix/debugging_warp_specialized.md:171-171](). |
| **Illegal Instruction** | `tcgen05` dealloc sequencing error. | Verify `tcgen05_relinquish_alloc_permit` precedes `tcgen05_dealloc` [appendix/debugging_warp_specialized.md:132-132](). |

**Sources:** [appendix/debugging_warp_specialized.md:32-49](), [appendix/debugging_warp_specialized.md:132-140](), [appendix/debugging_warp_specialized.md:166-172]()

## Synchronization and Phase Management

Warp-specialized kernels rely on `PipelineState` to track barrier phases. A common error is a "stale phase," where a consumer waits on a phase that has already been toggled by a fast producer.

**Diagram: Data Handoff and Signal Flow**
```mermaid
sequenceDiagram
    participant P as "TMA Producer (Warp 3)"
    participant B as "MBarrier (Shared SMEM)"
    participant C as "MMA Consumer (Warp 0)"

    Note over P, C: "Initial Phase: Producer=1, Consumer=0"
    P->>P: "cp.async.bulk.tensor (GMEM -> SMEM)"
    P->>B: "mbarrier.arrive.expect_tx (Count=1)"
    B-->>B: "Wait for TMA Hardware Completion"
    B->>B: "Phase flips (0 -> 1)"
    Note over B: "Phase 1 Ready"
    C->>B: "mbarrier.wait (Wait for Phase 1)"
    B-->>C: "Release Consumer"
    C->>C: "tcgen05.mma (Compute)"
    C->>B: "mbarrier.arrive (Signal SMEM reuse)"
```
**Sources:** [appendix/debugging_warp_specialized.md:4-6](), [appendix/debugging_warp_specialized.md:116-118](), [appendix/debugging_warp_specialized.md:130-130]()

### Critical Inspection Points in CUDA
*   **Barrier Counts:** For `ld2mma` barriers, if 128 threads (a full warpgroup) arrive, the init count must be `128` [appendix/debugging_warp_specialized.md:107-107]().
*   **Elect Sync:** `elect_sync` (lowered to `tvm_builtin_elect_one_sync_op`) must be used for single-warp TMA/MMA issuance to prevent redundant work or barrier over-counts [appendix/debugging_warp_specialized.md:116-117]().
*   **Phase Initialization:** The producer should typically start at phase `1` and the consumer at phase `0` for the first iteration to ensure the first `wait` correctly observes the first `arrive` [appendix/debugging_warp_specialized.md:130-130]().
*   **TMEM Deallocation:** The `tcgen05_dealloc` must be preceded by `tcgen05_relinquish_alloc_permit()` to safely release hardware resources [appendix/debugging_warp_specialized.md:132-132]().

**Sources:** [appendix/debugging_warp_specialized.md:101-132]()

---

# Page: Diagram Generation Scripts

# Diagram Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf.py](conf.py)
- [img/scripts/README.md](img/scripts/README.md)
- [img/scripts/gen_flash_attention_barrier_flow.py](img/scripts/gen_flash_attention_barrier_flow.py)
- [img/scripts/gen_gemm_perf.py](img/scripts/gen_gemm_perf.py)
- [img/scripts/gen_memory_dataflow.py](img/scripts/gen_memory_dataflow.py)
- [img/scripts/gen_warp_specialization_timeline.py](img/scripts/gen_warp_specialization_timeline.py)
- [zh/conf.py](zh/conf.py)

</details>



The `img/scripts/` utility suite provides a set of Python scripts used to generate the technical diagrams found throughout the documentation. These scripts leverage `matplotlib` and `numpy` to produce precise SVG and PNG visualizations of GPU hardware layouts, memory swizzling patterns, and asynchronous execution timelines.

## Execution Workflow

All scripts are designed to be executed from the `img/scripts/` directory. They typically output their results to the parent `img/` directory for inclusion in the MyST/Sphinx documentation [img/scripts/README.md:1-25]().

```bash
cd img/scripts
# Example: Generate MMA layout diagrams
python gen_mma_layouts.py
```

### Script Catalog

| Script | Primary Output(s) | Documentation Context |
| :--- | :--- | :--- |
| `gen_mma_layouts.py` | `mma_cg1_m128.svg`, `mma_block_scaled.svg` | TCGen05 operand/accumulator mapping |
| `gen_memory_dataflow.py` | `memory_dataflow.png` | The GMEM → SMEM → TMEM → RF data path |
| `gen_tmem_layout.py` | `tmem_layout_v3.png` | Flash Attention TMEM aliasing and offsets |
| `gen_flash_attention_barrier_flow.py` | `flash_attention_main_handoff.png` | FA4 MMA input gating and synchronization |
| `gen_flash_attention_pipeline.py` | `flash_attention_pipeline_v2.png` | FA4 multi-warpgroup timeline |
| `gen_warp_specialization_timeline.py` | `warp_specialization_timeline.png` | Producer/Consumer/Writeback overlap |
| `gen_gemm_perf.py` | `gemm_perf.png` | Optimization journey performance metrics |

**Sources:** [img/scripts/README.md:7-25]()

## Core Diagram Categories

### 1. Memory Data Flow and TMEM Layouts
The script `gen_memory_dataflow.py` illustrates the canonical data movement path for Blackwell-based kernels [img/scripts/gen_memory_dataflow.py:1-10](). It maps high-level memory spaces to the hardware engines that facilitate transfers.

**Diagram: Hardware Engine and Memory Mapping**
```mermaid
graph LR
    subgraph GMEM ["Global Memory (GMEM)"]
        direction TB
        G1["Input Matrices"]
        G2["Output Matrix"]
    end

    subgraph Engines ["Hardware Engines"]
        TMA_Load["TMA Engine (Load)"]
        TCGen05_MMA["tcgen05 (MMA)"]
        TCGen05_LD["tcgen05.ld"]
        TMA_Store["TMA Engine (Store)"]
    end

    subgraph Local_Mem ["Local Memory Hierarchy"]
        SMEM["Shared Memory (SMEM)"]
        TMEM["Tensor Memory (TMEM)"]
        RF["Register File (RF)"]
    end

    G1 -- "TMA load" --> SMEM
    SMEM -- "tcgen05 MMA" --> TMEM
    TMEM -- "tcgen05.ld" --> RF
    RF -- "thread write" --> SMEM
    SMEM -- "TMA store" --> G2

    TMA_Load -.-> SMEM
    TCGen05_MMA -.-> TMEM
    TMA_Store -.-> G2
```
**Sources:** [img/scripts/gen_memory_dataflow.py:18-50]()

For Flash Attention 4, `gen_tmem_layout.py` visualizes the specific 2D TMEM grid (128 rows x 512 columns) and how different regions ($S, P, O$) alias or offset based on the `tmem_s_base`, `tmem_p_base`, and `tmem_o_base` constants [img/scripts/gen_tmem_layout.py:27-60]().

### 2. Flash Attention Synchronization and Pipelining
Flash Attention 4 (FA4) requires complex coordination between TMA, TCGen05, and Softmax units. The `gen_flash_attention_barrier_flow.py` script generates diagrams explaining the "MMA Input Gates"—the specific barriers that must be satisfied before a Score or Value MMA can fire [img/scripts/gen_flash_attention_barrier_flow.py:78-103]().

#### FA4 Barrier Handshaking
The script also visualizes the `softmax_corr.full` and `softmax_corr.empty` lifecycle, which protects the SMEM slots used for rescaling factors between the Softmax producer and the WG2 consumer [img/scripts/gen_flash_attention_barrier_flow.py:125-146]().

**Diagram: Flash Attention 4 Barrier Handoff**
```mermaid
graph TD
    subgraph WG3 ["WG3 (TMA Producer)"]
        TMA_Q["load Q0"]
        TMA_K["load K[n-1]"]
        TMA_V["load V[n-1]"]
    end

    subgraph WG0_WG1 ["WG0/WG1 (Softmax)"]
        Softmax_Op["softmax S -> P"]
        Scale_Write["Write acc_scale to SMEM"]
    end

    subgraph Barriers ["Synchronization Gates"]
        Q_Load["q_load.full"]
        KV_Load["kv_load.full"]
        Softmax_Corr["softmax_corr.full"]
    end

    subgraph WG3_MMA ["WG3 (MMA Consumer)"]
        Score_MMA["score MMA (Q*K -> S)"]
        Value_MMA["value MMA (P*V -> O)"]
    end

    TMA_Q --> Q_Load
    TMA_K & TMA_V --> KV_Load
    Scale_Write --> Softmax_Corr

    Q_Load --> Score_MMA
    KV_Load --> Score_MMA
    KV_Load --> Value_MMA
    Softmax_Corr --> Value_MMA
```
**Sources:** [img/scripts/gen_flash_attention_barrier_flow.py:78-103](), [img/scripts/gen_flash_attention_barrier_flow.py:142-146](), [img/scripts/gen_flash_attention_pipeline.py:67-74]()

### 3. Warp Specialization Timelines
The `gen_warp_specialization_timeline.py` script compares the sequential execution of Step 4 (TMA without overlap) against the pipelined execution of Step 7 (Warp Specialization) [img/scripts/gen_warp_specialization_timeline.py:12-30](). It highlights the role of `tma2mma` and `mma2tma` barriers in maintaining a `PIPE_DEPTH=2` buffer [img/scripts/gen_warp_specialization_timeline.py:74-87]().

**Timeline Logic:**
* **Sequential**: Hardware remains 50% idle as it alternates between TMA loads and MMA compute [img/scripts/gen_warp_specialization_timeline.py:16-23]().
* **Specialized**: The TMA Producer (WG1 Warp 3) runs up to one stage ahead of the MMA Consumer (WG1 Warp 0), while WG0 handles the final Writeback from TMEM to GMEM [img/scripts/gen_warp_specialization_timeline.py:30-72]().

**Diagram: Pipelined Execution Entities**
```mermaid
graph TD
    subgraph WarpRoles ["Warp Roles (Step 7)"]
        TMA_P["TMA Producer (WG1 Warp 3)"]
        MMA_C["MMA Consumer (WG1 Warp 0)"]
        WB_C["Writeback Consumer (WG0)"]
    end

    subgraph SyncMechanisms ["Sync Barriers"]
        T2M["tma2mma barrier"]
        M2T["mma2tma barrier"]
    end

    TMA_P -- "signals" --> T2M
    T2M -- "gates" --> MMA_C
    MMA_C -- "signals" --> M2T
    M2T -- "gates" --> TMA_P
    MMA_C -- "handoff" --> WB_C
```
**Sources:** [img/scripts/gen_warp_specialization_timeline.py:36-87]()

## Implementation Details

### Visualization Utilities
The scripts use a common set of helper functions to maintain visual consistency:
* `box()` / `draw_box()`: Draws a `FancyBboxPatch` to represent memory regions or operations [img/scripts/gen_flash_attention_barrier_flow.py:41-53](), [img/scripts/gen_memory_dataflow.py:58-70]().
* `arrow()`: Uses `FancyArrowPatch` to show data movement or dispatch signals, often with custom curvature (`rad`) to avoid overlap [img/scripts/gen_flash_attention_barrier_flow.py:55-66]().
* `label()`: Places barrier names (e.g., `q_load.full`) inside rounded boxes to distinguish them from data blocks [img/scripts/gen_flash_attention_barrier_flow.py:68-81]().

### Performance Plotting
The `gen_gemm_perf.py` script visualizes the "Optimization Ladder" by plotting the execution time of GEMM kernels on a log scale [img/scripts/gen_gemm_perf.py:6-22](). It specifically tracks the massive performance jump from Step 3 (Sync Tiled, ~53ms) to Step 4 (TMA, ~0.49ms) and finally to Step 9 (Multi-Consumer, ~0.09ms), which matches cuBLAS performance [img/scripts/gen_gemm_perf.py:7]().

**Sources:** [img/scripts/gen_flash_attention_barrier_flow.py:41-81](), [img/scripts/gen_memory_dataflow.py:58-70](), [img/scripts/gen_gemm_perf.py:6-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [appendix/index.md](appendix/index.md)
- [chapter_data_layout/index.md](chapter_data_layout/index.md)
- [chapter_flash_attention/index.md](chapter_flash_attention/index.md)
- [chapter_intro_tirx/index.md](chapter_intro_tirx/index.md)
- [chapter_tensor_cores/index.md](chapter_tensor_cores/index.md)
- [img/async-warpgroup-smem-layout-128B-k.png](img/async-warpgroup-smem-layout-128B-k.png)
- [img/mma_cg1_m64.svg](img/mma_cg1_m64.svg)
- [img/scripts/gen_mma_layouts.py](img/scripts/gen_mma_layouts.py)
- [index.md](index.md)
- [zh/chapter_data_layout/index.md](zh/chapter_data_layout/index.md)
- [zh/chapter_flash_attention/index.md](zh/chapter_flash_attention/index.md)
- [zh/chapter_intro_tirx/index.md](zh/chapter_intro_tirx/index.md)
- [zh/chapter_tensor_cores/index.md](zh/chapter_tensor_cores/index.md)
- [zh/index.md](zh/index.md)

</details>



This page provides technical definitions for hardware jargon, TIRx DSL terms, and domain-specific concepts used throughout the `modern-gpu-programming-for-mlsys` codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level machine learning concepts and low-level Blackwell GPU implementation.

## Hardware and Execution Terms

| Term | Definition | Code Reference |
|:---|:---|:---|
| **SM (Streaming Multiprocessor)** | The basic unit of GPU compute. On Blackwell, it contains warp schedulers, shared memory, TMEM, and Tensor Cores. | [zh/chapter_tensor_cores/index.md:7-9]() |
| **Warp** | A group of 32 threads executing in SIMT fashion. The unit of execution for instructions like `mma.sync`. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **Warpgroup (WG)** | A group of 128 threads (4 warps). It is the unit for `wgmma` and `tcgen05` MMA coordination. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **CTA (Cooperative Thread Array)** | A thread block that runs on a single SM and shares an SMEM allocation. | [zh/chapter_intro_tirx/index.md:82-83]() |
| **Cluster** | A group of cooperating CTAs that can access each other's SMEM via DSMEM (Distributed Shared Memory). | [zh/index.md:34-34]() |
| **TMA (Tensor Memory Accelerator)** | A hardware engine for asynchronous, multi-dimensional tile copies between GMEM and SMEM. | [chapter_flash_attention/index.md:20-21]() |
| **TMEM (Tensor Memory)** | A Blackwell-specific 2D scratchpad (128 lanes x 512 columns) used as an accumulator for `tcgen05` MMAs. | [zh/chapter_tensor_cores/index.md:100-104]() |
| **tcgen05** | The Blackwell instruction family for Tensor Core operations, including MMA, load, and store from/to TMEM. | [zh/chapter_tensor_cores/index.md:46-50]() |
| **mbarrier** | A hardware synchronization object in SMEM that tracks arrival counts and transaction (tx) byte counts. | [zh/chapter_tensor_cores/index.md:87-90]() |
| **CLC (Cluster Launch Control)** | Hardware mechanism for dynamic work-stealing and persistent kernel scheduling. | [zh/index.md:34-34]() |

Sources: [zh/chapter_tensor_cores/index.md:46-58](), [zh/chapter_tensor_cores/index.md:100-104](), [zh/chapter_intro_tirx/index.md:82-83](), [chapter_flash_attention/index.md:20-21]()

## TIRx Programming Model

TIRx (Tensor IR neXt) is the Python DSL used to author these kernels. It is built on three pillars: **Scope**, **Layout**, and **Dispatch**.

### Design Pillars
*   **Scope**: Defines which group of threads (e.g., `Tx.cta`, `Tx.wg`, or an elected thread via `T.ptx.elect_sync`) executes an operation. [zh/chapter_intro_tirx/index.md:36-36]()
*   **Layout**: Describes the mapping of logical tensor indices to physical locations (SMEM, TMEM, or Registers) using the `S[(shape):(strides)]` notation. [zh/chapter_data_layout/index.md:22-28]()
*   **Dispatch**: Selects the hardware path for an operation, such as `dispatch="tcgen05"` for MMAs. [zh/chapter_intro_tirx/index.md:38-38]()

### TIRx Entity Relationship Diagram
The following diagram illustrates how TIRx abstractions map to hardware entities and memory spaces.

**TIRx Abstraction to Hardware Mapping**
```mermaid
graph TD
    subgraph "TIRx_DSL_Space"
        PrimFunc["@T.prim_func"]
        T_device_entry["T.device_entry()"]
        SMEM_Alloc["pool.alloc()"]
        TMEM_Decl["T.decl_buffer(scope='tmem')"]
        TileLayout["TileLayout S[...]"]
        Tx_gemm_async["Tx.gemm_async"]
        Tx_cta_copy["Tx.cta.copy"]
    end

    subgraph "Hardware_Entity_Space"
        CTA["CTA (Thread Block)"]
        WG["Warpgroup (128 threads)"]
        TMA_Engine["TMA Engine"]
        TC_Engine["tcgen05 (Tensor Core)"]
        SMEM_Space["Shared Memory (SMEM)"]
        TMEM_Space["Tensor Memory (TMEM)"]
    end

    PrimFunc --> CTA
    T_device_entry --> CTA
    SMEM_Alloc --> SMEM_Space
    TMEM_Decl --> TMEM_Space
    TileLayout -.-> SMEM_Space
    TileLayout -.-> TMEM_Space
    Tx_gemm_async --> TC_Engine
    Tx_cta_copy --> TMA_Engine
    TC_Engine --> TMEM_Space
    TMA_Engine --> SMEM_Space
```
Sources: [zh/chapter_intro_tirx/index.md:34-40](), [zh/chapter_intro_tirx/index.md:109-131](), [zh/chapter_intro_tirx/index.md:143-149]()

## Layout Notation and API

The codebase uses a unified notation to describe data placement.

| Notation/API | Description | Code Reference |
|:---|:---|:---|
| `S[...]` (Shape) | Defines the size of each tensor dimension in a layout. | [zh/chapter_data_layout/index.md:30-33]() |
| `strides` | Describes how many physical elements to move when a logical index increases by one. | [zh/chapter_data_layout/index.md:30-33]() |
| `Swizzle` | XOR-based address remapping to prevent SMEM bank conflicts. | [zh/chapter_data_layout/index.md:8-9]() |
| `@TLane` / `@TCol` | Named axes for TMEM hardware rows (128) and columns (512). | [zh/chapter_data_layout/index.md:150-162]() |
| `@laneid` / `@reg` | Named axes for register fragments within a warp. | [zh/chapter_data_layout/index.md:172-183]() |
| `mma_shared_layout` | Helper for standard TMA-compatible SMEM layouts. | [zh/chapter_intro_tirx/index.md:92-93]() |

### Data Flow through Layouts
This diagram shows how data moves between logical space and physical hardware storage using TIRx layouts.

**Logical-to-Physical Data Path**
```mermaid
graph LR
    subgraph "Logical_Space"
        Tensor["Tensor (M, N)"]
    end

    subgraph "Layout_Transformation"
        TL["TileLayout S[...]"]
        SL["SwizzleLayout"]
    end

    subgraph "Physical_Storage"
        GMEM["GMEM (HBM)"]
        SMEM["SMEM (Swizzled)"]
        TMEM["TMEM (TLane, TCol)"]
        Regs["Registers (Fragments)"]
    end

    Tensor --> TL
    TL --> SL
    SL --> SMEM
    TL --> TMEM
    TL --> Regs
    GMEM -- "Tx.cta.copy" --> SMEM
    SMEM -- "Tx.gemm_async" --> TMEM
    TMEM -- "Tx.wg.copy_async" --> Regs
```
Sources: [zh/chapter_data_layout/index.md:150-172](), [zh/chapter_intro_tirx/index.md:52-57](), [zh/chapter_intro_tirx/index.md:138-162]()

## Tensor Core Evolution Terms

*   **Fragment**: The portion of a matrix tile held in the registers of a single thread. [zh/chapter_data_layout/index.md:172-175]()
*   **cta_group**: A parameter for `tcgen05.mma` specifying whether to use one CTA (`cta_group::1`) or a CTA pair (`cta_group::2`). [zh/chapter_tensor_cores/index.md:64-64]()
*   **Block-scaled MMA**: Low-precision MMA (e.g., MXFP8, NVFP4) using shared scale factors (SFA/SFB) stored in TMEM. [zh/chapter_data_layout/index.md:209-223]()
*   **Accumulator**: The running sum of matrix products, stored in TMEM on Blackwell. [zh/chapter_tensor_cores/index.md:100-104]()

Sources: [zh/chapter_data_layout/index.md:209-223](), [zh/chapter_tensor_cores/index.md:62-75](), [zh/chapter_tensor_cores/index.md:100-104]()

## Synchronization and Pipelining

*   **tcgen05.commit**: Instruction to associate a group of MMA operations with an `mbarrier`. [zh/chapter_tensor_cores/index.md:87-90]()
*   **tcgen05.wait.ld**: Synchronization point ensuring that a TMEM-to-register load has completed. [zh/chapter_intro_tirx/index.md:159-159]()
*   **elect_sync**: A PTX intrinsic used to pick a single thread in a warp to perform a task (like issuing an MMA). [zh/chapter_intro_tirx/index.md:144-144]()
*   **mbarrier.try_wait**: A synchronization primitive that blocks until the associated asynchronous operations are complete. [zh/chapter_intro_tirx/index.md:151-151]()

Sources: [zh/chapter_tensor_cores/index.md:84-108](), [zh/chapter_intro_tirx/index.md:142-162]()