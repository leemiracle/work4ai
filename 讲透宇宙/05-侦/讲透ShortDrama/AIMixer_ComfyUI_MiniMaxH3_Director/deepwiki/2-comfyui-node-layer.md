<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 2 ComfyUI Node Layer · fetched 2026-11-12 -->

# ComfyUI Node Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- __init__.py
- director/face_refine/runtime.py
- director/face_refine/track.py
- nodes/__init__.py
- nodes/director.py

</details>



The ComfyUI Node Layer exposes the extension's functional components to the ComfyUI graph engine. It registers the primary timeline director node alongside modular auxiliary nodes (packer nodes, group nodes, and conditioning modifiers) that encapsulate configuration payloads for execution. These nodes bridge the frontend timeline interface and external graph inputs with the core planning and sampling execution engine.

For details, see the child pages:
- [MiniMaxH3Director Node](#2.1)
- [Shared Node Helpers (director_common)](#2.2)
- [Extension Packer Nodes](#2.3)

---

## Node Registration and Composition Overview

The extension registers all custom node classes and their display names within `__init__.py` [`__init__.py:22-51`](). The central orchestrator is the `MiniMaxH3Director` class [`nodes/director.py:47-48`](), which accepts foundational model inputs (`MODEL`, `VAE`, `CLIP`) [`nodes/director.py:54-69`](), timeline configuration parameters via shared helpers [`nodes/director.py:70`][], and optional auxiliary nodes through its optional input slots (`i2v_groups`, `r2v_groups`, `semantic_bridge`, `selflift`, `refine`, `face_refine`) [`nodes/director.py:72-142`]().

```mermaid
graph TD
    sub:UI["Frontend Timeline & Widgets"] --> node:Director["MiniMaxH3Director"]
    sub:Models["Model Loaders (UNET, VAE, CLIP)"] --> node:Director
    sub:Packs["Auxiliary Packer Nodes"] -->|MMX_DIR_*| node:Director
    
    node:Director -->|execute()| core:Executor["execute_director_plan_core"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2.1: High-level composition of the `MiniMaxH3Director` node and auxiliary inputs.*

**Sources:** `__init__.py:22-51`, `nodes/director.py:47-142`

---

## 2.1 MiniMaxH3Director Node

The `MiniMaxH3Director` class defines the main execution entry point for multi-segment video and audio generation. It implements standard ComfyUI node lifecycle methods including `INPUT_TYPES`, which aggregates required timeline specifications, global prompts, model loaders, and optional auxiliary wiring slots. 

For full technical specifications on its `INPUT_TYPES`, `VALIDATE_INPUTS`, `IS_CHANGED`, and `execute()` lifecycle, see [MiniMaxH3Director Node](#2.1).

**Sources:** `nodes/director.py:47-163`

---

## 2.2 Shared Node Helpers (`director_common`)

The director node delegates common parameter definitions, input validations, performance tuning arguments, and default JSON timeline generation to shared helper routines housed in the director common module. These helpers standardize inputs across both the main director and alternative timeline nodes, handling execution interruption states (`ExecutionBlocker`) and final output formatting.

For implementation details on `timeline_required_inputs`, performance inputs, default timeline schemas, and plan preparation, see [Shared Node Helpers (director_common)](#2.2).

**Sources:** `nodes/director.py:8-13`

---

## 2.3 Extension Packer Nodes

Modifications and second-pass operations are decoupled from the primary director node through specialized packer nodes. These include `MiniMaxH3DirectorSelfLift`, `MiniMaxH3DirectorSemanticBridge`, `MiniMaxH3DirectorRefine`, `MiniMaxH3DirectorFaceRefine`, and external group builders (`MiniMaxH3DirectorGroupImageToVideo`, `MiniMaxH3DirectorGroupReferenceToVideo`, `MiniMaxH3DirectorGroupsCombine`) [`__init__.py:12-20`][]. Each node packages parameters into a standardized dictionary payload (`pack`) that is unpacked during segment execution.

```mermaid
graph TD
    sub:Bridge["MiniMaxH3DirectorSemanticBridge"] -->|MMX_DIR_SEMANTIC_BRIDGE| node:Dir[MiniMaxH3Director]
    sub:Lift["MiniMaxH3DirectorSelfLift"] -->|MMX_DIR_SELFLIFT| node:Dir
    sub:Refine["MiniMaxH3DirectorRefine"] -->|MMX_DIR_REFINE| node:Dir
    sub:Face["MiniMaxH3DirectorFaceRefine"] -->|MMX_DIR_FACE_REFINE| node:Dir
    sub:Groups["MiniMaxH3DirectorGroupsCombine"] -->|MMX_DIR_GROUP| node:Dir

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2.2: Mapping of natural language auxiliary node concepts to Python class entities.*

For detailed descriptions of pack payloads, widget configurations, and wiring logic, see [Extension Packer Nodes](#2.3).

**Sources:** `__init__.py:12-20`, `nodes/director.py:93-142`

---

