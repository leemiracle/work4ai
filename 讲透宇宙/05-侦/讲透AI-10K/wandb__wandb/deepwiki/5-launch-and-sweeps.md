<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 5 Launch and Sweeps · fetched 2026-11-19 -->

# Launch and Sweeps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py](tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py)
- [tests/system_tests/test_sweep/test_launch_scheduler.py](tests/system_tests/test_sweep/test_launch_scheduler.py)
- [tests/system_tests/test_sweep/test_wandb_sweep.py](tests/system_tests/test_sweep/test_wandb_sweep.py)
- [tests/unit_tests/test_public_api/test_sweeps.py](tests/unit_tests/test_public_api/test_sweeps.py)
- [wandb/sdk/launch/_project_spec.py](wandb/sdk/launch/_project_spec.py)
- [wandb/sdk/launch/agent/agent.py](wandb/sdk/launch/agent/agent.py)
- [wandb/sdk/launch/builder/build.py](wandb/sdk/launch/builder/build.py)
- [wandb/sdk/launch/runner/abstract.py](wandb/sdk/launch/runner/abstract.py)
- [wandb/sdk/launch/runner/kubernetes_monitor.py](wandb/sdk/launch/runner/kubernetes_monitor.py)
- [wandb/sdk/launch/runner/kubernetes_runner.py](wandb/sdk/launch/runner/kubernetes_runner.py)
- [wandb/sdk/launch/runner/local_container.py](wandb/sdk/launch/runner/local_container.py)
- [wandb/sdk/launch/runner/sagemaker_runner.py](wandb/sdk/launch/runner/sagemaker_runner.py)
- [wandb/sdk/launch/runner/vertex_runner.py](wandb/sdk/launch/runner/vertex_runner.py)
- [wandb/sdk/launch/sweeps/__init__.py](wandb/sdk/launch/sweeps/__init__.py)
- [wandb/sdk/launch/sweeps/scheduler.py](wandb/sdk/launch/sweeps/scheduler.py)
- [wandb/sdk/launch/sweeps/scheduler_sweep.py](wandb/sdk/launch/sweeps/scheduler_sweep.py)
- [wandb/sdk/launch/sweeps/utils.py](wandb/sdk/launch/sweeps/utils.py)
- [wandb/sdk/launch/utils.py](wandb/sdk/launch/utils.py)
- [wandb/sdk/wandb_sweep.py](wandb/sdk/wandb_sweep.py)
- [wandb/sdk/wandb_watch.py](wandb/sdk/wandb_watch.py)
- [wandb/wandb_controller.py](wandb/wandb_controller.py)

</details>



The Weights & Biases (W&B) Launch and Sweeps systems enable robust orchestration of machine learning experiments at scale. The **Launch system** manages distributed job execution across diverse compute backends such as local containers, Kubernetes, AWS SageMaker, and GCP Vertex AI, providing containerized, reproducible environments. The **Sweep system** automates hyperparameter optimization via an agent-controller architecture to efficiently explore parameter spaces using multiple search strategies.

Together, these systems form an integral part of the W&B platform, integrating with core components like the Python SDK and Artifacts to provide end-to-end experiment management.

For detailed information on CLI commands, the launch system internals, sweep orchestration, and job management, see the respective child pages:
- [CLI Commands](#5.1)
- [Launch System](#5.2)
- [Sweep Orchestration](#5.3)
- [Jobs and Launch Inputs](#5.4)

---

## Launch System Architecture

The Launch system provides a flexible, extensible framework to execute ML jobs asynchronously on various resources. Users submit jobs, which are serialized to launch specifications and pushed onto run queues. Launch agents poll these queues continuously, pulling down jobs, building and running containerized environments, and tracking status.

### Key Components

```mermaid
graph TB
    User["User"]
    launch_add["launch_add()"]
    launch_cli["wandb launch CLI"]
    LaunchSpec["Launch Spec"]
    RunQueue["Run Queue"]
    LaunchAgent["LaunchAgent"]

    Loader["loader.py: component factory"]
    BuildContextManager["BuildContextManager"]
    DockerBuilder["DockerBuilder"]
    KanikoBuilder["KanikoBuilder"]

    AbstractRunner["AbstractRunner"]
    LocalContainerRunner["LocalContainerRunner"]
    KubernetesRunner["KubernetesRunner"]
    SageMakerRunner["SageMakerRunner"]
    VertexRunner["VertexRunner"]

    User -->|calls| launch_add
    User -->|runs| launch_cli
    launch_add -->|creates| LaunchSpec
    launch_cli -->|creates| LaunchSpec
    LaunchSpec -->|pushes to| RunQueue
    LaunchAgent -->|polls| RunQueue
    RunQueue -->|returns| LaunchSpec
    LaunchSpec -->|parsed by| Loader
    Loader --> BuildContextManager
    Loader --> DockerBuilder
    Loader --> KanikoBuilder
    Loader --> AbstractRunner
    DockerBuilder -->|builds| DockerImage["Docker Image"]
    KanikoBuilder -->|builds| DockerImage
    AbstractRunner --> LocalContainerRunner
    AbstractRunner --> KubernetesRunner
    AbstractRunner --> SageMakerRunner
    AbstractRunner --> VertexRunner
```

- **LaunchAgent** polls queues for jobs, dispatches containerized runs, and tracks lifecycle.
- **LaunchProject** (instantiated from specs) encapsulates code, entrypoint, environment, and resource configuration.
- **Builders** create Docker images using either local Docker daemon or Kubernetes Kaniko approach.
- **Runners** execute the job on the selected backend (e.g. local container, K8s job, SageMaker, Vertex AI).

This architecture supports a component factory pattern (`loader.py`) that dynamically instantiates builders, runners, environments, and registries based on configuration, allowing extensibility without direct import dependencies.

Sources:  
- [wandb/sdk/launch/agent/agent.py:1-212]()  
- [wandb/sdk/launch/_project_spec.py:1-183]()  
- [wandb/sdk/launch/loader.py:10-130]()  
- [wandb/sdk/launch/builder/build.py:1-195]()  
- [wandb/sdk/launch/runner/local_container.py:1-186]()  
- [wandb/sdk/launch/runner/kubernetes_runner.py:1-198]()  

---

### LaunchAgent

The `LaunchAgent` is the central orchestrator that continuously polls the run queues for new jobs, triggers job execution tasks, and manages run lifecycle and status reporting.

```mermaid
graph TB
    LaunchAgent["LaunchAgent"]
    AgentConfig["AgentConfig (max_jobs, max_schedulers, queues)"]
    PollLoop["loop() polling every 10s"]
    GetJob["get_job_and_queue()"]
    PopQueue["pop_from_queue()"]
    RunJob["run_job()"]
    TaskRunJob["async task_run_job()"]
    JobStatusTracker["JobAndRunStatusTracker"]
    FinishRun["finish_thread_id()"]

    AgentConfig --> LaunchAgent
    LaunchAgent --> PollLoop
    PollLoop --> GetJob
    GetJob --> PopQueue
    PopQueue --> RunJob
    RunJob --> TaskRunJob
    TaskRunJob --> JobStatusTracker
    TaskRunJob --> FinishRun
```

- Managed as a singleton (`LaunchAgent._instance`) ensuring only one agent per process.
- Polls queues every 10 seconds; pulls jobs and runs them concurrently up to configured limits.
- Uses `JobAndRunStatusTracker` to monitor job and run states.
- Supports graceful shutdown with defer state machine for flushing logs and finalizing runs.

Sources:  
- [wandb/sdk/launch/agent/agent.py:171-270]()  
- [wandb/sdk/launch/agent/agent.py:579-663]()  
- [wandb/sdk/launch/agent/agent.py:665-789]()  

---

### LaunchProject

`LaunchProject` encapsulates all information about a job launch — including code URI, job artifact, Docker image, entrypoint commands, runtime environment, and resource specifications.

```mermaid
graph TD
    LaunchProject["LaunchProject"]
    Source["source: LaunchSource (DOCKER, JOB, SCHEDULER)"]
    URI["uri: Optional[str]"]
    JobStr["job: Optional[str]"]
    DockerImage["docker_image: Optional[str]"]
    LaunchSpec["launch_spec dict"]
    TargetEntity["target_entity: str"]
    TargetProject["target_project: str"]
    Resource["resource: str"]
    ResourceArgs["resource_args: dict"]
    ProjectDir["project_dir: Optional[str]"]
    EntryPoint["entry_point: EntryPoint"]
    OverrideEntrypoint["override_entrypoint: Optional[EntryPoint]"]
    OverrideArgs["override_args: list"]
    RunID["run_id: str"]

    LaunchProject --> Source
    LaunchProject --> URI
    LaunchProject --> JobStr
    LaunchProject --> DockerImage
    LaunchProject --> LaunchSpec
    LaunchProject --> TargetEntity
    LaunchProject --> TargetProject
    LaunchProject --> Resource
    LaunchProject --> ResourceArgs
    LaunchProject --> ProjectDir
    LaunchProject --> EntryPoint
    LaunchProject --> OverrideEntrypoint
    LaunchProject --> OverrideArgs
    LaunchProject --> RunID
```

- Supports initialization from launch specs or CLI calls.
- Differentiates launch source types: prebuilt Docker image, W&B job artifact, or sweep scheduler.
- Manages project directory and Docker build context when needed.
- Overrides enable customization of entrypoints and arguments at launch time.

Sources:  
- [wandb/sdk/launch/_project_spec.py:39-183]()  

---

### Builders

Builders transform launch projects into runnable Docker images. Multiple builder types enable flexibility depending on environment constraints.

**Builder Types**

```mermaid
graph TD
    AbstractBuilder["AbstractBuilder"]
    DockerBuilder["DockerBuilder"]
    KanikoBuilder["KanikoBuilder"]
    NoOpBuilder["NoOpBuilder"]

    AbstractBuilder --> DockerBuilder
    AbstractBuilder --> KanikoBuilder
    AbstractBuilder --> NoOpBuilder
    
    subgraph DockerBuilderDetails
        docker_build["Build using local Docker daemon"]
        docker_push["Push to registry"]
        local_daemon["Requires local Docker daemon"]
    end

    subgraph KanikoBuilderDetails
        k8s_job["Launch Kubernetes Job"]
        kaniko_executor["Kaniko executor container"]
        cloud_storage["Uploads build context (S3/GCS/Azure)"]
    end

    DockerBuilder --> DockerBuilderDetails
    KanikoBuilder --> KanikoBuilderDetails
```

- **DockerBuilder** uses local Docker daemon for building and pushing images.
- **KanikoBuilder** executes build inside Kubernetes cluster, avoiding local Docker daemon dependency. Uploads build context to cloud storage and launches Kubernetes Job to run kaniko.
- **NoOpBuilder** is a passthrough for pre-built images.
- Builders are instantiated dynamically via the `loader.py` factory methods based on configuration.

Sources:  
- [wandb/sdk/launch/builder/build.py:89-148]()  
- [wandb/sdk/launch/loader.py:120-178]()  

---

### Runners

Runners are responsible for executing launch projects on specific backends. They provide a uniform `AbstractRunner` interface.

**Runner Variants**

```mermaid
graph TD
    AbstractRunner["AbstractRunner"]

    LocalContainerRunner["LocalContainerRunner"]
    LocalProcessRunner["LocalProcessRunner"]
    KubernetesRunner["KubernetesRunner"]
    SageMakerRunner["SageMakerRunner"]
    VertexRunner["VertexRunner"]

    AbstractRunner --> LocalContainerRunner
    AbstractRunner --> LocalProcessRunner
    AbstractRunner --> KubernetesRunner
    AbstractRunner --> SageMakerRunner
    AbstractRunner --> VertexRunner
```

- **LocalContainerRunner** runs the job locally in a Docker container with proper environment variables and volume mounts.
- **KubernetesRunner** deploys jobs as Kubernetes Jobs or Deployments, monitors pod and job status asynchronously, handles secrets and config management.
- **SageMakerRunner** and **VertexRunner** interface with AWS SageMaker and GCP Vertex AI services respectively for managed cloud training.
- Each runner produces an `AbstractRun` instance that tracks job status, logs, and cancellation.

Sources:  
- [wandb/sdk/launch/runner/local_container.py:39-186]()  
- [wandb/sdk/launch/runner/kubernetes_runner.py:1-198]()  
- [wandb/sdk/launch/runner/abstract.py:50-167]()  

---

## Sweep System Architecture

The Sweep system helps automate hyperparameter optimization by managing sweep configurations and coordinating the execution and scheduling of runs with different parameter sets.

### Core Components and Flow

```mermaid
graph TB
    User["User"]
    SweepConfig["Sweep Config (YAML)"]
    wandb_sweep["wandb sweep (creation)"]
    SweepController["Sweep Controller"]
    SweepObject["Sweep Object (backend)"]

    wandb_agent["wandb agent"]
    SweepAgent["Sweep Agent (wandb_agent.py)"]

    RunQueue["Run Queue (for launch sweeps)"]
    AgentProcess["AgentProcess"]
    RunExecution["Command or Function Execution"]
    WandbRun["wandb.Run"]

    User -->|defines| SweepConfig
    SweepConfig --> wandb_sweep
    wandb_sweep --> SweepController
    SweepController --> SweepObject

    User -->|starts| wandb_agent
    wandb_agent --> SweepAgent
    SweepAgent -->|polls| SweepObject
    SweepAgent -->|runs| AgentProcess
    AgentProcess --> RunExecution
    RunExecution --> WandbRun
    WandbRun --> SweepObject
```

- Users create sweeps specifying the parameter space and search method (e.g., grid, random, Bayesian).
- Sweep controllers manage the logic of scheduling runs and analyzing results.
- Sweep agents continuously poll the backend, obtain the next configuration to run, execute the job, and report results.
- For launch sweeps, jobs are enqueued in Launch's run queues and executed by `LaunchAgent`s.

Sources:  
- [wandb/wandb_agent.py:127-459]()  
- [wandb/sdk/launch/sweeps/scheduler.py:1-214]()  

---

### Sweep Agents

The sweep agent implemented in `wandb_agent.py` manages the lifecycle of sweep runs:

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Polling: Agent registered
    Polling --> ExecutingRun: Run command received
    ExecutingRun --> Polling: Run completed
    Polling --> StoppingRun: Stop command received
    StoppingRun --> Polling: Run terminated
    Polling --> Exiting: Exit command received
    Exiting --> [*]
    Polling --> Flapping: Too many failures detected
    Flapping --> [*]
```

- Implements flapping detection: if too many failures occur in a short window, the agent shuts down to conserve resources.
- Uses `Agent` and `AgentProcess` classes to manage polling and individual run executions.
- Supports runs as CLI commands or Python functions.

Sources:  
- [wandb/wandb_agent.py:31-126]()  
- [wandb/wandb_agent.py:127-459]()  

---

### Sweep Configuration and Search Methods

W&B sweeps support flexible parameter specifications and search methods.

**Example Sweep Configuration Parameters**

| Parameter Type | Description | Example YAML |
|----------------|-------------|--------------|
| Continuous with Distribution | Defines min/max and distribution (log_uniform, uniform) | `learning_rate: {min: 0.0001, max: 0.1, distribution: log_uniform_values}` |
| Discrete Values | Fixed list of possible values | `batch_size: {values: [16, 32, 64, 128]}` |
| Categorical | Set of string categories | `optimizer: {values: ["adam", "sgd", "rmsprop"]}` |
| Fixed Value | Constant single value (no sweep) | `epochs: {value: 100}` |

**Supported Search Methods**

- **Grid Search:** Exhaustive search over parameter combinations.
- **Random Search:** Randomly sample parameter combinations.
- **Bayesian Optimization:** Model-based search using Gaussian process surrogates.

Sources:  
- [wandb/sdk/launch/sweeps/utils.py:1-218]()  
- [wandb/cli/cli.py:755-1007]() (not shown, referenced in codebase)  

---

### Launch Sweeps

Launch sweeps integrate hyperparameter sweeps with the Launch system, queuing jobs and running them in isolated containers on remote or local resources.

```mermaid
sequenceDiagram
    participant User
    participant LaunchCLI as "wandb launch-sweep"
    participant Scheduler
    participant RunQueue
    participant LaunchAgent
    participant Runner

    User->>LaunchCLI: Create launch sweep with config
    LaunchCLI->>Scheduler: Instantiate scheduler job
    Scheduler->>Scheduler: Initialize sweep loop
    loop Run configs generation
        Scheduler->>RunQueue: Push run spec
        LaunchAgent->>RunQueue: Poll for jobs
        RunQueue->>LaunchAgent: Return run spec
        LaunchAgent->>Runner: Launch job container
        Runner->>Scheduler: Report run results
        Scheduler->>Scheduler: Update state and early stopping
    end
    Scheduler->>Scheduler: Complete sweep process
```

- Schedulers generate new run specs based on hyperparameter configurations.
- Launch agents poll job queues and execute runs using LaunchProject specifications.
- This pattern adds benefits of containerized isolation, consistent environments, and scalable resource management for sweeps.
  
Sources:  
- [wandb/sdk/launch/sweeps/scheduler.py:80-214]()  
- [wandb/sdk/launch/agent/agent.py:270-295]()  
- [wandb/cli/cli.py:1009-1179]() (not shown, referenced)  

---

## CLI Commands

The W&B CLI exposes commands to interact with both Launch and Sweep systems.

```mermaid
graph TD
    wandb_cli["wandb CLI"]

    subgraph Auth_and_Setup
        login["login"]
        init["init"]
    end

    subgraph LaunchCommands
        launch["launch"]
        launch_agent["launch-agent"]
        launch_sweep["launch-sweep"]
    end

    subgraph SweepCommands
        sweep["sweep"]
        agent["agent"]
        controller["controller (deprecated)"]
    end

    subgraph UtilityCommands
        sync["sync"]
        verify["verify"]
    end

    wandb_cli --> Auth_and_Setup
    wandb_cli --> LaunchCommands
    wandb_cli --> SweepCommands
    wandb_cli --> UtilityCommands
```

- `wandb login` / `init`: Handle authentication and project setup.
- `wandb launch`: Launch a job by specifying a job string or Docker image.
- `wandb launch-agent`: Start an agent to process launch job queues.
- `wandb launch-sweep`: Run sweeps on launch infrastructure.
- `wandb sweep`: Create and manage hyperparameter sweeps.
- `wandb agent`: Run sweep agents that execute sweep runs.
- `wandb sync`: Upload offline runs.
- `wandb verify`: Validate the installation.

Sources:  
- [wandb/cli/cli.py:220-462]()  
- [wandb/cli/cli.py:755-1315]()  

---

## Configuration and Usage Patterns

### Launch Agent Configuration

Launch agent is configured primarily through a YAML file `~/.config/wandb/launch-config.yaml` specifying parameters such as max concurrent jobs, queues, builders, registries, and environment.

Example configuration snippet:

```yaml
max_jobs: 5
max_schedulers: 2
queues:
  - default
  - priority

entity: my-team

builder:
  type: docker
  destination: gcr.io/my-project/wandb-jobs
  platform: linux/amd64

registry:
  type: gcr
  uri: gcr.io/my-project/wandb-jobs

environment:
  type: aws
  region: us-west-2
```

Configuration classes validate these settings, ensuring correct types and values.

Sources:  
- [wandb/sdk/launch/agent/config.py:189-230]()  
- [wandb/sdk/launch/_launch.py:50-145]()  

---

### Running Launch Jobs

Two main interfaces:

1. **Direct Launch:** 

```python
import wandb

run = wandb.launch(
    job="wandb/project/job:v0",
    resource="kubernetes",
    resource_args={
        "kubernetes": {"node_selector": {"gpu": "true"}}
    }
)
```

This submits a job and immediately runs it on the specified resource.

2. **Queue Submission and Agent Processing:**

```python
import wandb

queued_run = wandb.launch_add(
    job="wandb/project/job:v0",
    queue_name="default",
    priority=1
)

queued_run.wait_until_finished()
```

Jobs submitted to queues are executed asynchronously by `LaunchAgent`s polling these queues.

Sources:  
- [wandb/sdk/launch/_launch.py:251-274]()  
- [wandb/sdk/launch/_launch_add.py:36-234]()  

---

### Running Sweeps

**Basic sweep:**

```python
import wandb

sweep_id = wandb.sweep(sweep_config, project="my-project")

wandb.agent(sweep_id, function=train, count=10)
```

Creates a sweep and runs an agent that executes the sweep runs sequentially or concurrently.

**Launch sweep:**

Launch sweeps mix the sweep system with Launch queues:

```python
sweep_id = wandb.sweep(sweep_config, project="my-project", entity="my-team")

wandb.launch_add(
    job="wandb/project/scheduler:latest",
    queue_name="sweeps",
    sweep_id=sweep_id
)
```

The launch agent will pick up sweep jobs in the queue and execute them in containers.

Sources:  
- [wandb/sdk/wandb_sweep.py]()  
- [wandb/cli/cli.py:1009-1179]()  

---

## Build and Execution Pipeline

### Build Context Creation

When building Docker images from launch projects, the `BuildContextManager` generates the build context including the Dockerfile and related files.

```mermaid
graph TD
    BuildContextManager["BuildContextManager"]

    LaunchProject["LaunchProject"]
    PYTHON_SETUP["PYTHON_SETUP_TEMPLATE"]
    ACCELERATOR_SETUP["ACCELERATOR_SETUP_TEMPLATE"]
    PIP_TEMPLATE["PIP_TEMPLATE"]
    USER_CREATE["USER_CREATE_TEMPLATE"]
    ENTRYPOINT_TEMPLATE["ENTRYPOINT_TEMPLATE"]

    Dockerfile["Dockerfile.wandb"]
    src["src/ directory"]
    requirements["requirements.txt"]
    wandb_bootstrap["_wandb_bootstrap.py"]

    LaunchProject --> BuildContextManager
    BuildContextManager --> PYTHON_SETUP
    BuildContextManager --> ACCELERATOR_SETUP
    BuildContextManager --> PIP_TEMPLATE
    BuildContextManager --> USER_CREATE
    BuildContextManager --> ENTRYPOINT_TEMPLATE

    BuildContextManager --> Dockerfile
    BuildContextManager --> src
    BuildContextManager --> requirements
    BuildContextManager --> wandb_bootstrap
```

The multi-stage Dockerfile sets up the base environment (Python or GPU-based), installs dependencies with caching, creates a non-root user, copies code, and configures the entrypoint.

Sources:  
- [wandb/sdk/launch/builder/build.py:140-297]()  
- [wandb/sdk/launch/builder/templates/dockerfile.py]()  

---

### Image Registry Integration

Launch supports multiple container registry backends through a common API:

| Registry                   | Class                          | Features                        |
|----------------------------|--------------------------------|--------------------------------|
| Amazon ECR                 | `ElasticContainerRegistry`      | Auto token refresh, multi-region |
| Google Artifact Registry   | `GoogleArtifactRegistry`        | Service account auth, regional artifacts |
| Azure Container Registry   | `AzureContainerRegistry`        | Managed identity support       |
| Local                     | `LocalRegistry`                 | No push, local only            |

All registries implement methods for:  
- Authentication retrieval (`get_username_password()`)  
- Image existence checks (`check_image_exists()`)  
- Repository URI resolution (`get_repo_uri()`)

Sources:  
- [wandb/sdk/launch/registry/elastic_container_registry.py]()  
- [wandb/sdk/launch/registry/google_artifact_registry.py]()  
- [wandb/sdk/launch/registry/azure_container_registry.py:31-126]()  

---

### Job Status Tracking

`JobAndRunStatusTracker` monitors the lifecycle of launch jobs and their corresponding W&B runs.

```mermaid
graph TD
    JobAndRunStatusTracker["JobAndRunStatusTracker"]

    run_queue_item_id["run_queue_item_id"]
    queue["queue"]
    run_id["run_id"]
    project["project"]
    entity["entity"]
    run["run: AbstractRun"]
    failed_to_start["failed_to_start"]
    completed_status["completed_status"]
    is_scheduler["is_scheduler"]
    err_stage["err_stage"]
    saver["saver: RunQueueItemFileSaver"]

    JobAndRunStatusTracker --> run_queue_item_id
    JobAndRunStatusTracker --> queue
    JobAndRunStatusTracker --> run_id
    JobAndRunStatusTracker --> project
    JobAndRunStatusTracker --> entity
    JobAndRunStatusTracker --> run
    JobAndRunStatusTracker --> failed_to_start
    JobAndRunStatusTracker --> completed_status
    JobAndRunStatusTracker --> is_scheduler
    JobAndRunStatusTracker --> err_stage
    JobAndRunStatusTracker --> saver
```

This allows detecting backend stop signals, tracking run failures, and reporting job completion.

Sources:  
- [wandb/sdk/launch/agent/job_status_tracker.py:17-57]()  
- [wandb/sdk/launch/agent/agent.py:418-512]()  

---

## Technical Implementation Details

### Error Handling and Resilience

Both Launch and Sweep agents implement robust error handling:

- **Flapping Detection:** Agents track repeated run failures and terminate themselves to avoid wasted resources.
- **Graceful Shutdown:** Agents handle termination signals, flush logs, upload artifacts, and finalize run state.
- **Run Status Tracking:** Agents monitor job and run status to respond to backend stop requests and failures.

Sources:  
- [wandb/wandb_agent.py:174-189]()  
- [wandb/sdk/launch/agent/agent.py:656-688]()  

---

### Communication with Backend

Agent-to-backend communication happens via the internal API:  
- Sweep agents call heartbeat API endpoints to retrieve next runs and report results.  
- Launch agents pull jobs from run queues and update job status regularly.

This messaging architecture enables distributed, asynchronous orchestration with centralized control.

Sources:  
- [wandb/wandb_agent.py:280-285]()  
- [wandb/sdk/launch/agent/agent.py:383-394]()  

---

### Local Container Execution

The `LocalContainerRunner` executes jobs within Docker containers locally, enabling fast experimentation and debugging.

```mermaid
graph TD
    LaunchAgent["LaunchAgent"] --> LocalContainerRunner["LocalContainerRunner"]
    LocalContainerRunner --> DockerArgs["Docker Arguments"]
    DockerArgs --> EnvVars["Environment Variables"]
    DockerArgs --> Volumes["Volume Mounts"]
    DockerArgs --> Entrypoint["Entrypoint Command"]

    LocalContainerRunner --> DockerCommand["Docker CLI Command"]
    DockerCommand --> Container["Docker Container"]
    Container --> UserCode["Runs User Code"]
    Container --> Logs["Logs to wandb.Run"]

    LocalContainerRunner --> SubmittedRun["AbstractRun implementation"]
    SubmittedRun --> Status["Run Status"]
    SubmittedRun --> Logs
```

- Prepares Docker CLI parameters including environment, mounts, and commands.
- Pulls images as needed, handles container execution asynchronously.
- Captures logs and exit status, integrating with the Launch agent lifecycle.

Sources:  
- [wandb/sdk/launch/runner/local_container.py:39-186]()  
- [wandb/sdk/launch/runner/abstract.py:50-167]()  

---

This page gives a high-level overview of the Launch and Sweep systems in W&B. For in-depth technical details of each component and CLI usage, please refer to the linked child pages.

---

## References to Child Pages

- [CLI Commands](#5.1)  
- [Launch System](#5.2)  
- [Sweep Orchestration](#5.3)  
- [Jobs and Launch Inputs](#5.4)

---

