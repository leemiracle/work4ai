<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 6 Distribution & Publishing · fetched 2026-11-19 -->

# Distribution & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)

</details>



The `dashi-ppt-skill` is distributed as a self-contained agent skill. It is primarily packaged as an npm package to facilitate easy installation across various agent environments (Claude Code, Codex, etc.) and is listed in the Claude plugin marketplace. The distribution architecture focuses on atomic updates, dependency preservation, and accessibility for users in the China region via `npmmirror`.

### Marketplace Integration
The skill is defined for the Claude plugin marketplace via `.claude-plugin/marketplace.json`. This manifest specifies the skill's location and metadata, allowing agent hosts to discover and load the `dashi-ppt` skill from the local filesystem [/.claude-plugin/marketplace.json:1-21]().

## 6.1 NPM Installer (install.mjs)

The `npm-dist/install.mjs` script is the entry point for users running `npx dashi-ppt-skill`. Its primary responsibility is to detect agent skill directories and perform an atomic installation or upgrade of the skill files.

### Key Mechanism: Atomic Staging
To prevent corrupted installations, the installer uses a "staging and swap" strategy. It creates a temporary staging directory [npm-dist/install.mjs:92-92](), copies the new skill files into it [npm-dist/install.mjs:106-106](), and then uses `renameSync` to atomically replace the old skill directory with the new one [npm-dist/install.mjs:112-113]().

### Dependency & Registry Management
*   **Registry Probing**: The installer detects if the user is using `npmmirror` via the `npm_config_registry` environment variable. If detected, it locks the configuration using a `PROBED_MARK` in the generated `.npmrc` [npm-dist/install.mjs:64-70]().
*   **Dependency Sentinel**: During upgrades, the installer compares the old and new `package-lock.json` [npm-dist/install.mjs:101-110](). If dependencies have changed, it deletes the `.package-lock.json` sentinel in `node_modules`, signaling the runtime to execute a fresh `npm install` [npm-dist/install.mjs:117-120]().

For details on directory detection and legacy migration, see **[NPM Installer (install.mjs)](#6.1)**.

**Installer Data Flow**

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Source** | `SKILL_SOURCE` | The `skill/` directory inside the npm package [npm-dist/install.mjs:21-21](). |
| **Registry Logic** | `resolveNpmrc` | Reconstructs `.npmrc` from templates or existing probes [npm-dist/install.mjs:64-70](). |
| **Atomic Swap** | `renameSync` | Swaps `staging` -> `dest` and `dest` -> `retired` [npm-dist/install.mjs:112-113](). |
| **Migration** | `legacyDir` | Handles renaming `dashiai-ppt` to `dashi-ppt` [npm-dist/install.mjs:78-88](). |

**Sources:**
* [npm-dist/install.mjs:21-128]()
* [npm-dist/README.md:5-6]()

---

## 6.2 Publish Pipeline (publish-npm-skill.mjs)

The `publish-npm-skill.mjs` script automates the creation and publication of the `dashi-ppt-skill` package to the npm registry. It ensures that the published artifact is strictly synchronized with the current repository state.

### Automated Staging
The script does not publish from the local development directory directly. Instead, it:
1.  Triggers a fresh sync of the skill tree to a temporary directory using `scripts/sync-skill.mjs` [npm-dist/publish-npm-skill.mjs:39-46]().
2.  Validates the existence of critical files like `SKILL.md`, `project/src`, and rendering scripts [npm-dist/publish-npm-skill.mjs:51-55]().
3.  Assembles a staging area containing the skill payload, the installer bin, and a generated `package.json` [npm-dist/publish-npm-skill.mjs:70-89]().

### Idempotency and Sync
The pipeline checks the npm registry to see if the current version is already published [npm-dist/publish-npm-skill.mjs:59-68](). After a successful publish, it explicitly triggers a sync request to `npmmirror` to ensure the package is immediately available in the China region [npm-dist/publish-npm-skill.mjs:113-118]().

For details on validation rules and staging assembly, see **[Publish Pipeline (publish-npm-skill.mjs)](#6.2)**.

**Publication Pipeline Mapping**

```mermaid
graph TD
    subgraph "Local Workspace"
        A["scripts/sync-skill.mjs"] --> B["Temporary SKILL_ROOT"]
    end

    subgraph "Staging Area (staging)"
        B --> C["/skill"]
        D["npm-dist/install.mjs"] --> E["/bin/install.mjs"]
        F["Generated package.json"]
    end

    subgraph "Distribution Registries"
        G["npm Registry"]
        H["npmmirror (China)"]
    end

    C & E & F --> I["npm publish"]
    I --> G
    G -- "PUT /syncs" --> H
```

**Sources:**
* [npm-dist/publish-npm-skill.mjs:9-122]()
* [npm-dist/README.md:6-6]()

---

### Summary of Distribution Entities

| Entity | Path / Identifier | Description |
| :--- | :--- | :--- |
| **NPM Package** | `dashi-ppt-skill` | The public package name [npm-dist/publish-npm-skill.mjs:16-16](). |
| **Skill Payload** | `/skill` | The actual skill logic installed into agent directories [npm-dist/install.mjs:21-21](). |
| **Installer Bin** | `bin/install.mjs` | The script executed by `npx` [npm-dist/publish-npm-skill.mjs:80-80](). |
| **Registry Probe** | `# dashi-registry-probed` | Marker used to remember user's registry preference [npm-dist/install.mjs:24-24](). |

**Sources:**
* [npm-dist/install.mjs:21-24]()
* [npm-dist/publish-npm-skill.mjs:16-80]()

---

