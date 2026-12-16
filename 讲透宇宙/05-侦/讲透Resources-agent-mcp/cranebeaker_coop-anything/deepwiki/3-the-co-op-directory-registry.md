<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 3 The Co-op Directory Registry · fetched 2026-11-16 -->

# The Co-op Directory Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DIRECTORY.md](DIRECTORY.md)
- [data/directory.yaml](data/directory.yaml)

</details>



The Co-op Directory Registry serves as the structured data store for single-player games, community co-op mods, source ports, frameworks, emulators, and open engineering gaps tracked within the repository. Operating as the central inventory, it bridges human contributions and automated pipeline tooling to maintain an up-to-date catalog of cooperative gaming efforts. 

The core data flow relies on editing a single human-readable YAML database (`data/directory.yaml`), which is then processed by a build script to generate the markdown summary (`DIRECTORY.md`) consumed by users and CI checks.

```mermaid
graph TD
    A["HumanOrAgentEdit"] -->|Updates| B["data/directory.yaml"]
    B -->|ProcessedBy| C["tools/build_directory.py"]
    C -->|GeneratesTable| D["DIRECTORY.md"]
    E["GitHubWorkflow"] -->|ExecutesValidation| C
```
Sources: `[data/directory.yaml:1-50]`, `[DIRECTORY.md:1-10]`

---

## 3.1. data/directory.yaml and SCHEMA

The schema defines a strict record structure capturing essential metadata for every co-op entry. Each entry specifies properties such as game name, release year, underlying engine, project name, project kind (e.g., `mod`, `framework`, `decomp-port`, `official`), current status (`playable`, `alpha`, `prototype`, `abandoned`), coop scope breakdown (story, enemies, world state, items), network topology, and QA verification level.

For complete details on record structures, allowed enum values, and schema validation rules, see [data/directory.yaml and SCHEMA](#3.1).

Sources: `[data/directory.yaml:1-50]()`

---

## 3.2. build_directory.py and CI Generation

To prevent manual drift between raw data and rendered documentation, `DIRECTORY.md` is never edited directly. Instead, `tools/build_directory.py` reads `data/directory.yaml`, computes aggregate status counts, formats markdown tables, and writes out the final directory file. A GitHub Actions workflow (`directory.yml`) executes this script on pull requests to ensure submissions adhere to the schema and that generated files remain in sync.

For complete details on script execution, count computation logic, and CI validation workflows, see [build_directory.py and CI Generation](#3.2).

Sources: `[DIRECTORY.md:1-10]()`

---

## 3.3. Gaps and Up-for-Adoption

Beyond tracking existing or completed co-op projects, the registry maintains a catalog of "open gaps" (popular single-player games lacking co-op solutions) and identifies abandoned modifications that are "up for adoption." This allows contributors, researchers, and autonomous agents to locate high-impact target projects where community intervention can revive stalled codebases or initiate new engineering efforts from scratch.

For complete details on gap tracking criteria and the adoption workflow, see [Gaps and Up-for-Adoption](#3.3).

Sources: `[data/directory.yaml:51-74]()`

---

