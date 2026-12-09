<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 6 Model Encyclopedia · fetched 2026-11-28 -->

# Model Encyclopedia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encyclopedia/README.md](encyclopedia/README.md)
- [encyclopedia/build.py](encyclopedia/build.py)
- [encyclopedia/entries/__init__.py](encyclopedia/entries/__init__.py)
- [encyclopedia/entries/gpt_neo.py](encyclopedia/entries/gpt_neo.py)
- [encyclopedia/entries/olmo_hybrid.py](encyclopedia/entries/olmo_hybrid.py)
- [encyclopedia/static/block.js](encyclopedia/static/block.js)
- [encyclopedia/static/encyclopedia.css](encyclopedia/static/encyclopedia.css)
- [encyclopedia/static/encyclopedia.js](encyclopedia/static/encyclopedia.js)
- [encyclopedia/templates/family.html.j2](encyclopedia/templates/family.html.j2)
- [encyclopedia/templates/index.html.j2](encyclopedia/templates/index.html.j2)
- [encyclopedia/templates/panes.html.j2](encyclopedia/templates/panes.html.j2)
- [tests/test_encyclopedia.py](tests/test_encyclopedia.py)

</details>



The **Model Encyclopedia** is a static site generator and documentation system residing in `encyclopedia/` that produces a searchable, high-detail web application detailing every transformer family supported by `nnterp`. It bridges static code analysis with human-curated interpretability insights, merging structural information extracted from `nnterp.StandardizedTransformer` with qualitative notes, block diagrams, and quirk classifications defined in hand-written entry modules.

Sources: [`encyclopedia/build.py:1-27`(), `encyclopedia/README.md:1-6`()]

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Human Knowledge"]
        A[HubMetadata] -->|hub_cache.json| C[EncyclopediaGenerator]
        B[EntryModules] -->|encyclopedia/entries/*.py| C
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D[StandardizedTransformer] -->|support() / config| C
        E[FamilyRegistry] -->|nnterp.families| C
        F[PaletteGenerator] -->|encyclopedia/palette.py| C
    end

    C -->|encyclopedia/build.py| G[StaticSite]
    G -->|Outputs HTML/JS| H[encyclopedia/site/index.html]

    style NaturalLanguageSpace fill:none,stroke:#3A2516,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#3A2516,stroke-width:1px
    style C fill:none,stroke:#3A2516,stroke-width:1px
    style G fill:none,stroke:#3A2516,stroke-width:1px
    style H fill:none,stroke:#3A2516,stroke-width:1px
```
Sources: [`encyclopedia/build.py:6-27`(), `encyclopedia/README.md:1-5`()]

## Core Architecture and Data Sources

An encyclopedia page merges two distinct data sources into a unified layout containing a hero section, an interactive block visualizer, an API support ledger, markdown notes, and source code references (`[encyclopedia/templates/family.html.j2:38-124]()`):

1. **Code-Derived Data**: The family module is dynamically imported via `nnterp.families`, instantiated on the `meta` device using configuration objects (without loading full model weights), and inspected via `support()` under eager and default loading configurations [encyclopedia/build.py:6-10()].
2. **Human-Curated Entries**: Hand-written Python modules located in `encyclopedia/entries/<model_type>.py` define titles, subtitles, block visualization layouts (`BLOCK`), quirk tags (`QUIRKS`), checkpoints (`CHECKPOINTS`), and interpretability markdown notes (`NOTES`) [encyclopedia/entries/__init__.py:1-26()].
3. **Hub Cache & Asset Pipelines**: Repository parameter counts, creation dates, and organization metadata are cached in `encyclopedia/hub_cache.json`, while color palettes are automatically generated per family via `encyclopedia/palette.py` to ensure distinct, accessible syntax highlighting and diagram roles [encyclopedia/build.py:23-26(), encyclopedia/README.md:28-32()].

Sources: [`encyclopedia/build.py:6-27`(), `encyclopedia/entries/__init__.py:1-28`()]

## Child Pages

For detailed technical specifications on building the static site or authoring individual model encyclopedia entries, refer to the following child pages:

- **Build Pipeline (#6.1)**: Covers `encyclopedia/build.py` execution flow, Jinja2 templates (`encyclopedia/templates/`), static asset bundling (`encyclopedia/static/`), hue-based palette generation (`encyclopedia/palette.py`), Hugging Face Hub caching (`encyclopedia/hub_cache.json`), and output generation under `encyclopedia/site/`.
- **Writing Encyclopedia Entries (#6.2)**: Details the entry module schema (`MODEL_TYPE`, `BLOCK`, `QUIRKS`, `CHECKPOINTS`, `WRAPPERS`), helper functions, and concrete examples across the codebase's model and vision-language wrapper entries.

Sources: [`encyclopedia/build.py:1-27`(), `encyclopedia/entries/__init__.py:1-28`()]

---

