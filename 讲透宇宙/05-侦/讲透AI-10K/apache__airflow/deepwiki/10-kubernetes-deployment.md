<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 10 Kubernetes Deployment · fetched 2026-11-19 -->

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chart/Chart.yaml](chart/Chart.yaml)
- [chart/RELEASE_NOTES.rst](chart/RELEASE_NOTES.rst)
- [chart/files/pod-template-file.kubernetes-helm-yaml](chart/files/pod-template-file.kubernetes-helm-yaml)
- [chart/newsfragments/76601.significant.rst](chart/newsfragments/76601.significant.rst)
- [chart/reproducible_build.yaml](chart/reproducible_build.yaml)
- [chart/templates/NOTES.txt](chart/templates/NOTES.txt)
- [chart/templates/_helpers.yaml](chart/templates/_helpers.yaml)
- [chart/templates/api-server/api-server-deployment.yaml](chart/templates/api-server/api-server-deployment.yaml)
- [chart/templates/cleanup/cleanup-cronjob.yaml](chart/templates/cleanup/cleanup-cronjob.yaml)
- [chart/templates/dag-processor/dag-processor-deployment.yaml](chart/templates/dag-processor/dag-processor-deployment.yaml)
- [chart/templates/database-cleanup/database-cleanup-cronjob.yaml](chart/templates/database-cleanup/database-cleanup-cronjob.yaml)
- [chart/templates/flower/flower-deployment.yaml](chart/templates/flower/flower-deployment.yaml)
- [chart/templates/jobs/create-user-job.yaml](chart/templates/jobs/create-user-job.yaml)
- [chart/templates/jobs/migrate-database-job.yaml](chart/templates/jobs/migrate-database-job.yaml)
- [chart/templates/scheduler/scheduler-deployment.yaml](chart/templates/scheduler/scheduler-deployment.yaml)
- [chart/templates/triggerer/triggerer-deployment.yaml](chart/templates/triggerer/triggerer-deployment.yaml)
- [chart/templates/workers/worker-deployment.yaml](chart/templates/workers/worker-deployment.yaml)
- [chart/tests/helm_tests/airflow_aux/test_pod_template_file.py](chart/tests/helm_tests/airflow_aux/test_pod_template_file.py)
- [chart/tests/helm_tests/airflow_core/test_scheduler.py](chart/tests/helm_tests/airflow_core/test_scheduler.py)
- [chart/tests/helm_tests/airflow_core/test_triggerer.py](chart/tests/helm_tests/airflow_core/test_triggerer.py)
- [chart/tests/helm_tests/airflow_core/test_worker.py](chart/tests/helm_tests/airflow_core/test_worker.py)
- [chart/values.schema.json](chart/values.schema.json)
- [chart/values.yaml](chart/values.yaml)

</details>



## Purpose and Scope

This document provides a high-level overview of deploying Apache Airflow (version `3.4.0`) on Kubernetes using the official Helm chart (`version 2.0.0`) [chart/Chart.yaml:20-23](). It covers the chart architecture, deployment patterns for various Airflow components, configuration management, and Kubernetes resource generation strategies. For detailed coverage, refer to the linked child pages:

- Helm chart internals and configuration schema: see [Helm Chart Structure and Configuration](#10.1)
- Deployment specifications for components and sidecars: see [Component Deployments and Sidecars](#10.2)
- Storage management and RBAC setup: see [Storage and RBAC](#10.3)
- Worker autoscaling and management strategies: see [Autoscaling and Worker Management](#10.4)

---

## Helm Chart Architecture

The Kubernetes deployment of Airflow is managed via the Helm chart located under the [chart/](chart/) directory. It provides templated Kubernetes manifests that can be customized via values files, supporting different executor modes, storage options, and optional components.

### Chart Metadata

Key metadata from [chart/Chart.yaml:20-43]():

| Property      | Value               | Description                                |
|---------------|---------------------|--------------------------------------------|
| `apiVersion`  | `v2`                | Compatible with Helm 3                      |
| `name`        | `airflow`           | Name of the Helm chart                      |
| `version`     | `2.0.0`             | Chart version                              |
| `appVersion`  | `3.4.0`             | Default Airflow version deployed           |
| `type`        | `application`       | Type of Helm chart                         |
| Dependencies  | Bitnami PostgreSQL  | Optional dependency for metadata database  |

Sources: [chart/Chart.yaml:20-43]()

---

### Helm Templating Flow

The Helm chart uses several files and helpers for generating Kubernetes manifests, operating roughly as follows:

```mermaid
graph TB
    ValuesYAML["values.yaml"]
    ValuesSchema["values.schema.json"]
    Helpers["_helpers.yaml"]
    Templates["templates/*.yaml"]
    K8sResources["KubernetesResources"]

    ValuesYAML --> ValuesSchema
    ValuesSchema --> Helpers
    ValuesYAML --> Helpers
    Helpers --> Templates
    Templates --> K8sResources

    subgraph Helpers_Functions
        airflow_fullname["airflow.fullname"]
        airflow_image["airflow_image"]
        airflow_env["standard_airflow_environment"]
        pod_security["airflowPodSecurityContext"]
    end

    Helpers -.provides.-> airflow_fullname
    Helpers -.provides.-> airflow_image
    Helpers -.provides.-> airflow_env
    Helpers -.provides.-> pod_security
```

- User provides configuration in [chart/values.yaml:18-74]() checked against the JSON Schema [chart/values.schema.json:1-98]().
- Helpers define consistent resource names, environment variables, and security contexts in [chart/templates/_helpers.yaml:20-159]().
- Templates use helpers and configuration to output fully rendered Kubernetes manifests.

Sources: [chart/Chart.yaml:20-43](), [chart/values.yaml:18-70](), [chart/values.schema.json:1-98](), [chart/templates/_helpers.yaml:20-159]()

---

## Kubernetes Resources Generated

The Helm chart creates multiple Kubernetes resources reflecting Airflow’s components, supporting services, and setup tasks:

```mermaid
graph TB
    subgraph "Core Components"
        SchedulerDeploy["Scheduler Deployment/StatefulSet"]
        WorkerSet["Worker Deployment/StatefulSet"]
        APIServerDeploy["API Server Deployment"]
        TriggererDeploy["Triggerer Deployment/StatefulSet"]
        DagProcessorDeploy["DAG Processor Deployment"]
    end

    subgraph "Supporting Services"
        RedisStatefulSet["Redis StatefulSet"]
        PgBouncerDeploy["PgBouncer Deployment"]
        StatsDDeploy["StatsD Deployment"]
        FlowerDeploy["Flower Deployment"]
    end

    subgraph "Jobs"
        MigrateJob["Migrate Database Job"]
        CreateUserJob["Create User Job"]
    end

    subgraph "RBAC and Accounts"
        PodLauncherRole["Pod Launcher Role"]
        WorkerSA["Worker ServiceAccount"]
        SchedulerSA["Scheduler ServiceAccount"]
    end

    subgraph "Secrets and ConfigMaps"
        MetadataSecret["Metadata Secret"]
        FernetSecret["Fernet Key Secret"]
        ConfigMap["Airflow ConfigMap"]
    end

    SchedulerDeploy -.uses.-> SchedulerSA
    WorkerSet -.uses.-> WorkerSA

    SchedulerDeploy -.mounts.-> ConfigMap
    WorkerSet -.mounts.-> ConfigMap
    SchedulerDeploy -.reads.-> MetadataSecret
```

- Main components (scheduler, workers, API server, triggerer, dag processor) are deployed as either Deployments or StatefulSets [chart/templates/scheduler/scheduler-deployment.yaml:41-42](), [chart/templates/workers/worker-deployment.yaml:55-56](), [chart/templates/api-server/api-server-deployment.yaml:33-34]().
- Supporting components like Redis, PgBouncer, StatsD, and Flower dashboard are provisioned as needed.
- Lifecycle jobs include DB migration and user creation [chart/templates/jobs/migrate-database-job.yaml:1-20](), [chart/templates/jobs/create-user-job.yaml:1-20]().
- RBAC resources and secrets manage sensitive credentials and permissions.

Sources: [chart/templates/scheduler/scheduler-deployment.yaml:41-57](), [chart/templates/workers/worker-deployment.yaml:57-68](), [chart/templates/api-server/api-server-deployment.yaml:33-45](), [chart/templates/dag-processor/dag-processor-deployment.yaml:1-46]()

---

### StatefulSet vs Deployment Selection

Certain components use StatefulSets when persistence or stable network identity is needed; otherwise, Deployments are used. For details, see [Autoscaling and Worker Management](#10.4).

| Component | Resource Type        | Condition                                           |
|-----------|----------------------|---------------------------------------------------|
| Worker    | StatefulSet          | `workers.celery.persistence.enabled: true`         |
| Worker    | Deployment           | `workers.celery.persistence.enabled: false`        |
| Scheduler | StatefulSet          | `LocalExecutor` mode and persistence enabled      |
| Scheduler | Deployment           | Otherwise                                          |
| Triggerer | StatefulSet          | If `triggerer.persistence.enabled: true`           |

Sources: [chart/templates/workers/worker-deployment.yaml:34-56](), [chart/templates/scheduler/scheduler-deployment.yaml:24-42]()

---

## Executor-Specific Deployment Patterns

Helm deployments differ in resource generation depending on the selected executor type. For details on worker sets and pod templates, see [Autoscaling and Worker Management](#10.4).

```mermaid
graph TB
    Executor["values.yaml: executor"]

    subgraph CeleryExecutor
        CeleryWorkers["Worker StatefulSet/Deployment"]
        Redis["Redis StatefulSet"]
        Flower["Flower Dashboard"]
        BrokerSecrets["Broker URL Secrets"]
    end

    subgraph KubernetesExecutor
        PodTemplate["Worker Pod Template ConfigMap"]
        DynamicPods["Dynamic Worker Pods"]
    end

    Executor -->|CeleryExecutor| CeleryWorkers
    Executor -->|CeleryExecutor| Redis
    Executor -->|CeleryExecutor| BrokerSecrets
    Executor -->|CeleryExecutor| Flower
    Executor -->|KubernetesExecutor| PodTemplate
    PodTemplate --> DynamicPods
```

- With `CeleryExecutor`, the Helm chart deploys worker sets, Redis, optional Flower dashboard, and broker URL secrets.
- With `KubernetesExecutor`, workers are dynamically created pods defined by a pod-template file managed by the scheduler [chart/files/pod-template-file.kubernetes-helm-yaml:32-35]().

Sources: [chart/templates/workers/worker-deployment.yaml:32-35](), [chart/files/pod-template-file.kubernetes-helm-yaml:32-35]()

---

## Configuration System Overview

### Values Hierarchy

Configuration is primarily provided through [chart/values.yaml]() which exposes many configurable parameters. For schema validation details, see [Helm Chart Structure and Configuration](#10.1).

| Key                 | Description                       | Default or Location                         |
|---------------------|---------------------------------|----------------------------------------------|
| `executor`          | Executor type                   | Default `CeleryExecutor` or user provided  |
| `images.airflow`    | Airflow container image details | `apache/airflow:3.4.0` by default           |
| `uid`, `gid`        | Linux user and group for pod     | `uid=50000`, `gid=0`                        |
| `airflowHome`       | Airflow home directory           | `/opt/airflow`                              |

Sources: [chart/values.yaml:18-74]()

---

### Template Helper Functions

Several helper templates standardize the generated resources in [chart/templates/_helpers.yaml:20-159]().

- `airflow.fullname`: Provides a consistent Kubernetes resource full name based on release, chart name, and overrides [chart/templates/_helpers.yaml:25-38]().
- `standard_airflow_environment`: Injects essential environment variables into pods such as `AIRFLOW_HOME`, Fernet keys, and database connection secrets [chart/templates/_helpers.yaml:62-142]().

Sources: [chart/templates/_helpers.yaml:20-159]()

---

## Component Deployment Patterns and Sidecars

For deep dive documentation on component specifications and sidecars (such as `log-groomer`, `git-sync`, and Kerberos), see [Component Deployments and Sidecars](#10.2). For storage and RBAC configuration, see [Storage and RBAC](#10.3).

---

## Summary Diagram: Logical to Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Scheduler["SchedulerComponent"]
    Worker["WorkerComponent"]
    APIServer["APIServerComponent"]
    Triggerer["TriggererComponent"]
    DagProcessor["DagProcessorComponent"]
  end

  subgraph "CodeEntitySpace"
    SchedulerTemplate["chart/templates/scheduler/scheduler-deployment.yaml"]
    WorkerTemplate["chart/templates/workers/worker-deployment.yaml"]
    APIServerTemplate["chart/templates/api-server/api-server-deployment.yaml"]
    TriggererTemplate["chart/templates/triggerer/triggerer-deployment.yaml"]
    DagProcessorTemplate["chart/templates/dag-processor/dag-processor-deployment.yaml"]

    PodTemplateFile["chart/files/pod-template-file.kubernetes-helm-yaml"]
    HelpersFile["chart/templates/_helpers.yaml"]
    ValuesYAML["chart/values.yaml"]
  end

  Scheduler --> SchedulerTemplate
  Worker --> WorkerTemplate
  APIServer --> APIServerTemplate
  Triggerer --> TriggererTemplate
  DagProcessor --> DagProcessorTemplate

  Worker --> PodTemplateFile
  SchedulerTemplate -.uses.-> HelpersFile
  WorkerTemplate -.uses.-> HelpersFile
  APIServerTemplate -.uses.-> HelpersFile
  TriggererTemplate -.uses.-> HelpersFile

  SchedulerTemplate -.configures.-> ValuesYAML
  WorkerTemplate -.configures.-> ValuesYAML
  APIServerTemplate -.configures.-> ValuesYAML
  TriggererTemplate -.configures.-> ValuesYAML
  DagProcessorTemplate -.configures.-> ValuesYAML
```

Sources: [chart/templates/scheduler/scheduler-deployment.yaml:20-133](), [chart/templates/workers/worker-deployment.yaml:20-120](), [chart/templates/api-server/api-server-deployment.yaml:20-148](), [chart/templates/triggerer/triggerer-deployment.yaml:20-142](), [chart/files/pod-template-file.kubernetes-helm-yaml:20-126]()

---

## Summary

The Kubernetes deployment of Apache Airflow leverages a structured Helm chart that provides flexible configuration, reusable helper templates, and robust resource generation tailored to Airflow components and executors.

For more detailed technical guidance and configuration options, see the related child pages:
- [Helm Chart Structure and Configuration](#10.1)
- [Component Deployments and Sidecars](#10.2)
- [Storage and RBAC](#10.3)
- [Autoscaling and Worker Management](#10.4)

Sources: [chart/Chart.yaml:20-169](), [chart/values.yaml:1-183](), [chart/values.schema.json:1-174]()

---

