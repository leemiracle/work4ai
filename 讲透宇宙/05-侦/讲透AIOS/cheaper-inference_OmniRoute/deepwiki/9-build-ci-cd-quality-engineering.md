<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 9 Build, CI/CD & Quality Engineering · fetched 2026-11-16 -->

# Build, CI/CD & Quality Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [.github/workflows/lock-released-branch.yml](.github/workflows/lock-released-branch.yml)
- [.github/workflows/nightly-basepath-build.yml](.github/workflows/nightly-basepath-build.yml)
- [.github/workflows/nightly-release-green.yml](.github/workflows/nightly-release-green.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.trivyignore](.trivyignore)
- [config/quality/gate-manifest.json](config/quality/gate-manifest.json)
- [docs/architecture/QUALITY_GATES.md](docs/architecture/QUALITY_GATES.md)
- [scripts/build/afterpack-copy-node-modules.mjs](scripts/build/afterpack-copy-node-modules.mjs)
- [scripts/check/check-ts7-diagnostics-ratchet.mjs](scripts/check/check-ts7-diagnostics-ratchet.mjs)
- [scripts/check/check-workflows.mjs](scripts/check/check-workflows.mjs)
- [scripts/check/lib/provenanceRunner.mjs](scripts/check/lib/provenanceRunner.mjs)
- [scripts/ci/blacksmith-budget.mjs](scripts/ci/blacksmith-budget.mjs)
- [scripts/ci/docker-image-complete.mjs](scripts/ci/docker-image-complete.mjs)
- [scripts/ci/install-workflow-scanners.sh](scripts/ci/install-workflow-scanners.sh)
- [scripts/ci/release-green-result.mjs](scripts/ci/release-green-result.mjs)
- [scripts/ci/release-green-suite.mjs](scripts/ci/release-green-suite.mjs)
- [scripts/dev/smoke-electron-packaged.mjs](scripts/dev/smoke-electron-packaged.mjs)
- [scripts/quality/measure-boundary.mjs](scripts/quality/measure-boundary.mjs)
- [scripts/quality/validate-release-green.mjs](scripts/quality/validate-release-green.mjs)
- [tests/integration/_providerJourneyHarness.ts](tests/integration/_providerJourneyHarness.ts)
- [tests/unit/blacksmith-budget.test.ts](tests/unit/blacksmith-budget.test.ts)
- [tests/unit/build/check-boundary-ratchet.test.ts](tests/unit/build/check-boundary-ratchet.test.ts)
- [tests/unit/build/check-ts7-diagnostics-ratchet.test.ts](tests/unit/build/check-ts7-diagnostics-ratchet.test.ts)
- [tests/unit/build/check-workflows.test.ts](tests/unit/build/check-workflows.test.ts)
- [tests/unit/build/docker-image-complete.test.mjs](tests/unit/build/docker-image-complete.test.mjs)
- [tests/unit/build/docker-publish-multiarch.test.mjs](tests/unit/build/docker-publish-multiarch.test.mjs)
- [tests/unit/build/docker-published-image-smoke-11835.test.ts](tests/unit/build/docker-published-image-smoke-11835.test.ts)
- [tests/unit/build/hosted-lane-concurrency.test.ts](tests/unit/build/hosted-lane-concurrency.test.ts)
- [tests/unit/build/nightly-basepath-build-workflow.test.ts](tests/unit/build/nightly-basepath-build-workflow.test.ts)
- [tests/unit/build/release-green-complexity-outcomes.test.ts](tests/unit/build/release-green-complexity-outcomes.test.ts)
- [tests/unit/build/release-green-hosted-suites.test.ts](tests/unit/build/release-green-hosted-suites.test.ts)
- [tests/unit/build/release-green-suite-provenance.test.mjs](tests/unit/build/release-green-suite-provenance.test.mjs)
- [tests/unit/build/release-green-workflow-evidence.test.ts](tests/unit/build/release-green-workflow-evidence.test.ts)
- [tests/unit/build/release-green-workflow-verdict.test.ts](tests/unit/build/release-green-workflow-verdict.test.ts)
- [tests/unit/check-workflows-provenance-runner.test.ts](tests/unit/check-workflows-provenance-runner.test.ts)
- [tests/unit/cli-env-quality-docs-mirrors.test.ts](tests/unit/cli-env-quality-docs-mirrors.test.ts)
- [tests/unit/docker-publish-amd64-runner-selector.test.ts](tests/unit/docker-publish-amd64-runner-selector.test.ts)
- [tests/unit/docker-publish-runner-preflight-14560.test.ts](tests/unit/docker-publish-runner-preflight-14560.test.ts)
- [tests/unit/docs/remote-token-privilege-locales.test.ts](tests/unit/docs/remote-token-privilege-locales.test.ts)
- [tests/unit/electron-smoke-script.test.ts](tests/unit/electron-smoke-script.test.ts)
- [tests/unit/measure-boundary.test.ts](tests/unit/measure-boundary.test.ts)
- [tests/unit/quality-rail-gate-membership.test.ts](tests/unit/quality-rail-gate-membership.test.ts)
- [tests/unit/release-green-scanner-setup.test.mjs](tests/unit/release-green-scanner-setup.test.mjs)
- [tests/unit/validate-release-green.test.ts](tests/unit/validate-release-green.test.ts)
- [tests/unit/workflow-audit-execution.test.mjs](tests/unit/workflow-audit-execution.test.mjs)
- [tests/unit/workflow-scanner-installer.test.mjs](tests/unit/workflow-scanner-installer.test.mjs)

</details>



This page summarizes how OmniRoute builds and distributes artifacts, validates changes, and monitors release branches. It is a parent page: for implementation details, see [Build & Packaging](#9.1), [CI Workflows & Release Train](#9.2), and [Testing & Quality Gates](#9.3).

Sources: [.github/workflows/ci.yml:1-20](), [.github/workflows/quality.yml:1-14](), [docs/architecture/QUALITY_GATES.md:18-46]()

## Build & Packaging

Build and packaging workflows connect the shared application build to multiple distribution channels. The Electron release workflow can reuse a `next-build` artifact for the same commit and has a fallback that runs `npm run build`; it then packs the standalone bundle. Docker and npm publication are handled by separate workflows. For the assembly process, artifact inclusion policy, and deployment targets, see [Build & Packaging](#9.1).

Sources: [.github/workflows/electron-release.yml:67-79](), [.github/workflows/electron-release.yml:100-156](), [.github/workflows/docker-publish.yml:1-31](), [.github/workflows/npm-publish.yml:1-19]()

### Diagram: Build and Distribution Systems

```mermaid
flowchart LR
    Source["OmniRoute source"] --> Build["npm run build"]
    Build --> Standalone[".build/next/standalone"]
    Standalone --> Bundle["scripts/build/standaloneBundle.mjs"]
    Bundle --> Electron["electron-release.yml"]
    Source --> Docker["docker-publish.yml"]
    Source --> Npm["npm-publish.yml"]
```

Sources: [.github/workflows/electron-release.yml:100-156](), [.github/workflows/docker-publish.yml:1-31](), [.github/workflows/npm-publish.yml:1-19]()

## CI Workflows & Release Train

`.github/workflows/ci.yml` and `.github/workflows/quality.yml` classify changes and run applicable checks for pull requests to `main` or `release/**`, pushes to `main`, merge groups, and manual dispatches. Their selection logic distinguishes code, documentation, and localization changes; the quality workflow provides a docs fast path and fast quality gates, while the full build and package authority remains in CI. For job-level behavior and release automation, see [CI Workflows & Release Train](#9.2).

Release automation is distributed across workflows: Docker publishing supports branch, tag, release, and manual triggers; npm publishing responds to releases and manual dispatch; Electron builds run for version tags or dispatch. Release-Green validates release branches and `main`: it performs quick checks on relevant pushes and scheduled full sweeps, reporting hard failures separately from quality-metric drift. It is not a required contributor status check. For details, see [CI Workflows & Release Train](#9.2).

Sources: [.github/workflows/ci.yml:3-20](), [.github/workflows/ci.yml:93-115](), [.github/workflows/quality.yml:3-14](), [.github/workflows/quality.yml:84-108](), [.github/workflows/docker-publish.yml:3-31](), [.github/workflows/npm-publish.yml:3-19](), [.github/workflows/electron-release.yml:3-21](), [.github/workflows/nightly-release-green.yml:1-22](), [.github/workflows/nightly-release-green.yml:24-43]()

### Diagram: Workflow Names and Their Roles

```mermaid
flowchart TD
    PullRequest["Pull request or merge group"] --> CI["ci.yml"]
    PullRequest --> Quality["quality.yml"]
    CI --> Admission["Gate / CI"]
    Quality --> AdmissionQuality["Gate / Quality"]
    ReleasePush["release/v* push"] --> GreenQuick["nightly-release-green.yml quick validation"]
    Schedule["Scheduled sweep"] --> GreenFull["nightly-release-green.yml full validation"]
    VersionTag["Version tag or release"] --> Docker["docker-publish.yml"]
    VersionTag --> Npm["npm-publish.yml"]
    VersionTag --> Desktop["electron-release.yml"]
```

Sources: [.github/workflows/ci.yml:3-20](), [.github/workflows/quality.yml:3-14](), [docs/architecture/QUALITY_GATES.md:20-46](), [.github/workflows/nightly-release-green.yml:10-22](), [.github/workflows/nightly-release-green.yml:24-43](), [.github/workflows/docker-publish.yml:3-21](), [.github/workflows/npm-publish.yml:3-19](), [.github/workflows/electron-release.yml:3-21]()

## Testing & Quality Gates

Quality checks span workflow validation, documentation checks, static analysis, type checking, and test suites. The gate manifest records validation-related npm aliases and is checked by CI; it distinguishes aliases from workflow jobs and does not itself certify release acceptance. The authoritative gate reference describes admission policy and the relationship between CI and quality workflows. For the test layout, test configurations, and gate inventory, see [Testing & Quality Gates](#9.3).

Release-Green groups checks into hard failures and drift checks. Hard failures affect its verdict; ratchet drift is reported but does not independently fail that verdict. The validator also supports quick runs that skip slower suites and options for broader CI-equivalent checks. For baselines, suppressions, and local gate commands, see [Testing & Quality Gates](#9.3).

Sources: [config/quality/gate-manifest.json:1-5](), [docs/architecture/QUALITY_GATES.md:18-46](), [docs/architecture/QUALITY_GATES.md:62-85](), [scripts/quality/validate-release-green.mjs:14-48](), [tests/unit/validate-release-green.test.ts:138-158]()

### Diagram: Quality Engineering from Gate Inventory to Release-Green

```mermaid
flowchart LR
    Manifest["config/quality/gate-manifest.json"] --> CheckManifest["npm run check:gate-manifest"]
    CheckManifest --> Workflows["ci.yml and quality.yml"]
    Workflows --> Hard["Hard checks"]
    Workflows --> Drift["Ratchet drift checks"]
    Hard --> Validator["validate-release-green.mjs"]
    Drift --> Validator
    Validator --> Verdict["Release-Green verdict"]
```

Sources: [config/quality/gate-manifest.json:1-5](), [.github/workflows/ci.yml:65-79](), [.github/workflows/quality.yml:49-63](), [scripts/quality/validate-release-green.mjs:14-28](), [tests/unit/validate-release-green.test.ts:138-158]()

---

