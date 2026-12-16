<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 8 step.parts Catalog Skill · fetched 2026-11-19 -->

# step.parts Catalog Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/step-parts/SKILL.md](skills/step-parts/SKILL.md)
- [skills/step-parts/references/step-parts-api.md](skills/step-parts/references/step-parts-api.md)
- [skills/step-parts/scripts/download_step_part.py](skills/step-parts/scripts/download_step_part.py)

</details>



The `step-parts` skill provides the `text-to-cad` harness with the ability to discover, evaluate, and download standard hardware components from the [step.parts](https://www.step.parts) hosted catalog. This subsystem allows LLM agents to integrate real-world off-the-shelf parts—such as ISO/DIN fasteners, ball bearings, actuators, and electronic connectors—into generated CAD assemblies without needing to model them from scratch. [skills/step-parts/SKILL.md:1-10]()

### System Role and Architecture

The skill acts as a bridge between natural language hardware requests (e.g., "Find an M3 socket head screw 12mm long") and canonical STEP geometry. It utilizes a hosted REST API to perform fuzzy searches across metadata, standards, and physical attributes. [skills/step-parts/SKILL.md:12-14]()

**Code-to-Natural-Language Mapping**
The following diagram illustrates how high-level part requests are resolved through the code entities in the `step-parts` skill.

| User Request | Code Entity / API Logic | Result |
| :--- | :--- | :--- |
| "M3 screw" | `q` parameter in `search_parts` | Tokenized metadata search [skills/step-parts/scripts/download_step_part.py:88-89]() |
| "ISO 4762" | `standard` filter in `download_step_part.py` | Exact standard match [skills/step-parts/scripts/download_step_part.py:44-44]() |
| "Bearing" | `category` or `tag` facet | Filtered subset of parts [skills/step-parts/scripts/download_step_part.py:41-42]() |
| "Verify file" | `hashlib.sha256(data)` in `write_download` | Checksum integrity [skills/step-parts/scripts/download_step_part.py:143-145]() |

**Workflow Diagram**

```mermaid
graph TD
    subgraph "Agent / CLI Space"
        A["User/Agent Request"] --> B["download_step_part.py"]
        B --> C["argparse.Namespace"]
    end

    subgraph "Logic Space"
        C --> D["search_parts()"]
        C --> E["get_part() by ID"]
        D --> F["fetch_json()"]
        E --> F
    end

    subgraph "Remote API Space (api.step.parts)"
        F --> G["/v1/parts"]
        F --> H["/v1/parts/{id}"]
    end

    subgraph "Asset Acquisition"
        G --> I["stepUrl"]
        I --> J["request(stepUrl)"]
        J --> K["write_download()"]
        K --> L["SHA-256 Verification"]
    end

    L --> M[".step file in /tmp/step-parts"]
```
Sources: [skills/step-parts/scripts/download_step_part.py:23-46](), [skills/step-parts/scripts/download_step_part.py:83-112](), [skills/step-parts/SKILL.md:18-28]()

### Key Components

#### 1. Hosted REST API
The skill communicates with `https://api.step.parts` to retrieve enriched part records. These records include not only geometry links but also structured metadata such as `attributes` (e.g., `thread`, `lengthMm`, `bore1Mm`) and `standard` designations (e.g., `ISO 4762`). [skills/step-parts/references/step-parts-api.md:1-5]()

For details on endpoint schemas and search semantics, see [step.parts API Reference](#8.1).

#### 2. Python CLI Tool (`download_step_part.py`)
This is the primary interface used by coding agents. It handles the complexities of HTTP communication, URL encoding, and local file management. It supports:
*   **Fuzzy Search**: Passing a string query to the `/v1/parts` endpoint. [skills/step-parts/scripts/download_step_part.py:31-31]()
*   **Facet Filtering**: Narrowing results by `category`, `family`, `tag`, or `standard`. [skills/step-parts/scripts/download_step_part.py:41-44]()
*   **Integrity Checking**: Automatically calculating the SHA-256 hash of downloaded bytes and comparing it against the `sha256` field in the API response. [skills/step-parts/scripts/download_step_part.py:143-150]()

For details on CLI flags and usage examples, see [download_step_part CLI](#8.2).

### Data Flow and Provenance

When a part is downloaded, the system preserves its provenance by returning the `pageUrl` and `apiUrl` alongside the local file path. This ensures that the generated CAD model's bill of materials (BOM) can be traced back to a specific catalog entry. [skills/step-parts/scripts/download_step_part.py:151-162]()

| Field | Description | Source |
| :--- | :--- | :--- |
| `id` | Stable snake_case identifier (e.g., `iso4762_socket_head_cap_screw_m3x12`) | [skills/step-parts/scripts/download_step_part.py:121-121]() |
| `stepUrl` | Absolute URL to the STEP geometry | [skills/step-parts/references/step-parts-api.md:52-52]() |
| `sha256` | Checksum for download verification | [skills/step-parts/scripts/download_step_part.py:143-145]() |
| `attributes` | Family-specific facts (dimensions, materials) | [skills/step-parts/SKILL.md:69-70]() |

### CAD Viewer Handoff
After downloading a `.step` or `.stp` file, agents are instructed to hand the file path to the `$cad-viewer` skill. This ensures that the downloaded hardware is immediately visible to the user/agent in the 3D environment. [skills/step-parts/SKILL.md:29-32]()

### Sub-Pages

*   [step.parts API Reference](#8.1): Detailed documentation of the REST API, including machine endpoints like `/v1/catalog/schema` and the asset URL patterns for STEP and GLB files.
*   [download_step_part CLI](#8.2): Technical guide for the `download_step_part.py` script, covering search limits, output directory management, and overwrite policies.

Sources: [skills/step-parts/SKILL.md:33-52](), [skills/step-parts/references/step-parts-api.md:7-16](), [skills/step-parts/scripts/download_step_part.py:1-20]()

---

