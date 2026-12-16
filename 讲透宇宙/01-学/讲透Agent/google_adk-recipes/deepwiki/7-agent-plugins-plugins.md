<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 7 Agent Plugins (plugins/) · fetched 2026-11-13 -->

# Agent Plugins (plugins/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/review-rules.md](.github/review-rules.md)
- [.github/schemas/plugin-schema.json](.github/schemas/plugin-schema.json)
- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [docs/recipe-handbook/plugins.md](docs/recipe-handbook/plugins.md)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)
- [tools/affected_recipes.py](tools/affected_recipes.py)
- [tools/tests/test_affected_recipes.py](tools/tests/test_affected_recipes.py)
- [tools/tests/test_validate.py](tools/tests/test_validate.py)

</details>



The `plugins/` directory houses installable industry and domain-specific assistant packages conforming to the **Google Agent Plugins v1.0.0 specification** (`plugins/README.md:1-5]`). Unlike standalone deployable cloud microservices located in `contrib/` (`plugins/README.md:14-17]`), agent plugins package interactive conversational instructions, cloud infrastructure provisioning scripts, and local workspace surfacing utilities designed to be installed directly into AI coding assistants such as Gemini CLI, Claude Code, Antigravity, and Codex (`plugins/README.md:8-12]`).

```mermaid
graph TD
    User[""User Intent: npx skills add""] --> PluginRoot[""plugins/retail/plugin.json""]
    PluginRoot --> SkillFolder[""plugins/retail/skills/<skill-name>/SKILL.md""]
    SkillFolder --> MakeMakefile[""plugins/retail/Makefile: surface""]
    MakeMakefile --> AssistantDirs[""~/.gemini/skills/ & ~/.agents/skills/""]
```
Sources: `plugins/README.md`, `plugins/retail/plugin.json`, `plugins/retail/Makefile`.

---

## The Agent Plugins v1.0.0 Packaging Model

Each plugin under `plugins/<plugin-name>/` bundles metadata, schema definitions, and installable skills into a cohesive, spec-compliant structure (`plugins/README.md:8-12]`). 

- **`plugin.json`**: Located at the plugin root (e.g., `plugins/retail/plugin.json`), this manifest declares the plugin name, semantic version, description, license, keywords, and ownership metadata [plugins/retail/plugin.json:1-26]().
- **`skills/<name>/SKILL.md`**: Individual skill bundles housed under the `skills/` subdirectory contain interactive conversational runbooks, execution state machines (such as Q-MODE interviews), and design specifications [plugins/retail/README.md:3-6]().
- **`Makefile` Surfacing**: Top-level and skill-level Makefiles surface the skills into user assistant directories (`~/.gemini/skills/` and `~/.agents/skills/`) using configurable boolean flags like `SURFACE_GEMINI_SKILL` and `SURFACE_AGENTS_SKILL` [plugins/retail/README.md:54-69](), [plugins/retail/Makefile:19-29]().

Sources: `plugins/README.md`, `plugins/retail/plugin.json`, `plugins/retail/Makefile`, `plugins/retail/README.md`.

---

## 7.1 Retail: Virtual Try-On

The `retail-virtual-tryon` skill provides a generative image and 360° catwalk video virtual try-on solution across clothing, eyewear, footwear, jewelry, and cosmetics [plugins/retail/README.md:6](). Powered by Gemini image generation models and Veo orchestration (`gemini-3.7-flash`), it includes an automated pre-flight product-cutout catalog scanner (`scripts/scan_catalog.py`), interactive local sandbox (`scripts/server.py`), and a Cloud Run application exporter (`scripts/export_app.py`) [plugins/retail/README.md:6](), [plugins/retail/README.md:28]().

For detailed coverage of `SKILL.md` operational flows, `setup_tryon.py` infrastructure bootstrapping, catalog classifier mechanics, and Cloud Run deployment packaging, see [Retail: Virtual Try-On](#7.1).

Sources: `plugins/retail/README.md`, `plugins/retail/plugin.json`, `plugins/retail/skills/virtual-tryon/README.md`.

---

## 7.2 Retail: Product Search

The `retail-product-search` skill implements semantic and hybrid e-commerce product catalog search powered by Vector Search 2.0 on the Gemini Enterprise Agent Platform, BigQuery, and `gemini-embedding-001` embeddings [plugins/retail/README.md:5](). It automates dataset schema validation, sample catalog ingestion (`assets/sample-products.csv`), vector collection setup (`scripts/setup.py`), and resource cleanup (`scripts/cleanup.py`) [plugins/retail/README.md:27](), [plugins/retail/skills/product-search/README.md:102-155]().

For detailed coverage of CSV schema levels, BigQuery ingestion pipelines, Vector Search index creation, and ADK agent runtime execution, see [Retail: Product Search](#7.2).

Sources: `plugins/retail/README.md`, `plugins/retail/plugin.json`, `plugins/retail/skills/product-search/README.md`.

---

