<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Infrastructure, Deployment and Gemini Enterprise Registration · fetched 2026-11-13 -->

# Infrastructure, Deployment and Gemini Enterprise Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/Makefile](core/python/genmedia-for-commerce/Makefile)
- [core/python/genmedia-for-commerce/frontend/src/test/mockServer.ts](core/python/genmedia-for-commerce/frontend/src/test/mockServer.ts)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py)
- [core/python/genmedia-for-commerce/infra/setup_infra.sh](core/python/genmedia-for-commerce/infra/setup_infra.sh)
- [core/python/genmedia-for-commerce/infra/terraform.sh](core/python/genmedia-for-commerce/infra/terraform.sh)
- [core/python/genmedia-for-commerce/infra/terraform/iam.tf](core/python/genmedia-for-commerce/infra/terraform/iam.tf)
- [core/python/genmedia-for-commerce/infra/terraform/storage.tf](core/python/genmedia-for-commerce/infra/terraform/storage.tf)
- [core/python/genmedia-for-commerce/infra/terraform/variables.tf](core/python/genmedia-for-commerce/infra/terraform/variables.tf)
- [core/python/genmedia-for-commerce/tests/api/test_input_routes.py](core/python/genmedia-for-commerce/tests/api/test_input_routes.py)
- [core/python/genmedia-for-commerce/tests/infra/setup_infra_fakes.py](core/python/genmedia-for-commerce/tests/infra/setup_infra_fakes.py)
- [core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py](core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py)
- [core/python/genmedia-for-commerce/tests/infra/test_setup_infra.py](core/python/genmedia-for-commerce/tests/infra/test_setup_infra.py)
- [core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py](core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py)

</details>



## Purpose and Scope
This document covers the infrastructure provisioning, container deployment, web proxy configuration, and Gemini Enterprise custom Model Context Protocol (MCP) connector registration modules for the `genmedia-for-commerce` recipe (`core/python/genmedia-for-commerce`). It details the Terraform estate (least-privilege IAM and storage), Makefile deployment workflows, automated script helpers, and the Python-based Gemini Enterprise registration and organization policy unblocking engine.

---

## 1. Makefile Targets and Deployment Flow

The recipe's `Makefile` orchestrates configuration parsing via `python-dotenv`, local playground execution, deployment to Cloud Run via source builds, and identity bindings [core/python/genmedia-for-commerce/Makefile:1-98]().

### Key Makefile Components
*   `CONFIG_SH`: Parses `config.env` using Python `shlex` and `dotenv_values` into shell-safe key-value pairs [core/python/genmedia-for-commerce/Makefile:18]().
*   `CLOUDRUN_ENV_YAML`: Generates Cloud Run environment variable YAML blocks, filtering out secrets ending in `_KEY`, `_SECRET`, `_TOKEN`, `_PASSWORD`, or `_CREDENTIALS` to ensure they are handled securely via Secret Manager [core/python/genmedia-for-commerce/Makefile:20-21]().
*   `GRANT_WEB_INVOKER`: Automatically grants `roles/run.invoker` to the dedicated web proxy service account (`genmedia-web`) upon successful deployment [core/python/genmedia-for-commerce/Makefile:30-31]().

```mermaid
title "Deployment and Infrastructure Setup Pipeline"
graph TD
    subgraph "Make Commands"
        M[make config.env] --> I[make setup-infra]
        I --> D[make deploy]
        D --> W[make web]
    end

    subgraph "Code Entities"
        M -->|reads| CE[config.env.example]
        I -->|invokes| TS[infra/terraform.sh]
        TS -->|runs| TF[infra/terraform/*.tf]
        D -->|builds via| BS[genmedia-build SA]
        D -->|executes| CR[Cloud Run Service]
        W -->|runs proxy via| WP[infra/web_proxy.sh]
    end
```
*Sources: core/python/genmedia-for-commerce/Makefile:1-98, core/python/genmedia-for-commerce/infra/terraform.sh:1-85*

---

## 2. Terraform Infrastructure and Least-Privilege IAM

Infrastructure is managed using Terraform configurations under `infra/terraform/` [core/python/genmedia-for-commerce/infra/terraform/iam.tf:1-161](). To handle environments (such as Google Cloud Shell) where pre-installed Terraform binaries are stubs or missing, `infra/terraform.sh` automatically downloads, verifies, and executes a pinned release (`v1.16.6`) with SHA-256 integrity checks [core/python/genmedia-for-commerce/infra/terraform.sh:21-84]().

### Variable Definitions
The Terraform inputs (`variables.tf`) define configurable properties for deployment:
*   `project_id`: GCP Project ID [core/python/genmedia-for-commerce/infra/terraform/variables.tf:15-18]()
*   `region`: GCP Region for Cloud Run and builds (defaults to `us-central1`) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:20-24]()
*   `media_bucket`: GCS bucket name for storing payloads and session histories (defaults to `<project_id>-gfc-media`) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:32-36]()
*   `media_retention_days`: Retention period before automatic object deletion (defaults to 30 days) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:38-42]()

### Service Accounts and Least-Privilege IAM (`iam.tf`)
The architecture enforces strict separation of duties through dedicated service accounts:
1.  **Build Service Account (`genmedia-build`)**: Assigned `roles/run.builder` to read uploaded source code, push images to Artifact Registry, and write build logs during Cloud Run source deployments [core/python/genmedia-for-commerce/infra/terraform/iam.tf:25-40]().
2.  **Runtime Service Account (`genmedia-cloudrun`)**: Assigned least-privilege roles necessary for AI Platform interaction, logging, telemetry tracing, and object management on the media bucket [core/python/genmedia-for-commerce/infra/terraform/iam.tf:46-72]()：
    *   `roles/aiplatform.user`
    *   `roles/logging.logWriter`
    *   `roles/telemetry.tracesWriter` and `roles/telemetry.metricsWriter`
    *   `roles/storage.objectAdmin` on the media bucket
    *   `roles/iam.serviceAccountTokenCreator` on itself (for signing preview URLs via IAM `signBlob`) [core/python/genmedia-for-commerce/infra/terraform/iam.tf:76-80]().
3.  **Web Proxy Service Account (`genmedia-web`)**: Grants the local deployer or Cloud Shell environment the ability to mint identity tokens specifically for invoking the Cloud Run service securely [core/python/genmedia-for-commerce/infra/terraform/iam.tf:90-124]().
4.  **Vertex AI Service Agent**: Granted a conditional `roles/storage.objectViewer` binding scoped strictly to the media bucket resource prefix [core/python/genmedia-for-commerce/infra/terraform/iam.tf:131-161]().

*Sources: core/python/genmedia-for-commerce/infra/terraform.sh:1-85, core/python/genmedia-for-commerce/infra/terraform/iam.tf:1-162, core/python/genmedia-for-commerce/infra/terraform/variables.tf:1-49*

---

## 3. Web Proxy and Local/Remote Access
Local access and testing against private or IAM-secured Cloud Run deployments are facilitated by `infra/web_proxy.sh`, which leverages `gcloud run services proxy` on port `8080`. The deployer account holds `roles/iam.serviceAccountTokenCreator` on the `genmedia-web` service account, allowing token generation even when standard user credentials lack direct invocation permissions in ephemeral environments like Cloud Shell [core/python/genmedia-for-commerce/Makefile:23-31](), [core/python/genmedia-for-commerce/infra/terraform/iam.tf:83-124]().

*Sources: core/python/genmedia-for-commerce/Makefile:23-31, core/python/genmedia-for-commerce/infra/terraform/iam.tf:83-124*

---

## 4. Gemini Enterprise MCP Connector Registration & Policy Modules

The recipe includes an automation suite under `infra/` (`gemini_enterprise.py`, `gemini_enterprise_api.py`, `gemini_enterprise_steps.py`, and `gemini_enterprise_policy.py`) that registers the GenMedia Studio custom MCP server with Gemini Enterprise (Discovery Engine).

### Module Responsibilities
*   `gemini_enterprise_api.py`: Provides `DiscoveryEngine` REST client handling API calls (`v1alpha`), automatic token renewal on `401 Unauthorized`, error parsing (`ApiError`), and polling loops (`poll`, `retry_while`, `guide_user`) [core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py:39-193]().
*   `gemini_enterprise_steps.py`: Implements custom MCP data connector provisioning (`connector_request` with `dataSource: "custom_mcp"` and `auth_type: NO_AUTH`), connector activation, action enablement (`bapConfig`), and validation checks (`actions_loaded`) [core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py:52-173]().
*   `gemini_enterprise_policy.py`: Detects organization policy blocks (`discoveryengine.managed.disableCustomMcpServerConnector`), interactively prompts terminal users to apply a per-project override (`enforce: false`), enables the required `orgpolicy.googleapis.com` service, and polls until the policy propagates [core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py:41-168]().

```mermaid
title "Gemini Enterprise Custom MCP Registration Flow"
sequenceDiagram
    participant GE as gemini_enterprise.py
    participant S as gemini_enterprise_steps.py
    participant P as gemini_enterprise_policy.py
    participant API as DiscoveryEngine API

    GE->>S: create_collection(mcp_url)
    S->>API: POST :setUpDataConnector
    alt Policy Blocked (CUSTOM_ORG_POLICY_VIOLATION)
        API-->>S: GenMediaError
        S->>P: unblock(project, created)
        P->>P: ask(project) [interactive]
        P->>API: gcloud org-policies set-policy
        P->>S: wait_until_applied(created)
    end
    S->>API: PATCH :dataConnector (activate)
    S->>API: PATCH :engines (attach dataStoreIds)
    S->>API: PATCH :dataConnector (enableActions)
    GE->>GE: guide_user ("Reload custom actions")
```
*Sources: core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py:1-193, core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py:1-175, core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py:1-179*

---

## 5. Infrastructure and Registration Test Suite

The infrastructure code is validated by a robust suite of pytest modules under `tests/infra/`:
*   `test_deploy_files.py`: Asserts least-privilege Terraform settings, enforces bucket public access prevention, checks CORS headers on the media bucket, ensures containers run as an unprivileged user (`10001`), and validates `genmedia-web` bindings [core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py:15-181]().
*   `test_terraform_sh.py`: Verifies that Cloud Shell stubs are correctly bypassed in favor of the pinned Terraform binary [core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py:15-61]().
*   `test_gemini_enterprise.py`: Validates request payload construction, connector reuse logic, and IAM binding generation [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py:15-200]().
*   `test_gemini_enterprise_policy.py`: Tests interactive and non-interactive handling of organization policy blocks, error reporting, and gcloud CLI mocking [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py:15-191]().
*   `test_gemini_enterprise_waits.py`: Tests terminal polling mechanisms, timeout boundaries, and service agent propagation waits [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py:15-205]().

*Sources: core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py:1-181, core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py:1-62, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py:1-200, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py:1-191, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py:1-205*

---

