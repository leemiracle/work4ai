<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 7 CI/CD & Release Infrastructure · fetched 2026-11-19 -->

# CI/CD & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/audit.yml](.github/workflows/audit.yml)
- [.github/workflows/release-loop-audit.yml](.github/workflows/release-loop-audit.yml)
- [.github/workflows/release-loop-cost.yml](.github/workflows/release-loop-cost.yml)
- [.github/workflows/release-loop-init.yml](.github/workflows/release-loop-init.yml)
- [.github/workflows/validate-patterns.yml](.github/workflows/validate-patterns.yml)
- [LOOP.md](LOOP.md)
- [docs/RELEASE.md](docs/RELEASE.md)
- [scripts/append-run-log.mjs](scripts/append-run-log.mjs)
- [scripts/ci-audit-gates.sh](scripts/ci-audit-gates.sh)

</details>



The `loop-engineering` repository utilizes GitHub Actions to automate its own maintenance, validation, and release cycles. This infrastructure serves a dual purpose: it ensures the stability of the provided tools and patterns while acting as a "dogfooding" reference implementation for how to operate loops in production.

## Infrastructure Overview

The release and operational infrastructure is divided into three functional areas:
1.  **Autonomous Operations**: The "Daily Triage" loop that maintains the repository's internal state.
2.  **Quality Gates**: Automated audits and pattern validation enforced on every PR.
3.  **Release Pipelines**: Automated NPM publishing and versioning for the CLI toolset.

### Code-to-System Mapping: CI/CD Entities

The following diagram maps the high-level infrastructure concepts to the specific GitHub Actions workflows and scripts that implement them.

```mermaid
graph TD
    subgraph "Operational_Space_(Loops)"
        DT[".github/workflows/daily-triage.yml"]
        SL["scripts/append-run-log.mjs"]
    end

    subgraph "Quality_Space_(Gates)"
        AG["scripts/ci-audit-gates.sh"]
        VG["scripts/ci-validate-gates.sh"]
        AW[".github/workflows/audit.yml"]
        VW[".github/workflows/validate-patterns.yml"]
    end

    subgraph "Release_Space_(NPM)"
        RA[".github/workflows/release-loop-audit.yml"]
        RI[".github/workflows/release-loop-init.yml"]
        RC[".github/workflows/release-loop-cost.yml"]
        RS[".github/workflows/release-loop-sync.yml"]
        RX[".github/workflows/release-loop-context.yml"]
    end

    DT -->|appends| SL
    AW -->|executes| AG
    VW -->|executes| VG
```
**Sources:** [.github/workflows/daily-triage.yml:1-132](), [.github/workflows/audit.yml:1-28](), [.github/workflows/validate-patterns.yml:1-20](), [scripts/ci-audit-gates.sh:1-41](), [scripts/append-run-log.mjs:1-48]()

---

## Daily Triage & Dogfooding

The repository operates its own **Daily Triage** pattern to maintain `STATE.md` and `loop-run-log.md`. This loop is documented in `LOOP.md` as an L1 automated report loop [LOOP.md:9-14](). It uses the `loop-triage` skill and updates `STATE.md` for human review [LOOP.md:11-12]().

The operation involves:
*   **Run Logging**: Using `scripts/append-run-log.mjs` to maintain a 30-day history of loop activity in JSON format within `loop-run-log.md` [scripts/append-run-log.mjs:8-12]().
*   **Gate Validation**: Running `scripts/ci-audit-gates.sh` to ensure the repository maintains its own readiness standards [scripts/ci-audit-gates.sh:1-41]().

For details on the triage logic, the schedule (weekdays 8AM UTC), and branch protection tricks, see [Daily Triage Workflow & Branch Protection](#7.1).

**Sources:** [LOOP.md:9-14](), [scripts/append-run-log.mjs:1-48](), [scripts/ci-audit-gates.sh:1-41]()

---

## Audit & Validation Gates

Quality is enforced through two primary gating mechanisms that run on every push and pull request:

*   **Readiness Audit**: The `audit.yml` workflow executes `scripts/ci-audit-gates.sh` [audit.yml:27-28](). It builds the `loop-audit` tool and runs it against the repository root and all starters [scripts/ci-audit-gates.sh:9-25](). It enforces a minimum score of 58 for the reference repo and 38 for starters [scripts/ci-audit-gates.sh:20-39](). On PRs, it automatically comments with the score and level using `actions/github-script` [audit.yml:30-60]().
*   **Pattern Validation**: The `validate-patterns.yml` workflow ensures that all pattern definitions in the registry are syntactically correct via `scripts/ci-validate-gates.sh` [validate-patterns.yml:19-20]().

For details on the scoring algorithms and gate scripts, see [Audit & Pattern Validation Workflows](#7.2).

**Sources:** [.github/workflows/audit.yml:1-60](), [.github/workflows/validate-patterns.yml:1-20](), [scripts/ci-audit-gates.sh:1-41]()

---

## Release Infrastructure

The repository ships five public npm packages from the `tools/` directory: `loop-audit`, `loop-init`, `loop-cost`, `loop-sync`, and `loop-context` [docs/RELEASE.md:3-11](). Each has a dedicated release pipeline triggered by version tags (e.g., `loop-audit-v*`) [docs/RELEASE.md:42-61]().

### Release Pipeline Flow
The following diagram illustrates the transition from code changes to a published NPM package.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant NPM as NPM Registry
    
    Dev->>GH: Push Tag (loop-init-v*)
    GH->>GH: "release-loop-init.yml"
    GH->>GH: Build & Test (npm ci, npm test)
    GH->>GH: OIDC Auth (Trusted Publishing)
    GH->>NPM: Publish with --provenance
    Note right of NPM: @cobusgreyling/loop-init
```

The release workflows (e.g., `release-loop-init.yml`, `release-loop-audit.yml`) utilize GitHub's OIDC (OpenID Connect) for "Trusted Publishing" [docs/RELEASE.md:13-25](). They are configured with `id-token: write` permissions to support this [release-loop-init.yml:14-16](). Each release also uses the `--provenance` flag to verify the build's authenticity [release-loop-audit.yml:45]().

For details on tag naming conventions and the OIDC setup, see [NPM Release Pipelines](#7.3).

**Sources:** [docs/RELEASE.md:1-61](), [.github/workflows/release-loop-init.yml:1-41](), [.github/workflows/release-loop-audit.yml:1-47](), [.github/workflows/release-loop-cost.yml:1-47]()

---

