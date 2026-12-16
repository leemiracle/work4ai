<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 4 Orchestration Platforms · fetched 2026-11-19 -->

# Orchestration Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/metaflow_config.py](metaflow/metaflow_config.py)
- [metaflow/plugins/airflow/airflow.py](metaflow/plugins/airflow/airflow.py)
- [metaflow/plugins/argo/argo_workflows.py](metaflow/plugins/argo/argo_workflows.py)
- [metaflow/plugins/aws/batch/batch.py](metaflow/plugins/aws/batch/batch.py)
- [metaflow/plugins/aws/batch/batch_cli.py](metaflow/plugins/aws/batch/batch_cli.py)
- [metaflow/plugins/aws/batch/batch_client.py](metaflow/plugins/aws/batch/batch_client.py)
- [metaflow/plugins/aws/batch/batch_decorator.py](metaflow/plugins/aws/batch/batch_decorator.py)
- [metaflow/plugins/aws/step_functions/step_functions.py](metaflow/plugins/aws/step_functions/step_functions.py)
- [metaflow/plugins/kubernetes/kube_utils.py](metaflow/plugins/kubernetes/kube_utils.py)
- [metaflow/plugins/kubernetes/kubernetes.py](metaflow/plugins/kubernetes/kubernetes.py)
- [metaflow/plugins/kubernetes/kubernetes_cli.py](metaflow/plugins/kubernetes/kubernetes_cli.py)
- [metaflow/plugins/kubernetes/kubernetes_client.py](metaflow/plugins/kubernetes/kubernetes_client.py)
- [metaflow/plugins/kubernetes/kubernetes_decorator.py](metaflow/plugins/kubernetes/kubernetes_decorator.py)
- [metaflow/plugins/kubernetes/kubernetes_job.py](metaflow/plugins/kubernetes/kubernetes_job.py)
- [metaflow/plugins/kubernetes/kubernetes_jobsets.py](metaflow/plugins/kubernetes/kubernetes_jobsets.py)
- [test/unit/test_kubernetes.py](test/unit/test_kubernetes.py)

</details>



This document covers Metaflow's integration with production orchestration platforms for scalable workflow execution. These platforms enable automatic scheduling, dependency management, and distributed execution of Metaflow workflows in production environments.

Metaflow supports three primary orchestration platforms:

- **Argo Workflows** - Cloud-native workflow orchestration on Kubernetes with event-driven capabilities
- **AWS Step Functions** - Serverless workflow orchestration with AWS Batch compute integration  
- **Apache Airflow** - Traditional workflow orchestration with Kubernetes compute backend

Each platform compiles FlowSpec definitions into platform-specific representations while maintaining consistent execution semantics across environments.

For information about local execution and development environments, see [Core Execution Engine](#2). For programmatic deployment APIs, see [Deployer API](#3.2).

## Platform Architecture Overview

Metaflow's orchestration platforms follow a common pattern where workflows are compiled from FlowSpec definitions into platform-specific representations, then deployed and executed on the target infrastructure.

## Orchestration Platform Architecture

The diagram below maps user-facing concepts to the concrete compiler classes and output formats in the codebase.

```mermaid
graph TB
    subgraph "User_Definition" ["User Definition"]
        FlowSpec["FlowSpec\n(flow class)"]
        Decorators["@schedule @trigger\n@kubernetes @batch"]
    end

    subgraph "Compiler_Classes" ["Compiler Classes (plugins/)"]
        ArgoWorkflows["argo/argo_workflows.py\nArgoWorkflows"]
        StepFunctions["aws/step_functions/step_functions.py\nStepFunctions"]
        Airflow["airflow/airflow.py\nAirflow"]
    end

    subgraph "Platform_Outputs" ["Deployed Artifacts"]
        WorkflowTemplate["Argo WorkflowTemplate\n(Kubernetes CRD)"]
        StateMachine["AWS State Machine\n(JSON definition)"]
        AirflowDAG["Airflow DAG\n(Python file)"]
    end

    subgraph "Execution_Infrastructure" ["Execution Infrastructure"]
        ArgoController["Argo Workflows Controller"]
        SFNService["AWS Step Functions"]
        AirflowScheduler["Airflow Scheduler"]
    end

    subgraph "Compute_Backends" ["Compute Backends"]
        KubernetesJob["kubernetes_job.py\nKubernetesJob"]
        KubernetesJobSet["kubernetes_jobsets.py\nKubernetesJobSet"]
        BatchJob["batch/batch.py\nBatch"]
        KubernetesPods["KubernetesPodOperator"]
    end

    FlowSpec --> ArgoWorkflows
    FlowSpec --> StepFunctions
    FlowSpec --> Airflow

    ArgoWorkflows --> WorkflowTemplate
    StepFunctions --> StateMachine
    Airflow --> AirflowDAG

    WorkflowTemplate --> ArgoController
    StateMachine --> SFNService
    AirflowDAG --> AirflowScheduler

    ArgoController --> KubernetesJob
    ArgoController --> KubernetesJobSet
    SFNService --> BatchJob
    AirflowScheduler --> KubernetesPods
```

Sources: [metaflow/plugins/argo/argo_workflows.py:93-192](), [metaflow/plugins/aws/step_functions/step_functions.py:37-91](), [metaflow/plugins/airflow/airflow.py:61-114]()

## Core Orchestration Components

Each orchestration platform implements a common interface for workflow compilation, deployment, and execution management:

| Component | Argo Workflows | AWS Step Functions | Apache Airflow |
|-----------|----------------|-------------------|----------------|
| **Compiler Class** | `ArgoWorkflows` | `StepFunctions` | `Airflow` |
| **Client Class** | `ArgoClient` | `StepFunctionsClient` | File-based deployment |
| **Compiler file** | `argo/argo_workflows.py` | `aws/step_functions/step_functions.py` | `airflow/airflow.py` |
| **Output Format** | WorkflowTemplate YAML | State Machine JSON | Python DAG |
| **Scheduling** | `CronWorkflow` via `ArgoClient.schedule_workflow_template()` | `EventBridgeClient` | `schedule_interval` |
| **Compute Backend** | `KubernetesJob` / `KubernetesJobSet` | `Batch` / `BatchJob` | `KubernetesPodOperator` |
| **Event System** | Argo Events Sensors | EventBridge Rules | Airflow Sensors |
| **Resource Management** | K8s resource requests/limits | AWS Batch job definitions | K8s resource requests/limits |

## Platform Implementation Details

### Argo Workflows Implementation

The `ArgoWorkflows` class compiles FlowSpec definitions into Kubernetes-native WorkflowTemplates:

```mermaid
graph LR
    subgraph "ArgoWorkflows_Class" ["ArgoWorkflows Class"]
        compile_workflow["_compile_workflow_template()"]
        compile_sensor["_compile_sensor()"]
        process_params["_process_parameters()"]
        process_triggers["_process_triggers()"]
    end
    
    subgraph "ArgoClient_Methods" ["ArgoClient Methods"]
        register_template["register_workflow_template()"]
        schedule_template["schedule_workflow_template()"]
        trigger_template["trigger_workflow_template()"]
        delete_template["delete_workflow_template()"]
    end
    
    subgraph "Kubernetes_Resources" ["Kubernetes Resources"]
        WorkflowTemplate["WorkflowTemplate"]
        CronWorkflow["CronWorkflow"]
        Sensor["Argo Events Sensor"]
    end
    
    compile_workflow --> register_template
    compile_sensor --> register_template
    register_template --> WorkflowTemplate
    schedule_template --> CronWorkflow
    register_template --> Sensor
```

### AWS Step Functions Implementation

The `StepFunctions` class compiles workflows into AWS State Machine definitions:

```mermaid
graph LR
    subgraph "StepFunctions_Class" ["StepFunctions Class"]
        compile_method["_compile()"]
        batch_method["_batch()"]
        cron_method["_cron()"]
    end
    
    subgraph "AWS_Clients" ["AWS Clients"]
        SFNClient["StepFunctionsClient"]
        EventBridgeClient["EventBridgeClient"]
        BatchClient["BatchClient"]
    end
    
    subgraph "AWS_Resources" ["AWS Resources"]
        StateMachine["State Machine"]
        EventRule["EventBridge Rule"]
        BatchJobDef["Batch Job Definition"]
    end
    
    compile_method --> SFNClient
    cron_method --> EventBridgeClient
    batch_method --> BatchClient
    
    SFNClient --> StateMachine
    EventBridgeClient --> EventRule
    BatchClient --> BatchJobDef
```

### Apache Airflow Implementation

The `Airflow` class in [metaflow/plugins/airflow/airflow.py]() generates Python DAG files. Each Metaflow step becomes an `AirflowTask` backed by a `KubernetesPodOperator`.

```mermaid
graph LR
    subgraph "Airflow_Class" ["airflow/airflow.py :: Airflow"]
        get_schedule["_get_schedule()"]
        process_params["_process_parameters()"]
        compile_to_file["compile_to_file()"]
        create_task["_create_task()"]
    end

    subgraph "Airflow_Utils" ["airflow/airflow_utils.py"]
        AirflowTask["AirflowTask"]
        Workflow["Workflow"]
        AIRFLOW_MACROS["AIRFLOW_MACROS"]
    end

    subgraph "Airflow_Runtime" ["Airflow Runtime"]
        DAGFile["Python DAG File\n(dag.py template)"]
        KubePodOp["KubernetesPodOperator"]
        AirflowScheduler["Airflow Scheduler"]
    end

    get_schedule --> Workflow
    process_params --> AirflowTask
    create_task --> AirflowTask
    compile_to_file --> DAGFile
    AirflowTask --> KubePodOp
    DAGFile --> AirflowScheduler
    KubePodOp --> AirflowScheduler
```

Sources: [metaflow/plugins/airflow/airflow.py:61-114](), [metaflow/plugins/airflow/airflow.py:534-798]()

## Workflow Compilation Process

All platforms follow a similar compilation process that transforms FlowSpec definitions into platform-specific workflow representations:

### Workflow Compilation Process

Each orchestration platform traverses the `FlowGraph` and maps step node types to platform constructs. The `_compile_workflow_template()` method in `ArgoWorkflows` and `_compile()` in `StepFunctions` both implement this traversal.

```mermaid
graph TD
    subgraph "Graph_Analysis" ["FlowGraph Traversal"]
        FlowGraph["FlowGraph\n(graph.py)"]
        DAGNodes["graph.output_steps()"]
        NodeTypes["node.type:\nstart | linear | split\njoin | foreach | end"]
    end

    subgraph "Step_Processing" ["Per-Step Processing"]
        NodeDecorators["node.decorators"]
        StepDecorators["KubernetesDecorator\nBatchDecorator"]
        ResourceReqs["Resource Requirements\n(cpu, memory, gpu, image)"]
    end

    subgraph "Platform_Mapping" ["Platform-Specific Output"]
        ArgoTemplate["Argo: ContainerTemplate\n+ DAGTemplate"]
        SFNState["SFN: State\n(State / Map / Parallel)"]
        AirflowOperator["Airflow: AirflowTask\n(KubernetesPodOperator)"]
    end

    subgraph "Special_Constructs" ["Node Type Mappings"]
        ForeachArgo["foreach → DAGTemplate\n(fan-out)"]
        ForeachSFN["foreach → Map state\n+ DynamoDB cardinality"]
        SplitSFN["split → Parallel state\n(sub-workflows)"]
    end

    FlowGraph --> DAGNodes
    DAGNodes --> NodeTypes
    NodeTypes --> NodeDecorators
    NodeDecorators --> StepDecorators
    StepDecorators --> ResourceReqs

    ResourceReqs --> ArgoTemplate
    ResourceReqs --> SFNState
    ResourceReqs --> AirflowOperator

    NodeTypes --> ForeachArgo
    NodeTypes --> ForeachSFN
    NodeTypes --> SplitSFN
```

Sources: [metaflow/plugins/argo/argo_workflows.py:787-878](), [metaflow/plugins/aws/step_functions/step_functions.py:304-484](), [metaflow/plugins/airflow/airflow.py:230-534]()

### Parameter and Configuration Handling

Each platform implements parameter passing using different mechanisms:

```mermaid
graph TB
    subgraph "Flow_Parameters" ["Flow Parameters"]
        FlowParams["flow._get_parameters()"]
        ParamTypes["Parameter types: int, str, bool, JSON, IncludeFile"]
        ConfigParams["Config Parameters (IS_CONFIG_PARAMETER)"]
        DefaultValues["deploy_time_eval(default)"]
    end
    
    subgraph "Argo_Implementation" ["Argo Workflows"]
        ArgoArguments["Arguments().parameters()"]
        ArgoParams["Parameter(name).value()"]
        ArgoEvents["Event parameter mapping"]
    end
    
    subgraph "SFN_Implementation" ["Step Functions"]
        SFNInput["State Machine Input JSON"]
        SFNEnvVars["METAFLOW_PARAMETERS env var"]
        SFNDefaults["METAFLOW_DEFAULT_PARAMETERS"]
    end
    
    subgraph "Airflow_Implementation" ["Airflow"]
        AirflowParams["Airflow Params"]
        AirflowConfig["dag_config parameters"]
        TypeTransform["Type transformation dict"]
    end
    
    FlowParams --> ArgoArguments
    FlowParams --> SFNInput
    FlowParams --> AirflowParams
    
    ParamTypes --> ArgoParams
    ParamTypes --> SFNEnvVars
    ParamTypes --> TypeTransform
    
    ConfigParams --> ArgoEvents
    ConfigParams --> SFNDefaults
    ConfigParams --> AirflowConfig
```

Sources: [metaflow/plugins/argo/argo_workflows.py:488-549](), [metaflow/plugins/aws/step_functions/step_functions.py:484-516](), [metaflow/plugins/airflow/airflow.py:192-230]()

## Compute Resource Integration

### Kubernetes Integration

Argo Workflows and Airflow use the Kubernetes backend through the `@kubernetes` decorator:

```mermaid
graph TB
    subgraph "Kubernetes_Decorator" ["@kubernetes Decorator"]
        KubernetesDecorator["KubernetesDecorator"]
        ResourceDefaults["cpu: 1, memory: 4096, disk: 10240"]
        KubeConfig["namespace, service_account, image"]
    end
    
    subgraph "Kubernetes_Resources" ["Kubernetes Resources"]
        KubernetesJob["KubernetesJob"]
        KubernetesJobSet["KubernetesJobSet (parallel)"]
        PodSpec["V1PodSpec"]
        ContainerSpec["V1Container"]
    end
    
    subgraph "Resource_Specs" ["Resource Specifications"]
        ResourceRequests["qos_requests_and_limits()"]
        CPUMemory["CPU/Memory limits"]
        GPUVendor["GPU vendor: nvidia/amd"]
        Storage["ephemeral-storage"]
    end
    
    subgraph "Kubernetes_Client" ["Kubernetes Client"]
        KubernetesClient["KubernetesClient"]
        BatchV1Api["BatchV1Api"]
        CoreV1Api["CoreV1Api"]
    end
    
    KubernetesDecorator --> ResourceRequests
    ResourceRequests --> PodSpec
    PodSpec --> ContainerSpec
    ContainerSpec --> KubernetesJob
    
    KubernetesJob --> KubernetesClient
    KubernetesJobSet --> KubernetesClient
    KubernetesClient --> BatchV1Api
    KubernetesClient --> CoreV1Api
```

### AWS Batch Integration

Step Functions uses AWS Batch through the `@batch` decorator:

```mermaid
graph TB
    subgraph "Batch_Decorator" ["@batch Decorator"]
        BatchDecorator["BatchDecorator"]
        BatchDefaults["cpu: 1, memory: 4096, gpu: 0"]
        BatchConfig["image, queue, iam_role"]
    end
    
    subgraph "Batch_Resources" ["AWS Batch Resources"]
        BatchJob["BatchJob"]
        JobDefinition["Job Definition"]
        JobQueue["Job Queue"]
        ComputeEnvironment["Compute Environment"]
    end
    
    subgraph "Platform_Detection" ["Platform Detection"]
        PlatformType["EC2 | FARGATE | SPOT"]
        ExecutionRole["Fargate execution role"]
        LinuxParameters["Linux parameters for EC2"]
    end
    
    subgraph "Batch_Client" ["Batch Client"]
        BatchClient["BatchClient"]
        SubmitJob["submit_job()"]
        DescribeJobs["describe_jobs()"]
    end
    
    BatchDecorator --> JobDefinition
    JobDefinition --> PlatformType
    PlatformType --> ExecutionRole
    PlatformType --> LinuxParameters
    
    JobDefinition --> BatchJob
    BatchJob --> JobQueue
    JobQueue --> ComputeEnvironment
    
    BatchJob --> BatchClient
    BatchClient --> SubmitJob
    BatchClient --> DescribeJobs
```

Sources: [metaflow/plugins/kubernetes/kubernetes_decorator.py:54-139](), [metaflow/plugins/aws/batch/batch_decorator.py:31-137](), [metaflow/plugins/aws/batch/batch_client.py:143-201]()

## Scheduling and Event Systems

### Schedule Decorator Support

All platforms support the `@schedule` decorator with platform-specific implementations:

```mermaid
graph LR
    subgraph "Schedule Decorator"
        ScheduleDeco["@schedule(cron='...')"]
        CronExpr["Cron Expression"]
        Timezone["Timezone"]
    end
    
    subgraph "Platform Scheduling"
        CronWorkflow["Argo CronWorkflow"]
        EventBridge["AWS EventBridge"]
        AirflowSched["Airflow schedule_interval"]
    end
    
    ScheduleDeco --> CronExpr
    CronExpr --> CronWorkflow
    CronExpr --> EventBridge
    CronExpr --> AirflowSched
    
    Timezone --> CronWorkflow
    Timezone --> AirflowSched
```

## Event-Driven Execution

### Argo Events Integration

Argo Workflows supports event-driven execution through the `@trigger` and `@trigger_on_finish` decorators:

```mermaid
graph TB
    subgraph "Trigger_Decorators" ["Trigger Decorators"]
        TriggerDeco["@trigger(events=[...])"]
        TriggerOnFinish["@trigger_on_finish(flows=[...])"]
        EventValidation["Event name validation: ^[A-Za-z0-9_.-]+$"]
    end
    
    subgraph "Event_Processing" ["Event Processing"]
        ProcessTriggers["_process_triggers()"]
        EventNames["event['name']"]
        EventParameters["event['parameters']"]
        SanitizedNames["event['sanitized_name']"]
    end
    
    subgraph "Argo_Events_Resources" ["Argo Events Resources"]
        EventSource["EventSource"]
        EventBus["ARGO_EVENTS_EVENT_BUS"]
        Sensor["Sensor with triggers"]
        WebhookAuth["ARGO_EVENTS_WEBHOOK_AUTH"]
    end
    
    subgraph "Workflow_Triggering" ["Workflow Triggering"]
        SensorName["_sensor_name()"]
        CompileSensor["_compile_sensor()"]
        WorkflowExecution["Workflow Template execution"]
    end
    
    TriggerDeco --> ProcessTriggers
    TriggerOnFinish --> ProcessTriggers
    ProcessTriggers --> EventNames
    EventNames --> SanitizedNames
    
    SanitizedNames --> Sensor
    Sensor --> EventSource
    Sensor --> EventBus
    EventBus --> WorkflowExecution
    
    CompileSensor --> SensorName
    SensorName --> Sensor
```

### AWS EventBridge Integration

Step Functions uses AWS EventBridge for scheduled execution:

```mermaid
graph TB
    subgraph "Schedule_Decorator" ["@schedule Decorator"]
        ScheduleDeco["@schedule(cron='0 10 * * MON')"]
        CronValidation["Cron expression (no timezone support)"]
        ScheduleMethod["_cron()"]
    end
    
    subgraph "EventBridge_Client" ["EventBridge Client"]
        EventBridgeClient["EventBridgeClient"]
        CreateRule["cron().role_arn().schedule()"]
        RuleTarget["State machine ARN as target"]
    end
    
    subgraph "IAM_Roles" ["IAM Configuration"]
        EventsRole["EVENTS_SFN_ACCESS_IAM_ROLE"]
        SFNRole["SFN_IAM_ROLE"]
        Permission["Events -> Step Functions permission"]
    end
    
    subgraph "AWS_Resources" ["AWS Resources"]
        EventRule["EventBridge Rule"]
        StateMachine["Step Functions State Machine"]
        Execution["State Machine Execution"]
    end
    
    ScheduleDeco --> ScheduleMethod
    ScheduleMethod --> EventBridgeClient
    EventBridgeClient --> CreateRule
    CreateRule --> EventRule
    
    EventsRole --> Permission
    SFNRole --> StateMachine
    EventRule --> StateMachine
    StateMachine --> Execution
```

Sources: [metaflow/plugins/argo/argo_workflows.py:572-701](), [metaflow/plugins/aws/step_functions/step_functions.py:137-162](), [metaflow/plugins/aws/step_functions/event_bridge_client.py]()

## Environment and Code Management

### Code Package Distribution

All platforms handle code package distribution for workflow execution:

| Platform | Storage | Distribution Method |
|----------|---------|-------------------|
| **Argo Workflows** | S3/Azure/GS | Downloaded in init container |
| **AWS Step Functions** | S3 | Downloaded in Batch job |
| **Airflow** | S3/Azure/GS | Downloaded in Kubernetes pod |

### Environment Variables

Each platform configures environment variables for Metaflow runtime:

```mermaid
graph LR
    subgraph "Common Environment"
        CodeSHA["METAFLOW_CODE_SHA"]
        CodeURL["METAFLOW_CODE_URL"]
        ServiceURL["METAFLOW_SERVICE_URL"]
        Datastore["METAFLOW_DATASTORE_*"]
    end
    
    subgraph "Platform Specific"
        ArgoEnv["Argo Environment"]
        BatchEnv["Batch Environment"]
        AirflowEnv["Airflow Environment"]
    end
    
    subgraph "Runtime Context"
        RunID["METAFLOW_RUN_ID"]
        TaskID["METAFLOW_TASK_ID"]
        StepName["METAFLOW_STEP_NAME"]
    end
    
    CodeSHA --> ArgoEnv
    CodeSHA --> BatchEnv
    CodeSHA --> AirflowEnv
    
    CodeURL --> ArgoEnv
    CodeURL --> BatchEnv
    CodeURL --> AirflowEnv
    
    RunID --> ArgoEnv
    RunID --> BatchEnv
    RunID --> AirflowEnv
```

Sources: [metaflow/plugins/argo/argo_workflows.py:1150-1200](), [metaflow/plugins/aws/batch/batch.py:250-300](), [metaflow/plugins/kubernetes/kubernetes.py:235-300]()

## Management and Monitoring

### Lifecycle Management Operations

All orchestration platforms implement a consistent management interface:

```mermaid
graph TD
    subgraph "Common_Interface" ["Common Management Interface"]
        Deploy["deploy()"]
        Schedule["schedule()"]
        Trigger["trigger(name, parameters)"]
        Delete["delete(name)"]
        Terminate["terminate(flow_name, run_id)"]
    end
    
    subgraph "Argo_Operations" ["Argo Workflows Operations"]
        ArgoRegister["ArgoClient.register_workflow_template()"]
        ArgoSchedule["ArgoClient.schedule_workflow_template()"]
        ArgoTrigger["ArgoClient.trigger_workflow_template()"]
        ArgoDelete["ArgoClient.delete_workflow_template()"]
        ArgoTerminate["ArgoClient.terminate_workflow()"]
        ArgoSuspend["ArgoClient.suspend_workflow()"]
    end
    
    subgraph "SFN_Operations" ["Step Functions Operations"]
        SFNPush["StepFunctionsClient.push()"]
        SFNSchedule["EventBridgeClient.schedule()"]
        SFNTrigger["StepFunctionsClient.trigger()"]
        SFNDelete["StepFunctionsClient.delete()"]
        SFNTerminate["StepFunctionsClient.terminate_execution()"]
    end
    
    subgraph "Status_Operations" ["Status Operations"]
        GetStatus["get_workflow_status()"]
        GetExecution["get_execution()"]
        ListExecutions["list_executions()"]
        GetExistingDeployment["get_existing_deployment()"]
    end
    
    Deploy --> ArgoRegister
    Deploy --> SFNPush
    Schedule --> ArgoSchedule
    Schedule --> SFNSchedule
    Trigger --> ArgoTrigger
    Trigger --> SFNTrigger
    
    GetStatus --> ArgoClient
    GetExecution --> SFNClient
    ListExecutions --> SFNClient
```

### Error Handling and Monitoring

Each platform provides different levels of error handling and observability:

| Platform | Error Handling | Monitoring | Log Aggregation |
|----------|---------------|------------|-----------------|
| **Argo Workflows** | Workflow-level failure (`ArgoWorkflowsException`) | Argo UI, Kubernetes events | Container logs via K8s |
| **Step Functions** | State-level error (`StepFunctionsException`) | CloudWatch metrics | CloudWatch Logs |
| **Airflow** | Task-level retries (`AirflowException`) | Airflow UI, metrics | Kubernetes pod logs |

Metaflow's `@retry` decorator applies at all platforms to retry individual steps before the platform-level error is raised.

Sources: [metaflow/plugins/argo/argo_workflows.py:187-244](), [metaflow/plugins/aws/step_functions/step_functions.py:103-176](), [metaflow/plugins/argo/argo_client.py](), [metaflow/plugins/aws/step_functions/step_functions_client.py]()

### Error Handling and Retries

Platforms handle errors and retries at different levels:

| Level | Argo Workflows | Step Functions | Airflow |
|-------|----------------|----------------|---------|
| **Platform Level** | Workflow failure | State Machine failure | DAG failure |
| **Step Level** | Container restart | Batch job retry | Task retry |
| **Metaflow Level** | `@retry` decorator | `@retry` decorator | `@retry` decorator |

Sources: [metaflow/plugins/argo/argo_workflows.py:184-294](), [metaflow/plugins/aws/step_functions/step_functions.py:162-212](), [metaflow/plugins/airflow/airflow.py:165-181]()

---

