<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 7 Testing & Tooling · fetched 2026-11-13 -->

# Testing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/learnharness/LICENSE](skills/learnharness/LICENSE)
- [skills/learnharness/SKILL.md](skills/learnharness/SKILL.md)
- [skills/learnharness/references/data-format.md](skills/learnharness/references/data-format.md)
- [skills/learnharness/scripts/_data.py](skills/learnharness/scripts/_data.py)
- [skills/learnharness/scripts/graph.py](skills/learnharness/scripts/graph.py)
- [skills/learnharness/scripts/sessions.py](skills/learnharness/scripts/sessions.py)
- [tests/fixtures/golden-data/README.md](tests/fixtures/golden-data/README.md)
- [tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json](tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json)
- [tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json](tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json)
- [tests/fixtures/golden-data/graph/chains.jsonl](tests/fixtures/golden-data/graph/chains.jsonl)
- [tests/fixtures/golden-data/graph/coverage.jsonl](tests/fixtures/golden-data/graph/coverage.jsonl)
- [tests/fixtures/golden-data/graph/nodes.jsonl](tests/fixtures/golden-data/graph/nodes.jsonl)
- [tests/fixtures/golden-data/graph/positions.json](tests/fixtures/golden-data/graph/positions.json)
- [tests/fixtures/golden-data/graph/render-settings.json](tests/fixtures/golden-data/graph/render-settings.json)
- [tests/fixtures/golden-data/graph/sessions.jsonl](tests/fixtures/golden-data/graph/sessions.jsonl)
- [tests/fixtures/golden-data/graph/sources.json](tests/fixtures/golden-data/graph/sources.json)
- [tests/schema-stamps.test.ts](tests/schema-stamps.test.ts)
- [tests/skills/README.md](tests/skills/README.md)
- [tests/skills/test_data_helpers.py](tests/skills/test_data_helpers.py)
- [tests/skills/test_graph.py](tests/skills/test_graph.py)
- [tests/skills/test_sessions.py](tests/skills/test_sessions.py)
- [tests/skills/test_skill.py](tests/skills/test_skill.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the testing strategy, validation suites, and auxiliary tooling supporting LearnHarness. The test architecture relies on deterministic execution via Node's native test runner (`node:test` through `tsx`) without external network or LLM dependencies `[tests/skills/README.md:3-18]()`. 

For deep technical dives into test implementation details, smoke testing, fixture structures, and the Python skill package, refer to the child pages:
- [Test Suites & Fixtures](#7.1)
- [LearnHarness Skill (Python)](#7.2)

Sources: `tests/skills/README.md:3-18`, `tests/schema-stamps.test.ts:1-28`

---

## Testing Strategy & Seam Isolation

The test runner operates against isolated temporary directories via the `LH_DATA_DIR` environment variable seam `[tests/schema-stamps.test.ts:20-22]()`. This guarantees that write operations, schema stamp migrations, and ledger reads execute in isolation without polluting user data directories.

```mermaid
flowchart TB
    TestRunner["node:test via tsx"] -->|Sets LH_DATA_DIR| TempEnv["Isolated Temp Directory"]
    TempEnv --> ChatStore["chatStore in src/store/chats.ts"]
    TempEnv --> GraphStore["graphStore in src/store/graph.ts"]
    TempEnv --> FormatGuard["assertGraphFormat in src/store/graph-format.ts"]
    FormatGuard -->|Enforces Version| StampedRead["Read Operations"]

    subgraph NaturalLanguage["Test Architecture Concepts"]
        NL1["Deterministic Execution"]
        NL2["Schema Versioning & Lazy v1"]
        NL3["Golden Fixture Verification"]
    end

    NL1 -.-> TestRunner
    NL2 -.-> FormatGuard
    NL3 -.-> TempEnv
```
*Diagram 1: Test Infrastructure and Seam Isolation mapping architectural testing concepts to runtime code entities.*

Sources: `tests/schema-stamps.test.ts:20-28`, `src/store/chats.ts:24-25`, `src/store/graph.ts:24-25`

---

## 7.1. Test Suites & Fixtures

The test suite validates markup rendering using `renderToStaticMarkup`, HTTP route integration tests isolated under `LH_DATA_DIR`, schema stamps, and golden-data fixtures `[tests/fixtures/golden-data/README.md:1-15, tests/schema-stamps.test.ts:9-12]()`. Golden fixtures consist of real, unedited application records that ensure compatibility across schema updates.

For full details on render smoke tests, ledger verification, and schema version enforcement, see [Test Suites & Fixtures](#7.1).

Sources: `tests/fixtures/golden-data/README.md:1-48`, `tests/schema-stamps.test.ts:1-118`

---

## 7.2. LearnHarness Skill (Python)

Auxiliary Python tooling resides under `skills/learnharness/` and exposes external agent capabilities interacting with session data and knowledge graph ledgers `[skills/learnharness/SKILL.md:1-5]()`. This package includes structured parsers like `sessions.py` and `graph.py`, data format references, and dedicated Python integration tests `[tests/skills/README.md:9-14]()`.

For full details on the python agent skill layout and verification scripts, see [LearnHarness Skill (Python)](#7.2).

Sources: `skills/learnharness/SKILL.md:1-10`, `tests/skills/README.md:9-18`

---

## Data and Fixture Verification Pipeline

Golden fixtures and schema version stamps ensure that disk storage formats remain consistent across application updates and migrations `[tests/fixtures/golden-data/README.md:3-15]()`.

```mermaid
flowchart TB
    FixtureDir["tests/fixtures/golden-data/"] -->|Copies verifiably| TempDir["Temporary Test Directory"]
    TempDir --> ReadPath["Production Read Choke Points"]
    ReadPath --> CheckStamp["assertGraphFormat / Lazy v1 checks"]
    CheckStamp -->|Valid Version| Pass["Test Suite Passes"]
    CheckStamp -->|Newer Version| Fail["Honest Refusal (Downgrade Guard)"]

    subgraph CodeSpace["Code Entities"]
        CS1["chatStore.getChat in src/store/chats.ts"]
        CS2["graphStore.readNodes in src/store/graph.ts"]
        CS3["readRenderSettings in src/store/render-settings.ts"]
    end

    ReadPath -.-> CS1
    ReadPath -.-> CS2
    ReadPath -.-> CS3
```
*Diagram 2: Golden Fixtures and Schema Enforcement Pipeline linking fixture files to core validation modules.*

Sources: `tests/fixtures/golden-data/README.md:9-15`, `tests/schema-stamps.test.ts:50-65`, `skills/learnharness/scripts/_data.py:87-114`

---

