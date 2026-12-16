<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · extra page Skills & Skill Packages · fetched 2026-11-19 -->

# Skills & Skill Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/anti-spam-issues.yml](.github/workflows/anti-spam-issues.yml)
- [dashboard/src/api/modules/skillPackages.test.ts](dashboard/src/api/modules/skillPackages.test.ts)
- [dashboard/src/api/modules/skillPackages.ts](dashboard/src/api/modules/skillPackages.ts)
- [dashboard/src/api/types/skillPackage.ts](dashboard/src/api/types/skillPackage.ts)
- [dashboard/src/pages/Agent/Memory/VectorSearchConfig.tsx](dashboard/src/pages/Agent/Memory/VectorSearchConfig.tsx)
- [dashboard/src/pages/Agent/Memory/shared/deprecateAtom.tsx](dashboard/src/pages/Agent/Memory/shared/deprecateAtom.tsx)
- [dashboard/src/pages/Agent/Skills/components/InstalledSkillsTab.tsx](dashboard/src/pages/Agent/Skills/components/InstalledSkillsTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/PushSkillToPackageModal.tsx](dashboard/src/pages/Agent/Skills/components/PushSkillToPackageModal.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillCard.tsx](dashboard/src/pages/Agent/Skills/components/SkillCard.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillDrawer.test.ts](dashboard/src/pages/Agent/Skills/components/SkillDrawer.test.ts)
- [dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx](dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx](dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillImportModal.test.tsx](dashboard/src/pages/Agent/Skills/components/SkillImportModal.test.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillImportModal.tsx](dashboard/src/pages/Agent/Skills/components/SkillImportModal.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillPackagesTab.tsx](dashboard/src/pages/Agent/Skills/components/SkillPackagesTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts)
- [dashboard/src/pages/Agent/Skills/components/skillHubCache.ts](dashboard/src/pages/Agent/Skills/components/skillHubCache.ts)
- [dashboard/src/pages/Agent/Skills/index.module.less](dashboard/src/pages/Agent/Skills/index.module.less)
- [dashboard/src/pages/Agent/Skills/useSkills.ts](dashboard/src/pages/Agent/Skills/useSkills.ts)
- [dashboard/src/pages/SkillPackages/SkillsetFromHubDrawer.tsx](dashboard/src/pages/SkillPackages/SkillsetFromHubDrawer.tsx)
- [src/octop/api/routers/skill_packages.py](src/octop/api/routers/skill_packages.py)
- [src/octop/api/routers/skills.py](src/octop/api/routers/skills.py)
- [src/octop/i18n/domains/stream.py](src/octop/i18n/domains/stream.py)
- [src/octop/infra/agents/builtin_skills/__init__.py](src/octop/infra/agents/builtin_skills/__init__.py)
- [src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md](src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md)
- [src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py](src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py)
- [src/octop/infra/agents/experts/skillhub_market.py](src/octop/infra/agents/experts/skillhub_market.py)
- [src/octop/infra/backup/workspace_archive.py](src/octop/infra/backup/workspace_archive.py)
- [src/octop/infra/skills/skill_package_store.py](src/octop/infra/skills/skill_package_store.py)
- [src/octop/infra/skills/skill_packages.py](src/octop/infra/skills/skill_packages.py)
- [tests/integration/test_skill_packages_api.py](tests/integration/test_skill_packages_api.py)
- [tests/integration/test_skills_api.py](tests/integration/test_skills_api.py)
- [tests/integration/test_skills_hub.py](tests/integration/test_skills_hub.py)
- [tests/unit/agents/test_octop_builtin_skills.py](tests/unit/agents/test_octop_builtin_skills.py)
- [tests/unit/agents/test_skill_package_store.py](tests/unit/agents/test_skill_package_store.py)
- [tests/unit/agents/test_skill_packages.py](tests/unit/agents/test_skill_packages.py)
- [tests/unit/agents/test_skillhub_market.py](tests/unit/agents/test_skillhub_market.py)
- [tests/unit/backup/test_workspace_archive.py](tests/unit/backup/test_workspace_archive.py)
- [tests/unit/i18n/test_stream.py](tests/unit/i18n/test_stream.py)
- [tests/unit/test_skillhub_install_metadata.py](tests/unit/test_skillhub_install_metadata.py)
- [tests/unit/test_skills_hub_errors.py](tests/unit/test_skills_hub_errors.py)

</details>



This page covers the technical implementation of Octop's agent skill system, including the `SKILL.md` format specification, global and per-agent skill package storage (`SkillPackageStore`), ZIP import/parsing pipelines, built-in skill seeding (`_builtin_skills`), and the SkillHub remote marketplace integration flows.

---

## 1. Skill Format & Manifest Specification (`SKILL.md`)

Each skill in Octop resides in a dedicated directory under either the agent's workspace (`skills/<slug>/SKILL.md`) or the global package repository (`_builtin_skills/<slug>/SKILL.md`) [src/octop/api/routers/skills.py:80-184](). 

A skill file consists of a YAML frontmatter block followed by markdown instructions describing how and when the agent should invoke the skill [src/octop/api/routers/skills.py:110-133]().

```yaml
---
name: file-reader
description: Read and summarize text files
metadata:
  octop:
    emoji: 📄
    label:
      zh: PDF 阅读
      en: PDF Reader
    summary:
      zh: 阅读和处理 PDF
      en: Read and process PDFs
---
# File Reader
Use this skill when the user asks to read text files.
```

### Frontmatter Parsing and Presentation
The backend parses frontmatter using `_parse_frontmatter()`, supporting standard YAML delimiters (`---`) [src/octop/api/routers/skills.py:110-133]() and localizing presentation metadata via `apply_skill_presentation()` according to the request's `Accept-Language` header [src/octop/api/routers/skills.py:155-171](). 

The frontend counterpart (`SkillDrawer.tsx` / `parseSkillEmojiAndMetadata`) handles form state serialization and markdown construction [dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx:123-201]().

Sources:
- `src/octop/api/routers/skills.py`
- `tests/integration/test_skills_api.py`
- `dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx`

---

## 2. Skill Packages & `SkillPackageStore`

Global skill packages are managed centrally via `SkillPackageStore`, which persists skill package contents and archives below a host-local root directory [src/octop/infra/skills/skill_package_store.py:68-96]().

```
Natural Language Space          Code Entity Space (Data Flow)
──────────────────────          ─────────────────────────────
Global Skill Store         ===> `SkillPackageStore` (class)
                                 ├── `repo`: `SkillPackageRepo`
                                 └── `root`: `Path`
                                      ├── `create()` [src/octop/infra/skills/skill_package_store.py:75-93]()
                                      ├── `list_skill_summaries()` [src/octop/infra/skills/skill_package_store.py:98-154]()
                                      └── `write_skill()` [src/octop/infra/skills/skill_package_store.py:156-180]()
```

### Key Operations & Validations
- **Slug Validation**: `validate_skill_slug()` ensures package and skill slugs contain no path traversal sequences (`../`, absolute paths, null bytes) [src/octop/infra/skills/skill_packages.py:63-64]().
- **Size Enforcements**: `MAX_SKILL_BYTES` (default 64 MB) bounds total payload sizes during import or upload [tests/unit/agents/test_skill_packages.py:132-143]().
- **UTF-8 Resilience**: Manifest readers fall back to `repair_skill_manifest_file()` when encountering invalid encodings, flagging corrupted manifests gracefully [src/octop/infra/skills/skill_package_store.py:113-138]().

Sources:
- `src/octop/infra/skills/skill_package_store.py`
- `src/octop/infra/skills/skill_packages.py`
- `tests/unit/agents/test_skill_packages.py`

---

## 3. ZIP Import & Parsing Pipeline

Users can import custom skill packages or entire workspaces via ZIP archives. The frontend parser (`parseSkillZip`) and backend resolver (`resolve_skill_package`) handle normalization, structural validation, and wrapper stripping [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:83-86]().

```mermaid
graph TD
    A["User Uploads ZIP File"] --> B["parseSkillZip() JSZip Loader"]
    B --> C["isSkippedPath() / SKIP_MARKERS Filter"]
    C --> D["stripOuterWrapper() Wrapper Detection"]
    D --> E["Group Files by Top-Level Folder"]
    E --> F["Pass 2: Reattach Empty Directory Markers"]
    F --> G["ParsedZipSkill[] Array Output"]
    G --> H["POST /api/agents/{aid}/skills or Package Endpoint"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts`, `src/octop/infra/skills/skill_packages.py`, `tests/unit/backup/test_workspace_archive.py`*

### Parsing Steps
1. **Unzipping & Filtering**: `JSZip.loadAsync()` loads the binary blob while stripping macOS metadata (`__MACOSX/`, `.DS_Store`) and files exceeding 64 MB [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:87-95]().
2. **Wrapper Stripping**: `stripOuterWrapper()` detects single root folder wrappers that do not contain a direct `SKILL.md` and unwraps them so nested skill directories become top-level entries [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:61-81]().
3. **Empty Directory Preservation**: Folder entries ending with `/` without descendant files are preserved as empty directory markers (`ai/`, `scripts/`) so structural scaffolding survives roundtrips [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:138-166]().

Sources:
- `dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts`
- `src/octop/infra/skills/skill_packages.py`
- `tests/unit/backup/test_workspace_archive.py`

---

## 4. Built-in Skills & Seeding

Octop seeds a set of mandatory built-in skills into every newly provisioned agent workspace [src/octop/infra/agents/builtin_skills/__init__.py:1-47](). 

### Seeding Mechanism
- `sync_octop_builtin_skills()` inspects the bundled package resources under `octop.infra.agents.builtin_skills` [src/octop/infra/agents/builtin_skills/__init__.py:41-58]().
- It substitutes runtime path placeholders (`{{OCTOP_WORKSPACE}}`, `{{OCTOP_SKILLS}}`, `{{OCTOP_BUILTIN_SKILLS}}`) with agent-facing absolute or relative paths [src/octop/infra/agents/builtin_skills/__init__.py:59-78]().
- Superseded skills (such as legacy `install-skill`) are automatically purged [src/octop/infra/agents/builtin_skills/__init__.py:83-86]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Agent Workspace Seeding"]
    end

    subgraph "Code Entity Space"
      B["sync_octop_builtin_skills(workspace)"] --> C["resources.files(_PACKAGE)"]
      C --> D["_collect_files()"]
      D --> E["Token Replacement ({{OCTOP_WORKSPACE}}, etc.)"]
      E --> F["workspace.aupload_many()"]
    end

    A --> B

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `src/octop/infra/agents/builtin_skills/__init__.py`, `tests/unit/agents/test_octop_builtin_skills.py`*

Sources:
- `src/octop/infra/agents/builtin_skills/__init__.py`
- `tests/unit/agents/test_octop_builtin_skills.py`

---

## 5. SkillHub Marketplace & Installation Flows

The SkillHub marketplace allows users to browse, search, and install community skills directly into agents or global skill package stores [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:1-110]().

### UI Tabs & Ranking Types
The `SkillHubTab` component organizes discoveries into four ranking tabs fetched from upstream endpoints:
- `recommended`: Curated editorial recommendations [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `trending`: Rising community adoption [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `hot`: All-time download volume [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `newest`: Recently published packages [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()

### Installation Data Flow
When a user triggers an installation from the marketplace drawer:
1. The frontend invokes `skillHubInstallPath()` targeting the agent or package store [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:144-152]().
2. The backend downloads the skill package via `download_skillhub_package()` from `skillhub_market` [tests/integration/test_skills_hub.py:163-184]().
3. Presentation metadata (display names, localized labels, summaries, icon URLs) is persisted alongside the skill frontmatter [tests/integration/test_skills_hub.py:195-207]().

Sources:
- `dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx`
- `src/octop/infra/agents/experts/skillhub_market.py`
- `tests/integration/test_skills_hub.py`

---

