<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 14 CI/CD & Release Infrastructure · fetched 2026-11-13 -->

# CI/CD & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/mcp-security-audit.yml](.github/workflows/mcp-security-audit.yml)
- [.github/workflows/mcp-test-lint.yml](.github/workflows/mcp-test-lint.yml)
- [.github/workflows/mcp-test-package-build.yml](.github/workflows/mcp-test-package-build.yml)
- [.github/workflows/pr-metrics-analyze.yml](.github/workflows/pr-metrics-analyze.yml)
- [.github/workflows/pr-metrics-label.yml](.github/workflows/pr-metrics-label.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-integration-test.yml](.github/workflows/python-integration-test.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/python-publish-lambda-layer.yml](.github/workflows/python-publish-lambda-layer.yml)
- [.github/workflows/python-security-audit.yml](.github/workflows/python-security-audit.yml)
- [.github/workflows/python-test-package-build.yml](.github/workflows/python-test-package-build.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [.github/workflows/release-mcp.yml](.github/workflows/release-mcp.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-typescript.yml](.github/workflows/release-typescript.yml)
- [.github/workflows/typescript-integration-test.yml](.github/workflows/typescript-integration-test.yml)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)

</details>



This page provides an overview of the GitHub Actions workflows, release pipelines, repository automation, and test infrastructure for the Harness SDK monorepo. The infrastructure supports multiple languages (Python, TypeScript) and specialized packages (`strands-py`, `strands-ts`, `harness-py`, `harness-ts`, `strands-cli`, `strands-mcp`) through unified quality gates, selective change detection, and secure release mechanisms.

For child pages covering specific details, see:
- [Python & TypeScript Package Pipelines](#14.1)
- [Repo Automation: Strands Command, Reviews & Labels](#14.2)
- [Test Infrastructure (CDK)](#14.3)

## Workflow Orchestration & Change Detection

The monorepo uses a central `CI` workflow (`.github/workflows/ci.yml`) as a traffic controller, delegating validation to language-specific workflows based on file changes detected via `dorny/paths-filter` [.github/workflows/ci.yml:1-58]().

- **Change Filtering**: Selective filters identify modifications in `strands-py/`, `strands-ts/`, `strands-mcp/`, `site/`, and harness packages to avoid redundant execution [.github/workflows/ci.yml:21-73]().
- **Dependency Security**: A repo-level `dependency-review` job checks PRs for vulnerable dependencies across ecosystem files [.github/workflows/ci.yml:74-92]().
- **Aggregation Gate**: The `ci-gate` job uses `re-actors/alls-green` to verify that all activated checks pass successfully [.github/workflows/ci.yml:182-191]().

**CI Trigger & Delegation Flow**
```mermaid
graph TD
    Trigger["GitHub Push / PR"] --> Filter["detect-changes (.github/workflows/ci.yml)"]
    Filter -- "strands-py/**" --> PyCI["python"]
    Filter -- "strands-ts/**" --> TsCI["typescript"]
    Filter -- "strands-mcp/**" --> McpCI["mcp"]
    Filter -- "site/**" --> DocsCI["docs"]
    
    PyCI --> Gate["ci-gate (.github/workflows/ci.yml)"]
    TsCI --> Gate
    McpCI --> Gate
    DocsCI --> Gate
    
    subgraph "Validation Workflows"
        PyCI --> PyWorkflow[".github/workflows/python-test-lint.yml"]
        TsCI --> TsWorkflow[".github/workflows/typescript-pr-and-push.yml"]
        McpCI --> McpWorkflow[".github/workflows/mcp-pr-and-push.yml"]
    end
```
Sources: [.github/workflows/ci.yml:1-191]()

## Python & TypeScript Package Pipelines

Per-package workflows govern testing, linting, building, and publishing for `strands-py`, `strands-ts`, `harness-py`, `harness-ts`, `strands-cli`, and `strands-mcp`. Release pipelines (e.g., `release-python.yml`, `release-typescript.yml`, `release-mcp.yml`, `release-harness-cli.yml`) execute explicit scan, lint, unit test, integration test, security audit, and package pack stages before publishing via OIDC trusted publishing.

For details, see [Python & TypeScript Package Pipelines](#14.1).

Sources: [.github/workflows/release-python.yml:1-170](), [.github/workflows/release-typescript.yml:1-173](), [.github/workflows/release-mcp.yml:1-187](), [.github/workflows/release-harness-cli.yml:1-162]()

## Repo Automation: Strands Command, Reviews & Labels

The repository employs AI-assisted automation, including the `strands-command.yml` pipeline, `auto-strands-review` PR review gates, catalog editorial reviews, auto-close mechanics, issue responders, PR metrics, and complexity labeling.

For details, see [Repo Automation: Strands Command, Reviews & Labels](#14.2).

Sources: [.github/workflows/ci.yml:67-73](), [strands-cli/package.json:1-97]()

## Test Infrastructure (CDK)

Integration testing relies on AWS CDK applications (`test-infra`) that provision integration test IAM roles, Bedrock knowledge base test resources, and SSH EC2 test resources. Integration tests securely assume roles via GitHub OIDC tokens configured in workflows such as `typescript-integration-test.yml` and `python-integration-test.yml`.

For details, see [Test Infrastructure (CDK)](#14.3).

Sources: [.github/workflows/typescript-integration-test.yml:104-123](), [.github/workflows/python-integration-test.yml:98-137]()

**Infrastructure Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        CI_YML[".github/workflows/ci.yml"]
        PY_INTEG[".github/workflows/python-integration-test.yml"]
        TS_INTEG[".github/workflows/typescript-integration-test.yml"]
    end

    subgraph "Code Entity Space"
        HATCH_TEST["hatch test (strands-py/tests_integ)"]
        VITEST_INTEG["vitest --config vitest.integration.config.ts"]
        AWS_CREDS["aws-actions/configure-aws-credentials"]
    end

    CI_YML --> HATCH_TEST
    PY_INTEG --> AWS_CREDS
    TS_INTEG --> VITEST_INTEG
    AWS_CREDS --> HATCH_TEST
```
Sources: [.github/workflows/python-integration-test.yml:132-162](), [.github/workflows/typescript-integration-test.yml:117-152]()

---

