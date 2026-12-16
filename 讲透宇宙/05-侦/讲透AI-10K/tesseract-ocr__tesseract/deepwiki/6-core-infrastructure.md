<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 6 Core Infrastructure · fetched 2026-11-19 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccutil/genericvector.h](src/ccutil/genericvector.h)
- [src/ccutil/serialis.cpp](src/ccutil/serialis.cpp)
- [src/ccutil/serialis.h](src/ccutil/serialis.h)
- [src/ccutil/unicity_table.h](src/ccutil/unicity_table.h)
- [src/classify/classify.cpp](src/classify/classify.cpp)

</details>



This document provides an overview of the foundational infrastructure components located in `ccutil` and `ccstruct` that support the Tesseract OCR engine. The core infrastructure consists of generic data structures, serialization systems, spatial indexing utilities, statistical helpers, character/font registries, and parameter management systems used throughout the codebase.

The infrastructure is organized into six main child subsystems:
- [Collection Data Structures](#6.1) — GenericVector, PointerVector, UnicityTable, legacy ELIST/CLIST lists, oldlist, generic heap, and index maps
- [Serialization System](#6.2) — TFile serialization, endianness handling, scanutils, and FileReader/FileWriter callbacks
- [Spatial Indexing and Geometry](#6.3) — BBGrid, GridSearch, IntGrid, KDTree, points/rect geometry primitives, and outlines
- [Statistical Utilities](#6.4) — STATS histogram analysis, LLSQ linear regression, detlinefit, and mathematical helpers
- [Font and Character Information](#6.5) — FontInfo, FontInfoTable, UNICHARSET, UNICHAR, ambiguities, and character metadata management
- [Parameters and Global State](#6.6) — The CCUtil parameter system (`BOOL_VAR`, `INT_VAR`, `STRING_VAR`), parameter loading from config files, and per-instance global state

## Infrastructure Architecture Overview

The following diagram bridges natural language functional spaces to specific code entities within `ccutil` and `ccstruct`:

### Core Infrastructure Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_DynamicArrays["Dynamic Collections"]
        NS_BinaryIO["Binary Serialization"]
        NS_SpatialSearch["Spatial Indexing"]
        NS_CharReg["Character & Font Registry"]
        NS_Params["Parameter Management"]
    end
    
    subgraph "CodeEntitySpace"
        CE_GenericVector["GenericVector<T><br/>src/ccutil/genericvector.h"]
        CE_UnicityTable["UnicityTable<T><br/>src/ccutil/unicity_table.h"]
        CE_TFile["TFile<br/>src/ccutil/serialis.h"]
        CE_BBGrid["BBGrid<BBC><br/>src/textord/bbgrid.h"]
        CE_UNICHARSET["UNICHARSET<br/>src/ccutil/unicharset.h"]
        CE_CCUtil["CCUtil<br/>src/ccutil/ccutil.h"]
    end
    
    NS_DynamicArrays --> CE_GenericVector
    NS_DynamicArrays --> CE_UnicityTable
    NS_BinaryIO --> CE_TFile
    NS_SpatialSearch --> CE_BBGrid
    NS_CharReg --> CE_UNICHARSET
    NS_Params --> CE_CCUtil
    
    style CE_GenericVector fill:#e1f5ff
    style CE_TFile fill:#ffe1e1
    style CE_BBGrid fill:#e1ffe1
    style CE_UNICHARSET fill:#fff4e1
```

Sources: [src/ccutil/genericvector.h:38-189](), [src/ccutil/serialis.h:61-180](), [src/ccutil/unicity_table.h:36-121]()

---

## 6.1 Collection Data Structures

Tesseract implements custom container classes optimized for memory efficiency, deterministic serialization, and specialized iteration patterns. These include dynamic arrays like `GenericVector<T>` [src/ccutil/genericvector.h:38-189](), pointer-owning containers (`PointerVector<T>`), unique mapping structures like `UnicityTable<T>` [src/ccutil/unicity_table.h:36-121](), legacy intrusive lists (`ELIST`, `CLIST`), and heap/index map structures.

For detailed documentation, see **Collection Data Structures** (page 6.1).

Sources: [src/ccutil/genericvector.h:38-189](), [src/ccutil/unicity_table.h:36-121]()

---

## 6.2 Serialization System

The serialization subsystem provides portable binary reading and writing across platforms. The primary entry point is the `TFile` class [src/ccutil/serialis.h:61-180](), which wraps file streams or memory buffers (`LoadDataFromFile` [src/ccutil/serialis.cpp:32-49](), `SaveDataToFile` [src/ccutil/serialis.cpp:53-61]()), handles automatic endianness correction (`FReadEndian`), and accepts custom `FileReader` and `FileWriter` callback signatures [src/ccutil/serialis.h:40-41]().

For detailed documentation, see **Serialization System** (page 6.2).

Sources: [src/ccutil/serialis.h:31-184](), [src/ccutil/serialis.cpp:32-61]()

---

## 6.3 Spatial Indexing and Geometry

Geometric primitives and spatial grids support layout analysis and text extraction. Key classes include `BBGrid<BBC>`, `IntGrid`, `GridSearch<BBC>`, and `KDTree`, alongside standard bounding box, point, and outline structures. These allow fast neighborhood lookups during page segmentation.

For detailed documentation, see **Spatial Indexing and Geometry** (page 6.3).

Sources: [src/textord/bbgrid.h:52-500]()

---

## 6.4 Statistical Utilities

Statistical and mathematical helpers provide histogram analysis via `STATS`, linear regression via `LLSQ`, line fitting via `detlinefit`, and pseudo-random number generation or numerical clamping utilities [src/ccutil/helpers.h:1-100]().

For detailed documentation, see **Statistical Utilities** (page 6.4).

Sources: [src/ccutil/helpers.h:1-100]()

---

## 6.5 Font and Character Information

Character and font metadata management is centered around `UNICHAR`, `UNICHARSET`, `FontInfo`, and `FontInfoTable`. This subsystem handles character encoding, script properties, properties tables, and ambiguity specifications (`UnicharAmbigs`).

For detailed documentation, see **Font and Character Information** (page 6.5).

Sources: [src/ccutil/unicharset.h:1-200](), [src/ccutil/fontinfo.h:1-100]()

---

## 6.6 Parameters and Global State

The Tesseract parameter system provides type-safe global and instance-level configuration variables (`BOOL_VAR`, `INT_VAR`, `STRING_VAR`, `double_MEMBER`) initialized via `CCUtil` [src/classify/classify.cpp:27-43](). Parameters can be queried, modified programmatically, or loaded dynamically from configuration text files (`tessdata/configs/`).

For detailed documentation, see **Parameters and Global State** (page 6.6).

Sources: [src/classify/classify.cpp:27-133]()

---

