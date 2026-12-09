<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 6 Auditing, Hooks, and Agent Skills · fetched 2026-11-28 -->

# Auditing, Hooks, and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/audit_dir.py](service/scripts/audit_dir.py)
- [service/scripts/audit_lib.py](service/scripts/audit_lib.py)
- [service/scripts/check_staged.py](service/scripts/check_staged.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [tests/test_unscanned_file_accounting.py](tests/test_unscanned_file_accounting.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how `watermarks-remover` integrates into developer environments and automated agent workflows. The integration framework spans three core pillars: recursive repository and website audit pipelines, deterministic Git pre-commit hooks and agent write hooks, and cross-platform agent skills with editor integrations. 

Because this is a parent page, deep technical implementation details are delegated to its child pages:
- For repository and website scanning mechanics, see [Audit Pipeline (audit_lib, audit_dir, audit_website)](#6.1).
- For pre-commit gates and post-tool-use hooks, see [Git Hooks and Agent Write Hooks](#6.2).
- For skill manifests, installation targets, and editor setups, see [Agent Skills and Editor Integrations](#6.3).

Sources: [README.md:1-132](), [service/scripts/audit_lib.py:1-43]()

---

## 6.1 Audit Pipeline

The auditing subsystem provides batch inspection capabilities across directory trees and web properties. It normalizes text, images, AV containers, and structured documents into unified audit records [service/scripts/audit_lib.py:38-156](). 

Key components include multi-threaded directory traversal (`audit_dir.py`), unread/unrecognized file accounting [tests/test_unscanned_file_accounting.py:1-114](), and compliance reporting in human-readable, JSON, and OASIS SARIF 2.1.0 formats [service/scripts/audit_dir.py:58-165]().

For details, see [Audit Pipeline (audit_lib, audit_dir, audit_website)](#6.1).

### Diagram: Audit Pipeline Dataflow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    "DirectoryTree" -->|[service/scripts/audit_dir.py:40]| "walk_files"
    "walk_files" -->|[service/scripts/audit_lib.py:38]| "scan_file"
    "scan_file" -->|"classify"| "format_dispatch.py:classify"
    "scan_file" -->|"text"| "text_unicode.py:inspect_text"
    "scan_file" -->|"image"| "image_meta.py:inspect_image"
    "scan_file" -->|"container"| "container_meta.py:inspect_container"
    "scan_file" -->|"aggregate"| "audit_lib.py:aggregate"
    "aggregate" -->|"summary"| "SARIF/JSON/Human"
```
Sources: [service/scripts/audit_dir.py:40-125](), [service/scripts/audit_lib.py:38-182]()

---

## 6.2 Git Hooks and Agent Write Hooks

To prevent provenance marks from entering version control or persisting after agent executions, the codebase provides deterministic hooks. The pre-commit integration (`check_staged.py`) inspects staged files and fails commits if actionable marks are detected [service/scripts/check_staged.py:27-81](). 

Similarly, agent write hooks intercept post-tool-use writing events (`hook_written_file.py`) to either check or clean files autonomously.

For details, see [Git Hooks and Agent Write Hooks](#6.2).

---

## 6.3 Agent Skills and Editor Integrations

The agent skill ecosystem allows coding assistants (such as Claude Code, Cursor, and Cowork environments) to invoke the watermark removal service via thin HTTP wrappers. The deployment script `install_skill.py` packages and installs these skills into target-specific configuration directories [README.md:32-58]().

For details, see [Agent Skills and Editor Integrations](#6.3).

### Diagram: Agent & Pre-Commit Enforcement Architecture

```mermaid
graph TD
    "AgentOrCommit" -->|"StagedFiles"| "service/scripts/check_staged.py:27"
    "AgentOrCommit" -->|"WrittenFile"| "service/scripts/hook_written_file.py"
    "check_staged.py" -->|"audit_lib.py:scan_file"| "ActionableCheck["is_actionable()"]"
    "hook_written_file.py" -->|"CleanOrCheck"| "service/scripts/clean_file.py"
    "SkillClient" -->|"HTTP POST /inspect|clean"| "service/scripts/server.py"
```
Sources: [service/scripts/check_staged.py:27-54](), [README.md:68-96]()

---

