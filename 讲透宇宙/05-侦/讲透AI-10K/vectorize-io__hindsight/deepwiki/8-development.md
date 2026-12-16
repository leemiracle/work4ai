<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/code-review/SKILL.md](.claude/skills/code-review/SKILL.md)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [hindsight-api-slim/tests/test_document_tracking.py](hindsight-api-slim/tests/test_document_tracking.py)
- [hindsight-clients/go/model_document_response.go](hindsight-clients/go/model_document_response.go)
- [hindsight-control-plane/eslint.config.mjs](hindsight-control-plane/eslint.config.mjs)
- [hindsight-control-plane/knip.json](hindsight-control-plane/knip.json)
- [hindsight-control-plane/types/cytoscape-fcose.d.ts](hindsight-control-plane/types/cytoscape-fcose.d.ts)
- [scripts/hooks/lint.sh](scripts/hooks/lint.sh)

</details>



## Purpose and scope

This page orients contributors to Hindsight’s development workflow: the main code areas, local development and quality checks, generated clients, and releases. It is a parent page; use the linked child pages for detailed procedures. [CLAUDE.md:108-123]()

**Sources:** [CLAUDE.md:108-123]()

---

## Project Structure

The repository contains the core FastAPI server and memory engine in `hindsight-api-slim`, distribution packages in `hindsight-api`, `hindsight-all`, and `hindsight-all-slim`, and generated SDKs under `hindsight-clients`. Other major areas include the Next.js control plane, Rust CLI, embedded-mode tooling, integrations, tests, and documentation. [CLAUDE.md:108-123]()

The packages serve different development and distribution roles: the core server is the central implementation; clients and integrations connect other languages and frameworks to it; and the control plane, CLI, and embedded tooling provide user-facing interfaces. [CLAUDE.md:108-123]()

### Repository relationships

This diagram bridges contributor-facing concepts to repository names. It is an orientation map rather than a complete dependency graph. [CLAUDE.md:108-123]()

```mermaid
graph LR
    Contributor["Contributor workflow"] --> Core["hindsight-api-slim"]
    Core --> Distribution["hindsight-api"]
    Core --> Bundles["hindsight-all and hindsight-all-slim"]
    Core --> Clients["hindsight-clients"]
    Clients --> Integrations["hindsight-integrations"]
    Core --> ControlPlane["hindsight-control-plane"]
    Core --> RustCLI["hindsight-cli"]
    Core --> Embedded["hindsight-embed"]
    Core --> SystemTests["hindsight-system-tests"]
    Core --> Evaluations["hindsight-system-evals"]
    Core --> Extensions["hindsight-extensions"]
    Core --> DevTools["hindsight-dev"]
    Docs["hindsight-docs"] --> Contributor
```

Sources: [CLAUDE.md:108-123]()

For details, see [Project Structure](#8.1).

**Sources:** [CLAUDE.md:108-123]()

---

## Building from Source

The repository uses different toolchains across its major areas: Python development commands use `uv`, the control plane uses npm, and the Rust CLI uses Cargo. The development scripts provide shortcuts for starting the API and control plane together or independently. [CLAUDE.md:14-23](), [CLAUDE.md:42-61]()

The project’s lint hook runs checks in parallel and, in local use, can limit work to changed packages; CI or `LINT_ALL=1` enables full linting. For build commands, dependency setup, lint rules, and local Docker builds, see the child page. [scripts/hooks/lint.sh:1-6](), [scripts/hooks/lint.sh:62-76]()

**Sources:** [CLAUDE.md:14-23](), [CLAUDE.md:42-61](), [scripts/hooks/lint.sh:1-6](), [scripts/hooks/lint.sh:62-76]()

For details, see [Building from Source](#8.2).

**Sources:** [CLAUDE.md:14-23](), [scripts/hooks/lint.sh:1-6]()

---

## Testing

The development guidance describes tests for the API, control plane, and Rust CLI, alongside black-box system tests that run against local embedded PostgreSQL and a stub provider. It also points to accuracy and performance benchmark commands. [CLAUDE.md:25-32](), [CLAUDE.md:48-72](), [CLAUDE.md:90-103]()

The lint hook complements tests with Python and Node checks. Its local changed-package behavior and CI-wide behavior are described in the script; the child page explains test-suite responsibilities and CI gating in more detail. [scripts/hooks/lint.sh:1-6](), [scripts/hooks/lint.sh:62-76]()

**Sources:** [CLAUDE.md:25-32](), [CLAUDE.md:48-72](), [CLAUDE.md:90-103](), [scripts/hooks/lint.sh:1-6]()

For details, see [Testing](#8.3), including [System Tests and Stub Server](#8.3.1) and [Evaluations and Benchmarks](#8.3.2).

**Sources:** [CLAUDE.md:64-72](), [CLAUDE.md:90-103]()

---

## Client Generation from OpenAPI

The development workflow separates OpenAPI specification generation from SDK generation: regenerate the specification after endpoint changes, then regenerate the language clients as needed. The documented client-generation command covers Python, TypeScript, Rust, and Go. [CLAUDE.md:81-88]()

This parent page does not detail individual generators or post-generation steps. See the child page for the generation script and maintenance guidance. [CLAUDE.md:81-88]()

**Sources:** [CLAUDE.md:81-88]()

### From API changes to client packages

This diagram maps the API-change workflow to concrete repository commands and client directories. [CLAUDE.md:81-88](), [CLAUDE.md:114-116]()

```mermaid
flowchart LR
    Change["API endpoint change"] --> Spec["scripts/generate-openapi.sh"]
    Spec --> Generate["scripts/generate-clients.sh"]
    Generate --> Python["hindsight-clients/python"]
    Generate --> TypeScript["hindsight-clients/typescript"]
    Generate --> Rust["hindsight-clients/rust"]
    Generate --> Go["hindsight-clients/go"]
```

Sources: [CLAUDE.md:81-88](), [CLAUDE.md:114-116]()

For details, see [Client Generation from OpenAPI](#8.4).

**Sources:** [CLAUDE.md:81-88]()

---

## Release Process

The release workflow is covered in its own child page, which documents versioning, changelog generation, package ordering, and publishing targets. This parent page keeps release mechanics at a high level. **Sources:** [CLAUDE.md:108-123]()

The broader repository includes separate distribution and client packages, so release guidance should be read alongside the package map. For the specific workflow and release scripts, see [Release Process](#8.5). **Sources:** [CLAUDE.md:108-123]()

**Sources:** [CLAUDE.md:108-123]()

---

This page is an entry point for contributors. Use the child pages for focused guidance:

- [Project Structure](#8.1)
- [Building from Source](#8.2)
- [Testing](#8.3)
- [Client Generation from OpenAPI](#8.4)
- [Release Process](#8.5)

**Sources:** [CLAUDE.md:108-123]()

---

