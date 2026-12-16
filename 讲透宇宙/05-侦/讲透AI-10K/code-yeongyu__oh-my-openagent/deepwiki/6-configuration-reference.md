<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 6 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-cn.md](README.zh-cn.md)
- [assets/oh-my-opencode.schema.json](assets/oh-my-opencode.schema.json)
- [assets/omo.schema.json](assets/omo.schema.json)
- [changes/unreleased/10852.md](changes/unreleased/10852.md)
- [docs/examples/coding-focused.jsonc](docs/examples/coding-focused.jsonc)
- [docs/examples/default.jsonc](docs/examples/default.jsonc)
- [docs/examples/planning-focused.jsonc](docs/examples/planning-focused.jsonc)
- [docs/guide/agent-model-matching.md](docs/guide/agent-model-matching.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/orchestration.md](docs/guide/orchestration.md)
- [docs/guide/overview.md](docs/guide/overview.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/features.md](docs/reference/features.md)
- [docs/reference/omo-json.md](docs/reference/omo-json.md)
- [packages/omo-config-core/AGENTS.md](packages/omo-config-core/AGENTS.md)
- [packages/omo-config-core/src/schema/config-schema.test.ts](packages/omo-config-core/src/schema/config-schema.test.ts)
- [packages/omo-config-core/src/schema/config.ts](packages/omo-config-core/src/schema/config.ts)
- [packages/omo-config-core/src/schema/git-master.test.ts](packages/omo-config-core/src/schema/git-master.test.ts)
- [packages/omo-config-core/src/schema/git-master.ts](packages/omo-config-core/src/schema/git-master.ts)
- [packages/omo-config-core/src/schema/index.ts](packages/omo-config-core/src/schema/index.ts)
- [packages/omo-config-core/src/schema/model-profile.ts](packages/omo-config-core/src/schema/model-profile.ts)
- [packages/omo-config-core/src/schema/provenance.test.ts](packages/omo-config-core/src/schema/provenance.test.ts)
- [packages/omo-config-core/src/schema/provenance.ts](packages/omo-config-core/src/schema/provenance.ts)
- [packages/omo-senpi/scripts/qa/git-master-attribution-e2e.mjs](packages/omo-senpi/scripts/qa/git-master-attribution-e2e.mjs)
- [packages/omo-senpi/src/components/git-master/directive.ts](packages/omo-senpi/src/components/git-master/directive.ts)
- [packages/omo-senpi/src/components/git-master/git-env-prefix-parity.test.ts](packages/omo-senpi/src/components/git-master/git-env-prefix-parity.test.ts)
- [packages/omo-senpi/src/components/git-master/index.test.ts](packages/omo-senpi/src/components/git-master/index.test.ts)
- [packages/omo-senpi/src/components/git-master/index.ts](packages/omo-senpi/src/components/git-master/index.ts)
- [packages/omo-senpi/src/components/git-master/skill-content.ts](packages/omo-senpi/src/components/git-master/skill-content.ts)
- [packages/omo-senpi/src/components/task/task-skill-loader.test.ts](packages/omo-senpi/src/components/task/task-skill-loader.test.ts)
- [packages/omo-senpi/src/components/task/task-skill-loader.ts](packages/omo-senpi/src/components/task/task-skill-loader.ts)
- [script/build-schema-document.ts](script/build-schema-document.ts)
- [script/build-schema.test.ts](script/build-schema.test.ts)
- [script/build-schema.ts](script/build-schema.ts)
- [script/script-typecheck.test.ts](script/script-typecheck.test.ts)

</details>



## Purpose and scope

`omo.jsonc` is the unified configuration surface for OmO’s harnesses. This page summarizes where configuration lives, how JSONC is validated and resolved, and how harness blocks, profiles, and the models catalog fit together. The child pages cover individual settings in detail. [docs/reference/configuration.md:1-5]()

Sources: [docs/reference/configuration.md:1-5]()

---

## Configuration file locations and resolution

The user configuration is stored at `~/.omo/omo.jsonc`, with `omo.json` accepted as a fallback basename. Project configuration is read from `.omo/omo.jsonc` or `.omo/omo.json` in the working directory and its ancestors. Ancestors are merged before nearer directories, so a closer project file overrides farther project files and the user layer. [docs/reference/configuration.md:45-50]()

Layers merge from lowest to highest precedence. Plain objects merge recursively; arrays and scalar values replace lower-layer values. Symlinked project config directories and files are skipped as load sources. For the full resolution and safety rules, see [Harness Blocks and Profiles](#6.5). [docs/reference/omo-json.md:7-25]()

### Diagram: Configuration layers and loader entities

```mermaid
---
title: "Configuration Layers and Loader Entities"
---
graph TD
  User["~/.omo/omo.jsonc"] --> Paths["resolveOmoConfigPaths"]
  Ancestor["Ancestor .omo/omo.jsonc"] --> Paths
  Project["Nearest .omo/omo.jsonc"] --> Paths
  Paths --> Loader["omo-config-core loader"]
  Loader --> Merge["loader/merge.ts"]
  Merge --> Resolved["Merged configuration"]
```

Sources: [docs/reference/configuration.md:45-50](), [docs/reference/omo-json.md:7-25]()

---

## JSONC format and schema validation

Configuration files accept JSONC: line and block comments, and trailing commas. The optional `$schema` key supports editor schema integration; the generated schema artifact is `assets/omo.schema.json`. [docs/reference/configuration.md:89-103](), [docs/reference/omo-json.md:29-36]()

Validation is designed to preserve valid settings when an individual value is malformed: invalid subtrees and unknown keys are reported through diagnostics while valid siblings remain available. The final merged configuration is validated as well. See [Disabling Features](#6.3) and the relevant child pages for the settings themselves. [docs/reference/omo-json.md:20-27]()

### Diagram: User-authored JSONC to schema-backed configuration

```mermaid
---
title: "JSONC Validation Path"
---
flowchart LR
  User["User-edited omo.jsonc"] --> Loader["packages/omo-config-core/src/loader/loader.ts"]
  Schema["OmoConfigSchema"] --> Loader
  Loader --> Diagnostics["Validation diagnostics"]
  Loader --> Config["Resolved config"]
  Artifact["assets/omo.schema.json"] --> Editor["Editor schema support"]
```

Sources: [docs/reference/configuration.md:89-103](), [docs/reference/omo-json.md:20-36]()

---

## Harness blocks, profiles, and models catalog

After file layers merge, the active harness resolves its configuration in four stages: shared base keys, the harness block, the active profile, and that profile’s harness block. Defaults are applied after those layers. Supported blocks include `[opencode]`, `[native]`, and `[codex]`; `[senpi]` is accepted as a legacy spelling for `[native]`. [docs/reference/configuration.md:52-61](), [docs/reference/omo-json.md:39-48]()

Profiles are optional overlays under `profiles.<name>`. Activation checks `OMO_PROFILE`, then `OCX_PROFILE`, then an `OPENCODE_CONFIG_DIR` path ending in `profiles/<name>`. The top-level `models` catalog provides named model entries that agents and categories can reference; use-site tuning takes precedence over catalog defaults. For details, see [Harness Blocks and Profiles](#6.5), [Agent Configuration](#6.1), and [Category Configuration](#6.2). [docs/reference/configuration.md:63-76]()

### Diagram: Configuration concepts mapped to resolver entities

```mermaid
---
title: "Harness and Profile Resolution"
---
flowchart TD
  Base["Shared base keys"] --> Resolution["packages/omo-config-core/src/loader/resolution.ts"]
  Harness["[opencode] / [native] / [codex]"] --> Resolution
  Profile["profiles.<name>"] --> Resolution
  ProfileHarness["profiles.<name>.[harness]"] --> Resolution
  Catalog["models record"] --> ModelRef["Agent or category model reference"]
  Resolution --> HarnessView["Resolved harness view"]
  ModelRef --> CatalogEntry["Catalog model and reasoning defaults"]
```

Sources: [docs/reference/configuration.md:52-76](), [docs/reference/omo-json.md:39-59]()

---

## Legacy configuration migration

The migration engine imports supported legacy configuration files into the unified configuration. Legacy OpenCode-family files and `~/.omo/config.jsonc` are migration inputs, not runtime configuration sources; migration runs when a current harness starts and can also run during installation or through the CLI. [docs/reference/configuration.md:3](), [docs/reference/configuration.md:105-111]()

For migration behavior and the settings covered by each child topic, see [Harness Blocks and Profiles](#6.5). [docs/reference/configuration.md:105-111]()

Sources: [docs/reference/configuration.md:3](), [docs/reference/configuration.md:105-111]()

---

## Related child pages

| Child page | Coverage |
|---|---|
| [Agent Configuration](#6.1) | Agent overrides, model and variant settings, temperature, permissions, modes, and reasoning. |
| [Category Configuration](#6.2) | User-defined categories, model settings, reasoning effort, and inheritance. |
| [Disabling Features](#6.3) | `disabled_hooks`, `disabled_skills`, `disabled_mcps`, `disabled_commands`, `disabled_tools`, and `disabled_providers`. |
| [MCP Configuration](#6.4) | Built-in, Claude Code, and skill-embedded MCPs; options and OAuth. |
| [Harness Blocks and Profiles](#6.5) | Harness blocks, profile activation, models catalog, resolution order, and migration. |
| [Experimental Features](#6.6) | Experimental configuration flags and behavior. |
| [OpenClaw Integration](#6.7) | OpenClaw webhook and notification gateway configuration. |

The unified file and its layer/profile resolution are described in the reference documentation; the schema also includes feature-disable keys such as `disabled_mcps`, `disabled_skills`, `disabled_hooks`, `disabled_commands`, `disabled_tools`, and `disabled_providers`. [docs/reference/configuration.md:45-76](), [assets/oh-my-openagent.schema.json:32-82]()

Sources: [docs/reference/configuration.md:45-76](), [assets/oh-my-openagent.schema.json:32-82]()

---

