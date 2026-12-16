<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 5 GDScript Reference & Godot Quirks · fetched 2026-11-12 -->

# GDScript Reference & Godot Quirks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godot-task/SKILL.md
- skills/godot-task/doc_api/AABB.md

</details>



This section serves as the primary knowledge base for the `godot-task` skill when generating code and scenes. It bridges the gap between standard engine documentation and the specific patterns, limitations, and "tribal knowledge" required for automated Godot 4 development.

The reference material is divided into three main categories: language syntax, engine-specific behaviors (quirks), and a searchable API reference.

### High-Level Architecture

The `godot-task` executor relies on these references to navigate the **implement → screenshot → verify → VQA** loop. Before writing any code, the executor is instructed to consult `quirks.md` and `gdscript.md` to avoid common pitfalls that lead to parse errors or runtime crashes [skills/godot-task/SKILL.md:14-15]().

```mermaid
graph TD
    subgraph "Knowledge Base"
        G["GDScript Guide (#5.1)"]
        Q["Godot Quirks (#5.2)"]
        A["API Reference (#5.3)"]
    end

    subgraph "Task Execution (godot-task)"
        T["Analyze Task Targets"] --> P["Pre-code Check"]
        P -->|Consult| G
        P -->|Consult| Q
        P --> C["Generate .tscn / .gd"]
        C -->|Lookup Classes| A
        C --> V["Validate & Test"]
    end

    V -->|Failure| P
    V -->|Success| M["Update MEMORY.md"]
```
Sources: [skills/godot-task/SKILL.md:10-24](), [skills/godot-task/SKILL.md:34-52]()

---

### [GDScript Language Guide](#5.1)

The language guide provides a comprehensive syntax reference tailored for Godot 4. It emphasizes strict typing and specific coding patterns used by Godogen to ensure maintainability and reduce LLM hallucinations.

Key areas covered include:
*   **Type Inference Rules:** Critical instructions on when to use `:=` and when to avoid it (e.g., with polymorphic math functions or `instantiate()`) [skills/godot-task/SKILL.md:93-93]().
*   **Node Patterns:** Standardized ways to handle `@onready` variables, signal connections, and lifecycle methods.
*   **Common Game Logic:** Templates for state machines, 3D navigation, and physics-based movement (e.g., `VehicleBody3D`).

For the full syntax and pattern library, see [GDScript Language Guide (#5.1)]().

---

### [Known Godot Quirks & Workarounds](#5.2)

Godot, like any complex engine, has undocumented behaviors and edge cases that can break automated workflows. The Quirks database tracks these "gotchas" to prevent the agent from getting stuck in infinite fix loops.

Notable entries include:
*   **Headless Mode Limitations:** Behaviors like `_ready()` skipping or GPU-specific capture requirements in headless environments [skills/godot-task/SKILL.md:44-44]().
*   **Serialization Bugs:** Issues with `MultiMeshInstance3D` and `GLB` material overrides.
*   **Resource Management:** Handling RID leaks and the necessity of running `--import` before loading assets to avoid "No loader found" errors [skills/godot-task/SKILL.md:38-38]().

For the database of engine-level workarounds, see [Known Godot Quirks & Workarounds (#5.2)]().

---

### [Godot API Reference (doc_api)](#5.3)

To keep the LLM context window efficient, Godogen uses a lazy-loaded, Markdown-optimized version of the Godot 4 API reference. Instead of providing the entire engine documentation at once, the system uses a tiered lookup strategy.

| Component | Content | Usage |
| :--- | :--- | :--- |
| `_common.md` | ~128 common classes | Quick scan to identify correct node types [skills/godot-task/SKILL.md:22-22](). |
| `_other.md` | ~732 specialized classes | Fallback for niche engine components [skills/godot-task/SKILL.md:23-23](). |
| `{ClassName}.md` | Full class details | Detailed property/method reference for a specific class (e.g., `AABB.md`) [skills/godot-task/SKILL.md:24-24](). |

#### Example: Class Reference Structure
Individual class files like `AABB.md` provide a condensed view of properties and methods, including crucial notes on behavior (e.g., `AABB` does not support negative sizes) [skills/godot-task/doc_api/AABB.md:3-3]().

```mermaid
classDiagram
    class AABB {
        +Vector3 position
        +Vector3 size
        +abs() AABB
        +encloses(with: AABB) bool
        +intersects(with: AABB) bool
    }
    note for AABB "Negative values for size are not supported.\nEvaluates to false if position and size are zero."
```
Sources: [skills/godot-task/doc_api/AABB.md:1-35]()

For details on the API conversion pipeline and how to use the reference, see [Godot API Reference (#5.3)]().

---

