<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 9 Testing and Quality Infrastructure · fetched 2026-11-13 -->

# Testing and Quality Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/e2e-stack/oidc-profile.sh](.github/e2e-stack/oidc-profile.sh)
- [tests/e2e/AGENTS.md](tests/e2e/AGENTS.md)
- [tests/e2e/CONTRIBUTING.md](tests/e2e/CONTRIBUTING.md)
- [tests/e2e/access_control/access_control_client.py](tests/e2e/access_control/access_control_client.py)
- [tests/e2e/access_control/test_access_control_e2e.py](tests/e2e/access_control/test_access_control_e2e.py)
- [tests/e2e/access_control/test_model_access_group_e2e.py](tests/e2e/access_control/test_model_access_group_e2e.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/coverage_registry/management_cases.py](tests/e2e/coverage_registry/management_cases.py)
- [tests/e2e/coverage_registry/mgmt.yaml](tests/e2e/coverage_registry/mgmt.yaml)
- [tests/e2e/e2e_config.py](tests/e2e/e2e_config.py)
- [tests/e2e/e2e_http.py](tests/e2e/e2e_http.py)
- [tests/e2e/gateway/stage_mirror_ci_config.yml](tests/e2e/gateway/stage_mirror_ci_config.yml)
- [tests/e2e/management/jwt_actors.py](tests/e2e/management/jwt_actors.py)
- [tests/e2e/management/management_client.py](tests/e2e/management/management_client.py)
- [tests/e2e/management/test_config_misc_endpoints_e2e.py](tests/e2e/management/test_config_misc_endpoints_e2e.py)
- [tests/e2e/management/test_jwt_management_e2e.py](tests/e2e/management/test_jwt_management_e2e.py)
- [tests/e2e/management/test_key_lifecycle_e2e.py](tests/e2e/management/test_key_lifecycle_e2e.py)
- [tests/e2e/management/test_key_management_e2e.py](tests/e2e/management/test_key_management_e2e.py)
- [tests/e2e/management/test_management_e2e.py](tests/e2e/management/test_management_e2e.py)
- [tests/e2e/management/test_mcp_lifecycle_e2e.py](tests/e2e/management/test_mcp_lifecycle_e2e.py)
- [tests/e2e/management/test_model_test_connection_e2e.py](tests/e2e/management/test_model_test_connection_e2e.py)
- [tests/e2e/management/test_team_management_e2e.py](tests/e2e/management/test_team_management_e2e.py)
- [tests/e2e/models.py](tests/e2e/models.py)
- [tests/e2e/proxy_client.py](tests/e2e/proxy_client.py)
- [tests/e2e/pytest.ini](tests/e2e/pytest.ini)
- [tests/e2e/transport.py](tests/e2e/transport.py)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/_support/manifest.py](tests/integration/_support/manifest.py)
- [tests/integration/_support/ordering.py](tests/integration/_support/ordering.py)
- [tests/integration/_support/redis_process.py](tests/integration/_support/redis_process.py)
- [tests/integration/_support/sharding.py](tests/integration/_support/sharding.py)
- [tests/integration/compatibility/test_missing_body_param_status.py](tests/integration/compatibility/test_missing_body_param_status.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/database/test_harness_lifecycle.py](tests/integration/database/test_harness_lifecycle.py)
- [tests/integration/providers/test_assistants_evals_wire.py](tests/integration/providers/test_assistants_evals_wire.py)
- [tests/integration/providers/test_provider_lookup_status.py](tests/integration/providers/test_provider_lookup_status.py)
- [tests/integration/run.py](tests/integration/run.py)
- [tests/integration/sdk/conftest.py](tests/integration/sdk/conftest.py)
- [tests/integration/sdk/test_owned_redis_ports.py](tests/integration/sdk/test_owned_redis_ports.py)
- [tests/integration/streaming/test_assistants_evals_stream.py](tests/integration/streaming/test_assistants_evals_stream.py)
- [tests/unit/integration_support/test_ordering.py](tests/unit/integration_support/test_ordering.py)
- [tests/unit/integration_support/test_sharding.py](tests/unit/integration_support/test_sharding.py)
- [tests/unit/test_integration_run.py](tests/unit/test_integration_run.py)

</details>



This section provides a high-level overview of the comprehensive testing and quality assurance infrastructure employed in LiteLLM. Given the system's complexity — spanning a Python SDK, a FastAPI-based proxy server, over 100 provider integrations, and advanced capabilities — a multifaceted test suite and strict CI quality gates ensure correctness and reliability throughout development.

The testing infrastructure embraces a broad spectrum of test types, from isolated unit tests under `tests/unit/` to full end-to-end (e2e) scenarios under `tests/e2e/` involving live proxy and provider services [tests/e2e/CONTRIBUTING.md:1-3](). These tests are supported by fixtures, caching mechanisms, and replay capabilities to balance thoroughness, speed, and cost control.

This page is a parent overview and links out to child pages for detailed documentation of the test suites, fixtures, quota management, and coverage registries.

For details on unit and integration suites, see [Unit and Integration Test Suites](#9.1). For details on e2e suites, see [End-to-End Tests and Coverage Registry](#9.2).

Sources: `tests/e2e/conftest.py:1-169](), [tests/e2e/CONTRIBUTING.md:1-3]()

---

## 9.1 Unit and Integration Test Suites

The LiteLLM test organization separates fast unit tests (`tests/unit/`) from integration and feature-specific suites [tests/integration/README.md:1-3](). Unit tests cover core SDK modules, individual provider adapters, and proxy internals like authentication, routing, and guardrails. Integration suites test combinations of components across defined groups (such as `management`, `accounting`, `database`, `providers`, `extensions`, `mcp`, `sdk`, and `cost`), driven via `tests/integration/run.py` [tests/integration/README.md:10-11]().

Tests rely heavily on shared fixtures defined in `conftest.py`, VCR fixtures to record and replay provider network interactions, and provider caches to simulate responses without live network calls. Adding tests for a new provider involves registering mock payloads, testing model translation, and verifying error handling.

For comprehensive details on directory organization, conftest configuration, cost calculation harnesses, and adding new provider tests, see [Unit and Integration Test Suites](#9.1).

Sources: `tests/integration/README.md:1-28](), [.github/workflows/test-unit.yml:1-184]()

---

## 9.2 End-to-End Tests and Coverage Registry

The `tests/e2e/` directory contains live end-to-end suites that validate product correctness against a running proxy instance and real provider APIs [tests/e2e/CONTRIBUTING.md:1-3](). The proxy client harness (`tests/e2e/proxy_client.py`) coordinates HTTP requests, spend tracking, and authentication flows, supporting multi-replica environments and polling bounds defined in `tests/e2e/e2e_config.py` [tests/e2e/proxy_client.py:1-127](), [tests/e2e/e2e_config.py:1-146]().

End-to-end coverage is tracked using coverage registry YAML files (`tests/e2e/coverage_registry/`) that tie test cases to specific proxy routes and provider capabilities [tests/e2e/coverage_registry/mgmt.yaml:1-36](). Suites also cover quota management, conversational workloads (`llm_conversational`), authentication via Keycloak IdP (`tests/e2e/conftest.py:83-107](), [tests/e2e/CONTRIBUTING.md:30-61]`), and record-replay provider caching. Code-coverage gate scripts ensure new features are adequately tested before merging.

For detailed documentation on the proxy client harness, coverage registries, provider cache record-replay, quota management, and coverage gate scripts, see [End-to-End Tests and Coverage Registry](#9.2).

Sources: `tests/e2e/proxy_client.py:1-127](), [tests/e2e/e2e_config.py:1-146](), [tests/e2e/conftest.py:83-107](), [tests/e2e/CONTRIBUTING.md:30-61]()

---

## Quality Gates and Continuous Integration (CI)

LiteLLM enforces rigorous quality gates in its CI pipelines (GitHub Actions and CircleCI) that combine static analysis, linting (`ruff`, `basedpyright`), test quality checks, and code-coverage verification.

- **Linting and Type Discipline:** Ruff checks code style, while `basedpyright` enforces strict type checking. Budgets are ratcheted against the merge base to prevent error count regression [.github/workflows/test-linting.yml:1-179]().
- **Test Quality Gates:** Scripts such as `scripts/test_quality_gate.py` detect anti-patterns like zero-assert tests, raw environment writes, or global state mutations [Makefile:1-131]().
- **Gate Slot Locking:** To avoid machine-wide resource contention during parallel local runs or CI jobs, heavy checks queue on a slot lock managed by `scripts/gate_slot_lock.py` [Makefile:59-70]().

### CI Workflow Summary Diagram

```mermaid
flowchart TD
    PR["PushedPullRequest"] --> Checkout["CheckoutCode"]
    Checkout --> FetchBase["FetchMergeBaseSHA"]
    FetchBase --> SetupEnv["SetupPythonAndRustEnvs"]
    SetupEnv --> InstallDeps["InstallDepsAndGeneratePrismaClient"]
    InstallDeps --> RunLinting["RunLintingAndStaticChecks"]
    InstallDeps --> RunTests["RunTestSuites"]

    RunLinting --> RuffLint["RuffLintCheckAndBudgetGate"]
    RunLinting --> BasedPyrightLint["BasedPyrightTypeCheckingAndBudgetGate"]
    RunLinting --> TestQualityLint["TestQualityChecksAndBudgetGate"]

    RunTests --> UnitTests["UnitAndIntegrationTests_tests_unit"]
    RunTests --> E2ETests["EndToEndTests_tests_e2e"]

    RuffLint --> GateDecision["GateDecision"]
    BasedPyrightLint --> GateDecision
    TestQualityLint --> GateDecision
    UnitTests --> GateDecision
    E2ETests --> GateDecision

    GateDecision --> MergeAllowed["AllowMergeIfGatesPass"]
    GateDecision --> MergeBlocked["BlockMergeIfGatesFail"]
```

Sources: [.github/workflows/test-linting.yml:1-179](), [Makefile:1-131]()

---

## Natural Language to Code Entity Mapping

This mapping associates high-level testing concepts with their concrete code representations in the repository.

### Test Architecture Mapping

```mermaid
flowchart LR
    NLUnit["UnitAndIntegrationTests"]
    NLE2E["EndToEndTests"]
    NLCIGates["CIQualityGates"]

    NLUnit --> CTestsUnit["tests_unit"]
    NLUnit --> CTestsIntegration["tests_integration_run_py"]
    
    NLE2E --> CProxyClient["tests_e2e_proxy_client_py"]
    NLE2E --> CCoverageRegistry["tests_e2e_coverage_registry"]
    NLE2E --> CConftest["tests_e2e_conftest_py"]

    NLCIGates --> CRuff["scripts_ruff_strict_gate_py"]
    NLCIGates --> CTypeGate["scripts_type_discipline_gate_py"]
    NLCIGates --> CTestQualityGate["scripts_test_quality_gate_py"]
```

Sources: `tests/e2e/proxy_client.py:1-127](), [tests/e2e/conftest.py:1-169](), [Makefile:1-131]()

---

# Sources

- [.github/workflows/test-linting.yml:1-179]()
- [.github/workflows/test-unit.yml:1-184]()
- [Makefile:1-131]()
- [tests/e2e/CONTRIBUTING.md:1-61]()
- [tests/e2e/conftest.py:1-169]()
- [tests/e2e/e2e_config.py:1-146]()
- [tests/e2e/proxy_client.py:1-127]()
- [tests/integration/README.md:1-28]()

---

