<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 8 Provider Packages · fetched 2026-11-19 -->

# Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [providers/.last_release_date.txt](providers/.last_release_date.txt)
- [providers/amazon/README.rst](providers/amazon/README.rst)
- [providers/amazon/docs/changelog.rst](providers/amazon/docs/changelog.rst)
- [providers/amazon/docs/index.rst](providers/amazon/docs/index.rst)
- [providers/amazon/provider.yaml](providers/amazon/provider.yaml)
- [providers/amazon/pyproject.toml](providers/amazon/pyproject.toml)
- [providers/amazon/src/airflow/providers/amazon/__init__.py](providers/amazon/src/airflow/providers/amazon/__init__.py)
- [providers/amazon/src/airflow/providers/amazon/get_provider_info.py](providers/amazon/src/airflow/providers/amazon/get_provider_info.py)
- [providers/cncf/kubernetes/docs/changelog.rst](providers/cncf/kubernetes/docs/changelog.rst)
- [providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/backcompat/backwards_compat_converters.py](providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/backcompat/backwards_compat_converters.py)
- [providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/operators/job.py](providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/operators/job.py)
- [providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/pod_generator.py](providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/pod_generator.py)
- [providers/cncf/kubernetes/tests/unit/cncf/kubernetes/backcompat/test_backwards_compat_converters.py](providers/cncf/kubernetes/tests/unit/cncf/kubernetes/backcompat/test_backwards_compat_converters.py)
- [providers/cncf/kubernetes/tests/unit/cncf/kubernetes/operators/test_job.py](providers/cncf/kubernetes/tests/unit/cncf/kubernetes/operators/test_job.py)
- [providers/cncf/kubernetes/tests/unit/cncf/kubernetes/test_pod_generator.py](providers/cncf/kubernetes/tests/unit/cncf/kubernetes/test_pod_generator.py)
- [providers/edge3/docs/changelog.rst](providers/edge3/docs/changelog.rst)
- [providers/edge3/src/airflow/providers/edge3/migrations/versions/0007_5_1_0_add_priority_weight_to_edge_job.py](providers/edge3/src/airflow/providers/edge3/migrations/versions/0007_5_1_0_add_priority_weight_to_edge_job.py)
- [providers/edge3/src/airflow/providers/edge3/models/types.py](providers/edge3/src/airflow/providers/edge3/models/types.py)
- [providers/google/README.rst](providers/google/README.rst)
- [providers/google/docs/.latest-doc-only-change.txt](providers/google/docs/.latest-doc-only-change.txt)
- [providers/google/docs/changelog.rst](providers/google/docs/changelog.rst)
- [providers/google/docs/index.rst](providers/google/docs/index.rst)
- [providers/google/pyproject.toml](providers/google/pyproject.toml)

</details>



## Purpose and Scope

Provider packages serve as Apache Airflow's primary extension mechanism, enabling integration with over 100 external systems including major cloud platforms (Google Cloud, Microsoft Azure, Amazon Web Services), databases (Snowflake, MySQL, PostgreSQL), and SaaS tools. Each provider is independently versioned and packaged, allowing upgrades decoupled from `airflow-core`.

This page provides a high-level overview of the provider architecture, metadata system, discovery mechanisms, and integrations. For detailed technical specifications, refer to the child pages:
- [Provider Architecture and Metadata](#8.1)
- [Provider Build and Packaging](#8.2)
- [Provider Documentation Generation](#8.3)
- [Plugin System](#8.4)
- [Provider Registry](#8.5)
- [Common AI Provider](#8.6)

Sources: [providers/amazon/provider.yaml:1-40](), [providers/google/provider.yaml:1-40]()

---

## Provider Architecture and Metadata System

Airflow providers rely on a declarative metadata model centered around `provider.yaml` [providers/amazon/provider.yaml:1-40](), which acts as the single source of truth. Build tools and template engines generate downstream distribution files such as `pyproject.toml` [providers/amazon/pyproject.toml:1-30]() and runtime entry point modules like `get_provider_info.py` [providers/amazon/src/airflow/providers/amazon/get_provider_info.py:24-28]().

### Diagram: Provider System Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        P_META["ProviderMetadata"]
        P_LOGIC["IntegrationLogic"]
        P_DEPS["DependencyRules"]
    end

    subgraph "Code_Entity_Space"
        YAML["provider.yaml"]
        INFO["get_provider_info"]
        PYPROJ["pyproject.toml"]
        SRC["airflow.providers"]
        HOOKS["AwsDuckDBHook / CloudLoggingRemoteLogIO"]
    end

    P_META -.-> YAML
    YAML --> INFO
    P_LOGIC -.-> SRC
    SRC --> HOOKS
    P_DEPS -.-> PYPROJ
    
    INFO -- "Exposed via" --> EP["apache_airflow_provider Entry Point"]
```
Sources: [providers/amazon/provider.yaml:1-40](), [providers/amazon/src/airflow/providers/amazon/get_provider_info.py:24-28]()

### Diagram: Metadata Pipeline Entity Mapping

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_SRC["HumanMaintainedMetadata"]
        NL_BUILD["BuildAutomation"]
    end

    subgraph "Code_Entity_Space"
        YAML["provider.yaml"]
        BREEZE["airflow_breeze templates"]
        PYP["pyproject.toml"]
        GPI["get_provider_info.py"]
        README["README.rst"]
    end
    
    NL_SRC -.-> YAML
    YAML --> BREEZE
    BREEZE -.-> NL_BUILD
    BREEZE --> PYP
    BREEZE --> GPI
    BREEZE --> README
```
Sources: [providers/amazon/pyproject.toml:1-30](), [providers/amazon/provider.yaml:1-40]()

---

## Provider Discovery and Runtime Integration

Providers are discovered dynamically at runtime via Python entry points registered in `pyproject.toml`. Airflow's internal provider management inspects these entry points to load integration metadata, connections, hooks, operators, and decorators [providers/amazon/pyproject.toml:60-84]().

For implementation details, see [Provider Architecture and Metadata](#8.1) and [Plugin System](#8.4).

Sources: [providers/amazon/pyproject.toml:60-84](), [providers/amazon/provider.yaml:140-160]()

---

## Representative Providers and Integrations

Airflow houses over 100 providers. Representative examples include:

| Provider | Package Name | Key Components / Files |
| :--- | :--- | :--- |
| **Amazon Web Services** | `apache-airflow-providers-amazon` | `get_provider_info.py` [providers/amazon/src/airflow/providers/amazon/get_provider_info.py:24-28](), `provider.yaml` [providers/amazon/provider.yaml:1-35]() |
| **Google Cloud** | `apache-airflow-providers-google` | `get_provider_info.py` [providers/google/src/airflow/providers/google/get_provider_info.py:24-28](), `provider.yaml` [providers/google/provider.yaml:1-35]() |
| **Kubernetes (CNCF)** | `apache-airflow-providers-cncf-kubernetes` | `KubernetesJobOperator` [providers/cncf/kubernetes/src/airflow/providers/cncf/kubernetes/operators/job.py:64-106](), `changelog.rst` [providers/cncf/kubernetes/docs/changelog.rst:30-40]() |

Sources: [providers/amazon/provider.yaml:1-35](), [providers/google/provider.yaml:1-35](), [providers/cncf/kubernetes/operators/job.py:64-106]()

---

## Child Pages Overview

For deeper dives into specific aspects of the provider system, navigate to the child pages:
- [Provider Architecture and Metadata](#8.1)
- [Provider Build and Packaging](#8.2)
- [Provider Documentation Generation](#8.3)
- [Plugin System](#8.4)
- [Provider Registry](#8.5)
- [Common AI Provider](#8.6)

Sources: [providers/amazon/docs/index.rst:22-50](), [providers/google/docs/index.rst:22-50]()

---

