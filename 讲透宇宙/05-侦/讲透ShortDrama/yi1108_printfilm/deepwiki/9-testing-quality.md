<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 9 Testing & Quality · fetched 2026-11-12 -->

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/pytest.ini
- backend/requirements-dev.txt
- backend/tests/conftest.py
- backend/tests/test_billing_integration.py

</details>



## Purpose and Scope

The `printfilm` backend relies on a comprehensive `pytest` suite designed to validate core domain logic, task state transitions, and billing mechanics [backend/tests/test_billing_integration.py:1-197] under simulated concurrent conditions. Because AI pipelines involve non-deterministic upstream calls and credit ledgers, testing prioritizes database transaction isolation, mocking external pricing networks, and validating strict pre-authorization rules.

This page serves as a high-level overview of the testing methodology. For detailed implementation guides and coverage breakdowns, see the child pages:
- [Test Infrastructure](#9.1) — conftest fixtures, pytest.ini configuration, development requirements, and integration test patterns.
- [Domain Test Coverage Map](#9.2) — coverage of pricing, seedance segments, fragments, task runtimes, and TTS fallbacks.

---

## Test Suite Architecture & Conventions

The test suite is structured around `pytest` and `pytest-asyncio`, configured via `[pytest]` settings in `backend/pytest.ini` [backend/pytest.ini:1-6]. Test dependencies are declared in `backend/requirements-dev.txt` [backend/requirements-dev.txt:1-4]. To prevent accidental modification or pollution of production data, integration tests enforce automatic database name derivation and transaction rollback per test case [backend/tests/conftest.py:1-166].

```mermaid
graph TD
    pytestIni["pytest.ini"] --> testRunner["pytest Runner"]
    devReqs["requirements-dev.txt"] --> testRunner
    testRunner --> conftest["conftest.py Fixtures"]
    conftest --> dbSession["db_session (AsyncSession)"]
    dbSession --> billingTest["test_billing_integration.py"]

    style pytestIni fill:#none
    style testRunner fill:#none
    style devReqs fill:#none
    style conftest fill:#none
    style dbSession fill:#none
    style billingTest fill:#none
```
*Figure 1: Test execution and fixture bootstrapping flow.*

Sources: [backend/pytest.ini:1-5](), [backend/requirements-dev.txt:1-3](), [backend/tests/conftest.py:1-165](), [backend/tests/test_billing_integration.py:1-197]()

---

## Child Page References

- **Test Infrastructure**: Covers the details of `_resolve_test_database_url` and `_ensure_test_database` in `backend/tests/conftest.py`, `skip_tokenfree_pricing_network` and `billing_enabled` test fixtures, and session rollback strategies. See [Test Infrastructure](#9.1).
- **Domain Test Coverage Map**: Details specific test files covering billing lifecycle verification (`test_freeze_settle_refunds_unused_estimate`, `test_ensure_balance_rejects_insufficient_funds`), task state management, and edge-case mocking. See [Domain Test Coverage Map](#9.2).

---

