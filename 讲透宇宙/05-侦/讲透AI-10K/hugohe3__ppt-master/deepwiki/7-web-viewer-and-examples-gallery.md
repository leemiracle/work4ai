<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 7 Web Viewer and Examples Gallery · fetched 2026-11-19 -->

# Web Viewer and Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/screenshots/archive/preview_swiss_grid.png](docs/assets/screenshots/archive/preview_swiss_grid.png)
- [docs/assets/screenshots/preview_attention_is_all_you_need.webp](docs/assets/screenshots/preview_attention_is_all_you_need.webp)
- [docs/assets/screenshots/preview_china_telecom_2025.webp](docs/assets/screenshots/preview_china_telecom_2025.webp)
- [index.html](index.html)

</details>



## Purpose and Scope

The web viewer infrastructure provides a static presentation interface designed to showcase generated vector slides in an interactive environment. It decouples the core Python execution toolchain from user-facing presentation reviews, leveraging `index.html` for client-side redirection [index.html:1-14]() and utilizing centralized screenshot assets in `docs/assets/screenshots/` to display pre-rendered preview frames for curated project examples.

---

## System Architecture and Data Flow

The architecture maps natural language artifacts and structured project specifications into deployable web components and static asset inventories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["design_spec.md"]
        SL["spec_lock.md"]
    end

    subgraph "Code Entity Space"
        GI["generate_examples_index.py"]
        EJ["examples/examples.json"]
    end

    DS -->|"Defines layout parameters"| GI
    SL -->|"Locks structural rules"| GI
    GI -->|"Aggregates metadata"| EJ
```

**Sources:** [index.html:1-14]()

---

## Deployment Pipeline and Redirection (`index.html`)

The repository root houses `index.html`, which serves as a lightweight redirection stub pointing users and automated scrapers to the dedicated GitHub Pages hosting instance (`https://hugohe3.github.io/ppt-master-examples/`) [index.html:1-14]().

- **Meta Refresh Strategy:** Implements an immediate client-side redirection using a zero-second delay meta refresh tag (`<meta http-equiv="refresh" content="0; url=...">`) [index.html:6-6]().
- **Canonical Linking:** Declares explicit canonical URL headers to prevent search engine indexing fragmentation [index.html:7-7]().
- **Fallback Content:** Provides a semantic DOM anchor (`<p>`) with a hyperlink fallback for non-scripting user agents [index.html:11-13]().

```mermaid
graph TD
    subgraph "Hosting Space"
        IH["index.html"]
        CP["Client Browser"]
    end

    subgraph "Target Space"
        GH["GitHub Pages Host"]
    end

    CP -->|"Requests root"| IH
    IH -->|"Triggers meta refresh & canonical link"| GH
```

**Sources:** [index.html:1-14]()

---

## Example Gallery and Screenshot Assets

The repository maintains an archive of visual previews under `docs/assets/screenshots/` to render card thumbnails without dynamic runtime rendering overhead.

- **Transformer Architecture Deck:** Visualized via pre-rendered WebP frames such as `docs/assets/screenshots/preview_attention_is_all_you_need.webp` [docs/assets/screenshots/preview_attention_is_all_you_need.webp:1-1]().
- **Telecommunications Enterprise Deck:** Represented via asset frames like `docs/assets/screenshots/preview_china_telecom_2025.webp` [docs/assets/screenshots/preview_china_telecom_2025.webp:1-1]().

**Sources:** [docs/assets/screenshots/preview_attention_is_all_you_need.webp:1-1](), [docs/assets/screenshots/preview_china_telecom_2025.webp:1-1]()

---

## Navigation and Interactive Viewer Features

The presentation runtime handles multi-slide traversal, responsive SVG scaling, and parameter-based deck selection.

```mermaid
graph TD
    subgraph "Web Interface Space"
        VH["viewer.html"]
        IH["index.html"]
    end

    subgraph "Asset Space"
        SV["svg_final/*.svg"]
    end

    IH -->|"Redirects client"| VH
    VH -->|"Fetches vector frames"| SV
```

**Sources:** [index.html:1-14]()

- **Parameter Parsing:** The viewer extracts target project identifiers and index parameters from query strings.
- **Vector Embedding:** Slides are loaded into DOM container structures to preserve vector crispness across display densities.

**Sources:** [index.html:1-14]()

---

