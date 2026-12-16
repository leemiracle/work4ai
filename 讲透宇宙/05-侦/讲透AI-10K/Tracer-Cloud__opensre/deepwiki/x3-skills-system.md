<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · extra page Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/skills-sync.yml](.github/workflows/skills-sync.yml)
- [config/constants/github.py](config/constants/github.py)
- [config/constants/skill_prerequisites.py](config/constants/skill_prerequisites.py)
- [config/constants/skill_success.py](config/constants/skill_success.py)
- [core/agent_harness/prompts/skills/AGENTS.md](core/agent_harness/prompts/skills/AGENTS.md)
- [core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md](core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md)
- [core/agent_harness/prompts/skills/analyzing-local-repositories/SKILL.md](core/agent_harness/prompts/skills/analyzing-local-repositories/SKILL.md)
- [core/agent_harness/prompts/skills/analyzing-local-repositories/test_local_repositories_workflow.py](core/agent_harness/prompts/skills/analyzing-local-repositories/test_local_repositories_workflow.py)
- [core/agent_harness/prompts/skills/content/body.py](core/agent_harness/prompts/skills/content/body.py)
- [core/agent_harness/prompts/skills/fixing-github-merge-conflicts/SKILL.md](core/agent_harness/prompts/skills/fixing-github-merge-conflicts/SKILL.md)
- [core/agent_harness/prompts/skills/fixing-github-merge-conflicts/test_merge_conflicts_workflow.py](core/agent_harness/prompts/skills/fixing-github-merge-conflicts/test_merge_conflicts_workflow.py)
- [core/agent_harness/prompts/skills/snapshot/release_store.py](core/agent_harness/prompts/skills/snapshot/release_store.py)
- [core/agent_harness/spi/skill_releases.py](core/agent_harness/spi/skill_releases.py)
- [core/agent_harness/turns/action_menu_end.py](core/agent_harness/turns/action_menu_end.py)
- [core/tool_framework/skill_guidance.py](core/tool_framework/skill_guidance.py)
- [infrastructure/skills_registry/publish.py](infrastructure/skills_registry/publish.py)
- [infrastructure/skills_registry/puller.py](infrastructure/skills_registry/puller.py)
- [infrastructure/skills_registry/telemetry.py](infrastructure/skills_registry/telemetry.py)
- [infrastructure/terminal/spinner_frames.py](infrastructure/terminal/spinner_frames.py)
- [integrations/account_integrations.py](integrations/account_integrations.py)
- [integrations/github/tools/ci_health_scan/tool.py](integrations/github/tools/ci_health_scan/tool.py)
- [integrations/slack/verifier.py](integrations/slack/verifier.py)
- [surfaces/cli/commands/skills.py](surfaces/cli/commands/skills.py)
- [tests/cli/test_ask_progress.py](tests/cli/test_ask_progress.py)
- [tests/core/agent/orchestration/test_menu_turn_end.py](tests/core/agent/orchestration/test_menu_turn_end.py)
- [tests/core/agent/orchestration/test_skill_view_tool.py](tests/core/agent/orchestration/test_skill_view_tool.py)
- [tests/core/agent/test_tool_registry.py](tests/core/agent/test_tool_registry.py)
- [tests/core/agent_harness/prompts/test_skill_prerequisites.py](tests/core/agent_harness/prompts/test_skill_prerequisites.py)
- [tests/core/agent_harness/prompts/test_skill_success_criteria.py](tests/core/agent_harness/prompts/test_skill_success_criteria.py)
- [tests/core/tool_framework/test_skill_guidance.py](tests/core/tool_framework/test_skill_guidance.py)
- [tests/infrastructure/skills_registry/test_publish.py](tests/infrastructure/skills_registry/test_publish.py)
- [tests/infrastructure/skills_registry/test_puller.py](tests/infrastructure/skills_registry/test_puller.py)
- [tests/infrastructure/terminal/test_spinner_frames.py](tests/infrastructure/terminal/test_spinner_frames.py)
- [tests/integrations/slack/test_verifier.py](tests/integrations/slack/test_verifier.py)
- [tests/integrations/test_account_integrations.py](tests/integrations/test_account_integrations.py)
- [tests/interactive_shell/command_registry/test_setup_resume.py](tests/interactive_shell/command_registry/test_setup_resume.py)
- [tests/tools/interactive_shell/test_skill_entry.py](tests/tools/interactive_shell/test_skill_entry.py)
- [tests/tools/test_github_ci_health_scan.py](tests/tools/test_github_ci_health_scan.py)
- [tests/tools/test_registry.py](tests/tools/test_registry.py)
- [tests/tools/test_registry_skill_guidance.py](tests/tools/test_registry_skill_guidance.py)
- [tools/interactive_shell/actions/skill_entry.py](tools/interactive_shell/actions/skill_entry.py)
- [tools/interactive_shell/actions/skill_prerequisite_gate.py](tools/interactive_shell/actions/skill_prerequisite_gate.py)
- [tools/interactive_shell/actions/skill_view.py](tools/interactive_shell/actions/skill_view.py)
- [tools/registry.py](tools/registry.py)
- [tools/registry_skill_guidance.py](tools/registry_skill_guidance.py)

</details>



## Purpose and Scope
The Skills System in OpenSRE bridges high-level, human-authored natural language workflows (`SKILL.md` files) with the runtime agent harness, tool registry, and interactive shell execution surfaces. Skills provide structured, multi-step operating instructions for agents handling complex operational tasks (such as CI repair, incident investigation, or repository analysis). This page details the SKILL.md authoring contract, directory layout, action tools (`skill_view` and `skill_entry`), runtime prerequisite gates, success criteria tracking, declarative tool guidance attachment, and the cryptographic registry publish/pull pipeline.

Sources: `core/agent_harness/prompts/skills/AGENTS.md:1-53`, `core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-74` [core/agent_harness/prompts/skills/AGENTS.md:1-53]()

---

## 1. Directory Layout & SKILL.md Authoring Conventions

OpenSRE enforces a strict separation between human-owned instruction prose and execution logic. Every `SKILL.md` file in the tree is strictly human-owned; agents are prohibited from creating, editing, renaming, or deleting them (`[core/agent_harness/prompts/skills/AGENTS.md:3-15]()`). 

### Catalog and Storage Structure
Skills reside in structured directories under the prompts and skills package. Runtime catalog discovery, schema validation, and names are managed in `catalog/`, while Markdown resolution, body/reference loading, and index rendering reside in `content/` (`[core/agent_harness/prompts/skills/AGENTS.md:46-52]()`). The active catalog snapshot (`SkillCatalogSnapshot`) is loaded once per operation from one of three prioritized sources (`[core/agent_harness/prompts/skills/AGENTS.md:58-68]()`):
1. `OPENSRE_SKILLS_DIR` (exclusive local directory override).
2. The newest verified local release stored under `~/.opensre/skills/` that declares a matching `SKILLS_API_VERSION` and verifies successfully.
3. The bundled static tree.

### Frontmatter Schema
Every skill card requires a YAML frontmatter block adhering to the schema defined in `catalog/schema.py` (`[core/agent_harness/prompts/skills/AGENTS.md:105-134]`, `[core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-22]()`).

| Field | Contract & Description |
| --- | --- |
| `name` | Required stable lowercase kebab-case identifier; unique across cards (`[core/agent_harness/prompts/skills/AGENTS.md:115]()`). |
| `description` | Required nonempty discovery text stating behavior and activation conditions (`[core/agent_harness/prompts/skills/AGENTS.md:116]()`). |
| `metadata` | Required block containing `owner`, `last_changed_by`, `last_changed_at`, `version`, `usecases`, and `requires` (`[core/agent_harness/prompts/skills/AGENTS.md:123-125]()`). |
| `getting_started`, `demo_order` | Optional pair for interactive UI demo menus: nonempty demo label and positive integer order (`[core/agent_harness/prompts/skills/AGENTS.md:118]()`). |
| `includes` | Optional local Markdown files appended as shared instructions (`[core/agent_harness/prompts/skills/AGENTS.md:119]()`). |
| `recurring` | Optional boolean (`false` default); enables the recurring-skill cron runner (`[core/agent_harness/prompts/skills/AGENTS.md:120]()`). |
| `script_tools` | Optional pointer to `references/script-tools.md` declaring stdlib-only helper scripts (`[core/agent_harness/prompts/skills/AGENTS.md:121]()`). |

Sources: `core/agent_harness/prompts/skills/AGENTS.md:1-134`, `core/agent_harness/prompts/skills/_template/SKILL_TEMPLATE.md:1-74` [core/agent_harness/prompts/skills/AGENTS.md:1-134]()

---

## 2. Action Tools: `skill_view` & `skill_entry`

The agent interacts with skills dynamically during execution turns using action tools defined in the interactive shell layer.

### Natural Language to Code Execution Bridge
The following diagram illustrates how natural language skill requests from user or model prompts resolve to code entities like `skill_view_tool`, `execute_skill_view_tool`, and `enter_skill`.

```mermaid
graph TD
    A["UserPromptOrModelTurn"] --> B["skill_view_tool"]
    B --> C["run_skill_view"]
    C --> D["execute_skill_view_tool"]
    D --> E{"ReferenceSpecified?"}
    E -- "Yes" --> F["_view_skill_reference"]
    E -- "No" --> G["enter_skill"]
    G --> H["SessionActiveSkillUpdate"]
    G --> I["QueueEntryMenuOrPrerequisites"]

    classDef default stroke:#000,fill:none;
```
Sources: `tools/interactive_shell/actions/skill_view.py:46-95`, `tools/interactive_shell/actions/skill_entry.py:40-50` [tools/interactive_shell/actions/skill_view.py:46-95]()

### Implementation of `skill_view`
The `skill_view_tool` is a read-only `RegisteredTool` (`[tools/interactive_shell/actions/skill_view.py:97-135]()`) that loads the full body of an action-agent skill by name from the skills index. 
- **Reference Loading:** If the `reference` argument is supplied (e.g., `references/metrics.md`), `_view_skill_reference` loads the target reference file directly without re-entering the skill or resetting active session scopes (`[tools/interactive_shell/actions/skill_view.py:22-43]()`).
- **Guidance Fallback:** If a skill name matches tool-attached guidance rather than a standalone markdown card, `_already_loaded_guidance` returns the associated tool descriptions (`[tools/interactive_shell/actions/skill_view.py:70-83]()`).

### Skill Entry and Menu Queuing
When `enter_skill` executes (`[tools/interactive_shell/actions/skill_entry.py()`]), it establishes the session's `active_skill`, evaluates prerequisite gates, and queues the skill's entry menu or demo selection list through `ask_user_choice` (`[tests/tools/interactive_shell/test_skill_entry.py:117-138]()`).

Sources: `tools/interactive_shell/actions/skill_view.py:1-139`, `tools/interactive_shell/actions/skill_entry.py:1-50`, `tests/tools/interactive_shell/test_skill_entry.py:1-187` [tools/interactive_shell/actions/skill_view.py:1-138]()

---

## 3. Prerequisite Gates & Success Criteria

Before a gated skill begins execution, the host checks that necessary integrations and credentials are active.

### Prerequisite Validation
`SKILL_PREREQUISITES` maps skill names to required `SkillPrerequisite` checks (`[config/constants/skill_prerequisites.py:30-65]()`). For example:
- `ANALYZING_GITHUB_CI_PERFORMANCE_SKILL_NAME` requires `GITHUB_REST_TOKEN_CHECK` (`[config/constants/skill_prerequisites.py:59]()`).
- `CONNECTING_SLACK_SKILL_NAME` requires `SLACK_CONNECTED_CHECK` (`[config/constants/skill_prerequisites.py:62]()`).

If a credential or integration is missing, the host intercepts execution, halts the skill workflow, and presents an interactive setup menu (`PREREQUISITE_MENU_TITLE`) offering options to configure the service locally, link via the OpenSRE app, or select a fallback skill (`[config/constants/skill_prerequisites.py:68-116]()`).

### Success Criteria Tracking
Every skill maintains verifiable success criteria defined in `SUCCESS_CRITERIA` (`[config/constants/skill_success.py:10-76]()`). Each criterion points to an observable tool return value or reply fact enclosed in backticks. The host appends these criteria to the agent prompt context via `success_section(name)` so the agent can evaluate whether its workflow objectives have been met (`[config/constants/skill_success.py:79-86]()`).

Sources: `config/constants/skill_prerequisites.py:1-158`, `config/constants/skill_success.py:1-87` [config/constants/skill_prerequisites.py:1-158]()

---

## 4. Declarative Tool Skill Guidance Attachment

Skills are not only loaded on-demand via `skill_view`; they can also attach declarative workflow guidance directly to registered tools.

### Guidance Loading and Formatting
The module `core/tool_framework/skill_guidance.py` parses and validates explicit `SKILL.md` files that declare a `tools:` list (`[core/tool_framework/skill_guidance.py:35-108]()`).
- `load_tool_skill_guidance` reads frontmatter, validates tool name references against the active tool catalog, and produces `SkillGuidance` objects (`[core/tool_framework/skill_guidance.py:55-108]()`).
- `format_tool_skill_guidance` wraps the content inside an XML-escaped `<tool_guidance>` block (`[core/tool_framework/skill_guidance.py:111-133]()`).

### Registry Integration Flow
The following diagram details how tool skill guidance flows from raw `SKILL.md` files through `load_tool_skill_guidance` and `apply_skill_guidance` into `_load_registry_snapshot`.

```mermaid
graph TD
    A["RawSKILLMarkdownFiles"] --> B["load_tool_skill_guidance"]
    B --> C["SkillGuidanceDataclass"]
    C --> D["apply_skill_guidance"]
    D --> E["_with_skill_guidance"]
    E --> F["_load_registry_snapshot"]
    F --> G["RegisteredToolWithWorkflowGuidance"]

    classDef default stroke:#000,fill:none;
```
Sources: `core/tool_framework/skill_guidance.py:55-108`, `tools/registry_skill_guidance.py:80-125`, `tools/registry.py:70-113` [core/tool_framework/skill_guidance.py:55-108]()

`apply_skill_guidance` iterates over discovered guidance files, checks budget limits (`_MAX_TOOL_SKILL_GUIDANCE_CHARS`), appends success criteria sections, and appends the instructions directly to matching tool descriptions (`[tools/registry_skill_guidance.py:80-125]()`).

Sources: `core/tool_framework/skill_guidance.py:1-134`, `tools/registry_skill_guidance.py:1-126`, `tools/registry.py:70-125`, `tests/core/tool_framework/test_skill_guidance.py:1-48` [core/tool_framework/skill_guidance.py:1-134]()

---

## 5. Skills Registry Publish / Pull Pipeline

To update agent instructions across distributed installations without shipping monolithic binary releases, OpenSRE utilizes a signed remote registry architecture (`[core/agent_harness/prompts/skills/AGENTS.md:76-91]()`).

- **Publishing (`opensre skills push`):** Transmits skill packages whose `metadata.version` exceeds the live release to the OpenSRE app, which signs an immutable release archive (`[core/agent_harness/prompts/skills/AGENTS.md:76-79]()`).
- **Background Pulling:** Host instances pull updates into `~/.opensre/skills/` in the background every five minutes via `infrastructure/skills_registry/` (`[core/agent_harness/prompts/skills/AGENTS.md:80-81]()`).
- **Cryptographic Verification:** Client binaries verify ECDSA P-256 signatures against `SKILLS_RELEASE_PUBLIC_KEYS` defined in `config/constants/skills.py` before accepting any skill release snapshot (`[core/agent_harness/prompts/skills/AGENTS.md:82-86]()`).

Sources: `core/agent_harness/prompts/skills/AGENTS.md:76-91` [core/agent_harness/prompts/skills/AGENTS.md:76-91]()

---

