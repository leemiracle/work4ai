<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 9 Testing & Quality · fetched 2026-11-19 -->

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/services/test_visual_data_extractor.py](backend/tests/services/test_visual_data_extractor.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_evidence_accordion_label_logic.py](backend/tests/test_evidence_accordion_label_logic.py)
- [backend/tests/test_oauth_token_monitoring_executor_wix.py](backend/tests/test_oauth_token_monitoring_executor_wix.py)
- [backend/tests/test_phase2_linguistic_analysis.py](backend/tests/test_phase2_linguistic_analysis.py)
- [backend/tests/test_phase3_prompt_tightening.py](backend/tests/test_phase3_prompt_tightening.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [backend/tests/test_subscription_provider_detection.py](backend/tests/test_subscription_provider_detection.py)
- [backend/tests/test_wordpress_oauth_content.py](backend/tests/test_wordpress_oauth_content.py)
- [backend/tests/test_wordpress_publisher_dispatch.py](backend/tests/test_wordpress_publisher_dispatch.py)

</details>



## Purpose & Scope

This page provides a high-level overview of ALwrity's testing architecture, quality assurance workflows, pytest suites, fixture management, and maintenance tooling. ALwrity enforces rigorous test coverage across its FastAPI backend services, Semantic Intelligence Framework (SIF) pipelines, and route registration modules to guarantee enterprise reliability.

For detailed technical breakdowns, refer to the child pages:
- [Backend Test Suites & Fixtures](#9.1) — Covers the `tests/` layout, conftest patterns, database isolation, SIF regression tests, and smoke tests.
- [Scripts, Migrations & Maintenance Tooling](#9.2) — Covers `backend/scripts/`, database schema migrations, enum/constraint updates, and CI lint guards.

---

## 1. Test Architecture & Pytest Suites Overview

The backend test suite resides under `backend/tests/` and is powered by `pytest`. Tests are structured to isolate functional components—ranging from subscription provider heuristics [backend/tests/test_subscription_provider_detection.py:1-20]() to enterprise SEO services [backend/tests/test_enterprise_gsc_services.py:25-50]().

```mermaid
graph TD
    A["PytestRunner"] --> B["UnitTests[backend/tests/test_subscription_provider_detection.py]"]
    A --> C["IntegrationTests[backend/tests/test_enterprise_gsc_services.py]"]
    A --> D["SmokeTests[backend/tests/test_seo_dashboard_routes_smoke.py]"]
    A --> E["RegressionTests[backend/tests/test_sif2_issue_fixes.py]"]
    
    B --> F["ProviderDetection[detect_actual_provider]"]
    C --> G["EnterpriseSEO[EnterpriseSEOService]"]
    D --> H["RouteRegistry[fastapi_app.routes]"]
    E --> I["SIFFixes[Issue620Regression]"]

    sub5["Sources: backend/tests/conftest.py, backend/tests/test_subscription_provider_detection.py, backend/tests/test_seo_dashboard_routes_smoke.py, backend/tests/test_sif2_issue_fixes.py"]
    style sub5 fill:none,stroke:none
```
*Diagram 1: Test Suite Architecture mapping test runners to underlying service verification modules.*

Sources: `backend/tests/conftest.py:1-30]`, `backend/tests/test_subscription_provider_detection.py:1-20]`, `backend/tests/test_seo_dashboard_routes_smoke.py:1-40]`, `backend/tests/test_sif2_issue_fixes.py:1-25]()`

---

## 2. Test Fixtures & Environment Isolation (`conftest.py`)

The global test configuration in `backend/tests/conftest.py` sets up environment overrides, dynamic module stubs for optional heavy dependencies (e.g., `spacy`), and SQLite schema generators [backend/tests/conftest.py:1-110](). 

Key responsibilities of the conftest setup include:
- **Syspath Injection:** Inserts `BACKEND_ROOT` into `sys.path` to ensure absolute imports resolve correctly [backend/tests/conftest.py:14-16]().
- **Environment Forcing:** Forces testing configuration variables (e.g., `dotenv.load_dotenv`) [backend/tests/conftest.py:18-25]().
- **In-Memory Schema Bootstrapping:** Initializes lightweight SQLite tables (`wordpress_oauth_tokens`, `wordpress_sites`, etc.) to support database-dependent tests without touching production files [backend/tests/conftest.py:105-199]().

For detailed fixture lifecycles and conftest patterns, see [Backend Test Suites & Fixtures](#9.1).

Sources: `backend/tests/conftest.py:1-199]()`

---

## 3. Regression, Smoke & Quality Guard Tests

ALwrity employs specialized smoke and regression test modules to protect against deployment breakages, missing route bindings, and concurrency regressions:
- **Route Smoke Tests:** `test_seo_dashboard_routes_smoke.py` imports app entrypoints (`backend.app`, `backend.main`) and verifies that required endpoints such as `/api/seo-dashboard/cache-stats` and `/api/seo-dashboard/sif-health` are actively registered [backend/tests/test_seo_dashboard_routes_smoke.py:34-56]().
- **Source-Level Regression Tests:** `test_sif2_issue_fixes.py` inspects source code files directly (e.g., `services/scheduler/executors/sif_indexing_executor.py` and `services/intelligence/agent_flat_context.py`) to assert that specific bug fixes (such as 24-hour retry schedules and `get_workspace_root` delegation) remain intact [backend/tests/test_sif2_issue_fixes.py:1-60]().

```mermaid
graph TD
    A["CIQualityGate"] --> B["SmokeTest[test_seo_dashboard_routes_smoke.py]"]
    A --> C["SourceRegression[test_sif2_issue_fixes.py]"]
    A --> D["ProviderTests[test_subscription_provider_detection.py]"]
    
    B --> E["VerifyFastAPIRoutes[fastapi_app.routes]"]
    C --> F["InspectSourceCode[_read]"]
    D --> G["ParametrizedProviderChecks[detect_actual_provider]"]

    sub6["Sources: backend/tests/test_seo_dashboard_routes_smoke.py, backend/tests/test_sif2_issue_fixes.py, backend/tests/test_subscription_provider_detection.py"]
    style sub6 fill:none,stroke:none
```
*Diagram 2: CI Quality Gate validation flow checking route registration, source integrity, and heuristics.*

Sources: `backend/tests/test_seo_dashboard_routes_smoke.py:1-57]`, `backend/tests/test_sif2_issue_fixes.py:1-60]`, `backend/tests/test_subscription_provider_detection.py:1-25]()`

---

## 4. Maintenance Tooling & Migration Scripts

Maintenance tooling and database schema migration utilities are maintained under `backend/scripts/` and root execution paths. These tools provide automated DB inspection, enum/constraint migrations, and workspace verification.

For detailed documentation on executing maintenance scripts and running CI checks, see [Scripts, Migrations & Maintenance Tooling](#9.2).

Sources: `backend/tests/conftest.py:1-30]()`

---

