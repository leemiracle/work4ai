<!-- source: DeepWiki mcp.deepwiki.com · repo googleworkspace/cli · page 5 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/generate-skills.yml](.github/workflows/generate-skills.yml)
- [.github/workflows/publish-skills.yml](.github/workflows/publish-skills.yml)
- [crates/google-workspace-cli/registry/personas.toml](crates/google-workspace-cli/registry/personas.toml)
- [crates/google-workspace-cli/registry/recipes.toml](crates/google-workspace-cli/registry/recipes.toml)
- [crates/google-workspace-cli/src/generate_skills.rs](crates/google-workspace-cli/src/generate_skills.rs)
- [crates/google-workspace-cli/src/helpers/modelarmor.rs](crates/google-workspace-cli/src/helpers/modelarmor.rs)
- [crates/google-workspace-cli/templates/modelarmor/jailbreak.json](crates/google-workspace-cli/templates/modelarmor/jailbreak.json)

</details>



This page covers the full lifecycle of `SKILL.md` files in the `gws` repository: how they are generated from Google Discovery Documents and registry TOML files, how CI enforces that committed files stay current, and how they are published to ClawHub.

For how to *install* or *use* skills in an agent context, see the AI Agent Integration page ([AI Agent Integration](#3)) and the Skills usage page ([Skills](#3.1)). For the detailed internals of `src/generate_skills.rs`, see Skill Generation ([Skill Generation](#5.1)). For the publication workflow mechanics, see Skill Publication ([Skill Publication](#5.2)).

---

## Overview

`SKILL.md` files are structured Markdown documents consumed by AI agents. Each file describes one unit of capability — a Google Workspace service, a helper command, an agent persona, or a multi-step recipe — in a format that OpenClaw-compatible agents (Gemini CLI, Claude Desktop, VS Code, etc.) can load at runtime.

The files live under `skills/` in the repository, organized one-skill-per-directory:

```
skills/
  gws-shared/SKILL.md       # Global auth, flags, security rules
  gws-drive/SKILL.md        # Drive API resource reference
  gws-drive-upload/SKILL.md # +upload helper
  gws-gmail/SKILL.md
  persona-executive-assistant/SKILL.md
  recipe-label-and-archive-emails/SKILL.md
  ...
```

Every file is **generated, not hand-authored**. The source of truth is the Google Discovery Service (for API structure) and `registry/personas.toml` / `registry/recipes.toml` (for higher-level skills).

---

## Skill Categories

| Category | Name prefix | Source data | Example |
|----------|-------------|-------------|---------|
| Service | `gws-<alias>` | Discovery Document per service | `gws-drive/SKILL.md` |
| Helper | `gws-<alias>-<short>` | `clap` metadata from `helpers/` | `gws-drive-upload/SKILL.md` |
| Shared | `gws-shared` | Hardcoded template in `src/generate_skills.rs` | `gws-shared/SKILL.md` |
| Persona | `persona-<name>` | `registry/personas.toml` | `persona-exec-assistant/SKILL.md` |
| Recipe | `recipe-<name>` | `registry/recipes.toml` | `recipe-label-and-archive-emails/SKILL.md` |

Sources: [crates/google-workspace-cli/src/generate_skills.rs:104-107](), [crates/google-workspace-cli/src/generate_skills.rs:172-183](), [crates/google-workspace-cli/src/generate_skills.rs:27-28]()

---

## Architecture: Data Flow

**Diagram: Skills generation data flow (code entity view)**

```mermaid
flowchart TD
    subgraph "Inputs"
        Discovery["discovery::fetch_discovery_document()"]
        PersonasTOML["registry/personas.toml\n(PERSONAS_TOML const)"]
        RecipesTOML["registry/recipes.toml\n(RECIPES_TOML const)"]
        ServicesTable["services::SERVICES\n(static ServiceEntry slice)"]
    end

    subgraph "crates/google-workspace-cli/src/generate_skills.rs"
        Entry["handle_generate_skills()"]
        SharedGen["generate_shared_skill()"]
        ServiceRender["render_service_skill()"]
        HelperRender["render_helper_skill()"]
        PersonaRender["render_persona_skill()"]
        RecipeRender["render_recipe_skill()"]
        WriteSkill["write_skill()"]
    end

    subgraph "Outputs"
        SkillDirs["skills/gws-*/SKILL.md"]
        DocsIndex["docs/skills.md"]
    end

    Discovery --> Entry
    PersonasTOML --> Entry
    RecipesTOML --> Entry
    ServicesTable --> Entry

    Entry --> SharedGen
    Entry --> ServiceRender
    Entry --> HelperRender
    Entry --> PersonaRender
    Entry --> RecipeRender

    SharedGen --> WriteSkill
    ServiceRender --> WriteSkill
    HelperRender --> WriteSkill
    PersonaRender --> WriteSkill
    RecipeRender --> WriteSkill

    WriteSkill --> SkillDirs
    WriteSkill --> DocsIndex
```

Sources: [crates/google-workspace-cli/src/generate_skills.rs:81-203]()

---

## SKILL.md File Structure

Every generated file shares a common shape:

**Diagram: SKILL.md anatomy**

```mermaid
block-beta
    columns 1
    A["YAML frontmatter\n(name, version, description, openclaw metadata)"]
    B["Title and prerequisite notice\n(link to gws-shared)"]
    C["Content body\n(varies by category — see table below)"]
    D["Footer cross-references"]
```

The frontmatter fields that the OpenClaw protocol reads:

| Field | Value |
|-------|-------|
| `name` | Skill identifier, e.g. `gws-drive` |
| `version` | Always `1.0.0` (auto-generated) |
| `description` | Formatted and truncated description |
| `metadata.openclaw.category` | `productivity`, `security`, `persona`, or `recipe` |
| `metadata.openclaw.requires.bins` | `["gws"]` |
| `metadata.openclaw.requires.skills` | List of dependency skill names |

Sources: [crates/google-workspace-cli/src/generate_skills.rs:41-72]()

---

## Body Content by Category

### Service Skills (`render_service_skill`)

Generated by iterating `services::SERVICES`, fetching the Discovery Document via `discovery::fetch_discovery_document`, and building the CLI tree with `commands::build_cli`. The rendered sections include helper commands (starting with `+`) and resource-level methods. Specific methods like `delete` or `emptyTrash` are excluded via `BLOCKED_METHODS`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:32-39](), [crates/google-workspace-cli/src/generate_skills.rs:104-170]()

### Helper Skills (`render_helper_skill`)

One file per `+command` registered by a service's `Helper` implementation. These include specialized tools like `+triage` for Gmail or `+upload` for Drive. The skills include usage, flags, and examples extracted from `clap` metadata.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:172-202]()

### Shared Skill (`generate_shared_skill`)

A single hardcoded template covering authentication, global flags, CLI syntax reference, and security rules. Every other skill's prerequisite notice points back to this file.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:90-94]()

### Persona Skills (`render_persona_skill`)

Deserialized from `registry/personas.toml` (embedded as `PERSONAS_TOML`). Each `PersonaEntry` defines specific instructions and workflows (e.g., `+standup-report`) for roles like `exec-assistant` or `project-manager`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:27](), [crates/google-workspace-cli/registry/personas.toml:1-13]()

### Recipe Skills (`render_recipe_skill`)

Deserialized from `registry/recipes.toml` (embedded as `RECIPES_TOML`). Each `RecipeEntry` contains a sequence of steps to achieve a goal, such as `label-and-archive-emails` or `draft-email-from-doc`.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:28](), [crates/google-workspace-cli/registry/recipes.toml:1-11]()

---

## Generation Command

The entry point is the `generate-skills` subcommand:

```bash
cargo run -- generate-skills [--output-dir <DIR>]
```

`handle_generate_skills` validates the output path via `validate_safe_output_dir` to prevent path traversal.

Sources: [crates/google-workspace-cli/src/generate_skills.rs:81-85]()

---

## Workflow Lifecycle

**Diagram: Three-workflow pipeline (file and workflow names as code entities)**

```mermaid
sequenceDiagram
    participant Schedule as "hourly cron"
    participant GenWF as "generate-skills.yml"
    participant CIWF as "ci.yml (skills job)"
    participant PubWF as "publish-skills.yml"
    participant GWSBin as "cargo run -- generate-skills"
    participant Repo as "skills/** + docs/skills.md"
    participant ClawHub as "clawhub sync --root skills"

    Schedule ->> GenWF: trigger (hourly)
    GenWF ->> GWSBin: run
    GWSBin ->> Repo: write SKILL.md files
    GenWF ->> GenWF: git diff skills/ docs/skills.md
    alt "drift detected"
        GenWF ->> Repo: open PR (chore/sync-skills)\nwith .changeset/sync-skills.md
    end

    Note over CIWF: Runs on every PR and push to main
    CIWF ->> GWSBin: cargo run -- generate-skills
    CIWF ->> CIWF: git diff --exit-code skills/
    alt "drift detected"
        CIWF -->> CIWF: fail job
    end

    Note over PubWF: Runs hourly + on push/PR touching skills/**
    PubWF ->> PubWF: clawhub login --token CLAWHUB_TOKEN
    alt "pull_request"
        PubWF ->> ClawHub: clawhub sync --root skills --all --dry-run
    else "push or schedule"
        PubWF ->> ClawHub: clawhub sync --root skills --all
    end
```

Sources: [.github/workflows/generate-skills.yml:15-105](), [.github/workflows/publish-skills.yml:1-56]()

---

## CI Drift Check and Publication

The `generate-skills.yml` workflow runs hourly to detect if Google Discovery API specs have changed. If drift is found, it automatically opens a PR with a changeset. 

Publication to ClawHub is handled by `publish-skills.yml`, which uses `clawhub sync` to push the generated `skills/` directory. It includes a dry-run mode for PRs and a concurrency group to prevent parallel publish conflicts.

Sources: [.github/workflows/generate-skills.yml:71-105](), [.github/workflows/publish-skills.yml:18-20](), [.github/workflows/publish-skills.yml:49-56]()

For details, see [Skill Generation](#5.1) and [Skill Publication](#5.2).

---

