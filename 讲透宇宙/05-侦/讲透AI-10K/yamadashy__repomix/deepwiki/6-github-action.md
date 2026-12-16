<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 6 GitHub Action · fetched 2026-11-19 -->

# GitHub Action

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/repomix/action.yml](.github/actions/repomix/action.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci-quality.yml](.github/workflows/ci-quality.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude-issue-similar.yml](.github/workflows/claude-issue-similar.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pack-repository.yml](.github/workflows/pack-repository.yml)
- [.github/workflows/perf-benchmark-history.yml](.github/workflows/perf-benchmark-history.yml)
- [.github/workflows/perf-benchmark.yml](.github/workflows/perf-benchmark.yml)
- [.github/workflows/pinact.yml](.github/workflows/pinact.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/test-action.yml](.github/workflows/test-action.yml)

</details>



This page covers the official Repomix GitHub Action wrapper, located at `.github/actions/repomix/action.yml`. It provides a high-level overview of the action's purpose, configuration inputs, execution lifecycle, artifact handling, and CI/CD workflow integration.

As a parent page, this document outlines core concepts. For a complete catalog of all input parameters and outputs, see [Action Inputs and Outputs](#6.1). For concrete, copy-pasteable CI/CD workflow examples ranging from minimal setups to advanced release pipelines, see [Action Usage Examples](#6.2).

---

## Overview

The Repomix GitHub Action is a **composite action** that automates installing the `repomix` npm package and executing it against a target repository or subdirectory during a workflow run. The resulting output is a unified package file tailored for Large Language Model (LLM) consumption.

The action is defined as a composite action (`runs.using: "composite"`), executing a predictable sequence of bash steps rather than running inside a container or standalone Node script.

### Composite Action Execution Architecture
```mermaid
flowchart TD
    WorkflowJob["WorkflowJob"] --> Action["ActionYmlCompositeAction"]
    Action --> SetupNode["SetupNodeAndDependencies"]
    SetupNode --> InstallRepomix["InstallGlobalRepomix"]
    InstallRepomix --> ExecuteCli["ExecuteRepomixCliWithOptions"]
    ExecuteCli --> SurfaceOutput["SurfaceOutputFileViaGithubOutput"]
```
Sources: [.github/workflows/pack-repository.yml:14-26]()

---

## Action Inputs and Outputs

The action accepts several optional inputs to customize directory selection, glob patterns, compression, output styling, and additional CLI flags. It exposes an `output_file` property indicating the path of the generated bundle.

For a complete reference table of all parameters (including `directories`, `include`, `ignore`, `output`, `style`, `compress`, `additional-args`, `repomix-version`, and `node-version`) along with validation rules and usage examples, see [Action Inputs and Outputs](#6.1).

Sources: [.github/workflows/pack-repository.yml:22-26]()

---

## Execution Pipeline

The composite action runs through a series of shell steps to prepare the environment and invoke the `repomix` command safely:

1. **Setup Node.js**: Provisions the requested Node runtime (defaults to version `24`) using `actions/setup-node`.
2. **Install Dependencies**: Conditionally runs `npm install` if a `package.json` file is present in the workspace, ensuring local configuration files can resolve dependencies properly.
3. **Install Repomix**: Globally installs the specified `repomix` version from npm.
4. **Run Repomix**: Parses inputs into a safe bash array and executes the CLI to generate the bundle.
5. **Set Output**: Writes the output path to `$GITHUB_OUTPUT` for downstream steps.

### Action Execution Sequence
```mermaid
sequenceDiagram
    participant GH as "GithubActionsRunner"
    participant Action as "ActionYmlCompositeAction"
    participant NPM as "NpmRegistry"
    participant CLI as "RepomixCli"

    GH->>+Action: "ExecuteStep"
    Action->>+NPM: "NpmInstallGlobalRepomix"
    NPM-->>-Action: "PackageInstalled"
    Action->>+CLI: "RepomixCliArgsArray"
    CLI-->>-Action: "PackedFileCreated"
    Action-->>-GH: "SetsOutputFile"
```
Sources: [.github/workflows/pack-repository.yml:14-32]()

---

## Artifact Handling and Workflows

Once Repomix generates the packed file, CI/CD workflows commonly upload it as an artifact using `actions/upload-artifact` so it can be retrieved for external code review, auditing, or automated AI ingestion. An example of this can be seen in the `pack-repository.yml` workflow, which uploads the `repomix-output.xml` artifact [.github/workflows/pack-repository.yml:27-32]().

For complete workflow configurations covering minimal, basic, full, and matrix-based integration patterns (including artifact retention policies), see [Action Usage Examples](#6.2).

Sources: [.github/workflows/pack-repository.yml:14-32]()

---

