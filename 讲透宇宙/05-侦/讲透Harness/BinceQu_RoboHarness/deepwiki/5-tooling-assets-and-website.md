<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 5 Tooling, Assets and Website · fetched 2026-11-13 -->

# Tooling, Assets and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets.lock.json](assets.lock.json)
- [docs/project-page.md](docs/project-page.md)

</details>



The tooling, asset management, documentation site, and deployment infrastructure provide the supporting scaffolding for RoboHarness. Large binary files, such as rollout videos and test fixtures, are decoupled from Git and tracked via secure cryptographic manifests [assets.lock.json:1-13](). Project pages and documentation portals are statically compiled and published automatically [docs/project-page.md:1-35](). 

This parent page summarizes the supporting infrastructure. For deep technical details, refer to the child pages:
- Asset Management: See [Asset Management](#5.1).
- Project Website and Pages Deployment: See [Project Website and Pages Deployment](#5.2).
- Testing and CI Checks: See [Testing and CI Checks](#5.3).
- Figures and Paper Assets: See [Figures and Paper Assets](#5.4).

---

## 5.1. Asset Management

RoboHarness manages heavy binaries, rollouts, test fixtures, and 3D meshes outside of the main Git repository [assets.lock.json:1-5](). The system relies on `assets.lock.json`, which pins each asset path to a specific Hugging Face dataset revision and SHA-256 checksum [assets.lock.json:1-13](). 

Assets are retrieved and verified using `scripts/fetch_assets.py`, ensuring that all local developer environments and CI pipelines synchronize matching file contents. The registry covers rollout videos (`docs/assets/rollouts/`), method promotional clips (`docs/assets/method/`), test fixtures (`eval/robodojo/tests/upstream/fixtures/`), and robot meshes (`harness/v2/ARX_X5/robot_config/meshes/`) [assets.lock.json:6-158]().

```mermaid
graph TD
    A["AssetLockJson"] -->|"pins revision and hash"| B["FetchAssetsPy"]
    B -->|"downloads from"| C["HuggingFaceHosting"]
    C -->|"verifies SHA-256"| D["LocalFileSystem"]
```
*Figure 5.1: Asset management and verification flow from `assets.lock.json` to local storage.*

For detailed information on asset locking, synchronization scripts, and Hugging Face remote configuration, see [Asset Management](#5.1).

**Sources:**
- `assets.lock.json:1-158`

---

## 5.2. Project Website and Pages Deployment

The project homepage and documentation portal (`website/`) are structured for clean static serving without Node.js build dependencies [docs/project-page.md:1-6](). The repository houses the portal (`website/portal/`), versioned paper pages (`website/`), and V2 workspace articles (`website/v2/`) [docs/project-page.md:8-15]().

Building and packaging are handled by `scripts/build_site.py` and `package_site.py`, which validate task instruction hashes [docs/project-page.md:98-100], compile rollout scores [docs/project-page.md:104-108], and inject pinned Hugging Face asset URLs into `{{ASSET:path}}` markers [docs/project-page.md:16-21]. Automated deployment to GitHub Pages is managed via GitHub Actions workflow definitions in `pages.yml`.

```mermaid
graph TD
    A["WebsiteSourceDir"] -->|"processed by"| B["BuildSitePy"]
    B -->|"reads manifests"| C["TaskJsonAndLock"]
    B -->|"outputs static site"| D["SiteDirectory"]
    D -->|"deployed via"| E["PagesYamlWorkflow"]
```
*Figure 5.2: Website build and publication workflow connecting `website/` sources with `scripts/build_site.py` and GitHub Actions.*

For detailed coverage of the website layout, build scripts, and deployment rules, see [Project Website and Pages Deployment](#5.2).

**Sources:**
- `docs/project-page.md:1-126`

---

## 5.3. Testing and CI Checks

Quality assurance and regression testing across the codebase are governed by `scripts/check.sh` and the unit test suites under `tests/` and evaluator submodules [tests/]. These scripts validate interface states, run offline checks, and execute python selectors across agent and interface boundaries without requiring live simulator instances for basic sanity checks.

For detailed information on unit test suites, execution commands, and CI configurations, see [Testing and CI Checks](#5.3).

**Sources:**
- `docs/project-page.md:23-35`

---

## 5.4. Figures and Paper Assets

Paper figures, system architecture diagrams, and method posters under `docs/assets/` serve as primary visual documentation for the research. These assets—including keypoint-tracking visualizations, object-generalization charts, and method posters—are referenced directly in the project READMEs and website manifests [docs/project-page.md:54-68]. 

For instructions on how these figures are structured, referenced, and regenerated, see [Figures and Paper Assets](#5.4).

**Sources:**
- `docs/project-page.md:54-68`

---

