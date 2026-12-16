<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 11 Project Governance · fetched 2026-11-19 -->

# Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/airflow-translations/locales/it.md](.agents/skills/airflow-translations/locales/it.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/boring-cyborg.yml](.github/boring-cyborg.yml)
- [airflow-core/docs/extra-packages-ref.rst](airflow-core/docs/extra-packages-ref.rst)
- [airflow-core/docs/project.rst](airflow-core/docs/project.rst)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/README.md](airflow-core/src/airflow/ui/public/i18n/locales/it/README.md)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/admin.json](airflow-core/src/airflow/ui/public/i18n/locales/it/admin.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/assets.json](airflow-core/src/airflow/ui/public/i18n/locales/it/assets.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/browse.json](airflow-core/src/airflow/ui/public/i18n/locales/it/browse.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/common.json](airflow-core/src/airflow/ui/public/i18n/locales/it/common.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/components.json](airflow-core/src/airflow/ui/public/i18n/locales/it/components.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/dag.json](airflow-core/src/airflow/ui/public/i18n/locales/it/dag.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/dags.json](airflow-core/src/airflow/ui/public/i18n/locales/it/dags.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/dashboard.json](airflow-core/src/airflow/ui/public/i18n/locales/it/dashboard.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/it/hitl.json](airflow-core/src/airflow/ui/public/i18n/locales/it/hitl.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/admin.json](airflow-core/src/airflow/ui/public/i18n/locales/th/admin.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/assets.json](airflow-core/src/airflow/ui/public/i18n/locales/th/assets.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/browse.json](airflow-core/src/airflow/ui/public/i18n/locales/th/browse.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/common.json](airflow-core/src/airflow/ui/public/i18n/locales/th/common.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/components.json](airflow-core/src/airflow/ui/public/i18n/locales/th/components.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/dag.json](airflow-core/src/airflow/ui/public/i18n/locales/th/dag.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/dags.json](airflow-core/src/airflow/ui/public/i18n/locales/th/dags.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/dashboard.json](airflow-core/src/airflow/ui/public/i18n/locales/th/dashboard.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/th/hitl.json](airflow-core/src/airflow/ui/public/i18n/locales/th/hitl.json)
- [airflow-core/src/airflow/ui/src/i18n/config.test.ts](airflow-core/src/airflow/ui/src/i18n/config.test.ts)
- [airflow-core/src/airflow/ui/src/i18n/config.ts](airflow-core/src/airflow/ui/src/i18n/config.ts)
- [airflow-core/src/airflow/ui/src/i18n/dayjsArabicPlurals.test.ts](airflow-core/src/airflow/ui/src/i18n/dayjsArabicPlurals.test.ts)
- [airflow-core/src/airflow/ui/src/i18n/dayjsArabicPlurals.ts](airflow-core/src/airflow/ui/src/i18n/dayjsArabicPlurals.ts)
- [airflow-core/src/airflow/ui/src/i18n/dayjsLocale.test.ts](airflow-core/src/airflow/ui/src/i18n/dayjsLocale.test.ts)
- [airflow-core/src/airflow/ui/src/i18n/dayjsLocale.ts](airflow-core/src/airflow/ui/src/i18n/dayjsLocale.ts)
- [airflow-core/src/airflow/ui/src/layouts/Nav/LanguageSelector.test.tsx](airflow-core/src/airflow/ui/src/layouts/Nav/LanguageSelector.test.tsx)
- [airflow-core/src/airflow/ui/src/layouts/Nav/LanguageSelector.tsx](airflow-core/src/airflow/ui/src/layouts/Nav/LanguageSelector.tsx)
- [dev/README_RELEASE_AIRFLOW.md](dev/README_RELEASE_AIRFLOW.md)
- [dev/README_RELEASE_AIRFLOWCTL.md](dev/README_RELEASE_AIRFLOWCTL.md)
- [dev/README_RELEASE_HELM_CHART.md](dev/README_RELEASE_HELM_CHART.md)
- [dev/README_RELEASE_PROVIDERS.md](dev/README_RELEASE_PROVIDERS.md)
- [dev/README_RELEASE_PYTHON_CLIENT.md](dev/README_RELEASE_PYTHON_CLIENT.md)
- [dev/assign_cherry_picked_prs_with_milestone.py](dev/assign_cherry_picked_prs_with_milestone.py)
- [dev/breeze/doc/09_release_management_tasks.rst](dev/breeze/doc/09_release_management_tasks.rst)
- [dev/breeze/doc/images/output_release-management.svg](dev/breeze/doc/images/output_release-management.svg)
- [dev/breeze/doc/images/output_release-management.txt](dev/breeze/doc/images/output_release-management.txt)
- [dev/breeze/doc/images/output_setup_check-all-params-in-groups.svg](dev/breeze/doc/images/output_setup_check-all-params-in-groups.svg)
- [dev/breeze/doc/images/output_setup_check-all-params-in-groups.txt](dev/breeze/doc/images/output_setup_check-all-params-in-groups.txt)
- [dev/breeze/doc/images/output_setup_regenerate-command-images.svg](dev/breeze/doc/images/output_setup_regenerate-command-images.svg)
- [dev/breeze/doc/images/output_setup_regenerate-command-images.txt](dev/breeze/doc/images/output_setup_regenerate-command-images.txt)
- [dev/breeze/src/airflow_breeze/commands/release_candidate_command.py](dev/breeze/src/airflow_breeze/commands/release_candidate_command.py)
- [dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py](dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py)
- [dev/breeze/src/airflow_breeze/provider_issue_TEMPLATE.md.jinja2](dev/breeze/src/airflow_breeze/provider_issue_TEMPLATE.md.jinja2)
- [dev/breeze/src/airflow_breeze/utils/check_release_files.py](dev/breeze/src/airflow_breeze/utils/check_release_files.py)
- [dev/breeze/tests/test_check_release_files.py](dev/breeze/tests/test_check_release_files.py)
- [dev/breeze/tests/test_environment_check.py](dev/breeze/tests/test_environment_check.py)
- [dev/breeze/tests/test_provider_issue_template.py](dev/breeze/tests/test_provider_issue_template.py)
- [dev/breeze/tests/test_release_candidate_command.py](dev/breeze/tests/test_release_candidate_command.py)
- [dev/breeze/tests/test_release_management_commands.py](dev/breeze/tests/test_release_management_commands.py)
- [dev/verify_airflow_ctl_rc.sh](dev/verify_airflow_ctl_rc.sh)
- [dev/verify_python_client_rc.sh](dev/verify_python_client_rc.sh)
- [generated/provider_metadata.json](generated/provider_metadata.json)

</details>



## Purpose and Scope

This document provides an overview of Apache Airflow’s governance model, with emphasis on release management, versioning strategies, contribution workflows, and community resources. It serves as the top-level introduction to how the project is managed, while directing readers to detailed child pages for specific topics:

- For code ownership, contribution workflow, bot automation, and PR processes, see [Code Ownership and Contribution Guidelines](#11.1).
- For the full release lifecycle including artifact preparation, voting, and deployment, see [Release Process and Artifact Management](#11.2).

Apache Airflow operates under the Apache Software Foundation (ASF) governance model, overseen by a Project Management Committee (PMC) and a core group of Committers responsible for codebase stewardship, release cycles, and branch protections [.github/CODEOWNERS:1-143]().

Sources: [.github/CODEOWNERS:1-143]()

---

## Release Artifacts and Versioning

The Airflow project maintains multiple independent release streams to support its modular architecture.

| **Component**   | **Directory Path**       | **Versioning Scheme**  | **Release Cadence**                |
|-----------------|--------------------------|-----------------------|----------------------------------|
| Apache Airflow  | `airflow-core/`           | Semantic (X.Y.Z)      | Quarterly minor, ad-hoc patches  |
| Task SDK        | `task-sdk/`               | Semantic (X.Y.Z)      | Synchronized with Airflow core   |
| Providers       | `providers/`              | Independent semantic  | Bi-weekly provider release waves |
| Airflow CTL     | `airflow-ctl/`            | Semantic (X.Y.Z)      | Ad-hoc                          |
| Helm Chart      | `chart/`                  | Semantic (X.Y.Z)      | Independent                    |

### Semantic Versioning Rules

- **Airflow Core, Task SDK, Airflow CTL, Helm Chart** follow standard semantic versioning:
  - `MAJOR`: Breaking changes and architectural shifts.
  - `MINOR`: New features and enhancements without breaking backward compatibility.
  - `PATCH`: Bug fixes and security updates.

- **Provider Packages** operate independently with semantic versioning per provider. The project tracks provider release history and Airflow compatibility metadata in `generated/provider_metadata.json` [generated/provider_metadata.json:1-201]().

Sources: [generated/provider_metadata.json:1-201]()

---

## Release Management Structure

Release governance involves multiple roles and automated workflows:

### Project Roles and Teams

- **Project Management Committee (PMC)** oversees project direction, approves releases, and guides the community.
- **Committers** manage the codebase, perform reviews, and maintain project quality.
- **Issue Triage Team** helps label, prioritize, and manage issues and pull requests.
- **Translation Owners** maintain quality of internationalization/localization efforts [.github/CODEOWNERS:38-60]().

### Automated Pull Request Management

- The project uses the `boring-cyborg` bot configuration in `.github/boring-cyborg.yml` to apply labels automatically based on changed files' paths [.github/boring-cyborg.yml:18-308]().
- Release management commands are driven via Breeze CLI utilities in `dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py` [dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py:19-97]().

### Governance to Code Mapping Diagram

Title: "Governance to Code Entity Mapping"

```mermaid
graph TD
    subgraph "Natural Language Space (Governance)"
        PMC["ProjectManagementCommittee"]
        Committer["CommitterRole"]
        TriageTeam["IssueTriageTeam"]
        I18nOwner["TranslationOwners"]
    end

    subgraph "Code Entity Space"
        CODEOWNERS[".github/CODEOWNERS"]
        BORING_CFG[".github/boring-cyborg.yml"]
        RELEASE_CFG["dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py"]
    end

    PMC -->|Governed via| CODEOWNERS
    Committer -->|Rights mapped in| CODEOWNERS
    TriageTeam -->|Managed via| BORING_CFG
    I18nOwner -->|Permissions defined in| CODEOWNERS
    Committer -->|Automation by| BORING_CFG
    PMC -->|Releases managed via| RELEASE_CFG
```

Sources: [.github/CODEOWNERS:1-143](), [.github/CODEOWNERS:38-60](), [.github/boring-cyborg.yml:18-308](), [dev/breeze/src/airflow_breeze/commands/release_management_commands_config.py:19-97]()

---

## Internationalization (i18n) Governance

Apache Airflow’s user interface supports multiple languages, maintained through a structured i18n governance approach:

- UI localization is based on the `i18next` library, initialized in `airflow-core/src/airflow/ui/src/i18n/config.ts`.
- The set of supported languages is fixed and each language pack is maintained by dedicated **Translation Owners**.
- These owners are registered in `.github/CODEOWNERS` and assigned per locale directory to ensure peer code reviews on translations [.github/CODEOWNERS:38-60]().

### i18n Governance to Runtime Mapping Diagram

Title: "i18n Governance Runtime Mapping"

```mermaid
graph LR
    subgraph "UI Runtime Space"
        I18N_CFG["airflow-core/src/airflow/ui/src/i18n/config.ts"]
        LOCALE_JSON["locales/lng/ns.json"]
    end

    subgraph "Governance Code Entity Space"
        OWNERS[".github/CODEOWNERS"]
    end

    I18N_CFG -->|Loads translation files| LOCALE_JSON
    OWNERS -->|Assign code reviewers| LOCALE_JSON
```

Sources: [.github/CODEOWNERS:38-60]()

---

## Release Automation and Development Guidelines

Development and release processes are supported by structured developer guides, such as `dev/README_RELEASE_AIRFLOW.md` [dev/README_RELEASE_AIRFLOW.md:1-115](), `dev/README_RELEASE_PROVIDERS.md` [dev/README_RELEASE_PROVIDERS.md:1-110](), `dev/README_RELEASE_AIRFLOWCTL.md` [dev/README_RELEASE_AIRFLOWCTL.md:1-118](), and `dev/README_RELEASE_HELM_CHART.md` [dev/README_RELEASE_HELM_CHART.md:1-138](), detailing branch strategies, backport workflows, and release preparations.

Sources: [dev/README_RELEASE_AIRFLOW.md:1-115](), [dev/README_RELEASE_PROVIDERS.md:1-110](), [dev/README_RELEASE_AIRFLOWCTL.md:1-118](), [dev/README_RELEASE_HELM_CHART.md:1-138]()

---

## Community Resources

- **Mailing Lists**: Developer, commits, and user mailing lists coordinate project discussions and announcements.
- **Issues on GitHub**: Tracks bugs, feature requests, and community contributions.
- **Airflow Improvement Proposals (AIPs)**: Major architectural changes are driven via AIPs on the community Confluence workspace.

---

For detailed governance, contribution, and release processes, please refer to the child pages:

- [Code Ownership and Contribution Guidelines](#11.1) — Document contribution workflow, code review process, pre-commit requirements, and the CODEOWNERS file. Covers the boring-cyborg bot, PR templates, AGENTS.md agent skills, and the contributor quick-start guide.
- [Release Process and Artifact Management](#11.2) — Explain the release process: RC preparation, voting, verification, SVN/PyPI publishing, and documentation. Covers start-rc-process, start-release commands, and Helm chart release.

---

