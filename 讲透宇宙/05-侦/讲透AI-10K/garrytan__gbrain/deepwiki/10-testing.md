<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 10 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/heavy-tests.yml](.github/workflows/heavy-tests.yml)
- [.github/workflows/stress.yml](.github/workflows/stress.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/TESTING.md](docs/TESTING.md)
- [scripts/e2e-matrix.ts](scripts/e2e-matrix.ts)
- [scripts/e2e-provider-key-notice.sh](scripts/e2e-provider-key-notice.sh)
- [scripts/require-executed-tests.ts](scripts/require-executed-tests.ts)
- [test/hook-push-spawn-env.test.ts](test/hook-push-spawn-env.test.ts)
- [test/paid-lanes-switch-5903.test.ts](test/paid-lanes-switch-5903.test.ts)
- [test/scripts/ci-gates.test.ts](test/scripts/ci-gates.test.ts)
- [test/scripts/ci-runner-routing.test.ts](test/scripts/ci-runner-routing.test.ts)
- [test/scripts/e2e-matrix.test.ts](test/scripts/e2e-matrix.test.ts)
- [test/scripts/e2e-provider-key-notice.test.ts](test/scripts/e2e-provider-key-notice.test.ts)
- [test/scripts/e2e-wiring.test.ts](test/scripts/e2e-wiring.test.ts)
- [test/scripts/heavy-door-workflow.test.ts](test/scripts/heavy-door-workflow.test.ts)

</details>



The purpose of this page is to provide a high-level overview of the GBrain test suite architecture, covering unit tests, end-to-end (E2E) tiers, fixtures, sharding and parallel test runners, Docker Compose integration, and CI/CD pipelines. This serves as a parent overview, linking to specialized child sections for detailed examination.

For details on individual sub-topics, see the child pages:
- [Unit Tests](#10.1)
- [End-to-End Tests & Fixtures](#10.2)
- [CI Workflows, Sharding & Code Ratchets](#10.3)

---

### Testing Strategy & Command Tiers

Testing is executed via multiple layered command tiers, balancing speed and coverage according to the scope of recent changes and developer goals:

| Command | Coverage | Execution Time | Typical Use Case |
|---|---|---|---|
| `bun run test` | Parallel unit tests (fast) with 10 weighted shards plus serial pass | A few minutes | Default inner edit loop |
| `bun run verify` | CI gate: typechecks, schema guards, admin build, eval checks, parallelized with test sharding | ~1 minute | Pre-push/stable branch gating |
| `bun run test:full` | Combines `verify`, unit and slow-path tests, plus selected smart E2E tests | 3–5 minutes | Pre-merge sanity verification |
| `bun run ci:local` | Full local gate inside Docker Compose with unit/E2E shards, slow lanes, and security scans | Corpus-dependent | Full local validation before shipping |
| `bun run test:slow` | Cold-path correctness tests (`*.slow.test.ts`) | Seconds to minutes | Testing infrequently touched code |
| `bun run test:serial` | Quarantined `*.serial.test.ts` executed serially via 4 pooled workers | Few minutes | Debugging flaky or long tests |
| `bun run test:e2e` | Real PostgreSQL + pgvector backed E2E tests over sharded databases | 5–10 minutes | Pre-ship and nightly integration|
| `bun run test:heavy` | Ops-shape shell scripts under `tests/heavy/` | Up to 75 minutes | Label-gated and nightly heavy operations |
| `bun run test:admin` | Browser tests for the admin dashboard (`admin/e2e/*.pw.ts`) | Variable | Admin UI validation |
| `bun run test:compile-smoke` | Self-update binary integrity under real Bun compilation | ~5 seconds | Testing binary self-update mechanics |

Tests requiring database access demand explicit `DATABASE_URL` environment setup. The test harness enforces safety by requiring test-specific database names to avoid data loss or corruption [docs/TESTING.md:19-22]().

Sources: [docs/TESTING.md:10-43]()

---

### Testing Infrastructure & Code Mapping

The testing framework bridges high-level test concepts to concrete code entities, test runners, and engine subsystems:

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["Natural Language Testing Tiers"]
    UT["Unit Tests (*.test.ts)"]
    SUT["Serial Tests (*.serial.test.ts)"]
    SlowT["Slow Tests (*.slow.test.ts)"]
    E2ET["E2E Tests (test/e2e/*.test.ts)"]
    HeavyT["Heavy Ops Tests (tests/heavy/*.sh)"]
    AdminT["Admin Browser Tests (admin/e2e/*.pw.ts)"]
  end

  subgraph Test_Runners ["Test Runner Scripts & Tools"]
    BunTest["bun test"]
    RunUnitParallel["scripts/run-unit-parallel.sh"]
    RunSerialTests["scripts/run-serial-tests.sh"]
    RunE2E["scripts/run-e2e.sh"]
    RunHeavy["bun run test:heavy"]
    RunAdmin["bun run test:admin"]
    ShardingTS["scripts/sharding.ts"]
    VerifyTS["scripts/verify-nightly-e2e.ts"]
    ClassifyShardsTS["scripts/classify-full-e2e-shards.ts"]
  end

  subgraph Engines_Fixtures ["Engines and Fixtures"]
    PGLiteEngine["PGLiteEngine"]
    PostgresEngine["PostgresEngine (pgvector/pgvector:pg16)"]
    PGLiteSnapshot["test/fixtures/pglite-snapshot.tar"]
    PostgresBootstrap["setupDB() / teardownDB()"]
  end

  UT --> BunTest
  SUT --> BunTest
  SlowT --> BunTest
  E2ET --> BunTest
  AdminT --> BunTest

  BunTest -- "Parallel execution" --> RunUnitParallel
  BunTest -- "Serial execution" --> RunSerialTests
  BunTest -- "E2E execution" --> RunE2E
  BunTest -- "Heavy execution" --> RunHeavy
  BunTest -- "Admin execution" --> RunAdmin

  RunUnitParallel --> ShardingTS
  RunE2E --> ShardingTS
  RunUnitParallel --> PGLiteSnapshot
  RunSerialTests --> PGLiteSnapshot
  PGLiteSnapshot --> PGLiteEngine

  RunE2E --> PostgresBootstrap
  PostgresBootstrap --> PostgresEngine

  E2ET --> PostgresEngine
  HeavyT --> PostgresEngine

  VerifyTS -- "Verifies E2E coverage" --> ClassifyShardsTS
```

- **Unit tests** (`*.test.ts`) leverage sharding logic from `scripts/sharding.ts` coordinated by `scripts/run-unit-parallel.sh`. They run isolated against an in-memory snapshot of the PGLite schema to speed startup and prevent repeated migrations [docs/TESTING.md:12-14](), [scripts/structural-suites.tsv:5-80]().
- **Serial quarantined tests** (`*.serial.test.ts`) are run serially by `bun run test:serial` to contain known flaky or slow cases [docs/TESTING.md:38]().
- **E2E tests** (`test/e2e/*.test.ts`) are executed sequentially within shards by `scripts/run-e2e.sh` targeting real Postgres + pgvector installations [docs/TESTING.md:40]().
- **Heavy ops tests** (`tests/heavy/*.sh`) cover stress, concurrency, memory, and daemon lifecycle scenarios under `tests/heavy/` [docs/TESTING.md:42](). These are run via `bun run test:heavy` and often involve Docker Compose for isolated environments [heavy-tests.yml:104-105]().
- **Admin browser tests** (`admin/e2e/*.pw.ts`) validate the admin dashboard UI [docs/TESTING.md:43]().

Sources: [docs/TESTING.md:12-43](), [scripts/structural-suites.tsv:5-80](), [.github/workflows/heavy-tests.yml:104-105]()

---

### Unit Tests

The unit test suite covers core subsystems: markdown parsing, chunking, sync, parity checks between CLI and MCP, configuration files, import pipelines, migrations, doctor health checks, blob storage, and slug normalization. Tests run rapidly without needing a live database by default. Many tests are classified as "structural suites" where assertions read repository source or documentation text, ensuring consistency between code and documentation [scripts/structural-suites.tsv:1-4]().

For details on test file mappings, guard behaviors, and public-export checks, see [Unit Tests](#10.1).

Sources: [docs/TESTING.md:12-14](), [scripts/structural-suites.tsv:1-4]()

---

### End-to-End Tests & Fixtures

The E2E test suite verifies system integration, cross-subsystem orchestration, transactional integrity, and external dependencies against real PostgreSQL + pgvector deployments. It utilizes a 3-tier structure, sequential shard runners to prevent race conditions during database resets, and heavy ops simulations under `tests/heavy/`. The `jsonb-parity` job, for instance, specifically targets a JSONB double-encode bug class that only manifests on real Postgres, ensuring no silent skips [e2e.yml:44-51](). Fixtures include a PGLite snapshot used for faster test setup [e2e.yml:81-89]().

For details, see [End-to-End Tests & Fixtures](#10.2).

Sources: [e2e.yml:44-51](), [e2e.yml:81-89](), [docs/TESTING.md:40]()

---

### CI Workflows, Sharding & Code Ratchets

Continuous Integration leverages GitHub Actions workflows (`test.yml`, `e2e.yml`, `heavy-tests.yml`, `stress.yml`) to orchestrate parallelized testing across Ubicloud runner fleets [docs/TESTING.md:47-60](). It includes shard and parallel test runner scripts, Docker Compose test automation, structural suites, and module-size ratchet enforcement. The `test.yml` workflow handles unit tests, while `e2e.yml` manages E2E tests, and `heavy-tests.yml` runs resource-intensive operations. Concurrency groups are used to cancel superseded runs, optimizing runner usage [test.yml:54-66](). The `stress.yml` workflow is called for repeated-run lanes, such as stress testing changed files or race hunts [stress.yml:1-18]().

For comprehensive details, see [CI Workflows, Sharding & Code Ratchets](#10.3).

Sources: [test.yml:1-144](), [e2e.yml:1-120](), [heavy-tests.yml:1-149](), [stress.yml:1-127](), [docs/TESTING.md:47-60](), [test.yml:54-66]()

---

### Navigation to Subsections

- [Unit Tests](#10.1) — The unit test suite: markdown/chunking/sync/parity/config/import/migration/doctor/storage/slug tests, pathological and crash-robot suites, db guards, preload guards, and public-export checks.
- [End-to-End Tests & Fixtures](#10.2) — 3-tier E2E architecture, Postgres bootstrap helpers, MCP tests, fixtures and goldens, bench-vs-openclaw, and heavy ops tests in tests/heavy and tests/docker.
- [CI Workflows, Sharding & Code Ratchets](#10.3) — GitHub Actions (test, e2e, heavy-tests, persistence-validation, native-locks, release, semgrep, osv-scanner, actionlint), shard/parallel test runners and weights, Ubicloud runner routing, docker-compose CI, structural suites, and the module-size ratchet enforcement.

---

