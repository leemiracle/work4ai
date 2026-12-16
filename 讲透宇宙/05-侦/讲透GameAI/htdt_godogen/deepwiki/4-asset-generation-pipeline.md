<!-- source: DeepWiki mcp.deepwiki.com · repo htdt/godogen · page 4 Asset Generation Pipeline · fetched 2026-11-12 -->

# Asset Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/godogen/asset-gen.md
- skills/godogen/tools/asset_gen.py
- skills/godogen/tools/tripo3d.py

</details>



The Asset Generation Pipeline is a suite of CLI tools and Python scripts designed to automate the creation of 2D and 3D game assets. It leverages Gemini (via `google-genai`) for image and sprite sheet generation and Tripo3D for 2D-to-3D model conversion [skills/godogen/asset-gen.md:3-3](). The pipeline is designed to be cost-aware, with built-in budget tracking and specific prompt engineering strategies to ensure assets are suitable for game engine integration.

### Pipeline Architecture

The pipeline bridges high-level natural language prompts to concrete file entities like `.png` and `.glb` files.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Animation: knight swinging sword'"]
        B["'3D model of a red car'"]
        C["'Seamless stone texture'"]
    end

    subgraph "Code Entity Space (asset_gen.py)"
        A -->|"spritesheet subcommand"| D["knight_raw.png (4x4 Grid)"]
        B -->|"image + glb subcommands"| E["car.png (Ref) -> car.glb"]
        C -->|"image subcommand"| F["stone_tex.png (1K)"]
    end

    subgraph "Post-Processing Space"
        D -->|"spritesheet_slice.py"| G["knight.png (Sheet) / items/ (Split)"]
        E -->|"rembg_matting.py"| H["car_nobg.png (Alpha)"]
    end
```
Sources: [skills/godogen/asset-gen.md:9-83](), [skills/godogen/tools/asset_gen.py:5-7]()

### Core CLI Tools

The pipeline is primarily driven by `asset_gen.py`, which acts as a unified interface for external AI services.

| Tool | Primary Function | Key Dependencies |
| :--- | :--- | :--- |
| `asset_gen.py` | Main entry point for Image, Spritesheet, and GLB generation. | `google-genai`, `tripo3d.py` |
| `spritesheet_slice.py` | Slices 4x4 grids into usable Godot sheets or individual files. | `Pillow` |
| `rembg_matting.py` | Removes backgrounds using alpha matting for clean edges. | `rembg`, `isnet-anime` model |
| `tripo3d.py` | API client for the Tripo3D service. | `requests` |

Sources: [skills/godogen/asset-gen.md:7-34](), [skills/godogen/tools/asset_gen.py:17-20](), [skills/godogen/tools/tripo3d.py:15-16]()

### Generation Workflow

The pipeline follows a strict "Budget -> Generate -> Process" flow to ensure financial limits are respected and assets are game-ready.

**Asset Generation Logic**

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant AG as asset_gen.py
    participant B as budget.json
    participant AI as AI Services (Gemini/Tripo3D)

    O->>AG: Call subcommand (image/glb/spritesheet)
    AG->>B: check_budget(cost_cents)
    B-->>AG: Budget OK
    AG->>AI: generate_content() / create_task()
    AI-->>AG: Binary Data / Task ID
    AG->>B: record_spend(cost, service)
    AG-->>O: JSON Result {"ok": true, "path": "..."}
```
Sources: [skills/godogen/tools/asset_gen.py:37-55](), [skills/godogen/tools/asset_gen.py:101-107](), [skills/godogen/tools/tripo3d.py:32-87]()

---

### 4.1 Image & Sprite Sheet Generation
This stage handles the creation of raw 2D content. It uses size presets ranging from `512` to `4K` and supports a variety of aspect ratios [skills/godogen/asset-gen.md:16-17](). Sprite sheets are generated using a mandatory 4x4 grid template, ensuring exactly 16 frames or items per generation [skills/godogen/asset-gen.md:38-38]().
*   **Key Concept:** Always use a solid background color (e.g., `#00FF00`) instead of prompting for transparency to avoid "checkerboard" artifacts [skills/godogen/asset-gen.md:128-128]().
*   **For details, see [Image & Sprite Sheet Generation](#4.1)**

### 4.2 Sprite Sheet Post-Processing
Raw generations often contain grid lines or unwanted backgrounds. `spritesheet_slice.py` provides modes like `clean-bg` (removes background and grid) and `split-clean` (extracts 16 individual files) [skills/godogen/asset-gen.md:59-73](). For high-quality alpha channels, `rembg_matting.py` uses the `isnet-anime` model to handle fine details like hair or glass [skills/godogen/asset-gen.md:23-29]().
*   **Key Concept:** Background removal is performed locally to save costs and provide better control over fringing.
*   **For details, see [Sprite Sheet Post-Processing](#4.2)**

### 4.3 3D Model Generation (GLB via Tripo3D)
3D assets are created by first generating a 2D reference image (ideally a 3/4 front elevated view on a white background) and then passing it to Tripo3D [skills/godogen/asset-gen.md:168-170](). The pipeline supports quality presets from `lowpoly` (5k faces) to `ultra` (detailed geometry and textures) [skills/godogen/tools/asset_gen.py:69-97]().
*   **Key Concept:** The `smart_low_poly` flag is used for game-ready topology [skills/godogen/tools/tripo3d.py:46-46]().
*   **For details, see [3D Model Generation (GLB via Tripo3D)](#4.3)**

---
**Sources:**
- [skills/godogen/asset-gen.md:1-174]()
- [skills/godogen/tools/asset_gen.py:1-113]()
- [skills/godogen/tools/tripo3d.py:1-164]()

---

