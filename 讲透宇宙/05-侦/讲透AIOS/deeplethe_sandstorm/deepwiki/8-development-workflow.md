<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 8 Development Workflow · fetched 2026-11-16 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-typescript.yml](.github/workflows/ci-typescript.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-policy.yml](.github/workflows/pr-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/dev/panel.sh](scripts/dev/panel.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the development workflow for Sandstorm, covering contribution guidelines, continuous integration (CI) enforcement, and local developer harnesses. Detailed technical specifications, deep-dive procedures, and experimental proofs of concept are maintained in the respective child pages:
- For contribution rules and CI pipeline definitions, see [CI Pipelines & Contribution Policy](#8.1).
- For local harness execution scripts and experiments, see [Developer Scripts & Experiments](#8.2).

Sources: `CONTRIBUTING.md:1-54`, `.github/workflows/ci.yml:1-17`

---

## CI Pipelines & Contribution Policy

Sandstorm enforces a strict branch and contribution model to ensure code quality and traceability. Daily development targets the `dev` branch, while `main` represents the stable release line [CONTRIBUTING.md:3-8]. Pull requests to `main` are restricted exclusively to the `dev` branch via automated policy enforcement (`.github/workflows/pr-policy.yml`) [CONTRIBUTING.md:7-8, .github/workflows/pr-policy.yml:9-30].

Automated validation runs across multiple environments using GitHub Actions, validating Rust targets, Python benchmarks, agent environments, TypeScript SDKs, and Model Context Protocol (MCP) toolchains [.github/workflows/ci.yml:16-117]. Additionally, every commit requires a Developer Certificate of Origin (DCO) sign-off (`git commit --signoff`) [CONTRIBUTING.md:17-27].

For full details regarding pipeline configurations, matrix builds, backend labeling (`backend:gvisor` vs `backend:firecracker`), and branch restrictions, see [CI Pipelines & Contribution Policy](#8.1).

### CI and Branch Promotion Flow

```mermaid
graph TD
    sub1[""Developer Commit""] -->|"git commit --signoff"| sub2[""dev Branch""]
    sub2 -->|push event| sub3[".github/workflows/ci.yml"]
    sub3 -->|rust target| sub4["cargo test --all"]
    sub3 -->|python target| sub5["test_agent_env.py"]
    sub2 -->|"PR promotion"| sub6[".github/workflows/pr-policy.yml"]
    sub6 -->|validation gate| sub7["main Branch"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `.github/workflows/ci.yml:1-117`, `.github/workflows/pr-policy.yml:1-31`, `CONTRIBUTING.md:1-28`

---

## Developer Scripts & Experiments

Local development leverages orchestration scripts located in the `scripts/dev/` directory to spin up master control planes, configure node agents, execute mTLS handshakes, and validate single-node or multi-node topologies [scripts/dev/panel.sh:15-88]. For instance, `scripts/dev/panel.sh` automates a comprehensive end-to-end test of the web panel, token generation, API endpoints (`/v1/node-bootstrap`), and `systemd` service provisioning [scripts/dev/panel.sh:15-82].

Experimental architectures (such as userfaultfd (`UFFD`) and `memfd` live-fork proofs of concept) are staged separately before integration into the primary `sandstorm-core` or `sandstorm-vmm` crates. 

For a complete breakdown of the developer harness utilities, testing scripts, and experimental features, see [Developer Scripts & Experiments](#8.2).

### Local Developer Harness Architecture

```mermaid
graph TD
    sub1[""Harness Entrypoint""] -->|"shell invocation"| sub2["scripts/dev/panel.sh"]
    sub2 -->|binary execution| sub3["sandstormd serve"]
    sub3 -->|token issuance| sub4["/v1/node-bootstrap"]
    sub2 -->|service install| sub5["sandstorm-node.service"]
    sub2 -->|metrics query| sub6["/v1/nodes"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `scripts/dev/panel.sh:1-99`, `CONTRIBUTING.md:29-54`

---

