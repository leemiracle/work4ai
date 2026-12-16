<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 7 Maintenance & Tooling · fetched 2026-11-19 -->

# Maintenance & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/qoder-hooks.json](hooks/qoder-hooks.json)
- [package.json](package.json)
- [scripts/check-rule-copies.js](scripts/check-rule-copies.js)
- [scripts/check-versions.js](scripts/check-versions.js)

</details>



This page documents the developer-facing tooling and infrastructure used to maintain Ponytail's repository integrity, version consistency, cross-platform rule distribution, testing, and clean uninstallation. Because Ponytail is distributed across numerous AI agent ecosystems and host platforms, automated scripts and strict CI checks prevent drift, broken manifests, or orphaned state files.

For details, see the child pages:
- [Rule Synchronization (check-rule-copies.js)](#7.1)
- [Test Suite & CI](#7.2)
- [Marketplace & Plugin Manifests + Version Guard](#7.3)
- [Uninstall Script (scripts/uninstall.js)](#7.4)
- [Branding Assets & Localization](#7.5)

---

## 7.1. Rule Synchronization (check-rule-copies.js)

Ponytail maintains consistency across disparate host platforms using a hub-and-spoke rule distribution model where `AGENTS.md` acts as the canonical source [scripts/check-rule-copies.js:15-16](). Host-specific copies (such as Cursor, Windsurf, Cline, Qoder, Copilot, and Kiro rule files) are validated by `scripts/check-rule-copies.js` to ensure they do not diverge [scripts/check-rule-copies.js:19-27]().

The sync checker performs automated frontmatter stripping and byte-level comparison against the canonical body [scripts/check-rule-copies.js:11-37](). Furthermore, it enforces load-bearing textual invariants in `skills/ponytail/SKILL.md` and `AGENTS.md` to guarantee that core behavioral mandates—such as naive heuristics, input validation at trust boundaries, and the test reflex—survive intact [scripts/check-rule-copies.js:44-69]().

For details, see **[Rule Synchronization (check-rule-copies.js)](#7.1)**.

**Sources:** [scripts/check-rule-copies.js:1-76]()

---

## 7.2. Test Suite & CI

Ponytail's test suite covers hook execution, state management, CLI commands, and cross-platform behavior. Orchestrated primarily via `npm test`, it invokes Node.js test runner instances across the root package, sub-packages like `pi-extension`, and MCP tools [package.json:37]().

### Code Entity Relationship: Test Orchestration
The following diagram bridges the test runner configuration to the spawned child processes and state verification logic.

**Title: Test Execution and Mocking Workflow**
```mermaid
graph TD
    subgraph "NPM Orchestration"
        package_json["package.json"] -- "runs" --> node_test_runner["node --test"]
        node_test_runner -- "executes" --> tests_files["tests/*.test.js"]
    end

    subgraph "Test Utilities"
        tests_files -- "invokes" --> spawn_sync_helper["spawnSync"]
        spawn_sync_helper -- "mocks" --> env_variables["process.env"]
    end

    subgraph "Runtime Scripts"
        env_variables -- "targets" --> ponytail_activate_js["ponytail-activate.js"]
        env_variables -- "targets" --> ponytail_mode_tracker_js["ponytail-mode-tracker.js"]
    end
```

For details on test harnesses, environment variable mocking, and GitHub Actions CI pipelines (`test.yml`, `publish.yml`), see **[Test Suite & CI](#7.2)**.

**Sources:** [package.json:37-39]()

---

## 7.3. Marketplace & Plugin Manifests + Version Guard

Ponytail ships across numerous agent hosts, requiring a comprehensive set of metadata and plugin manifests—including Claude Code, Codex, Devin, Copilot, Qoder, and Gemini extensions [scripts/check-versions.js:22-29](). To prevent version drift across these independent distribution channels, `scripts/check-versions.js` enforces that all version-bearing files share a single pinned semver and match release tags during CI builds [scripts/check-versions.js:2-12]().

### Code Entity Relationship: Manifest Version Verification
This diagram maps the version guard script to the various marketplace manifests distributed across the codebase.

**Title: Manifest-to-Version Guard Mapping**
```mermaid
graph LR
    subgraph "Validation Script"
        check_versions_js["check-versions.js"] -- "reads" --> VERSION_FILES["VERSION_FILES array"]
        check_versions_js -- "checks" --> GITHUB_REF_TYPE["GITHUB_REF_TYPE env"]
    end

    subgraph "Manifest Files"
        VERSION_FILES -- "includes" --> claude_plugin_json[".claude-plugin/plugin.json"]
        VERSION_FILES -- "includes" --> gemini_extension_json["gemini-extension.json"]
        VERSION_FILES -- "includes" --> root_package_json["package.json"]
    end

    subgraph "Verification Outcome"
        claude_plugin_json -- "must_match" --> pinned_semver["PINNED_SEMVER"]
        gemini_extension_json -- "must_match" --> pinned_semver
        root_package_json -- "must_match" --> pinned_semver
    end
```

For details on manifest formats, marketplace schema constraints, and the version-consistency guard, see **[Marketplace & Plugin Manifests + Version Guard](#7.3)**.

**Sources:** [scripts/check-versions.js:1-78](), [package.json:1-47]()

---

## 7.4. Uninstall Script (scripts/uninstall.js)

To provide a clean teardown experience for developers removing Ponytail, `scripts/uninstall.js` handles removal of persistent state files (`.ponytail-active`, `config.json`) and status line entries from host editor configurations [package.json:32](). The script is designed to be fully idempotent, safely stripping BOM headers, handling malformed JSON, and performing clean file deletions without throwing errors if files are already missing.

For details on the uninstall logic and its test coverage, see **[Uninstall Script (scripts/uninstall.js)](#7.4)**.

**Sources:** [package.json:32]()

---

## 7.5. Branding Assets & Localization

The repository includes a centralized `assets/` directory housing graphical brand elements, logos, icons, benchmark SVGs, and waitlist banners referenced by documentation and marketplace descriptions [package.json:34](). Additionally, Ponytail maintains localized README translations (such as Spanish and Korean) alongside standard open-source licensing and funding configurations to support global developer adoption.

For details on asset organization, localization workflows, and funding files, see **[Branding Assets & Localization](#7.5)**.

**Sources:** [package.json:34]()

---

