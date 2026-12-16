<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page Batch Sampling · fetched 2026-11-13 -->

# Batch Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/batch_polopt.py](rllab/algos/batch_polopt.py)
- [rllab/algos/tnpg.py](rllab/algos/tnpg.py)
- [rllab/algos/trpo.py](rllab/algos/trpo.py)
- [rllab/envs/base.py](rllab/envs/base.py)
- [rllab/envs/mujoco/mujoco_env.py](rllab/envs/mujoco/mujoco_env.py)
- [rllab/sampler/base.py](rllab/sampler/base.py)
- [sandbox/rocky/tf/samplers/batch_sampler.py](sandbox/rocky/tf/samplers/batch_sampler.py)
- [scripts/resume_training.py](scripts/resume_training.py)
- [scripts/run_experiment_lite.py](scripts/run_experiment_lite.py)

</details>



## Purpose and Overview

This document describes the batch sampling system in rllab, which is responsible for collecting samples (trajectories) from environments during policy optimization. Batch sampling is a core component that gathers the experience data needed for reinforcement learning algorithms, particularly batch policy optimization methods like TRPO, TNPG, and VPG. For details on the specific algorithms that use this sampling system, see [Algorithm System](#3.3) and its sub-pages.

The batch sampling system implements an efficient way to collect trajectories by executing a policy in an environment, optionally in parallel, and then processes these trajectories to compute advantages, returns, and other statistical quantities needed for policy updates.

## Sampler Architecture

The rllab framework implements a structured hierarchy of sampler classes that provide different functionalities for sample collection.

```mermaid
graph TD
    subgraph "Sampler Hierarchy"
        Sampler["Sampler\n(Interface)"]
        BaseSampler["BaseSampler\n(Base Implementation)"]
        BatchSampler["BatchSampler\n(Standard Implementation)"]
        TFBatchSampler["BatchSampler\n(TensorFlow Implementation)"]
        
        Sampler --> BaseSampler
        BaseSampler --> BatchSampler
        BaseSampler --> TFBatchSampler
    end
    
    subgraph "Related Components"
        BatchPolopt["BatchPolopt\n(Base Algorithm)"]
        ParallelSampler["parallel_sampler\n(Parallelization Utilities)"]
    end
    
    BatchSampler --> ParallelSampler
    TFBatchSampler --> ParallelSampler
    BatchPolopt --> BatchSampler
```

Sources: [rllab/sampler/base.py:10-40](), [rllab/algos/batch_polopt.py:9-34](), [sandbox/rocky/tf/samplers/batch_sampler.py:16-41]()

### Sampler Interface

The base `Sampler` interface defines the core methods that any sampler must implement:

1. `start_worker()`: Initializes the sampling workers (particularly important for parallel sampling)
2. `obtain_samples(itr)`: Collects samples for a specific iteration
3. `process_samples(itr, paths)`: Processes the collected samples
4. `shutdown_worker()`: Terminates the workers when done

Sources: [rllab/sampler/base.py:10-38]()

### BaseSampler Implementation

The `BaseSampler` class provides a concrete implementation of the `process_samples()` method while leaving the other methods to be implemented by subclasses. It handles:

- Computing path returns and advantages
- Applying Generalized Advantage Estimation (GAE)
- Fitting the baseline
- Logging diagnostic information
- Processing samples differently for recurrent and non-recurrent policies

Sources: [rllab/sampler/base.py:41-182]()

### BatchSampler Implementation

The `BatchSampler` class implements the remaining methods from the `Sampler` interface, specifically for batch collection of samples:

```mermaid
flowchart TD
    subgraph "BatchSampler Methods"
        start_worker["start_worker()"]
        obtain_samples["obtain_samples(itr)"]
        shutdown_worker["shutdown_worker()"]
    end
    
    subgraph "parallel_sampler Module"
        populate_task["populate_task()"]
        sample_paths["sample_paths()"]
        truncate_paths["truncate_paths()"]
        terminate_task["terminate_task()"]
    end
    
    start_worker --> populate_task
    obtain_samples --> sample_paths
    obtain_samples --> truncate_paths
    shutdown_worker --> terminate_task
```

Sources: [rllab/algos/batch_polopt.py:9-34]()

## Batch Sampling Process

### Initialization

The batch sampling process begins with initialization of the sampler and workers:

1. An algorithm (inheriting from `BatchPolopt`) creates a `BatchSampler` instance
2. When training starts, `sampler.start_worker()` is called
3. This initializes the parallel sampling infrastructure using `parallel_sampler.populate_task()`

Sources: [rllab/algos/batch_polopt.py:107-110](), [rllab/algos/batch_polopt.py:9-18]()

### Sample Collection

During each iteration of the algorithm, samples are collected as follows:

1. `sampler.obtain_samples(itr)` is called
2. Current policy parameters are retrieved with `policy.get_param_values()`
3. `parallel_sampler.sample_paths()` is used to collect trajectories up to `batch_size` samples
4. If `whole_paths=True` (default), complete trajectories are returned; otherwise, they're truncated to match `batch_size` exactly

The collected trajectories (paths) contain observations, actions, rewards, and other information from the environment-policy interaction.

Sources: [rllab/algos/batch_polopt.py:22-34](), [rllab/algos/batch_polopt.py:116-121]()

### Sample Processing

After collection, the samples are processed to prepare them for policy optimization:

```mermaid
flowchart TD
    subgraph "Sample Processing Flow"
        paths["Collected Paths"]
        predict["Predict Baselines"]
        compute_adv["Compute Advantages"]
        compute_return["Compute Returns"]
        concat["Concatenate Tensors"]
        center["Center Advantages (Optional)"]
        positive["Shift to Positive (Optional)"]
        fit["Fit Baseline"]
        log["Log Diagnostics"]
        samples["Processed Samples Data"]
    end
    
    paths --> predict
    predict --> compute_adv
    predict --> compute_return
    compute_adv --> concat
    compute_return --> concat
    concat --> center
    center --> positive
    positive --> fit
    fit --> log
    log --> samples
```

Key processing steps include:

1. Baseline prediction for each path
2. Advantage computation using GAE (Generalized Advantage Estimation)
3. Return computation using discounted cumulative rewards
4. Concatenation of tensor data from all paths
5. Optional normalization of advantages
6. Baseline fitting using the processed data
7. Logging of statistical information about the collected samples

Sources: [rllab/sampler/base.py:48-182]()

## Integration with Policy Optimization

The `BatchPolopt` class serves as the base for batch policy optimization algorithms that use the batch sampling system. The main training loop follows this pattern:

```python
def train(self):
    self.start_worker()
    self.init_opt()
    for itr in range(self.current_itr, self.n_itr):
        paths = self.sampler.obtain_samples(itr)
        samples_data = self.sampler.process_samples(itr, paths)
        self.log_diagnostics(paths)
        self.optimize_policy(itr, samples_data)
        # Save snapshot, log data, etc.
```

This pattern is followed by algorithms like TRPO, TNPG, and VPG, which implement the specific `optimize_policy()` method using the processed samples.

Sources: [rllab/algos/batch_polopt.py:115-139](), [rllab/algos/trpo.py](), [rllab/algos/tnpg.py]()

## Batch Sampler Configuration

The `BatchPolopt` class accepts several parameters that configure the batch sampling process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Number of samples to collect per iteration | 5000 |
| `max_path_length` | Maximum length of a single trajectory | 500 |
| `whole_paths` | Whether to include only complete trajectories | True |
| `n_itr` | Number of iterations to run | 500 |
| `discount` | Discount factor for returns and advantages | 0.99 |
| `gae_lambda` | Lambda parameter for GAE | 1.0 |
| `center_adv` | Whether to normalize advantages | True |
| `positive_adv` | Whether to shift advantages to be positive | False |

These parameters influence how samples are collected and processed, affecting the learning dynamics of the algorithm.

Sources: [rllab/algos/batch_polopt.py:43-106]()

## Parallel Sampling

The batch sampling system supports parallel sample collection through the `parallel_sampler` module. This is configured in the `run_experiment_lite.py` script:

```mermaid
flowchart TD
    subgraph "Parallel Sampling Setup"
        run_exp["run_experiment_lite.py"]
        n_parallel["--n_parallel argument"]
        initialize["parallel_sampler.initialize()"]
        set_seed["parallel_sampler.set_seed()"]
        worker_pool["Singleton Pool of Workers"]
    end
    
    run_exp --> n_parallel
    n_parallel --> initialize
    initialize --> worker_pool
    n_parallel --> set_seed
```

When using TensorFlow, additional initialization is required to set up TensorFlow sessions for each worker:

```python
# Initialize TensorFlow in workers
singleton_pool.run_each(worker_init_tf)
# Initialize TensorFlow variables
singleton_pool.run_each(worker_init_tf_vars)
```

Sources: [scripts/run_experiment_lite.py:73-77](), [sandbox/rocky/tf/samplers/batch_sampler.py:7-22]()

## Special Considerations for Environment Types

Different environment types may require special handling during batch sampling. For instance, MuJoCo environments have specific initialization and cleanup procedures that the batch sampler needs to be aware of:

```python
# Reset MuJoCo environment
def reset(self, init_state=None):
    self.reset_mujoco(init_state)
    self.model.forward()
    self.current_com = self.model.data.com_subtree[0]
    self.dcom = np.zeros_like(self.current_com)
    return self.get_current_obs()
```

The batch sampler properly handles these environment-specific details, ensuring consistent behavior across different environment types.

Sources: [rllab/envs/mujoco/mujoco_env.py:126-132]()

## Summary

The batch sampling system in rllab provides a flexible and efficient mechanism for collecting samples from environments. It supports:

1. Standardized interfaces for different sampling strategies
2. Efficient processing of trajectories for policy optimization
3. Parallel sampling for improved throughput
4. Integration with various policy optimization algorithms
5. Support for different environment types and policy architectures

This system forms a core part of the reinforcement learning pipeline in rllab, connecting environment interaction with algorithm optimization.

---

