<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 8 Logging and Monitoring · fetched 2026-12-07 -->

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/output_structure.png](docs/source/_static/output_structure.png)
- [docs/source/pages/extra-configuration.rst](docs/source/pages/extra-configuration.rst)
- [docs/source/pages/modules/sinergym.utils.common.rst](docs/source/pages/modules/sinergym.utils.common.rst)
- [docs/source/pages/modules/sinergym.utils.constants.rst](docs/source/pages/modules/sinergym.utils.constants.rst)
- [docs/source/pages/modules/sinergym.utils.controllers.rst](docs/source/pages/modules/sinergym.utils.controllers.rst)
- [docs/source/pages/modules/sinergym.utils.logger.rst](docs/source/pages/modules/sinergym.utils.logger.rst)
- [docs/source/pages/modules/sinergym.utils.rewards.rst](docs/source/pages/modules/sinergym.utils.rewards.rst)
- [docs/source/pages/modules/sinergym.utils.rst](docs/source/pages/modules/sinergym.utils.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.rst](docs/source/pages/modules/sinergym.utils.wrappers.rst)
- [docs/source/pages/output.rst](docs/source/pages/output.rst)
- [examples/sinergym_package.ipynb](examples/sinergym_package.ipynb)
- [scripts/consult_environment.py](scripts/consult_environment.py)
- [sinergym/utils/callbacks.py](sinergym/utils/callbacks.py)
- [sinergym/utils/logger.py](sinergym/utils/logger.py)

</details>



This page covers Sinergym's comprehensive logging and monitoring system, which provides multi-layered tracking capabilities for building energy simulations and reinforcement learning experiments. The system encompasses terminal output, file-based data logging, experiment tracking integration, and performance monitoring during training.

For information about the output file structure and data formats, see [Output Management](#8.1). For evaluation strategies and callback usage during training, see [Evaluation and Callbacks](#8.2).

## Logging Architecture Overview

Sinergym implements a hierarchical logging system that captures different types of information at various levels of detail. The architecture supports both real-time feedback and persistent data storage.

```mermaid
graph TB
    subgraph "Application Layer"
        A["User/Researcher"]
        B["Training Scripts"]
        C["Environment Interactions"]
    end

    subgraph "Logging Infrastructure"
        D["TerminalLogger"]
        E["LoggerStorage"]
        F["BaseLoggerWrapper"]
        G["LoggerEvalCallback"]
    end

    subgraph "Output Systems"
        H["Console Output"]
        I["CSV Files"]
        J["WandB Dashboard"]
        K["Model Checkpoints"]
    end

    subgraph "Data Storage"
        L["progress.csv"]
        M["observations.csv"]
        N["actions.csv"]
        O["rewards.csv"]
        P["evaluation_metrics.csv"]
    end

    A --> B
    B --> C
    C --> F
    
    D --> H
    E --> I
    F --> E
    G --> K
    
    F --> L
    F --> M
    F --> N
    F --> O
    G --> P
    
    F --> J
    G --> J
```

**Core Logging Architecture Components**
Sources: [sinergym/utils/logger.py:1-253](), [sinergym/utils/callbacks.py:1-236](), [sinergym/utils/wrappers.py]()

## Terminal Logging System

The terminal logging system provides real-time feedback during simulation execution and training processes. It uses customizable formatters and logging levels to control output verbosity.

```mermaid
graph LR
    A["TerminalLogger"] --> B["CustomFormatter"]
    A --> C["TqdmLoggingHandler"]
    
    B --> D["Color-coded Messages"]
    C --> E["Progress Bar Integration"]
    
    F["SimpleLogger"] --> G["Basic Message Output"]
    
    H["Log Levels"] --> I["DEBUG"]
    H --> J["INFO"] 
    H --> K["WARNING"]
    H --> L["ERROR"]
    H --> M["CRITICAL"]
```

**Terminal Logger Implementation**

The `TerminalLogger` class provides the primary interface for console output with customizable formatting and progress bar integration.

Sources: [sinergym/utils/logger.py:47-75]()

Key components:
- `CustomFormatter`: Applies color coding based on log levels [sinergym/utils/logger.py:12-33]()
- `TqdmLoggingHandler`: Integrates with tqdm progress bars to prevent output interference [sinergym/utils/logger.py:35-45]()
- `SimpleLogger`: Provides basic message output without formatting [sinergym/utils/logger.py:77-102]()

## Simulation Data Storage

The `LoggerStorage` class manages the collection and temporary storage of simulation data before writing to persistent formats.

```mermaid
graph TD
    A["LoggerStorage"] --> B["observations: List[List[float]]"]
    A --> C["normalized_observations: List[List[float]]"]
    A --> D["actions: List[Union[int, np.ndarray]]"]
    A --> E["rewards: List[float]"]
    A --> F["infos: List[Dict[str, Any]]"]
    A --> G["terminateds: List[bool]"]
    A --> H["truncateds: List[bool]"]
    A --> I["custom_metrics: List[Any]"]
    
    J["log_interaction()"] --> A
    K["log_norm_obs()"] --> A
    L["reset_data()"] --> A
```

**Data Collection Methods**

Sources: [sinergym/utils/logger.py:104-197]()

The `LoggerStorage` class provides methods for collecting different types of simulation data:
- `log_interaction()`: Records complete step interactions [sinergym/utils/logger.py:121-157]()
- `log_norm_obs()`: Stores normalized observations [sinergym/utils/logger.py:158-167]()
- `log_obs()`: Records raw observations [sinergym/utils/logger.py:168-177]()
- `log_info()`: Stores info dictionary data [sinergym/utils/logger.py:178-185]()
- `reset_data()`: Clears all stored data [sinergym/utils/logger.py:186-197]()

## WandB Integration

Sinergym provides integration with Weights & Biases for experiment tracking and visualization through the `WandBOutputFormat` class.

```mermaid
graph TB
    A["WandBOutputFormat"] --> B["SB3 Integration"]
    A --> C["Custom Metrics"]
    A --> D["Step Tracking"]
    
    B --> E["time/* metrics"]
    B --> F["train/* metrics"] 
    B --> G["rollout/* metrics"]
    
    C --> H["Evaluation/* metrics"]
    C --> I["best_model/* metrics"]
    
    D --> J["time/total_timesteps"]
    
    K["wandb.define_metric()"] --> L["X-axis Configuration"]
    M["wandb.log()"] --> N["Data Upload"]
```

**WandB Logger Configuration**

Sources: [sinergym/utils/logger.py:199-253]()

The `WandBOutputFormat` class extends Stable Baselines 3's logging capabilities:
- Defines metric step relationships for proper X-axis scaling [sinergym/utils/logger.py:209-216]()
- Filters and processes key-value pairs for logging [sinergym/utils/logger.py:217-244]()
- Integrates with SB3's native logging system

## Evaluation Callback System

The `LoggerEvalCallback` provides automated model evaluation and logging during training processes.

```mermaid
graph TD
    A["LoggerEvalCallback"] --> B["Evaluation Execution"]
    A --> C["Model Saving"]
    A --> D["Metrics Collection"]
    A --> E["WandB Logging"]
    
    B --> F["_evaluate_policy()"]
    C --> G["best_model.zip"]
    D --> H["evaluation_metrics.csv"]
    E --> I["Evaluation/* metrics"]
    
    F --> J["n_eval_episodes"]
    F --> K["deterministic actions"]
    
    L["_on_step()"] --> M["eval_freq check"]
    M --> N["_on_event()"]
    N --> B
    
    O["_sync_envs()"] --> P["NormalizeObservation sync"]
```

**Callback Workflow**

Sources: [sinergym/utils/callbacks.py:18-236]()

The evaluation callback operates through several key methods:
- `_on_step()`: Checks if evaluation should trigger based on frequency [sinergym/utils/callbacks.py:95-103]()
- `_on_event()`: Executes full evaluation cycle [sinergym/utils/callbacks.py:105-192]()
- `_evaluate_policy()`: Runs evaluation episodes and collects metrics [sinergym/utils/callbacks.py:207-235]()
- `_sync_envs()`: Synchronizes training and evaluation environments [sinergym/utils/callbacks.py:193-206]()

**Evaluation Features**:
- Configurable evaluation frequency and episode count [sinergym/utils/callbacks.py:24-49]()
- Automatic best model detection and saving [sinergym/utils/callbacks.py:162-188]()
- WandB integration for evaluation metrics [sinergym/utils/callbacks.py:84-94]()
- Normalization calibration preservation [sinergym/utils/callbacks.py:172-183]()

## Logger Configuration and Levels

Sinergym supports dynamic logger level configuration for different system components.

| Component | Default Level | Purpose |
|-----------|---------------|---------|
| ENVIRONMENT | INFO | Environment lifecycle events |
| SIMULATOR | INFO | EnergyPlus simulation status |
| MODEL | INFO | Building model operations |
| REWARD | INFO | Reward calculation details |
| WRAPPER | INFO | Wrapper operation logs |
| CALLBACK | INFO | Training callback events |

**Dynamic Level Setting**

Users can modify logging levels at runtime using the package-level configuration:

```python
import sinergym
sinergym.set_logger_level('ENVIRONMENT', 'DEBUG')
```

Sources: [examples/sinergym_package.ipynb:115-132](), [sinergym/utils/constants.py]()

## Output File Structure

The logging system generates a structured directory hierarchy containing various data files and evaluation results.

```mermaid
graph TD
    A["<env_name>-res<num>"] --> B["episode-<num>/"]
    A --> C["progress.csv"]
    A --> D["evaluation/"]
    A --> E["weather_variability_config.csv"]
    
    B --> F["monitor/"]
    B --> G["output/"]
    B --> H["environment.epJSON"]
    B --> I["weather.epw"]
    
    F --> J["observations.csv"]
    F --> K["actions.csv"]
    F --> L["rewards.csv"]
    F --> M["infos.csv"]
    F --> N["normalized_observations.csv"]
    
    D --> O["best_model.zip"]
    D --> P["evaluation_metrics.csv"]
    D --> Q["mean.txt"]
    D --> R["var.txt"]
```

**File Descriptions**

Sources: [docs/source/pages/output.rst:5-66]()

The logging system creates several types of output files:
- **progress.csv**: Episode-level summary metrics [docs/source/pages/output.rst:47-48]()
- **monitor/ directory**: Timestep-by-timestep interaction data [docs/source/pages/output.rst:24-43]()
- **evaluation/ directory**: Training evaluation results and best models [docs/source/pages/output.rst:59-66]()
- **Configuration files**: Environment and wrapper settings preservation

This comprehensive logging and monitoring system ensures complete traceability of experiments while providing real-time feedback and integration with modern MLOps tools.

---

