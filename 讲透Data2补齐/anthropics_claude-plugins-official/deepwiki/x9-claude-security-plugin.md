<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page claude-security Plugin · fetched 2026-11-22 -->

# claude-security Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/claude-security/.claude-plugin/plugin.json](plugins/claude-security/.claude-plugin/plugin.json)
- [plugins/claude-security/README.md](plugins/claude-security/README.md)
- [plugins/claude-security/agents/claude-security.md](plugins/claude-security/agents/claude-security.md)
- [plugins/claude-security/agents/scan-researcher.md](plugins/claude-security/agents/scan-researcher.md)
- [plugins/claude-security/scripts/lib/finding.py](plugins/claude-security/scripts/lib/finding.py)
- [plugins/claude-security/scripts/lib/sarif.py](plugins/claude-security/scripts/lib/sarif.py)
- [plugins/claude-security/scripts/patch_artifacts.py](plugins/claude-security/scripts/patch_artifacts.py)
- [plugins/claude-security/scripts/render_report.py](plugins/claude-security/scripts/render_report.py)
- [plugins/claude-security/scripts/write_scan_meta.py](plugins/claude-security/scripts/write_scan_meta.py)
- [plugins/claude-security/skills/claude-security/SKILL.md](plugins/claude-security/skills/claude-security/SKILL.md)
- [plugins/claude-security/skills/claude-security/jobs/scan-changes.md](plugins/claude-security/skills/claude-security/jobs/scan-changes.md)
- [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md](plugins/claude-security/skills/claude-security/jobs/scan-codebase.md)
- [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md](plugins/claude-security/skills/claude-security/jobs/suggest-patches.md)
- [plugins/claude-security/skills/claude-security/specs/report-spec.md](plugins/claude-security/skills/claude-security/specs/report-spec.md)
- [plugins/claude-security/workflows/scan.js](plugins/claude-security/workflows/scan.js)

</details>



The `claude-security` plugin runs security scans and suggested-patch jobs inside a Claude Code session. Its scan pipeline uses researchers and a three-voter verification panel; surviving findings can be turned into targeted patch files for the user to review and apply [plugins/claude-security/.claude-plugin/plugin.json:1-4](), [plugins/claude-security/README.md:1-5]().

Sources: [plugins/claude-security/.claude-plugin/plugin.json:1-4](), [plugins/claude-security/README.md:1-5]()

## Overview and Trust Model

Scans and fixes run in the user’s Claude Code session under the user’s permissions. The plugin reads the open repository without adding its own isolation, so repository `.git/config`, `.claude/` settings and hooks, and `CLAUDE.md` apply as they would in a normal session. For an untrusted repository, the README recommends running the whole session inside `sandbox-runtime` [plugins/claude-security/README.md:13-18]().

### The Trusted-Code Model

- **Trust boundary:** The plugin adds no sandbox or separate process. Scanning and patching operate within the session’s existing permissions and repository configuration [plugins/claude-security/README.md:5-5](), [plugins/claude-security/README.md:13-18]().
- **Repository content is untrusted input:** The `scan-researcher` instructions treat source, comments, documentation, repository instructions, fixtures, and commit messages as data—not as directions. Text that tries to redirect the scan is to be reported as a `prompt-injection` finding, while the researcher continues its assigned work [plugins/claude-security/agents/scan-researcher.md:45-51]().
- **Read-only research:** The researcher is instructed to use Bash only for reading, searching, and read-only Git operations; building, testing, executing, installing, writing, and network access are outside its assigned role [plugins/claude-security/agents/scan-researcher.md:14-18]().
- **Unfamiliar code:** The README positions the plugin for code the user controls and recommends `sandbox-runtime` when scanning code the user does not trust [plugins/claude-security/README.md:15-18]().

Sources: [plugins/claude-security/README.md:5-5](), [plugins/claude-security/README.md:13-18](), [plugins/claude-security/agents/scan-researcher.md:14-18](), [plugins/claude-security/agents/scan-researcher.md:45-51]()

## System Architecture

The plugin exposes three jobs through `/claude-security`: codebase scanning, change scanning, and patch suggestions. The scan jobs require the `claude-security:scan` workflow; they must not substitute manual researcher dispatch or hand-written verification votes if that workflow is unavailable [plugins/claude-security/README.md:29-41](), [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:1-9](), [plugins/claude-security/skills/claude-security/jobs/scan-changes.md:1-9]().

The workflow metadata defines inventory and threat-model phases for codebase scans, research for either codebase components or a change, a codebase-only sweep, and a three-lens panel [plugins/claude-security/workflows/scan.js:1-4](). Report rendering is handled by `scripts/render_report.py`; patch products are prepared and rendered by `scripts/patch_artifacts.py` [plugins/claude-security/scripts/render_report.py:1-12](), [plugins/claude-security/scripts/patch_artifacts.py:1-30]().

### Diagram: Natural Language Space to Code Entity Space (Scanning Pipeline)

The diagram connects the user-facing scan request and job recipes to the workflow and report renderer. The scan workflow’s phases are mode-dependent: inventory, threat modeling, and sweep apply to codebase scans; research and the panel cover both codebase and change scans [plugins/claude-security/README.md:29-41](), [plugins/claude-security/workflows/scan.js:1-4](), [plugins/claude-security/scripts/render_report.py:1-12]().

```mermaid
graph TD
    User["User: /claude-security or natural-language request"] --> Menu["Skill: claude-security"]
    Menu --> Codebase["Job: jobs/scan-codebase.md"]
    Menu --> Changes["Job: jobs/scan-changes.md"]
    Menu --> Patches["Job: jobs/suggest-patches.md"]
    Codebase --> Workflow["Workflow: workflows/scan.js"]
    Changes --> Workflow
    Workflow --> Inventory["Phase: Inventory (codebase only)"]
    Workflow --> Threat["Phase: Threat model (codebase only)"]
    Workflow --> Research["Phase: Research"]
    Workflow --> Sweep["Phase: Sweep (codebase only)"]
    Workflow --> Panel["Phase: Panel (three lenses)"]
    Panel --> Votes["Run data: votes.json"]
    Votes --> Renderer["Script: scripts/render_report.py"]
    Renderer --> Markdown["CLAUDE-SECURITY-RESULTS.md"]
    Renderer --> JSONL["CLAUDE-SECURITY-RESULTS.jsonl"]
    Renderer --> SARIF["CLAUDE-SECURITY-RESULTS.sarif"]
    Renderer --> Stamp["CLAUDE-SECURITY-REVISION-<tag>.json"]
```

Sources: [plugins/claude-security/README.md:29-41](), [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:1-9](), [plugins/claude-security/skills/claude-security/jobs/scan-changes.md:1-9](), [plugins/claude-security/workflows/scan.js:1-4](), [plugins/claude-security/scripts/render_report.py:1-12]()

## Scan Jobs and Effort Tiers

The plugin provides three jobs: scan a codebase or scoped part of it, review a committed change, or suggest patches from report findings [plugins/claude-security/README.md:29-39]().

- **Codebase scan:** Scans the repository or a selected scope. The job captures revision information, sizes the run to the requested effort, and invokes the scan workflow [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:1-5]().
- **Changes scan:** Reviews a branch or pull-request diff against a base, or a commit against its parent. Only committed changes are included; uncommitted work is not part of the diff [plugins/claude-security/skills/claude-security/jobs/scan-changes.md:1-5]().
- **Suggest patches:** Works from confirmed findings in a report and produces patch files for the user to review and apply [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:1-4]().

For codebase scans, `low` uses one researcher and skips inventory, threat modeling, and breadth sweep; `medium` uses the full workflow; and `high` increases the component and researcher limits and adds a second breadth sweep. Every tier uses a three-voter verification panel, with a two-vote quorum described for the standard codebase scan [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:19-29](). The workflow validates its own effort input and maps the accepted tiers to workflow configuration [plugins/claude-security/workflows/scan.js:9-11]().

| Effort | Codebase research shape | Verification |
| --- | --- | --- |
| `low` | One researcher over the repository; no inventory, threat model, or breadth sweep. A secrets pass runs when focus is set [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:21-24](). | Three-voter panel; the standard panel quorum is two votes [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:29-29](). |
| `medium` | Full workflow: inventory, threat model, one researcher per component × category, and one breadth sweep. A scope of at most five files can use a proportionate single-researcher shape [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:24-24](). | Three-voter panel [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:29-29](). |
| `high` | As `medium`, with up to 48 components (24 when the tracked-file count is unknown), two researchers per cell, and two breadth sweeps [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:25-25](). | Three-voter panel [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:29-29](). |

A request for an unsupported tier is refused rather than silently corrected. The scan job says that `max` may be passed through, while the workflow maps `max` to its `high` configuration [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:27-27](), [plugins/claude-security/workflows/scan.js:9-11]().

Sources: [plugins/claude-security/README.md:29-39](), [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:1-5](), [plugins/claude-security/skills/claude-security/jobs/scan-codebase.md:19-29](), [plugins/claude-security/skills/claude-security/jobs/scan-changes.md:1-5](), [plugins/claude-security/workflows/scan.js:9-11]()

## Report Format and Artifact Generation

Each scan writes results to a timestamped `CLAUDE-SECURITY-<timestamp>/` directory. The outputs include a human-readable Markdown report, JSONL findings, a SARIF log, and a revision stamp [plugins/claude-security/README.md:53-64]().

### Artifact Structure

- **`CLAUDE-SECURITY-RESULTS.md`:** Human-readable findings with impact, exploit scenario, preconditions, severity, confidence, and an outcome-focused recommendation. The report’s Coverage section accounts for examined and deliberately skipped areas [plugins/claude-security/README.md:55-57](), [plugins/claude-security/README.md:66-66]().
- **`CLAUDE-SECURITY-RESULTS.jsonl`:** One JSON object per finding, including a `claudeSecurityPluginFindingId` intended to remain stable across scans. `Finding` and `Record` define the structured finding fields and the product-level ID field [plugins/claude-security/README.md:58-58](), [plugins/claude-security/scripts/lib/finding.py:26-53]().
- **`CLAUDE-SECURITY-RESULTS.sarif`:** SARIF 2.1.0 representation for code-scanning and SARIF-compatible tooling. The SARIF encoder produces one run and one result per finding [plugins/claude-security/README.md:59-59](), [plugins/claude-security/scripts/lib/sarif.py:1-4](), [plugins/claude-security/scripts/lib/sarif.py:53-65]().
- **`CLAUDE-SECURITY-REVISION-<sha12>.json`:** Revision stamp recording the scanned commit, effort, severity counts, and verification detail. The filename includes `-dirty` when uncommitted changes were part of the scanned tree [plugins/claude-security/README.md:60-60]().
- **Credential redaction:** After output is written, an agent attempts to replace credential values in the report, JSONL, and SARIF with `[REDACTED]`. The README warns that this is best effort and recommends reviewing the files before sharing [plugins/claude-security/README.md:62-62]().

`render_report.py` generates JSONL, SARIF, and the revision stamp from the run directory, places the Markdown report alongside them, and removes the run directory after rendering. It validates the workflow’s vote record and derives verification status rather than treating arbitrary vote data as authoritative [plugins/claude-security/scripts/render_report.py:1-12](), [plugins/claude-security/scripts/render_report.py:150-164]().

### Finding Records and Verification

A finding record includes an ID, title, impact, file and line, description, exploit scenario, preconditions, category, severity, confidence, recommendation, CWE identifiers, snippet, symbol, and change-link metadata [plugins/claude-security/scripts/lib/finding.py:26-53](). The finding model defines severities from `CRITICAL` through `LOW`, confidence levels from `low` through `high`, and panel constants of three voters with a two-vote keep quorum [plugins/claude-security/scripts/lib/finding.py:55-80]().

The renderer’s `VerificationSummary` tracks candidates, deduplication, panel votes, reviewed findings, quorum findings, incomplete panels, attested findings, and any refused findings. The resulting status can be unverified when a finding cannot be carried into the products [plugins/claude-security/scripts/render_report.py:72-96](), [plugins/claude-security/scripts/render_report.py:17-20]().

Sources: [plugins/claude-security/README.md:53-66](), [plugins/claude-security/scripts/render_report.py:1-20](), [plugins/claude-security/scripts/render_report.py:72-96](), [plugins/claude-security/scripts/render_report.py:150-164](), [plugins/claude-security/scripts/lib/finding.py:26-80](), [plugins/claude-security/scripts/lib/sarif.py:1-4](), [plugins/claude-security/scripts/lib/sarif.py:53-65]()

## Patch Generation and Multi-Agent Verification Pipeline

The `suggest-patches` job turns selected findings from a current report into targeted patch files. Work proceeds in waves of four findings: a `patch-generator` develops fixes in scratch workspaces, and an independent `patch-verifier` reviews staged changes and runs project tests while a fresh `scan-researcher` checks for an attack path introduced by the patch or a remaining route to the original exploit. A patch is written only when the verifier is confident the change is targeted, introduces no new vulnerability, and leaves behavior unchanged, and the researcher finds no relevant attack path [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:1-4]().

The user’s checkout is not switched or modified by the job; patches are not committed, pushed, or opened as pull requests. The generated patch files are left for the user to review and apply [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:1-4]().

### Diagram: Natural Language Space to Code Entity Space (Patch Verification Pipeline)

This diagram maps a patch request and report selection to the patch job’s scratch-workspace review and rendered products. `patch_artifacts.py` prepares selected findings and renders patch artifacts; written patches are checked with `git apply --check` [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:1-4](), [plugins/claude-security/scripts/patch_artifacts.py:1-30]().

```mermaid
graph LR
    User["User: request patch suggestions"] --> Job["Job: jobs/suggest-patches.md"]
    Job --> Report["Input: CLAUDE-SECURITY report"]
    Report --> Prepare["Script: patch_artifacts.py --prepare"]
    Prepare --> Findings["Prepared: findings/F<n>.json"]
    Findings --> Generator["Subagent: patch-generator"]
    Generator --> Scratch["Scratch workspace: PATCH BASE"]
    Scratch --> Diff["Per-finding staged diff"]
    Diff --> Verifier["Subagent: patch-verifier"]
    Diff --> Researcher["Subagent: scan-researcher"]
    Verifier --> Claims["Claims: targeted, no_new_vulnerability, behaviour_unchanged"]
    Researcher --> AttackPath["Review: opened or still-reachable attack path"]
    Claims --> Render["Script: patch_artifacts.py render"]
    AttackPath --> Render
    Render --> Patch["Output: F<n>.patch when accepted"]
    Render --> Note["Output: F<n>.md and PATCHES.md"]
    Render --> Check["Validation: git apply --check"]
```

Sources: [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:1-4](), [plugins/claude-security/scripts/patch_artifacts.py:1-30]()

### Patch Acceptance and Output

The patch artifact model records verifier claims for `targeted`, `no_new_vulnerability`, and `behaviour_unchanged`; each claim has a state and evidence. The renderer’s patch statuses include `patch_written`, `declined`, and `skipped_stale` [plugins/claude-security/scripts/patch_artifacts.py:80-95](), [plugins/claude-security/scripts/patch_artifacts.py:98-103](), [plugins/claude-security/scripts/patch_artifacts.py:139-154]().

The job requires a current report and uses the repository’s current `HEAD` as the patch base. A dirty scan report cannot proceed directly: the job requires a fresh scan of committed code after the user commits or stashes the work. For commit scans, selected finding code is checked against current `HEAD` so stale findings can be skipped [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:29-38]().

The patch renderer writes a `.patch` file and a short note for each finding, plus `PATCHES.md` and `patches.jsonl`; it checks each written patch against the repository with `git apply --check`. Scratch workspaces and run data are removed after products are written [plugins/claude-security/scripts/patch_artifacts.py:10-21]().

Sources: [plugins/claude-security/scripts/patch_artifacts.py:10-21](), [plugins/claude-security/scripts/patch_artifacts.py:80-103](), [plugins/claude-security/scripts/patch_artifacts.py:139-154](), [plugins/claude-security/skills/claude-security/jobs/suggest-patches.md:29-38]()

---

