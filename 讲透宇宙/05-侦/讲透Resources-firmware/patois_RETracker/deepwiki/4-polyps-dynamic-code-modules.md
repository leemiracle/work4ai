<!-- source: DeepWiki mcp.deepwiki.com · repo patois/RETracker · page 4 Polyps: Dynamic Code Modules · fetched 2026-11-16 -->

# Polyps: Dynamic Code Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polyp/example.py](polyp/example.py)
- [tracker/memory.py](tracker/memory.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the polyp plugin architecture within RETracker. Polyps represent on-the-fly assembled payloads that are dynamically transferred to RAM and executed on the Polyend Tracker target hardware. They act as modular extensions to the core firmware patching pipeline, enabling custom runtime behaviors without requiring permanent firmware flashing or repacking. 

For deep technical details, authoring instructions, and specific subsystem implementations, refer to the respective child pages linked throughout this document.

---

## 1. Polyp Lifecycle and Architecture Overview

The polyp subsystem relies on a base class contract defined in `tracker/memory.py` [tracker/memory.py:1-10](). Individual polyp plugins implement a factory function named `get_polyp(ti)` which validates connected firmware and hardware versions before instantiating the module with specific assembly patches [polyp/example.py:39-54](). Once initialized, the host runtime invokes the polyp's execution logic, assembling instructions via Keystone and transmitting them to the scratch RAM region for execution [polyp/example.py:24-37]().

### Diagram: Polyp Instantiation and Execution Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Version Check"] --> B["Factory Instantiation"]
        B --> C["Assembly Payload"]
        C --> DST["RAM Execution"]
    end
    subgraph "Code Entity Space"
        D["ti.get_version() polyp/example.py:42"] --> E["get_polyp(ti) polyp/example.py:39"]
        E --> F["ExamplePolyp polyp/example.py:24"]
        F --> G["Polyp.run() tracker/memory.py:6"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
    DST -.-> G
```
Sources: `tracker/memory.py:1-10`, `polyp/example.py:24-54`

For detailed information on the `Polyp` base class contract, `Patch` and `PatchLoc` usage, and the `--polypargs` CLI interface, see [Polyp Base Class and Authoring Guide](#4.1).

---

## 2. Pad Control Polyps

Pad control polyps interface directly with the hardware button grid on the Polyend Tracker. These dynamic modules inject routines such as `stub_set_pad` and interact with memory structures like `pads_struct` and `set_pad` to render custom frame buffers, apply 20-bit fonts, and drive hardware animations.

### Diagram: Pad Control Module Layout
```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Grid Animation"] --> I["Framebuffer Update"]
        I --> J["Pad Injection"]
    end
    subgraph "Code Entity Space"
        K["PadsDemo pads.py"] --> L["Scroller scroller.py"]
        L --> M["stub_set_pad pads.py"]
    end
    H -.-> K
    I -.-> L
    J -.-> M
```
Sources: `tracker/memory.py:1-10`

For detailed implementation of pad animations, framebuffer handling, and font rendering, see [Pad Control Polyps](#4.2).

---

## 3. Screen Brightness Polyps

Screen brightness polyps control the display subsystem parameters of the device. They utilize assembly stubs loaded at designated scratch memory locations (such as `0x70100020` and `0x70100040`) and reference internal tracker symbols like `addr_screen_brightness` to dynamically adjust backlighting intensity and execute flashing routines [polyp/example.py:22-22]().

### Diagram: Screen Subsystem Interaction
```mermaid
graph TD
    subgraph "Natural Language Space"
        N["Brightness Control"] --> O["Flash Sequence"]
    end
    subgraph "Code Entity Space"
        P["screen.py screen.py"] --> Q["flashscreen.py flashscreen.py"]
        Q --> R["addr_screen_brightness polyp/example.py:22"]
    end
    N -.-> P
    O -.-> Q
    P -.-> R
```
Sources: `polyp/example.py:22-22`, `tracker/memory.py:1-10`

For complete code walkthroughs and assembly stubs governing display brightness and flashing sequences, see [Screen Brightness Polyps](#4.3).

---

