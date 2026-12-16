<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 7 Documentation and Project Knowledge Base · fetched 2026-11-19 -->

# Documentation and Project Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archives/106-template-management/README.md](docs/archives/106-template-management/README.md)
- [docs/archives/106-template-management/event-propagation-fix.md](docs/archives/106-template-management/event-propagation-fix.md)
- [docs/archives/106-template-management/troubleshooting.md](docs/archives/106-template-management/troubleshooting.md)
- [docs/archives/112-desktop-ipc-fixes/README.md](docs/archives/112-desktop-ipc-fixes/README.md)
- [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md](docs/archives/112-desktop-ipc-fixes/language-switch-fix.md)
- [docs/archives/123-advanced-features-implementation/README.md](docs/archives/123-advanced-features-implementation/README.md)
- [docs/archives/123-advanced-features-implementation/experience.md](docs/archives/123-advanced-features-implementation/experience.md)
- [docs/archives/123-advanced-features-implementation/implementation.md](docs/archives/123-advanced-features-implementation/implementation.md)
- [docs/archives/README.md](docs/archives/README.md)
- [docs/developer/general-experience.md](docs/developer/general-experience.md)
- [docs/developer/todo.md](docs/developer/todo.md)
- [mkdocs/docs/en/basic/data.md](mkdocs/docs/en/basic/data.md)
- [mkdocs/docs/en/basic/favorites.md](mkdocs/docs/en/basic/favorites.md)
- [mkdocs/docs/en/basic/prompt-garden.md](mkdocs/docs/en/basic/prompt-garden.md)
- [mkdocs/docs/en/index.md](mkdocs/docs/en/index.md)
- [mkdocs/docs/zh/basic/data.md](mkdocs/docs/zh/basic/data.md)
- [mkdocs/docs/zh/basic/favorites.md](mkdocs/docs/zh/basic/favorites.md)
- [mkdocs/docs/zh/basic/prompt-garden.md](mkdocs/docs/zh/basic/prompt-garden.md)
- [mkdocs/docs/zh/index.md](mkdocs/docs/zh/index.md)
- [mkdocs/mkdocs-dev.yml](mkdocs/mkdocs-dev.yml)
- [mkdocs/mkdocs-zh.yml](mkdocs/mkdocs-zh.yml)
- [mkdocs/mkdocs.yml](mkdocs/mkdocs.yml)
- [mkdocs/overrides/partials/header.html](mkdocs/overrides/partials/header.html)
- [mkdocs/requirements.txt](mkdocs/requirements.txt)

</details>



This parent page provides a high-level overview of the `docs/` directory and project knowledge base for the Prompt Optimizer repository. The documentation ecosystem encompasses structured technical guides, numbered architecture decision archives, workspace design notes, a bilingual user documentation site built with `mkdocs`, and a standalone marketing landing page.

For detailed information, please refer to the child pages:
- [Architecture Decision Archives](#7.1) — Summarize `docs/archives/` numbered refactor records (IPC fixes, template management, session stores) and maintenance rules.
- [User Documentation Site (mkdocs) and Marketing Site](#7.2) — Document the `docs/` tree content organization, bilingual configuration (`mkdocs/mkdocs.yml`), and auxiliary features.

Sources: [docs/archives/README.md:1-17](), [docs/developer/general-experience.md:1-6](), [mkdocs/mkdocs.yml:1-22]()

---

## Documentation Ecosystem Overview

The project documentation is organized by target audience and function, separating end-user manuals, developer guides, project management artifacts, and historical refactor archives. 

```mermaid
graph TD
    Root["docs/ Documentation Root"] --> User["user/ User Manuals & Deployment"]
    Root --> Dev["developer/ Technical & Architecture Guides"]
    Root --> Pro["project/ PRD & Status Tracking"]
    Root --> Arc["archives/ Numbered Refactor Records"]
    Root --> Wks["workspace/ Temporary Notes & Experiments"]
    
    Arc --> Arc101["101-singleton-refactor/"]
    Arc --> Arc102["102-web-architecture-refactor/"]
    Arc --> Arc103["103-desktop-architecture/"]
    Arc --> Arc106["106-template-management/"]
    Arc --> Arc112["112-desktop-ipc-fixes/"]
    Arc --> Arc123["123-advanced-features-implementation/"]
    Dev --> GenExp["general-experience.md"]
    Dev --> Todo["todo.md"]
```
*Diagram: Documentation Tree and Knowledge Base Organization linking repository paths to architectural records*

Sources: [docs/archives/README.md:19-74](), [docs/developer/general-experience.md:1-18](), [docs/developer/todo.md:1-147]()

---

## 7.1 Architecture Decision Archives

The `docs/archives/` directory preserves historical refactor records, design documents, troubleshooting guides, and lessons learned during the evolution of the prompt optimizer codebase. Each functional series is tracked using a sequential numbering system starting from `101`, ensuring that architectural decisions and migration contexts remain traceable even if specific features or patterns are subsequently updated [docs/archives/README.md:1-17]().

The archives are categorized into architecture refactoring, feature development, system optimization, and problem fixes. Each archived record contains a `README.md` for an overview and auxiliary files like `plan.md`, `design.md`, `implementation.md`, `experience.md`, and `troubleshooting.md` [docs/archives/README.md:75-85](). For instance, `112-desktop-ipc-fixes/` details solutions for asynchronous IPC call serialization bugs [docs/archives/112-desktop-ipc-fixes/README.md:9-12](), [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md:3-14](). `106-template-management/` addresses event propagation chains across components like `TemplateManager` and `PromptPanelUI` [docs/archives/106-template-management/event-propagation-fix.md:21-47]().

For detailed analysis of historical refactor records, IPC serialization fixes, and governance rules, see [Architecture Decision Archives](#7.1).

Sources: [docs/archives/README.md:1-147](), [docs/archives/112-desktop-ipc-fixes/README.md:1-31](), [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md:3-70](), [docs/archives/106-template-management/event-propagation-fix.md:21-47](), [docs/developer/general-experience.md:9-18]()

---

## 7.2 User Documentation Site (mkdocs) and Marketing Site

The repository maintains public-facing web presences alongside core application packages via `mkdocs/mkdocs.yml` and related configuration files (`mkdocs/mkdocs-dev.yml`):
1. **User Documentation Site**: Built using `mkdocs` with the `material` theme, providing bilingual (English/Chinese) user guides, deployment instructions, workspace overviews (`basic/system-optimization.md`, `image/text2image-workspace.md`), and troubleshooting procedures [mkdocs/mkdocs.yml:1-125]().
2. **Marketing Site / Landing Page (`site/`)**: A standalone landing page and product presentation interface targeting potential users across web and desktop platforms, integrated with auxiliary guides like Prompt Garden (`basic/prompt-garden.md`) and Favorites (`basic/favorites.md`) [mkdocs/docs/zh/index.md:1-209](), [mkdocs/docs/zh/basic/favorites.md:1-210]().

For detailed configuration parameters, content organization conventions, and build instructions, see [User Documentation Site (mkdocs) and Marketing Site](#7.2).

Sources: [mkdocs/mkdocs.yml:1-177](), [mkdocs/docs/zh/index.md:1-209](), [mkdocs/docs/zh/basic/favorites.md:1-210](), [mkdocs/mkdocs-dev.yml:1-177]()

---

