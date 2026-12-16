<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 7 Contributing, Validation, and CI · fetched 2026-12-14 -->

# Contributing, Validation, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-stack.yml](.github/ISSUE_TEMPLATE/new-stack.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_ZH.md](CONTRIBUTING_ZH.md)
- [community/README.md](community/README.md)

</details>



## Purpose and Scope

This page covers the change-landing process for the `mcode-stack` repository, including contribution rules, the local validation script, GitHub workflows, templates, and community stack policies [CONTRIBUTING.md:1-12, community/README.md:1-10](). 

As a PARENT page, this section provides a high-level overview of validation procedures, automation, and community governance. For granular implementation details, see the child pages:
- [Validation Script (scripts/check.mjs)](#7.1) — What `scripts/check.mjs` validates: manifest consistency, marketplace entries, versions, skill paths; how to run it [CONTRIBUTING.md:36-43]().
- [GitHub Automation and Templates](#7.2) — `validate.yml` CI workflow, issue templates (`new-stack`, `i-use-this`, `config`), PR template, `LICENSE`, and `.gitignore` [.github/ISSUE_TEMPLATE/new-stack.yml:1-26]().
- [Community Stacks and Public-Safe Policy](#7.3) — `community/` directory rules, external contributor flow, and the public-safe content policy for skills [CONTRIBUTING.md:12-35, community/README.md:1-35]().

---

## Contribution Rules and Workflow

Contributions to `mcode-stack` follow strict guidelines to ensure that all added stacks represent real daily engineering practices rather than theoretical prompts or private system bindings [CONTRIBUTING.md:12-20]. 

```mermaid
graph TD
    A[BeginContribution] --> B{IsCollaborator?}
    B -->|No| C[OpenNewStackIssue]
    C --> D[WaitForCollaboratorReview]
    B -->|Yes| E[CopyStackTemplateToCommunityId]
    E --> F[RegisterInMarketplaceJson]
    F --> G[RunLocalChecksCheckMjs]
    G --> H[OpenPullRequestWithUsageRecord]
    H --> I[MaintainerReview]
    I --> J[MergeIntoMain]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
```
*Figure 7.1: Contribution pipeline mapping natural language contributions to repository code structures.*

Sources: `[CONTRIBUTING.md:12-48]`, `[community/README.md:10-34]`

### What is Accepted vs. Rejected
- **Accepted:** One stack consisting of a `WORKFLOW.md` plus at least one runnable skill or checklist reflecting real daily agent usage [CONTRIBUTING.md:14-15].
- **Rejected:** Pure prompt collections, ideal processes that are never executed, and assets tightly bound to private systems that cannot be executed elsewhere [CONTRIBUTING.md:16-17].

### Submission Steps for Collaborators
1. Open a **New stack** issue describing the author, agent usage pattern, and intended contents [CONTRIBUTING.md:26-27].
2. Copy the template to `community/<id>/`, ensuring the `id` matches the `name` in `.minimax-plugin/plugin.json` [CONTRIBUTING.md:28-30].
3. Add a marketplace entry in `.claude-plugin/marketplace.json` with matching `"name"` and `"source": "./community/<id>"` [CONTRIBUTING.md:31-35].
4. Execute validation checks locally via `node scripts/check.mjs` [CONTRIBUTING.md:36-39].
5. Submit a pull request including a genuine usage record demonstrating the agent executing the workflow [CONTRIBUTING.md:45-47].

Sources: `[CONTRIBUTING.md:12-48]`, `[.github/ISSUE_TEMPLATE/new-stack.yml:1-27]`

---

## Validation and CI Overview

Whenever changes are made to a stack, its version field in `.minimax-plugin/plugin.json` must be incremented (e.g., from `0.2.0` to `0.2.1`) [CONTRIBUTING.md:49-54]. The continuous integration pipeline and local validation scripts enforce strict consistency across all plugin manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`) [CONTRIBUTING.md:55-58].

```mermaid
graph TD
    CI[GitHubActionsCIWorkflow] --> V[ValidateYamlCheckJob]
    V --> M[NodeScriptsCheckMjs]
    M --> C1[.minimaxPluginPluginJson]
    M --> C2[.claudePluginMarketplaceJson]
    M --> C3[CommunityDirectoryMapping]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 7.2: Validation architecture linking CI workflows to manifest verification code.*

Sources: `[CONTRIBUTING.md:36-59]`

---

## Community Governance and Public-Safe Policy

The `community/` directory houses stacks contributed by developers outside the core team [community/README.md:1-5]. Authors retain maintenance responsibilities for their respective directories under `community/` [CONTRIBUTING.md:77-80]. 

- **Safety Boundaries:** Contributions must be strictly public-safe—no API keys, tokens, or internal network addresses [CONTRIBUTING.md:69-71].
- **Licensing:** All submitted materials are released under the repository's `MIT License`, and third-party content must include proper license attribution inside the stack's `NOTICE.md` [CONTRIBUTING.md:96-100].

Sources: `[CONTRIBUTING.md:69-100]`, `[community/README.md:1-35]`

---

