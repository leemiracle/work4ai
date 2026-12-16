<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 7 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/experiment_process.jpg](docs/img/experiment_process.jpg)
- [examples/trials/sklearn/requirements.txt](examples/trials/sklearn/requirements.txt)
- [ts/nni_manager/common/shellUtils.ts](ts/nni_manager/common/shellUtils.ts)
- [ts/nni_manager/config/aml/amlUtil.py](ts/nni_manager/config/aml/amlUtil.py)
- [ts/nni_manager/test/common/shell_utils.test.ts](ts/nni_manager/test/common/shell_utils.test.ts)
- [ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts](ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts](ts/nni_manager/training_service/kubernetes/kubernetesJobRestServer.ts)
- [ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts](ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts)
- [ts/nni_manager/training_service/local/gpuScheduler.ts](ts/nni_manager/training_service/local/gpuScheduler.ts)
- [ts/nni_manager/training_service/local/localTrainingService.ts](ts/nni_manager/training_service/local/localTrainingService.ts)
- [ts/nni_manager/training_service/remote_machine/gpuScheduler.ts](ts/nni_manager/training_service/remote_machine/gpuScheduler.ts)
- [ts/nni_manager/training_service/reusable/aml/amlClient.ts](ts/nni_manager/training_service/reusable/aml/amlClient.ts)
- [ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts](ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts)
- [ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts](ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts)
- [ts/nni_manager/training_service/reusable/routerTrainingService.ts](ts/nni_manager/training_service/reusable/routerTrainingService.ts)
- [ts/nni_manager/training_service/reusable/trialDispatcher.ts](ts/nni_manager/training_service/reusable/trialDispatcher.ts)

</details>



This page describes the deployment options available in NNI (Neural Network Intelligence) for running experiments. NNI supports a range of environments from local machines to remote servers, cloud services, and container orchestration platforms. Understanding these deployment options will help you choose the most appropriate environment for your needs.

For detailed configuration of specific deployment options, see [Docker Deployment](#7.1) and [Kubernetes Integration](#7.2).

## Deployment Architecture Overview

NNI uses a flexible architecture to support multiple deployment environments. The system employs a modular approach where different training services can be used for various deployment targets.

### System Architecture

```mermaid
graph TD
    NNIManager["NNI Manager"] --> RouterTrainingService["RouterTrainingService"]
    RouterTrainingService --> TrialDispatcher["TrialDispatcher"]
    RouterTrainingService --> StandardTrainingServices["Standard Training Services"]
    TrialDispatcher --> EnvironmentServices["Environment Services"]
    
    StandardTrainingServices --> KubeflowTrainingService["KubeflowTrainingService"]
    StandardTrainingServices --> FrameworkControllerTrainingService["FrameworkControllerTrainingService"]
    
    EnvironmentServices --> LocalEnvironmentService["LocalEnvironmentService"]
    EnvironmentServices --> RemoteEnvironmentService["RemoteEnvironmentService"] 
    EnvironmentServices --> AMLEnvironmentService["AMLEnvironmentService"]
    EnvironmentServices --> KubeflowEnvironmentService["KubeflowEnvironmentService"]
    EnvironmentServices --> FrameworkControllerEnvironmentService["FrameworkControllerEnvironmentService"]
    
    LocalEnvironmentService --> LocalMachine["Local Machine"]
    RemoteEnvironmentService --> RemoteServers["Remote SSH Servers"]
    AMLEnvironmentService --> AzureML["Azure Machine Learning"]
    KubeflowEnvironmentService --> KubernetesCluster1["Kubernetes with Kubeflow"]
    FrameworkControllerEnvironmentService --> KubernetesCluster2["Kubernetes with FrameworkController"]
```

Sources:
- ts/nni_manager/training_service/reusable/routerTrainingService.ts
- ts/nni_manager/training_service/reusable/trialDispatcher.ts
- ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts

## Local Deployment

Local deployment runs experiments on your local machine. This is the simplest option to get started with NNI.

### Use Cases
- Quick experimentation and testing
- Small-scale experiments with limited resources
- Development and debugging of trials

### Configuration

```json
{
  "trainingService": {
    "platform": "local",
    "maxTrialNumberPerGpu": 1,
    "useActiveGpu": false,
    "gpuIndices": [0, 1]
  }
}
```

Key configuration options:
- `maxTrialNumberPerGpu`: Maximum number of trials per GPU
- `useActiveGpu`: Whether to use GPUs that already have processes running
- `gpuIndices`: Optional list of GPU indices to use

### Implementation

Local deployment uses these key components:
1. `LocalTrainingService`: Manages trial jobs on the local machine
2. `LocalEnvironmentService`: Handles environment setup 
3. `GPUScheduler`: Allocates GPU resources when needed

The local training service creates subprocesses to run trials and manages GPU allocation through the scheduler.

Sources:
- ts/nni_manager/training_service/local/localTrainingService.ts
- ts/nni_manager/training_service/reusable/environments/localEnvironmentService.ts
- ts/nni_manager/training_service/local/gpuScheduler.ts

## Remote Machine Deployment

Remote machine deployment runs experiments on remote servers accessible via SSH, allowing you to utilize more computational resources.

### Use Cases
- Experiments requiring more compute resources than available locally
- Distributed training across multiple machines
- Utilizing existing server infrastructure

### Configuration

```json
{
  "trainingService": {
    "platform": "remote",
    "machineList": [
      {
        "ip": "192.168.1.1",
        "port": 22,
        "username": "username",
        "passwd": "password",
        "useActiveGpu": false,
        "maxTrialNumberPerGpu": 1,
        "gpuIndices": [0, 1]
      },
      {
        "ip": "192.168.1.2",
        "port": 22,
        "username": "username",
        "sshKeyPath": "/path/to/sshkey"
      }
    ]
  }
}
```

Key configuration options:
- `machineList`: List of remote machines to use
- `useActiveGpu`: Whether to use GPUs with active processes
- `maxTrialNumberPerGpu`: Maximum number of trials per GPU
- `gpuIndices`: Optional list of GPU indices to use on each machine

### Implementation

Remote deployment uses:
1. `RemoteEnvironmentService`: Manages environments on remote machines
2. `ShellExecutor`: Executes commands via SSH
3. `ExecutorManager`: Manages SSH connections

The service establishes SSH connections to remote machines, transfers necessary files, and manages job execution through SSH commands.

Sources:
- ts/nni_manager/training_service/reusable/environments/remoteEnvironmentService.ts
- ts/nni_manager/training_service/remote_machine/gpuScheduler.ts

## Azure Machine Learning Deployment

Azure Machine Learning (AML) deployment allows you to run experiments on Azure ML compute clusters.

### Use Cases
- Cloud-based experiments requiring scalable resources
- Integration with Azure ecosystem
- Managed compute resources without infrastructure overhead

### Configuration

```json
{
  "trainingService": {
    "platform": "aml",
    "subscriptionId": "your-subscription-id",
    "resourceGroup": "your-resource-group",
    "workspaceName": "your-workspace-name",
    "computeTarget": "your-compute-target",
    "dockerImage": "your-docker-image",
    "maxTrialNumberPerGpu": 1
  }
}
```

Key configuration options:
- `subscriptionId`: Azure subscription ID
- `resourceGroup`: Azure resource group name
- `workspaceName`: AML workspace name
- `computeTarget`: AML compute target name
- `dockerImage`: Docker image for running trials

### Implementation

AML deployment uses:
1. `AMLEnvironmentService`: Manages environments on AML compute
2. `AMLClient`: Communicates with AML service via Python subprocess
3. `amlUtil.py`: Python script that interacts with the AML SDK

The AML environment service creates and manages jobs on Azure ML compute clusters using the AML Python SDK.

Sources:
- ts/nni_manager/training_service/reusable/environments/amlEnvironmentService.ts
- ts/nni_manager/training_service/reusable/aml/amlClient.ts
- ts/nni_manager/config/aml/amlUtil.py

## Kubernetes-based Deployments

NNI supports Kubernetes-based deployments through Kubeflow and FrameworkController options.

### Trial Dispatcher Architecture

```mermaid
graph TD
    TD["TrialDispatcher"] --> ES["EnvironmentServices"]
    TD --> CC["CommandChannels"]
    TD --> SS["StorageServices"]
    
    ES --> LEI["LocalEnvironmentInformation"]
    ES --> REI["RemoteEnvironmentInformation"]
    ES --> AMLEI["AMLEnvironmentInformation"]
    ES --> KEI["KubernetesEnvironmentInformation"]
    
    CC --> HTTP["HttpCommandChannel"]
    CC --> SSH["SshCommandChannel"]
    CC --> AML["AMLCommandChannel"]
    
    SS --> MountedSS["MountedStorageService"]
    SS --> NFSSharedSS["NFSSharedStorageService"]
    SS --> AzureBlobSS["AzureBlobSharedStorageService"]
    
    TD --> TJ["TrialDetail (job)"]
```

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts
- ts/nni_manager/training_service/reusable/environments/environmentServiceFactory.ts

### Kubeflow

Kubeflow is a machine learning toolkit for Kubernetes. NNI supports running trials with TensorFlow and PyTorch operators.

#### Configuration

```json
{
  "trainingService": {
    "platform": "kubeflow",
    "operator": "tf-operator",
    "apiVersion": "v1alpha2",
    "storage": "nfs",
    "nfs": {
      "server": "nfs-server-address",
      "path": "/path/to/nfs"
    },
    "namespace": "nni"
  }
}
```

Key configuration options:
- `operator`: Kubeflow operator type (`tf-operator` or `pytorch-operator`)
- `apiVersion`: API version of the operator
- `storage`: Storage type (`nfs` or `azureStorage`)
- `namespace`: Kubernetes namespace for jobs

#### Implementation

Kubeflow deployment uses:
1. `KubeflowTrainingService`: Manages Kubeflow jobs
2. `KubeflowJobInfoCollector`: Collects information about running jobs
3. `KubeflowOperatorClientFactory`: Creates clients for Kubeflow operators

The service creates Kubernetes custom resources for TensorFlow or PyTorch jobs using the Kubernetes API.

Sources:
- ts/nni_manager/training_service/kubernetes/kubeflow/kubeflowTrainingService.ts
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts

### FrameworkController

FrameworkController is a general-purpose Kubernetes controller for orchestrating applications. It offers more flexibility than Kubeflow for custom frameworks.

#### Configuration

```json
{
  "trainingService": {
    "platform": "frameworkcontroller",
    "serviceAccountName": "frameworkcontroller-account",
    "storage": "nfs",
    "nfs": {
      "server": "nfs-server-address",
      "path": "/path/to/nfs"
    },
    "namespace": "nni"
  }
}
```

Key configuration options:
- `serviceAccountName`: Kubernetes service account name
- `storage`: Storage type (`nfs`, `azureStorage`, or `pvc`)
- `namespace`: Kubernetes namespace for jobs

#### Implementation

FrameworkController deployment uses:
1. `FrameworkControllerTrainingService`: Manages FrameworkController jobs
2. `FrameworkControllerJobInfoCollector`: Collects job information
3. `FrameworkControllerClientFactory`: Creates clients for FrameworkController

This service creates Kubernetes custom resources for FrameworkController with more customized pod specifications.

Sources:
- ts/nni_manager/training_service/kubernetes/frameworkcontroller/frameworkcontrollerTrainingService.ts
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts

## Reusable Training Service Workflow

The reusable training service infrastructure provides a common foundation for different deployment options.

```mermaid
sequenceDiagram
    participant TD as "TrialDispatcher"
    participant ES as "EnvironmentService"
    participant SS as "StorageService"
    participant CC as "CommandChannel"
    participant ENV as "EnvironmentInformation"
    
    TD->>ES: createEnvironmentInformation(envId, envName)
    ES-->>TD: environment
    
    TD->>SS: getStorageService(environmentService)
    SS-->>TD: storageService
    
    TD->>TD: setEnvironmentSetting(environment)
    
    TD->>ES: startEnvironment(environment)
    ES->>ENV: Prepare environment
    ES->>ENV: Launch runner
    ENV-->>ES: Environment started
    ES-->>TD: Environment ready
    
    TD->>CC: open(environment)
    CC-->>TD: Channel opened
    
    TD->>TD: allocateEnvironment(trial, environment)
    TD->>SS: Write parameter file
    
    TD->>CC: sendCommand(NEW_TRIAL_JOB, trial.settings)
    CC-->>TD: Command sent
```

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:673-756
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:84-196

## Storage Options

NNI supports multiple storage options for code and data sharing:

1. **Local File System**: Used in local deployment
2. **SSH File Transfer**: Used in remote machine deployments
3. **NFS (Network File System)**: Used in Kubernetes-based deployments
4. **Azure Storage**: Used with AML and Azure-integrated Kubernetes clusters
5. **PVC (Persistent Volume Claim)**: Used in Kubernetes-based deployments

Sources:
- ts/nni_manager/training_service/reusable/trialDispatcher.ts:210-266
- ts/nni_manager/training_service/kubernetes/kubernetesTrainingService.ts:279-308

## Comparison of Deployment Options

| Deployment Option | Best For | Key Advantages | Limitations |
|-------------------|----------|----------------|-------------|
| Local | Small-scale experiments, development | Simplest setup, no additional infrastructure | Limited by local resources |
| Remote Machine | Medium-scale experiments, distributed training | Uses existing server infrastructure | Requires SSH access to servers |
| Azure ML | Cloud-based experiments | Managed compute, scalable resources | Requires Azure subscription |
| Kubeflow | Large-scale TensorFlow/PyTorch training | Integration with Kubeflow ecosystem | Requires Kubernetes with Kubeflow |
| FrameworkController | Custom distributed training frameworks | Fine-grained control over Kubernetes resources | More complex configuration |

## Requirements for Different Deployment Options

### Local Deployment
- NNI installed on local machine
- Required Python packages for trials
- CUDA for GPU-based trials

### Remote Machine Deployment
- SSH access to remote machines
- NNI installed on the local machine
- Python and required packages on remote machines

### Azure ML Deployment
- Azure subscription
- Azure Machine Learning workspace
- Azure CLI and authentication
- Azure Machine Learning Python SDK

### Kubernetes-based Deployments
- Kubernetes cluster
- Kubeflow or FrameworkController installed
- Storage solution (NFS, Azure Storage, or PVC)
- Kubernetes service account with appropriate permissions

Sources:
- examples/trials/sklearn/requirements.txt
- ts/nni_manager/common/shellUtils.ts

## Conclusion

NNI provides flexible deployment options to accommodate various experimental environments, from local development to large-scale distributed training. The modular architecture allows for easy extension to support additional deployment environments, and the reusable components enable efficient resource utilization across different platforms.

By choosing the appropriate deployment option based on your specific requirements, you can optimize your machine learning experimentation workflow and make efficient use of available resources.

---

