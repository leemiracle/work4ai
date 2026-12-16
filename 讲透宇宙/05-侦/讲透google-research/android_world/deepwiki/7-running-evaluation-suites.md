<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 7 Running Evaluation Suites · fetched 2026-11-24 -->

# Running Evaluation Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [minimal_task_runner.py](minimal_task_runner.py)
- [run.py](run.py)

</details>



This page describes how to run comprehensive evaluation suites using the Android World framework to assess agent performance across multiple tasks. Evaluation suites allow you to systematically test autonomous agents on collections of Android tasks with standardized metrics and result tracking. For information about running a single task instead, see [Running Your First Task](#1.2), and for analyzing evaluation results, see [Checkpointing and Result Analysis](#7.1).

## Overview of Evaluation Suites

An evaluation suite in Android World enables systematic testing of agent performance through the `Suite` class in `suite_utils.py`. The `Suite` class extends `dict[str, list[task_eval.TaskEval]]` and maps task names to lists of instantiated `TaskEval` objects, each with unique parameters.

**Core Suite Components and Flow:**

```mermaid
flowchart TD
    subgraph "Suite Creation"
        TaskRegistry["registry.TaskRegistry"]
        create_suite["suite_utils.create_suite()"]
        Suite["suite_utils.Suite"]
        _instantiate_task["suite_utils._instantiate_task()"]
    end

    subgraph "Execution Engine"
        run_func["suite_utils.run()"]
        _run_task_suite["suite_utils._run_task_suite()"]
        _run_task["suite_utils._run_task()"]
        episode_runner["episode_runner.run_episode()"]
    end

    subgraph "State Management"
        IncrementalCheckpointer["checkpointer_lib.IncrementalCheckpointer"]
        save_episodes["checkpointer.save_episodes()"]
        _get_task_info["suite_utils._get_task_info()"]
    end

    subgraph "Result Processing"
        process_episodes["suite_utils.process_episodes()"]
        _extract_task_metadata["suite_utils._extract_task_metadata()"]
        EpisodeConstants["constants.EpisodeConstants"]
    end

    TaskRegistry -->|"get_registry()"| create_suite
    create_suite -->|"generates"| Suite
    create_suite -->|"calls"| _instantiate_task
    run_func -->|"orchestrates"| _run_task_suite
    _run_task_suite -->|"per task"| _run_task
    _run_task -->|"executes"| episode_runner
    _run_task -->|"saves to"| save_episodes
    save_episodes -->|"writes"| IncrementalCheckpointer
    _run_task_suite -->|"loads from"| _get_task_info
    _run_task_suite -->|"final analysis"| process_episodes
    process_episodes -->|"metadata from"| _extract_task_metadata
    process_episodes -->|"uses"| EpisodeConstants
```

Sources: [android_world/suite_utils.py:47-193](), [android_world/suite_utils.py:319-420](), [android_world/constants.py:21-54]()

## Creating an Evaluation Suite

The `create_suite` function builds a suite of tasks for evaluation. You can specify which tasks to include, how many instances of each task to create, and control parameter generation with a seed.

```python
suite = suite_utils.create_suite(
    task_registry.get_registry(family='android_world'),
    n_task_combinations=3,  # Create 3 instances of each task
    seed=42,  # Set seed for reproducibility
    tasks=['CalendarAddEvent', 'ClockSetAlarm'],  # Only include these tasks
)
```

The suite structure looks like:

```python
{
    'CalendarAddEvent': [
        CalendarAddEvent(params1),  # Instance 1 with unique parameters
        CalendarAddEvent(params2),  # Instance 2 with unique parameters
        CalendarAddEvent(params3),  # Instance 3 with unique parameters
    ],
    'ClockSetAlarm': [
        ClockSetAlarm(params4),  # Instance 1
        ClockSetAlarm(params5),  # Instance 2
        ClockSetAlarm(params6),  # Instance 3
    ],
}
```

Sources: [android_world/suite_utils.py:100-166]()</android_world/suite_utils.py:100-166>

## Running Evaluation Suites with run.py

The primary way to run evaluation suites is using the `run.py` script, which provides various command-line options to configure your evaluation:

```bash
python run.py \
    --suite_family=android_world \
    --tasks=CalendarAddEvent,ClockSetAlarm \
    --n_task_combinations=3 \
    --task_random_seed=42 \
    --agent_name=m3a_gpt4v \
    --checkpoint_dir=/path/to/checkpoint \
    --console_port=5554
```

### Key Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--suite_family` | Suite family to run (android_world, miniwob, etc.) | android_world |
| `--tasks` | List of specific tasks to run (comma-separated) | None (all tasks) |
| `--n_task_combinations` | Number of instances per task | 1 |
| `--task_random_seed` | Seed for task randomness | 30 |
| `--agent_name` | Agent to use for evaluation | m3a_gpt4v |
| `--checkpoint_dir` | Directory for checkpointing | "" (auto-generated) |
| `--output_path` | Path to save results | ~/android_world/runs |
| `--fixed_task_seed` | Whether to use same seed for all task instances | False |
| `--console_port` | Console port of Android device | 5554 |

Sources: [run.py:84-138]()</run.py:84-138>

## Execution Flow

The evaluation suite execution follows a precise flow through multiple system components, managed by `suite_utils._run_task_suite()`:

**Complete Execution Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant main_py["run.py._main()"]
    participant env_launcher["env_launcher.load_and_setup_env()"]
    participant create_suite["suite_utils.create_suite()"]
    participant get_agent["run.py._get_agent()"]
    participant suite_run["suite_utils.run()"]
    participant run_task_suite["suite_utils._run_task_suite()"]
    participant run_task["suite_utils._run_task()"]
    participant episode_runner["episode_runner.run_episode()"]
    participant checkpointer["IncrementalCheckpointer"]

    User->>main_py: "Execute with flags"
    main_py->>env_launcher: "console_port, adb_path"
    env_launcher-->>main_py: "AsyncEnv"
    main_py->>create_suite: "TaskRegistry.get_registry()"
    create_suite-->>main_py: "Suite"
    main_py->>get_agent: "env, suite_family"
    get_agent-->>main_py: "EnvironmentInteractingAgent"
    main_py->>suite_run: "suite, agent, checkpointer"
    
    suite_run->>run_task_suite: "suite, run_episode_fn, env"
    
    loop "For each task name in suite.items()"
        loop "For each instance in task instances"
            run_task_suite->>run_task: "task, run_episode_fn, env"
            run_task->>episode_runner: "goal, agent, max_n_steps"
            episode_runner-->>run_task: "EpisodeResult"
            run_task->>checkpointer: "save_episodes([episode])"
            run_task-->>run_task_suite: "episode metadata"
        end
    end
    
    run_task_suite->>run_task_suite: "process_episodes()"
    run_task_suite-->>suite_run: "episodes_metadata"
    suite_run-->>main_py: "results"
```

Sources: [run.py:197-243](), [android_world/suite_utils.py:417-482](), [android_world/suite_utils.py:319-420]()

## Task Execution Process

Each task execution is managed by `suite_utils._run_task()`, which handles the complete lifecycle including error handling and result collection:

**Task Execution Lifecycle:**

```mermaid
flowchart TD
    subgraph "_run_task() Implementation"
        start["start = time.time()"]
        initialize_task["task.initialize_task(env)"]
        log_goal["_log_and_print() goal"]
        run_episode["run_episode(task)"]
        is_successful["task.is_successful(env)"]
        tear_down["task.tear_down(env)"]
        create_result["Create episode result dict"]
        exception_handler["Exception handling"]
    end

    subgraph "Result Data Structure"
        goal["EpisodeConstants.GOAL"]
        task_template["EpisodeConstants.TASK_TEMPLATE"]
        episode_data["EpisodeConstants.EPISODE_DATA"]
        is_successful_field["EpisodeConstants.IS_SUCCESSFUL"]
        run_time["EpisodeConstants.RUN_TIME"]
        episode_length["EpisodeConstants.EPISODE_LENGTH"]
        aux_data["EpisodeConstants.AUX_DATA"]
        seed["EpisodeConstants.SEED"]
    end

    start --> initialize_task
    initialize_task --> log_goal
    log_goal --> run_episode
    run_episode --> is_successful
    is_successful --> tear_down
    tear_down --> create_result
    
    initialize_task -.->|"Exception"| exception_handler
    run_episode -.->|"Exception"| exception_handler
    is_successful -.->|"Exception"| exception_handler
    
    create_result --> goal
    create_result --> task_template
    create_result --> episode_data
    create_result --> is_successful_field
    create_result --> run_time
    create_result --> episode_length
    create_result --> aux_data
    create_result --> seed
```

**Step Budget Allocation:**

The system dynamically allocates steps using `suite_utils._allocate_step_budget()`:

```python
def _allocate_step_budget(task_complexity: float) -> int:
    return int(10 * (task_complexity))
```

This means a task with `complexity=2.5` receives 25 steps, while `complexity=1.0` receives 10 steps.

Sources: [android_world/suite_utils.py:223-290](), [android_world/suite_utils.py:491-502](), [android_world/constants.py:21-54]()

## Checkpointing and Resume Functionality

The checkpointing system enables robust evaluation runs that can be interrupted and resumed using `checkpointer_lib.IncrementalCheckpointer`. The system tracks task completion at the instance level using the format `{task_name}_INSTANCE_SEPARATOR_{instance_id}`.

**Checkpointing Architecture:**

```mermaid
flowchart TD
    subgraph "Checkpointer Interface"
        IncrementalCheckpointer["checkpointer_lib.IncrementalCheckpointer"]
        save_episodes["save_episodes(episodes, instance_name)"]
        load_checkpoint["load(fields=metadata_fields)"]
        create_run_directory["checkpointer_lib.create_run_directory()"]
    end

    subgraph "Resume Logic in _run_task_suite()"
        get_task_info["suite_utils._get_task_info()"]
        completed_tasks["completed: defaultdict[list]"]
        failed_tasks["failed: defaultdict[list]"]
        instance_check["instance_name in completed_tasks"]
        skip_logic["Skip already processed task"]
    end

    subgraph "Instance Naming"
        INSTANCE_SEPARATOR["checkpointer_lib.INSTANCE_SEPARATOR"]
        instance_name["task.name + '_' + str(i)"]
    end

    load_checkpoint -->|"returns episodes"| get_task_info
    get_task_info -->|"separates"| completed_tasks
    get_task_info -->|"separates"| failed_tasks
    instance_check -->|"True"| skip_logic
    save_episodes -->|"uses"| instance_name
    instance_name -->|"format"| INSTANCE_SEPARATOR
```

**Resume Logic Implementation:**

The resume functionality is implemented in `suite_utils._run_task_suite()` at lines 358-392:

```python
completed_tasks, failed_tasks = _get_task_info(
    checkpointer.load(fields=metadata_fields)
)

for name, instances in suite.items():
    for i, instance in enumerate(instances):
        instance_name = (
            instance.name + checkpointer_lib.INSTANCE_SEPARATOR + str(i)
        )
        if instance_name in completed_tasks:
            completed_episodes = completed_tasks[instance_name]
            episodes_metadata.extend(completed_episodes)
        already_processed = (
            instance_name in completed_tasks and instance_name not in failed_tasks
        )
        if already_processed:
            _log_and_print('Skipping already processed task %s', instance_name)
            continue
```

**Checkpoint Directory Structure:**

Run directories are created using `checkpointer_lib.create_run_directory()` which generates timestamped directories like `~/android_world/runs/2024-01-15_14-30-45/`.

Sources: [android_world/suite_utils.py:292-316](), [android_world/suite_utils.py:358-392](), [run.py:224-237]()

## Result Analysis and Metrics Generation

The `suite_utils.process_episodes()` function provides comprehensive analysis of evaluation results, integrating task metadata and generating performance metrics across multiple dimensions:

**Result Processing Pipeline:**

```mermaid
flowchart TD
    subgraph "process_episodes() Implementation"
        input_episodes["episodes: list[dict[str, Any]]"]
        create_dataframe["pd.DataFrame(episodes)"]
        groupby_task["groupby(EpisodeConstants.TASK_TEMPLATE)"]
        agg_metrics["agg() - count, mean, sum"]
        extract_metadata["_extract_task_metadata()"]
        merge_metadata["merge(metadata_df)"]
        print_summary["print_summary=True"]
    end

    subgraph "Metadata Integration"
        task_metadata_json["task_metadata.json"]
        metadata_fields["difficulty, optimal_steps, tags"]
        print_results_by_tag["_print_results_by_tag()"]
        exploded_df["explode('tags')"]
    end

    subgraph "Generated Metrics"
        num_complete_trials["num_complete_trials"]
        mean_success_rate["mean_success_rate"]
        mean_episode_length["mean_episode_length"]
        total_runtime_s["total_runtime_s"]
        num_fail_trials["num_fail_trials"]
    end

    input_episodes --> create_dataframe
    create_dataframe --> groupby_task
    groupby_task --> agg_metrics
    extract_metadata --> task_metadata_json
    task_metadata_json --> metadata_fields
    agg_metrics --> merge_metadata
    extract_metadata --> merge_metadata
    print_summary --> print_results_by_tag
    print_results_by_tag --> exploded_df
    
    agg_metrics --> num_complete_trials
    agg_metrics --> mean_success_rate
    agg_metrics --> mean_episode_length
    agg_metrics --> total_runtime_s
    agg_metrics --> num_fail_trials
```

**Aggregation Logic:**

The function performs pandas aggregation using `EpisodeConstants` fields:

```python
result_df = df.groupby(
    constants.EpisodeConstants.TASK_TEMPLATE, dropna=True
).agg({
    constants.EpisodeConstants.IS_SUCCESSFUL: ['count', 'mean'],
    constants.EpisodeConstants.EPISODE_LENGTH: 'mean',
    constants.EpisodeConstants.RUN_TIME: 'sum',
    constants.EpisodeConstants.EXCEPTION_INFO: [
        ('none_count', lambda x: x.notnull().sum())
    ],
})
```

**Sample Output Structure:**

```
|                         task |   task_num |   num_complete_trials |   mean_success_rate |   mean_episode_length |   total_runtime_s |   num_fail_trials |
|-----------------------------:|-----------:|----------------------:|--------------------:|----------------------:|------------------:|------------------:|
| CalendarAddEvent             |          0 |                     3 |                0.67 |                  15.3 |              42.1 |                 0 |
| ClockSetAlarm                |          1 |                     3 |                1.00 |                  12.7 |              35.6 |                 0 |
| ========= Average =========  |          0 |                     3 |                0.83 |                  14.0 |              38.9 |                 0 |

Success Rate by Tag and Difficulty:
|       |   mean_success_rate          |                                |
|       |   easy                       |   medium                       |   hard   |
|-------|------------------------------|--------------------------------|----------|
| time  |   1.00                       |   0.83                         |   -      |
| ui    |   0.67                       |   -                            |   -      |
```

**Metadata Integration:**

Task metadata from `task_metadata.json` is loaded via `suite_utils._extract_task_metadata()` and includes:
- `difficulty`: Task complexity level (easy/medium/hard)
- `optimal_steps`: Expected number of steps for completion
- `tags`: Categorical labels for task grouping

Sources: [android_world/suite_utils.py:622-727](), [android_world/suite_utils.py:589-620](), [android_world/constants.py:21-54]()

## Complete Example: Programmatic Suite Execution

Here's a comprehensive example demonstrating programmatic suite creation and execution with proper error handling and result processing:

```python
# Import required modules
from android_world import registry, suite_utils, checkpointer as checkpointer_lib
from android_world.agents import m3a, t3a, infer
from android_world.env import env_launcher

def run_custom_evaluation():
    # 1. Environment initialization
    env = env_launcher.load_and_setup_env(
        console_port=5554,
        emulator_setup=False,  # Assume emulator already configured
        adb_path='/path/to/adb'
    )
    
    # 2. Suite creation with specific configuration
    task_registry = registry.TaskRegistry()
    suite = suite_utils.create_suite(
        task_registry.get_registry(family=registry.TaskRegistry.ANDROID_WORLD_FAMILY),
        n_task_combinations=3,  # 3 instances per task
        seed=42,  # Reproducible parameter generation
        tasks=['CalendarAddEvent', 'ClockSetAlarm', 'SMSSendSms'],
        use_identical_params=False,  # Each instance has unique params
        env=env
    )
    suite.suite_family = registry.TaskRegistry.ANDROID_WORLD_FAMILY
    
    # 3. Agent initialization with LLM wrapper
    llm_wrapper = infer.Gpt4Wrapper('gpt-4-turbo-2024-04-09')
    agent = m3a.M3A(env, llm_wrapper)
    agent.name = 'custom_m3a_evaluation'
    
    # 4. Checkpointing setup for resumable runs
    checkpoint_dir = checkpointer_lib.create_run_directory('~/android_world/runs')
    incremental_checkpointer = checkpointer_lib.IncrementalCheckpointer(checkpoint_dir)
    
    # 5. Execute evaluation suite with full episode data collection
    print(f'Starting evaluation with {len(suite)} task types...')
    results = suite_utils.run(
        suite=suite,
        agent=agent,
        checkpointer=incremental_checkpointer,
        demo_mode=False,
        return_full_episode_data=False,  # Memory-efficient metadata only
        process_episodes_fn=suite_utils.process_episodes,
        check_episode_fn=None  # No custom episode validation
    )
    
    # 6. Result analysis and metrics generation
    df_results = suite_utils.process_episodes(results, print_summary=True)
    
    # 7. Access specific metrics
    overall_success_rate = df_results['mean_success_rate'].mean()
    total_episodes = len(results)
    
    print(f'Evaluation completed: {total_episodes} episodes, '
          f'{overall_success_rate:.2%} success rate')
    print(f'Results saved to: {checkpoint_dir}')
    
    # 8. Environment cleanup
    env.close()
    
    return df_results, checkpoint_dir

# Execute the evaluation
if __name__ == '__main__':
    results_df, output_dir = run_custom_evaluation()
```

**Key Configuration Options:**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `n_task_combinations` | Instances per task type | `3` |
| `seed` | Reproducible random params | `42` |
| `use_identical_params` | Same params across instances | `False` |
| `return_full_episode_data` | Memory vs. detail tradeoff | `False` |
| `demo_mode` | Visual feedback during execution | `False` |

Sources: [run.py:197-243](), [android_world/suite_utils.py:423-488](), [android_world/suite_utils.py:106-172]()

## Suite Definition and Structure

The `Suite` class is a specialized dictionary that maps task names to lists of task instances. Each task instance is an instantiated `TaskEval` object with specific parameters:

```mermaid
classDiagram
    class Suite {
        +dict[str, list[TaskEval]] tasks
        +str suite_family
        +__init__()
        +suite_family(getter)
        +suite_family(setter)
    }
    
    class TaskEval {
        +float complexity
        +str name
        +tuple[str] app_names
        +dict schema
        +dict params
        +str goal
        +initialize_task(env)
        +is_successful(env)
        +tear_down(env)
        +generate_random_params()
    }
    
    Suite "1" o-- "many" TaskEval : contains
```

When creating a suite, you can control how parameters are generated for each task instance:

- Use `seed` to ensure reproducible parameter generation
- Use `use_identical_params=True` to make all instances of a task use the same parameters
- Use `tasks` to specify which tasks to include in the suite

Sources: [android_world/suite_utils.py:47-69]()</android_world/suite_utils.py:47-69>, [android_world/task_evals/task_eval.py:28-108]()</android_world/task_evals/task_eval.py:28-108>

## Special Case: MiniWoB Tasks

Android World includes support for Mini World of Bits (MiniWoB) tasks, which have a special execution flow:

```mermaid
flowchart TD
    subgraph "MiniWoB Task Execution"
        A["MiniWoBTask.initialize_task()"]
        B["Start MiniWoB Activity"]
        C["_get_episode_utterance()"]
        D["Agent Execution"]
        E["is_episode_terminated()"]
        F["get_episode_reward()"]
        G["is_successful()"]
    end

    A -->|"1. Configure task"| B
    B -->|"2. Reset and start"| C
    C -->|"3. Get task instructions"| D
    D -->|"4. Check termination"| E
    E -->|"5. If terminated"| F
    F -->|"6. Validate success"| G

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

MiniWoB tasks use a JavaScript-based environment running in a WebView, with special actions to interact with the task and evaluate success:

- The agent is instructed not to navigate away from the MiniWoB app
- The system uses a shorter transition pause (0.2 seconds) for MiniWoB tasks
- Task success is determined by the reward value returned from the environment

Sources: [android_world/task_evals/miniwob/miniwob_base.py:67-141]()</android_world/task_evals/miniwob/miniwob_base.py:67-141>, [run.py:141-192]()</run.py:141-192>

## Minimal Task Runner vs. Full Evaluation

While this page focuses on running comprehensive evaluation suites, Android World also provides a simpler way to run individual tasks using `minimal_task_runner.py`. The key differences are:

| Feature | minimal_task_runner.py | run.py |
|---------|------------------------|--------|
| Purpose | Quick testing of a single task | Comprehensive evaluation of multiple tasks |
| Configuration | Limited command-line options | Extensive configuration options |
| Task Selection | Single task (random or specified) | Multiple tasks via suite configuration |
| Checkpointing | Not supported | Fully supported |
| Result Analysis | Basic success/failure reporting | Detailed metrics and analysis |
| Agent Options | Limited to T3A with GPT-4 | Multiple agent types and configurations |

For simple experimentation, the minimal task runner can be more convenient:

```bash
python minimal_task_runner.py --task=CalendarAddEvent
```

Sources: [minimal_task_runner.py:86-130]()</minimal_task_runner.py:86-130>, [run.py:197-243]()</run.py:197-243>

## Summary

Running evaluation suites in Android World involves:

1. Creating a suite of tasks using `create_suite`
2. Initializing an agent to perform the tasks
3. Setting up checkpointing to enable resuming interrupted runs
4. Running the evaluation using `run`
5. Analyzing the results with `process_episodes`

This process enables systematic evaluation of agent performance across a variety of Android tasks, with standardized metrics and reproducible results.

For more details on analyzing results and using checkpointing to resume interrupted runs, see [Checkpointing and Result Analysis](#7.1).

Sources: [android_world/suite_utils.py:417-482]()</android_world/suite_utils.py:417-482>

---

