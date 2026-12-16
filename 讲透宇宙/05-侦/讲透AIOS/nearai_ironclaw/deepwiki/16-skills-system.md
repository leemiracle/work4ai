<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 16 Skills System · fetched 2026-11-16 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/deslop-reborn.md](.claude/commands/deslop-reborn.md)
- [.claude/commands/ship.md](.claude/commands/ship.md)
- [.claude/commands/trace.md](.claude/commands/trace.md)
- [.claude/commands/triage-prs.md](.claude/commands/triage-prs.md)
- [.claude/skills/ironclaw-reborn-architecture-review/SKILL.md](.claude/skills/ironclaw-reborn-architecture-review/SKILL.md)
- [.claude/skills/ironclaw-reborn-architecture-review/references/worked-examples.md](.claude/skills/ironclaw-reborn-architecture-review/references/worked-examples.md)
- [.claude/skills/ironclaw-reborn-orientation/SKILL.md](.claude/skills/ironclaw-reborn-orientation/SKILL.md)
- [.claude/skills/ironclaw-reborn-testing/SKILL.md](.claude/skills/ironclaw-reborn-testing/SKILL.md)
- [.claude/skills/ironclaw-reborn-testing/references/exemplar-tests.md](.claude/skills/ironclaw-reborn-testing/references/exemplar-tests.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.githooks/pre-push](.githooks/pre-push)
- [.sqlfluff](.sqlfluff)
- [crates/app/ironclaw_architecture_tests/tests/reborn_capability_dto_collapse_ratchet.rs](crates/app/ironclaw_architecture_tests/tests/reborn_capability_dto_collapse_ratchet.rs)
- [crates/app/ironclaw_architecture_tests/tests/reborn_composition_boundaries.rs](crates/app/ironclaw_architecture_tests/tests/reborn_composition_boundaries.rs)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/configuration-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-actions.test.ts](crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-actions.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-detail.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/user-detail.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/admin/components/users-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-components.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/provider-components.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/restart-banner.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/restart-banner.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-toolbar.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/tools-tab.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/settings-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/settings-page.tsx)
- [release-plz.toml](release-plz.toml)
- [scripts/ci/check-hermetic-env.sh](scripts/ci/check-hermetic-env.sh)
- [scripts/ci/check-include-str-paths.sh](scripts/ci/check-include-str-paths.sh)
- [scripts/ci/delta_lint.sh](scripts/ci/delta_lint.sh)
- [scripts/ci/quality_gate.sh](scripts/ci/quality_gate.sh)
- [scripts/ci/test-check-hermetic-env.sh](scripts/ci/test-check-hermetic-env.sh)
- [scripts/ci/test-check-include-str-paths.sh](scripts/ci/test-check-include-str-paths.sh)
- [scripts/ci/test-quality-gate-runner.sh](scripts/ci/test-quality-gate-runner.sh)
- [scripts/dev-setup.sh](scripts/dev-setup.sh)
- [skills/review-checklist/SKILL.md](skills/review-checklist/SKILL.md)

</details>



## Purpose and Scope

The Skills system provides **context-aware dynamic prompt augmentation** based on conversation relevance. Skills are `SKILL.md` files consisting of YAML frontmatter and a Markdown prompt body [crates/ironclaw_skills/src/lib.rs:3-5](). They extend the agent's behavior through prompt-level instructions, allowing for modular personas and domain-specific guidance without changing core application code [crates/ironclaw_skills/src/lib.rs:3-6]().

The system handles discovery from the filesystem, gating via environment requirements, deterministic scoring for relevance, trust-based authority attenuation, and context injection [crates/ironclaw_skills/src/lib.rs:39-48]().

---

## Architecture Overview

The skills system is split between the `ironclaw_skills` crate (core types, parsing, and management) and the `ironclaw_reborn_composition` crate (integration with the agent loop and context budgeting). In the **Engine v2** architecture, skill selection and scoring logic is moved to the Python orchestrator (`orchestrator/default.py`), while the Rust core handles the underlying registry, validation, and snapshotting [crates/ironclaw_skills/src/lib.rs:7-14]().

### Skills System Data Flow
Title: "Skill Lifecycle and Context Pipeline"
```mermaid
graph TB
    subgraph "Discovery [SkillManagementContext]"
        USER["/skills (User)"]
        SYS["/system/skills (System)"]
        INST["Installed (ClawHub)"]
        PARSER["parse_skill_md"]
    end
    
    subgraph "Gating [check_requirements]"
        BINS["Binary Check"]
        ENV["Env Var Check"]
        CONF["Config Check"]
    end
    
    subgraph "Snapshotting [SkillRunSnapshot]"
        TRUST["SkillTrustLevel"]
        VIS["SkillVisibility"]
        ACT["SkillActivationState"]
        DIGEST["SHA-256 Digest"]
    end
    
    subgraph "Context Injection [SkillContextService]"
        BUDGET["SkillContextBudget"]
        SNIP["LoopContextSnippet"]
        MODEL["LLM System Prompt"]
    end

    USER --> PARSER
    SYS --> PARSER
    INST --> PARSER
    PARSER --> BINS
    BINS --> ENV
    ENV --> CONF
    CONF -->|"InstalledSkillSnapshot"| TRUST
    TRUST --> VIS
    VIS --> ACT
    ACT --> DIGEST
    DIGEST --> BUDGET
    BUDGET --> SNIP
    SNIP --> MODEL
```
Sources: [crates/ironclaw_skills/src/management.rs:33-35](), [crates/ironclaw_skills/src/gating.rs:58-75](), [crates/ironclaw_first_party_extension_ports/src/skills.rs:8-20](), [crates/ironclaw_first_party_extension_ports/src/skills.rs:30-33]()

---

## Skill Definition and Parsing

Skills use the `SKILL.md` format. The `parse_skill_md` function extracts the `SkillManifest` from YAML frontmatter and the `prompt_content` from the Markdown body [crates/ironclaw_skills/src/parser.rs:59-59]().

### Manifest Structure
| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Validated identifier (alphanumeric, dots, hyphens) [crates/ironclaw_skills/src/validation.rs:8-14](). |
| `activation` | `ActivationCriteria` | Keywords, patterns, tags, and `auto_activate` toggle [crates/ironclaw_skills/src/types.rs:77-113](). |
| `requires` | `GatingRequirements` | Binaries, env vars, and config files needed for the skill to load [crates/ironclaw_skills/src/types.rs:171-185](). |
| `credentials` | `Vec<SkillCredentialSpec>` | Declarations for secrets (e.g., OAuth) to be injected [crates/ironclaw_skills/src/types.rs:160-160]().

### Gating Requirements
The `check_requirements` function validates that a skill's environment is ready [crates/ironclaw_skills/src/gating.rs:58-58]():
- **bins**: Checks if binaries exist on `PATH` using `which` or `where`.
- **env**: Checks if specific environment variables are set.
- **config**: Checks for the existence of configuration files.

Sources: [crates/ironclaw_skills/src/types.rs:145-164](), [crates/ironclaw_skills/src/validation.rs:8-14](), [crates/ironclaw_skills/src/gating.rs:58-75]()

---

## Discovery and Trust Model

The `SkillManagementContext` manages skills across system and user directories [crates/ironclaw_skills/src/management.rs:80-84]().

### Trust Levels
Trust determines what content the model receives and what tools the skill can access [crates/ironclaw_first_party_extension_ports/src/skills.rs:8-12]().
- **`SkillTrustLevel::Trusted`**: User-placed or workspace skills. The model sees the full prompt content after activation [crates/ironclaw_first_party_extension_ports/src/skills.rs:118-119]().
- **`SkillTrustLevel::Installed`**: Registry/external skills. Restricted to a "safe description" only; prompt content is withheld [crates/ironclaw_first_party_extension_ports/src/skills.rs:116-117]().

### Visibility and Activation
- **`SkillVisibility`**: Controls if the model is aware of the skill at all (`Visible`, `Hidden`, `Denied`) [crates/ironclaw_first_party_extension_ports/src/skills.rs:95-104]().
- **`SkillActivationState`**: Determines if a visible skill is just metadata (`Discoverable`) or full context (`Loaded`) [crates/ironclaw_first_party_extension_ports/src/skills.rs:137-142]().

Sources: [crates/ironclaw_first_party_extension_ports/src/skills.rs:95-151](), [crates/ironclaw_skills/src/management.rs:163-168]()

---

## Skill Management and Installation

The system supports installing skills from Markdown content or bundles containing extra files (e.g., icons, local tools) [crates/ironclaw_skills/src/management.rs:198-205]().

### Installation Process
1. **Validation**: Names and content are validated against size limits (max 2MB for prompts) [crates/ironclaw_skills/src/lib.rs:55]().
2. **Bundling**: `SkillInstallFile` allows accompanying files to be written to the skill directory [crates/ironclaw_skills/src/management.rs:202]().
3. **Persistence**: Skills are stored in `/skills/` (user) or `/system/skills/` (built-in) [crates/ironclaw_skills/src/management.rs:33-34]().
4. **Locking**: `SkillMutationLock` ensures atomic updates to the filesystem to prevent corruption during concurrent installs [crates/ironclaw_skills/src/management.rs:37-40]().

### Skill Catalog (ClawHub)
The `SkillCatalog` provides an interface to resolve and fetch skills from external registries by name or slug [crates/ironclaw_skills/src/catalog.rs:19-21]().

Sources: [crates/ironclaw_skills/src/management.rs:1-40](), [crates/ironclaw_skills/src/management/install_bundle.rs:23-31](), [crates/ironclaw_first_party_extensions/src/skills.rs:80-88]()

---

## Context Injection and Budgeting

The `SkillContextService` transforms a `SkillRunSnapshot` into model-visible snippets [crates/ironclaw_first_party_extension_ports/src/skills.rs:3-5]().

### Budgeting and Truncation
To prevent the system prompt from becoming oversized, the service enforces strict byte budgets [crates/ironclaw_first_party_extension_ports/src/skills.rs:161-166]():
- **`max_snippet_bytes`**: Maximum size for a single skill's prompt (Default: 20,000 bytes) [crates/ironclaw_first_party_extension_ports/src/skills.rs:175]().
- **`max_total_bytes`**: Aggregate limit for all skills in the run (Default: 60,000 bytes) [crates/ironclaw_first_party_extension_ports/src/skills.rs:177]().

### Fail-Closed Semantics
If trust data is missing, the snapshot version is inconsistent, or budgets are exceeded, the service returns a `SkillContextError` rather than providing partial or unsafe data [crates/ironclaw_first_party_extension_ports/src/skills.rs:21-27]().

Title: "Context Generation Logic"
```mermaid
graph LR
    SNAP["SkillRunSnapshot"]
    VER["VerifySHA256Version"]
    FILTER["FilterVisibility"]
    CONTENT["ContentSelection"]
    BUDGET["ApplyBudget"]
    SNIP["LoopContextSnippet"]

    SNAP --> VER
    VER --> FILTER
    FILTER --> CONTENT
    CONTENT --> BUDGET
    BUDGET --> SNIP
```
Sources: [crates/ironclaw_first_party_extension_ports/src/skills.rs:222-260](), [crates/ironclaw_first_party_extension_ports/src/skills.rs:270-279]()

---

## Agent-Callable Skill Tools

Agents can manage their own skills through conversation using built-in tools. The `builtin.skill_activate` capability allows the model to explicitly activate skills, injecting their full instructions into subsequent model requests [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:19-21]().

| Tool | Function |
|------|----------|
| `builtin.skill_activate` | Loads full instructions for one or more skills from the available-skills list [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:21](). |
| `builtin.skill_list` | Lists all currently installed skills and their metadata [crates/ironclaw_first_party_extensions/src/skills.rs:80-88](). |
| `builtin.skill_install` | Fetches and installs a skill from a URL or provided content [crates/ironclaw_first_party_extensions/src/skills.rs:80-88](). |
| `builtin.skill_remove` | Deletes a skill and its associated files from the filesystem [crates/ironclaw_first_party_extensions/src/skills.rs:80-88](). |
| `builtin.skill_search` | Searches the ClawHub catalog for new capabilities [crates/ironclaw_first_party_extensions/src/skills.rs:80-88](). |

### Skill Activation Flow
When `builtin.skill_activate` is called, the `SkillActivationHandler` processes the request:
1. **Parse Names**: Extracts skill names from the input, normalizing them to lowercase [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:64-67]().
2. **Activate Skills**: Calls `activate_skills_for_run` on the `ComposedSelectableSkillContextSource` to load the skill content [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:70-72]().
3. **Handle Errors**: Model-recoverable selection failures (e.g., too many skills, ambiguous names) are surfaced as tool errors, allowing the model to retry [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:76-84]().
4. **Record Result**: The activated skills are recorded as a capability result, including the count and names of activated skills [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:92-95]().

### Chain Installation
The `skill_install` tool supports recursive dependency resolution. If a skill's manifest includes `requires_skills`, the installer uses a BFS queue to install dependencies up to a `MAX_CHAIN_DEPS` limit (default 10) [crates/ironclaw_first_party_extensions/src/skills.rs:80-88]().

Sources: [crates/ironclaw_reborn_composition/src/runtime/local_dev/skill_activation.rs:19-118](), [crates/ironclaw_first_party_extensions/src/skills.rs:80-88](), [tests/integration/skill_activate.rs:32-80]()

---

## Skills UI and CLI Management

Operators can inspect and manage skills via the WebChat v2 Settings interface and the IronClaw CLI [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx:1-40]().

### Settings UI Integration
The Skills Tab (`SkillsTab`) within the settings view allows operators to:
- View all installed skills and their validation/gating status [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx:40-80]().
- Toggle skill activation or permissions [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx:81-120]().
- Search across skill catalogues or custom bundles [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx:121-160]().

### CLI Commands
Operators manage skills via subcommands:
- `ironclaw skills list`: Enumerates available local and system skills alongside their gating status.
- `ironclaw skills activate <name>`: Force-activates or provisions a skill in the default workspace context.
- `ironclaw skills deactivate <name>`: Disables a currently active skill.

Sources: [crates/product/ironclaw_webui/frontend/src/pages/settings/components/skills-tab.tsx:1-160]()

---

