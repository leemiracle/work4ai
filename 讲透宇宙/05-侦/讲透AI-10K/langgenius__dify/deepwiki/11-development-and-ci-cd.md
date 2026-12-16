<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 11 Development and CI/CD · fetched 2026-11-19 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/backend-code-review/SKILL.md](.agents/skills/backend-code-review/SKILL.md)
- [.gitattributes](.gitattributes)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/linters/.yaml-lint.yml](.github/linters/.yaml-lint.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/api-tests.yml](.github/workflows/api-tests.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/build-push.yml](.github/workflows/build-push.yml)
- [.github/workflows/db-migration-test.yml](.github/workflows/db-migration-test.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/main-ci.yml](.github/workflows/main-ci.yml)
- [.github/workflows/pyrefly-diff.yml](.github/workflows/pyrefly-diff.yml)
- [.github/workflows/pyrefly-type-coverage-comment.yml](.github/workflows/pyrefly-type-coverage-comment.yml)
- [.github/workflows/pyrefly-type-coverage.yml](.github/workflows/pyrefly-type-coverage.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/tool-test-sdks.yaml](.github/workflows/tool-test-sdks.yaml)
- [.github/workflows/translate-i18n-claude.yml](.github/workflows/translate-i18n-claude.yml)
- [.github/workflows/trigger-i18n-sync.yml](.github/workflows/trigger-i18n-sync.yml)
- [.github/workflows/vdb-tests-full.yml](.github/workflows/vdb-tests-full.yml)
- [.github/workflows/vdb-tests.yml](.github/workflows/vdb-tests.yml)
- [.github/workflows/web-e2e.yml](.github/workflows/web-e2e.yml)
- [.github/workflows/web-tests.yml](.github/workflows/web-tests.yml)
- [.vite-hooks/pre-commit](.vite-hooks/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [api/AGENTS.md](api/AGENTS.md)
- [api/controllers/API_SCHEMA_GUIDE.md](api/controllers/API_SCHEMA_GUIDE.md)
- [api/tests/unit_tests/services/billing_client/conftest.py](api/tests/unit_tests/services/billing_client/conftest.py)
- [docs/BACKEND_ARCHITECTURE.md](docs/BACKEND_ARCHITECTURE.md)
- [docs/BACKEND_DATABASE_SCHEMA.md](docs/BACKEND_DATABASE_SCHEMA.md)
- [docs/BACKEND_REPOSITORIES.md](docs/BACKEND_REPOSITORIES.md)
- [docs/BACKEND_SQLALCHEMY.md](docs/BACKEND_SQLALCHEMY.md)
- [vite.config.ts](vite.config.ts)
- [web/docs/lint.md](web/docs/lint.md)

</details>



## Purpose and scope

This page provides a high-level overview of Dify’s development environment setup, testing infrastructure, CI pipelines, code quality enforcement, automated maintenance, agent skills, CLI tooling, and performance testing. The CI workflows use separate jobs for Python checks, web checks, tests, migrations, vector-database tests, and image builds [.github/workflows/style.yml:44-48](), [.github/workflows/api-tests.yml:16-19](), [.github/workflows/web-tests.yml:12-17](), [.github/workflows/db-migration-test.yml:10-13](), [.github/workflows/vdb-tests.yml:13-16](), [.github/workflows/build-push.yml:26-29]().

Sources: [.github/workflows/style.yml:44-48](), [.github/workflows/api-tests.yml:16-19](), [.github/workflows/web-tests.yml:12-17](), [.github/workflows/db-migration-test.yml:10-13](), [.github/workflows/vdb-tests.yml:13-16](), [.github/workflows/build-push.yml:26-29]()

## 11.1 Development Environment Setup

The local development environment relies on modern toolchains such as `uv` for Python dependency management and `pnpm` for frontend packages. Developers can leverage pre-configured Makefile targets to bootstrap dependencies, initialize local middleware via Docker Compose, and run database migrations [.github/workflows/style.yml:63-78](), [.github/workflows/style.yml:130-146](), [Makefile:19-47]().

For local setup with `uv` and `pnpm`, devcontainers, VS Code launch configurations, helper scripts, and Makefile targets, see [Development Environment Setup](#11.1).

Sources: [.github/workflows/style.yml:63-78](), [.github/workflows/style.yml:130-146](), [Makefile:19-47]()

## 11.2 Testing Infrastructure and Strategies

Testing is split across backend unit and integration tests, frontend Vitest suites, browser execution, database migrations, and vector-store smoke tests. API unit tests are planned across shards using `api/dev/pytest_sharding.py`, while web unit tests run in partitioned Vitest projects [.github/workflows/api-tests.yml:16-19](), [.github/workflows/api-tests.yml:40-52](), [.github/workflows/web-tests.yml:53-76](), [.github/workflows/web-tests.yml:90-113](), [.github/workflows/web-e2e.yml:91-149](), [.github/workflows/db-migration-test.yml:10-13](), [.github/workflows/db-migration-test.yml:61-67](), [.github/workflows/vdb-tests.yml:59-67]().

**Test execution map bridging Natural Language Space to Code Entity Space**

```mermaid
flowchart LR
    ApiCI["api-tests.yml"] --> Plan["pytest_sharding.py"]
    Plan --> ApiShards["API unit test shards"]
    WebCI["web-tests.yml"] --> Vitest["vp test run"]
    Vitest --> Unit["unit project shards"]
    WebCI --> Browser["browser project"]
    E2ECI["web-e2e.yml"] --> Cucumber["e2e:full"]
    MigrationCI["db-migration-test.yml"] --> Postgres["db_postgres"]
    MigrationCI --> MySQL["db_mysql"]
    VDBCI["vdb-tests.yml"] --> Stores["Chroma, pgvector, Qdrant, Weaviate"]
```

Sources: [.github/workflows/api-tests.yml:40-52](), [.github/workflows/api-tests.yml:108-131](), [.github/workflows/web-tests.yml:53-76](), [.github/workflows/web-tests.yml:90-113](), [.github/workflows/web-e2e.yml:145-149](), [.github/workflows/db-migration-test.yml:42-49](), [.github/workflows/db-migration-test.yml:96-103](), [.github/workflows/vdb-tests.yml:59-67]()

For pytest configuration and fixtures, integration-test services, Vitest sharding, migration tests, and Cucumber/Playwright suites, see [Testing Infrastructure and Strategies](#11.2).

Sources: [.github/workflows/api-tests.yml:16-19](), [.github/workflows/web-tests.yml:53-76](), [.github/workflows/web-e2e.yml:91-149](), [.github/workflows/db-migration-test.yml:10-13](), [.github/workflows/vdb-tests.yml:59-67]()

## 11.3 CI Pipeline Architecture

GitHub Actions workflows orchestrate continuous integration via path-based filters and job delegation. The `main-ci.yml` pipeline coordinates checks, while `build-push.yml` handles multi-architecture container image creation and publishing using Depot and Docker build actions [.github/workflows/main-ci.yml:23-58](), [.github/workflows/build-push.yml:26-91](), [.github/workflows/build-push.yml:143-172]().

**CI workflow and build entities mapping**

```mermaid
flowchart LR
    PullRequest["Pull request checks"] --> Style["style.yml"]
    PullRequest --> ApiTests["api-tests.yml"]
    PullRequest --> WebTests["web-tests.yml"]
    PullRequest --> Migration["db-migration-test.yml"]
    Style --> ImportLint["lint-imports"]
    Style --> Contracts["lint_response_contracts.py"]
    ApiTests --> Sharder["api/dev/pytest_sharding.py"]
    WebTests --> Setup[".github/actions/setup-web"]
    Push["Push to main or tag"] --> Build["build-push.yml"]
    Build --> ApiImage["api/Dockerfile"]
    Build --> WebImage["web/Dockerfile"]
```

Sources: [.github/workflows/style.yml:1-4](), [.github/workflows/style.yml:76-82](), [.github/workflows/api-tests.yml:40-52](), [.github/workflows/api-tests.yml:108-120](), [.github/workflows/web-tests.yml:24-26](), [.github/workflows/build-push.yml:3-12](), [.github/workflows/build-push.yml:34-91]()

For orchestration, path-based filtering, build-push behavior, ownership, and labeling details, see [CI Pipeline Architecture](#11.3).

Sources: [.github/workflows/style.yml:3-37](), [.github/workflows/build-push.yml:3-12](), [.github/workflows/build-push.yml:26-91](), [.github/workflows/build-push.yml:143-172]()

## 11.4 Code Quality and Linting

Code quality is maintained through strict static analysis tools, including Ruff for Python formatting and linting, import-linter contracts, Flask response contract checks, type check utilities (`pyrefly`, `mypy`), and Oxlint/ESLint for TypeScript [.github/workflows/style.yml:72-82](), [.github/workflows/style.yml:130-146](), [.github/workflows/style.yml:182-189]().

| Area | Representative check |
|---|---|
| Python imports and API contracts | `lint-imports`, `api/dev/lint_response_contracts.py` [.github/workflows/style.yml:76-82]() |
| Python type checking | `make type-check-core` [.github/workflows/style.yml:130-135]() |
| Dify Agent checks | `make -C dify-agent check`, `make -C dify-agent typecheck` [.github/workflows/style.yml:136-142]() |
| Web checks | `i18n:check-types`, `tsslint` [.github/workflows/style.yml:182-189]() |
| Environment files | `dotenv-linter` [.github/workflows/style.yml:144-146]() |

Sources: [.github/workflows/style.yml:72-82](), [.github/workflows/style.yml:130-146](), [.github/workflows/style.yml:182-189]()

For Ruff, Oxlint/ESLint, SuperLinter, type-checking tools, and lint contracts, see [Code Quality and Linting](#11.4).

Sources: [.github/workflows/style.yml:72-82](), [.github/workflows/style.yml:130-146](), [.github/workflows/style.yml:182-189]()

## 11.5 Automated Fixes and Code Modernization

Automated maintenance workflows such as `autofix.ci` inspect pull requests, perform code formatting, execute AST-based refactoring rules via `ast-grep`, modernize SQLAlchemy queries, and regenerate OpenAPI documentation and frontend contracts [.github/workflows/autofix.yml:23-64](), [.github/workflows/autofix.yml:72-102](), [.github/workflows/autofix.yml:104-146]().

For details on the autofix workflow, `ast-grep` rules, SQLAlchemy modernization, and generated documentation/contracts, see [Automated Fixes and Code Modernization](#11.5).

Sources: [.github/workflows/autofix.yml:23-64](), [.github/workflows/autofix.yml:72-102](), [.github/workflows/autofix.yml:104-146]()

## 11.6 AI Coding Agent Skills

Specialized AI coding agent definitions under `.agents/`, `.claude/`, and `skills/` provide automated assistance for backend and frontend code reviews, component refactoring, test generation, and translation synchronization as seen in `.github/workflows/translate-i18n-claude.yml` [.github/workflows/translate-i18n-claude.yml:1-25](), [.github/workflows/translate-i18n-claude.yml:160-169]().

For agent skill definitions and their use in code review, refactoring, testing, `difyctl`, and E2E authoring, see [AI Coding Agent Skills](#11.6).

Sources: [.github/workflows/translate-i18n-claude.yml:1-25](), [.github/workflows/translate-i18n-claude.yml:160-169]()

## 11.7 `difyctl` CLI (`cli/`) Architecture and Workflows

The `difyctl` CLI (compiled with Bun) provides administrative management and operations capabilities. It features modular command structures, device-flow authentication, HTTP clients, and strict alignment with backend server contracts [.github/workflows/style.yml:1-4]().

For the command framework, device-flow authentication, and server-contract alignment, see [difyctl CLI (cli/) Architecture and Workflows](#11.7).

Sources: [.github/workflows/style.yml:1-4]()

## 11.8 Performance and Stress Testing

Performance verification utilizes Locust suites and Server-Sent Events (SSE) load tests located in `scripts/stress-test` to validate workflow streaming endpoints and system bottlenecks under concurrent load [.github/workflows/api-tests.yml:108-131](), [.github/workflows/web-e2e.yml:145-149]().

For Locust/SSE suites, exercised endpoints, and local reproduction guidance, see [Performance and Stress Testing](#11.8).

Sources: [.github/workflows/api-tests.yml:108-131](), [.github/workflows/web-e2e.yml:145-149]()

---

