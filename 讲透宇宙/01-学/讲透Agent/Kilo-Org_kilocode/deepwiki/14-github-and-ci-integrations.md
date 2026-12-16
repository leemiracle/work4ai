<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 14 GitHub and CI Integrations · fetched 2026-11-13 -->

# GitHub and CI Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-git-committer/action.yml](.github/actions/setup-git-committer/action.yml)
- [.github/workflows/beta.yml](.github/workflows/beta.yml)
- [.github/workflows/docs-check-links.yml](.github/workflows/docs-check-links.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/nix-hashes.yml](.github/workflows/nix-hashes.yml)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [github/README.md](github/README.md)
- [github/action.yml](github/action.yml)
- [nix/hashes.json](nix/hashes.json)
- [nix/node_modules.nix](nix/node_modules.nix)
- [packages/kilo-docs/lychee.toml](packages/kilo-docs/lychee.toml)
- [packages/kilo-docs/public/oauth/kilo/client.json](packages/kilo-docs/public/oauth/kilo/client.json)
- [packages/kilo-docs/source-links.md](packages/kilo-docs/source-links.md)
- [packages/opencode/src/cli/cmd/github.ts](packages/opencode/src/cli/cmd/github.ts)
- [packages/opencode/src/kilocode/installation/index.ts](packages/opencode/src/kilocode/installation/index.ts)
- [packages/opencode/src/kilocode/installation/latest.ts](packages/opencode/src/kilocode/installation/latest.ts)
- [packages/opencode/src/kilocode/mcp/client-metadata.ts](packages/opencode/src/kilocode/mcp/client-metadata.ts)
- [packages/opencode/test/cli/github-action.test.ts](packages/opencode/test/cli/github-action.test.ts)
- [packages/opencode/test/kilocode/installation/upgrade.test.ts](packages/opencode/test/kilocode/installation/upgrade.test.ts)
- [packages/opencode/test/kilocode/nvidia-headers.test.ts](packages/opencode/test/kilocode/nvidia-headers.test.ts)
- [script/beta.ts](script/beta.ts)
- [script/extract-source-links.ts](script/extract-source-links.ts)

</details>



This page provides an overview of Kilo's GitHub-facing integrations, covering both the GitHub Action that enables AI-powered interactions on GitHub issues and pull requests, and the repository automation agents that maintain repository health and perform automated tasks. These integrations work collaboratively to enhance developer workflows and ensure repository quality.

---

## Overview

Kilo integrates with GitHub to support two complementary domains:

1. **Developer Workflows via GitHub Actions**  
   The Kilo GitHub Action enables triggering AI agents directly from issue and pull request comments using commands like `/kilo` or `/kc`. This allows AI-powered code assistance and automation triggered seamlessly within GitHub's UI. The action triggers the Kilo CLI commands (`kilo github run`) to process events and interact with issues or PRs, leveraging secure OIDC token exchanges with the Kilo API to interact as a GitHub App [github/action.yml:1-89](), [packages/opencode/src/cli/cmd/github.ts:7-42]().

2. **Repository Maintenance Automation Agents**  
   Autonomous agents configured under the `.opencode/` directory perform routine repository maintenance tasks such as triaging issues, detecting duplicate pull requests, automating commits, generating changelogs, spell checking, and more. These agents run on scheduled triggers or repository events to keep the repository organized and high-quality without manual intervention [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65]().

### Integration Architecture

```mermaid
graph TD
    GH["GitHub Webhook / Comment"] -->|triggers| ActionYml["Kilo GitHub Action\n(github/action.yml)"]
    ActionYml -->|invokes| CLI["GithubCommand\npackages/opencode/src/cli/cmd/github.ts:37-42"]
    CLI -->|runs handler| Handler["githubRun / githubInstall\npackages/opencode/src/cli/cmd/github.handler.ts"]

    RepoEvent["Scheduled Workflow or Event"] -->|runs agent| TriageAgent["Repository Automation Agents\n(.opencode/agent/triage.md)"]
    TriageAgent -->|executes tools| TriageTool["github-triage Tool\n(.opencode/tool/github-triage.ts:41-65)"]
```

Sources: [github/action.yml:1-89](), [packages/opencode/src/cli/cmd/github.ts:7-42](), [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65]()

---

## 14.1. GitHub Action

The Kilo GitHub Action is a composite action defined in `github/action.yml` which sets up the Kilo CLI in the GitHub Actions runner and listens for GitHub events including issue comments and pull request review comments. When triggered, it executes the CLI command `kilo github run` with the appropriate event payload and authentication tokens [github/action.yml:1-89]().

Under the hood, the CLI commands for GitHub integration are defined in `packages/opencode/src/cli/cmd/github.ts`, including `github install` (`GithubInstallCommand`) and `github run` (`GithubRunCommand`) [packages/opencode/src/cli/cmd/github.ts:7-42](). These handlers use OIDC token exchange mechanisms with `api.kilo.ai` to securely obtain GitHub App credentials [packages/opencode/src/cli/cmd/github.ts:7-42]().

For detailed documentation on the command implementations, event processing, action inputs, and security flow, see [GitHub Action](#14.1).

Sources: [github/action.yml:1-89](), [packages/opencode/src/cli/cmd/github.ts:7-42]()

---

## 14.2. Repository Automation Agents

Kilo employs a suite of autonomous repository maintenance agents under the `.opencode/` directory to automate commonly needed tasks that improve repository health and developer experience.

Key components include the Triage Agent (`.opencode/agent/triage.md`) which invokes the `github-triage` tool [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65](), alongside additional automation agents and commands [.opencode/command/commit.md:1-15](). Furthermore, specialized scripts like `script/beta.ts` run periodically via `.github/workflows/beta.yml` to batch merge pull requests labeled for the beta branch using LLM conflict resolution and deterministic smoke checks [script/beta.ts:1-227](), [.github/workflows/beta.yml:1-37]().

For full details, see [Repository Automation Agents](#14.2).

Sources: [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65](), [.opencode/command/commit.md:1-15](), [script/beta.ts:1-227](), [.github/workflows/beta.yml:1-37]()

---

# Natural Language to Code Entity Mapping Diagrams

### Diagram 1: GitHub Action Components

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
      NL_GH["GitHub Webhook / Comment"]
    end
    subgraph CodeSpace["Code Entity Space"]
      ActionYml["github/action.yml"]
      GithubCmd["GithubCommand\npackages/opencode/src/cli/cmd/github.ts:37-42"]
      RunCmd["GithubRunCommand\npackages/opencode/src/cli/cmd/github.ts:17-35"]
      InstallCmd["GithubInstallCommand\npackages/opencode/src/cli/cmd/github.ts:7-15"]
      Handler["github.handler.ts"]
    end
    NL_GH -->|"Triggers" ActionYml
    ActionYml -->|"Runs kilo github run" GithubCmd
    GithubCmd --> RunCmd
    GithubCmd --> InstallCmd
    RunCmd -->|"Dynamic import" Handler
    InstallCmd -->|"Dynamic import" Handler
```

Sources: [github/action.yml:1-89](), [packages/opencode/src/cli/cmd/github.ts:7-42]()

---

### Diagram 2: Repository Automation Agents and Scripts

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
      NL_Sched["Scheduled Workflow"]
      NL_Agent["Triage Agent"]
    end
    subgraph CodeSpace["Code Entity Space"]
      BetaScript["script/beta.ts"]
      BetaWorkflow[".github/workflows/beta.yml"]
      OpencodeRun["opencode run"]
      TriageAgentDoc[".opencode/agent/triage.md"]
      TriageTool[".opencode/tool/github-triage.ts"]
    end
    NL_Sched --> BetaWorkflow
    BetaWorkflow --> BetaScript
    BetaScript -->|"LLM Conflict Resolution" OpencodeRun
    NL_Agent --> TriageAgentDoc
    TriageAgentDoc --> TriageTool
```

Sources: [script/beta.ts:1-227](), [.github/workflows/beta.yml:1-37](), [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65]()

---

# Summary

Kilo's GitHub and CI integrations combine AI-augmented workflows and automated repository maintenance. The GitHub Action enables real-time AI assistance triggered by GitHub events, while automation agents proactively uphold repository quality and manage merge workflows. 

Links to child pages:  
- For implementation details on the GitHub Action, see [GitHub Action](#14.1)  
- For details on repository automation tooling and beta branch sync, see [Repository Automation Agents](#14.2)  

Sources:  
[github/action.yml:1-89](), [packages/opencode/src/cli/cmd/github.ts:7-42](), [.opencode/agent/triage.md:1-12](), [.opencode/tool/github-triage.ts:41-65](), [.opencode/command/commit.md:1-15](), [script/beta.ts:1-227](), [.github/workflows/beta.yml:1-37]()

---

