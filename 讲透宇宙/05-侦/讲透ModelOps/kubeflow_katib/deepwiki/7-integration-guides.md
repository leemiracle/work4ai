<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 7 Integration Guides · fetched 2026-11-28 -->

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1beta1/argo/README.md](examples/v1beta1/argo/README.md)
- [examples/v1beta1/argo/argo-workflow.yaml](examples/v1beta1/argo/argo-workflow.yaml)
- [examples/v1beta1/tekton/README.md](examples/v1beta1/tekton/README.md)
- [examples/v1beta1/tekton/pipeline-run.yaml](examples/v1beta1/tekton/pipeline-run.yaml)
- [manifests/v1beta1/components/namespace/namespace.yaml](manifests/v1beta1/components/namespace/namespace.yaml)
- [manifests/v1beta1/components/webhook/webhooks.yaml](manifests/v1beta1/components/webhook/webhooks.yaml)
- [pkg/metricscollector/v1beta1/common/const.go](pkg/metricscollector/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/common/const.go](pkg/webhook/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/pod/const.go](pkg/webhook/v1beta1/pod/const.go)

</details>



This document provides comprehensive guidance on integrating Katib with other Kubernetes-native systems. Katib's flexible architecture allows it to work with various workflow engines and execution frameworks to run hyperparameter tuning and neural architecture search experiments.

## Overview of Katib Integrations

Katib can be integrated with various workflow engines and execution frameworks to enhance its capabilities and fit into existing ML workflows. The primary integrations covered in this guide include:

1. **Tekton Pipelines** - For running Katib trials as part of CI/CD pipelines
2. **Argo Workflows** - For complex ML workflow orchestration with Katib experiments

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
        MetricsCollector["Metrics Collector"]
    end
    
    subgraph "Integration Systems"
        TektonPipelines["Tekton Pipelines"]
        ArgoWorkflows["Argo Workflows"]
        KubernetesJobs["Kubernetes Jobs"]
        OtherCRDs["Other Custom Resources"]
    end
    
    KatibController --> TrialController
    TrialController --> TektonPipelines
    TrialController --> ArgoWorkflows
    TrialController --> KubernetesJobs
    TrialController --> OtherCRDs
    
    MetricsCollector -.- TektonPipelines
    MetricsCollector -.- ArgoWorkflows
    MetricsCollector -.- KubernetesJobs
    MetricsCollector -.- OtherCRDs
```

Sources: [examples/v1beta1/tekton/README.md](), [examples/v1beta1/argo/README.md]()

## Metrics Collector Sidecar Injection

A key component for all Katib integrations is the Metrics Collector, which enables metrics gathering from trial workloads. Katib uses a sidecar injection mechanism to automatically add metrics collectors to trial pods.

### How Sidecar Injection Works

```mermaid
sequenceDiagram
    participant User
    participant K8sAPI as "Kubernetes API"
    participant MutatingWebhook as "Katib Pod Mutating Webhook"
    participant WorkflowSystem as "Workflow System (Tekton/Argo)"
    participant Pod as "Trial Pod"
    
    User->>K8sAPI: Create Experiment with TrialTemplate
    K8sAPI->>WorkflowSystem: Create Workflow
    WorkflowSystem->>K8sAPI: Create Pod
    K8sAPI->>MutatingWebhook: Intercept Pod creation
    Note over MutatingWebhook: Check namespace label
    Note over MutatingWebhook: Check pod annotations
    MutatingWebhook->>K8sAPI: Add metrics collector sidecar
    K8sAPI->>Pod: Create Pod with sidecar
    Pod->>Pod: Run workload & collect metrics
```

To enable metrics collector sidecar injection, apply the `katib.kubeflow.org/metrics-collector-injection: enabled` label to the namespace where trial pods will run:

```yaml
kubectl label namespace <your-namespace> katib.kubeflow.org/metrics-collector-injection=enabled
```

The Katib Pod Mutating Webhook will automatically inject the appropriate metrics collector sidecar into pods created in labeled namespaces.

Sources: [manifests/v1beta1/components/webhook/webhooks.yaml:51-74](), [pkg/webhook/v1beta1/common/const.go](), [manifests/v1beta1/components/namespace/namespace.yaml]()

## Tekton Pipelines Integration

Tekton Pipelines is a Kubernetes-native CI/CD system that can be integrated with Katib to run hyperparameter tuning as part of ML pipelines.

### Setup and Configuration

1. **Install Tekton Pipelines**:
   ```bash
   kubectl apply -f https://storage.googleapis.com/tekton-releases/pipeline/previous/v0.26.0/release.yaml
   ```

2. **Modify Tekton's `nop` image**:
   Tekton uses a `nop` image to stop sidecar containers after the main container completes. For Katib integration, this image must be changed to the metrics collector image to prevent the metrics collector from being killed prematurely.

   ```bash
   kubectl patch deploy tekton-pipelines-controller -n tekton-pipelines --type='json' \
     -p='[{"op": "replace", "path": "/spec/template/spec/containers/0/args/9", "value": "ghcr.io/kubeflow/katib/file-metrics-collector"}]'
   ```

3. **Update Katib ClusterRole**:
   Add permissions for Katib to create and manage Tekton resources:

   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["tekton.dev"],"resources":["pipelineruns", "taskruns"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

4. **Update Katib Configuration**:
   Add Tekton's `PipelineRun` resource to Katib's list of supported trial resources:

   ```yaml
   trialResources:
     - PipelineRun.v1beta1.tekton.dev
   ```

Sources: [examples/v1beta1/tekton/README.md:8-109]()

### Integration Architecture

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
    end
    
    subgraph "Tekton System"
        TektonController["Tekton Controller"]
        PipelineRun["PipelineRun"]
        TaskRun1["TaskRun 1 (Data Preprocessing)"]
        TaskRun2["TaskRun 2 (Model Training)"]
        Pod["Training Pod"]
        MetricsCollector["Metrics Collector Sidecar"]
    end
    
    KatibController -->|"Creates"| PipelineRun
    TrialController -->|"Monitors"| PipelineRun
    
    PipelineRun -->|"Creates"| TaskRun1
    TaskRun1 -->|"Output used as input"| TaskRun2
    TaskRun2 -->|"Creates"| Pod
    Pod -->|"Contains"| MetricsCollector
    
    MetricsCollector -->|"Reports metrics to"| KatibController
```

### Example Trial Template for Tekton PipelineRun

The following trial template structure shows how to configure Katib to use Tekton PipelineRun as a trial:

```yaml
trialTemplate:
  retain: true
  primaryPodLabels:
    tekton.dev/pipelineTask: model-training
  primaryContainerName: step-model-training
  successCondition: status.conditions.#(type=="Succeeded")#|#(status=="True")#
  failureCondition: status.conditions.#(type=="Succeeded")#|#(status=="False")#
  trialParameters:
    - name: learningRate
      description: Learning rate for the training model
      reference: lr
  trialSpec:
    apiVersion: tekton.dev/v1beta1
    kind: PipelineRun
    spec:
      # PipelineRun specification
```

Key components to configure:
1. `primaryPodLabels` - Identifies which pod contains the training container
2. `primaryContainerName` - Specifies the container from which to collect metrics
3. `successCondition` and `failureCondition` - JSONPath expressions to determine trial status
4. `trialParameters` - Maps Katib parameters to PipelineRun parameters

Sources: [examples/v1beta1/tekton/pipeline-run.yaml]()

## Argo Workflows Integration

Argo Workflows is a workflow engine for orchestrating parallel jobs on Kubernetes, which can be integrated with Katib for complex ML experiments.

### Setup and Configuration

1. **Install Argo Workflows**:
   ```bash
   kubectl create namespace argo
   kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.1.3/install.yaml
   ```

2. **Enable metrics collector sidecar injection**:
   ```bash
   kubectl patch namespace argo -p '{"metadata":{"labels":{"katib.kubeflow.org/metrics-collector-injection":"enabled"}}}'
   ```

3. **Change Argo container runtime executor**:
   Argo Workflows needs to use the `emissary` executor to prevent it from killing the metrics collector sidecar:
   
   ```bash
   kubectl patch ConfigMap -n argo workflow-controller-configmap --type='merge' -p='{"data":{"containerRuntimeExecutor":"emissary"}}'
   ```

4. **Update Katib ClusterRole**:
   Add permissions for Katib to create and manage Argo resources:

   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["argoproj.io"],"resources":["workflows"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

5. **Update Katib Configuration**:
   Add Argo's `Workflow` resource to Katib's list of supported trial resources:

   ```yaml
   trialResources:
     - Workflow.v1alpha1.argoproj.io
   ```

Sources: [examples/v1beta1/argo/README.md:9-124]()

### Integration Architecture

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
    end
    
    subgraph "Argo System"
        ArgoController["Argo Workflow Controller"]
        Workflow["Workflow"]
        Step1["Step 1 (Data Preprocessing)"]
        Step2["Step 2 (Model Training)"]
        Pod["Training Pod"]
        MetricsCollector["Metrics Collector Sidecar"]
    end
    
    KatibController -->|"Creates"| Workflow
    TrialController -->|"Monitors"| Workflow
    
    Workflow -->|"Contains"| Step1
    Workflow -->|"Contains"| Step2
    Step1 -->|"Output used as input"| Step2
    Step2 -->|"Creates"| Pod
    Pod -->|"Contains"| MetricsCollector
    
    MetricsCollector -->|"Reports metrics to"| KatibController
```

### Example Trial Template for Argo Workflow

The following trial template structure shows how to configure Katib to use Argo Workflow as a trial:

```yaml
trialTemplate:
  retain: true
  primaryPodLabels:
    katib.kubeflow.org/model-training: "true"
  primaryContainerName: main
  successCondition: status.[@this].#(phase=="Succeeded")#
  failureCondition: status.[@this].#(phase=="Failed")#
  trialParameters:
    - name: learningRate
      description: Learning rate for the training model
      reference: lr
  trialSpec:
    apiVersion: argoproj.io/v1alpha1
    kind: Workflow
    spec:
      # Workflow specification
```

Key components to configure:
1. `primaryPodLabels` - Identifies which pod contains the training container
2. `primaryContainerName` - Specifies the container from which to collect metrics
3. `successCondition` and `failureCondition` - JSONPath expressions to determine workflow status
4. `trialParameters` - Maps Katib parameters to Workflow parameters

Sources: [examples/v1beta1/argo/argo-workflow.yaml]()

## Common Integration Patterns

When integrating Katib with external workflow systems, several patterns emerge:

### 1. Parameter Passing

Both Tekton and Argo examples show how parameters can be passed through the workflow:

```mermaid
graph LR
    subgraph "Parameter Flow"
        KatibExperiment["Experiment CRD"] -->|"trialParameters"| TrialTemplate
        TrialTemplate -->|"maps to"| WorkflowParams["Workflow Parameters"]
        WorkflowParams -->|"passed to"| Step1["Preprocessing Step"]
        Step1 -->|"results"| Step2["Training Step"]
        Step2 -->|"uses parameter"| TrainingCode["Training Code"]
    end
```

### 2. Metrics Collection Architecture

The metrics collection process works similarly across integrations:

```mermaid
graph TD
    subgraph "Metrics Collection Architecture"
        Training["Training Container"] -->|"writes metrics"| LogsOrFiles["Logs or Files"]
        MetricsCollector["Metrics Collector Sidecar"] -->|"reads"| LogsOrFiles
        MetricsCollector -->|"parses metrics"| DbManager["Katib DB Manager"]
        DbManager -->|"stores metrics"| KatibDB["Katib DB"]
        KatibController["Katib Controller"] -->|"retrieves metrics"| DbManager
        SuggestionService["Suggestion Service"] -->|"uses metrics"| KatibController
    end
```

Sources: [pkg/metricscollector/v1beta1/common/const.go](), [pkg/webhook/v1beta1/pod/const.go]()

### 3. Trial Status Monitoring

Katib monitors the status of trials by checking the conditions specified in the trial template:

```mermaid
sequenceDiagram
    participant EC as "Experiment Controller"
    participant TC as "Trial Controller"
    participant WF as "Workflow System"
    participant DB as "Katib DB"
    
    EC->>TC: Create Trial
    TC->>WF: Create Workflow
    loop Status Monitoring
        TC->>WF: Check status using successCondition/failureCondition
        WF->>TC: Return current status
    end
    TC->>DB: Report Trial status
    DB->>EC: Trial status updated
```

## Best Practices for Integration

1. **Label Namespaces Correctly**: Ensure that namespaces where trials run have the `katib.kubeflow.org/metrics-collector-injection: enabled` label.

2. **Configure Container Runtime Executors**: For workflow engines that manage containers (like Argo), ensure they don't terminate the metrics collector sidecars.

3. **Define Precise Success/Failure Conditions**: Use specific JSONPath expressions in `successCondition` and `failureCondition` to accurately determine trial status.

4. **Properly Structure Multi-Step Workflows**: When using preprocessing steps, ensure outputs are properly passed to training steps.

5. **Add Required RBAC Permissions**: Update Katib ClusterRole to have permissions for the CRDs it needs to create and manage.

6. **Register Trial Resources**: Add the CRD to Katib's `trialResources` configuration to enable proper handling.

Sources: [examples/v1beta1/tekton/README.md](), [examples/v1beta1/argo/README.md]()

## Troubleshooting Integration Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Metrics not collected | Metrics collector sidecar not injected | Check namespace labels and pod annotations |
| Workflow doesn't start | Missing RBAC permissions | Update Katib ClusterRole with appropriate permissions |
| Sidecar terminated too early | Incorrect container runtime executor | Configure workflow engine to preserve sidecars |
| Parameters not passed to training | Incorrect trialParameters configuration | Check parameter references and mappings |
| Trial stuck in running state | Incorrect success/failure conditions | Update JSONPath expressions in trial template |

For more information on Katib's webhooks and validation system, see [Webhooks and Validation](#2.4).

---

