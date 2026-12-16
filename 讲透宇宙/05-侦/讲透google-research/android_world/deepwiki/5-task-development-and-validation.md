<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 5 Task Development and Validation · fetched 2026-11-24 -->

# Task Development and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/task_evals/common_validators/file_validators_test.py](android_world/task_evals/common_validators/file_validators_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)
- [android_world/task_evals/utils/receipt_generator.py](android_world/task_evals/utils/receipt_generator.py)
- [android_world/task_evals/utils/user_data_generation.py](android_world/task_evals/utils/user_data_generation.py)

</details>



This document covers the framework for developing custom tasks and validating their execution within AndroidWorld. It explains the `TaskEval` base class system, synthetic data generation utilities, and validation patterns used to create reliable benchmarks for autonomous Android agents.

For information about running existing tasks, see [Task Execution and Result Processing](#7.1). For examples of specific task implementations, see [Example Task Implementations](#8).

## TaskEval Framework

The foundation of AndroidWorld's task system is the `TaskEval` abstract base class, which defines the interface and lifecycle for all tasks. Every task must inherit from this class and implement specific abstract methods to define task behavior and success criteria.

### Core TaskEval Architecture

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +template: str
        +device_time: datetime
        +start_on_home_screen: bool
        +complexity*: float
        +app_names*: tuple[str]
        +schema*: dict[str, Any]
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params()*: dict[str, Any]
        +goal: str
        +params: dict[str, Any]
    }
    
    class BrowserTask {
        +app_names: ["chrome"]
        +complexity: 2
        +HTML: str
        +preamble: str
        +initialize_device_time(env)
    }
    
    class MiniWoBTask {
        +app_names: ["com.google.androidenv.miniwob"]
        +complexity: 3
        +start_on_home_screen: false
        +template: "Follow instructions: {utterance}"
    }
    
    class FileValidators {
        +CreateFile
        +DeleteFile
        +MoveFile
    }
    
    TaskEval <|-- BrowserTask
    TaskEval <|-- MiniWoBTask
    TaskEval <|-- FileValidators
    
    BrowserTask <|-- BrowserMaze
    BrowserTask <|-- BrowserMultiply
    BrowserTask <|-- BrowserDraw
```

**Sources:** [android_world/task_evals/task_eval.py:30-191](), [android_world/task_evals/single/browser.py:29-114](), [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### Task Lifecycle

Every task follows a standardized lifecycle managed by the `TaskEval` framework:

```mermaid
sequenceDiagram
    participant S as "Suite Runner"
    participant T as "TaskEval Instance"
    participant E as "AsyncEnv"
    participant D as "Android Device"
    
    S->>T: "generate_random_params()"
    T->>S: "Random parameters dict"
    S->>T: "TaskEval(params)"
    
    S->>T: "initialize_task(env)"
    T->>E: "Reset interaction_cache"
    T->>T: "initialize_device_time()"
    T->>T: "_initialize_apps()"
    T->>D: "App snapshots & setup"
    T->>S: "Task initialized"
    
    loop "Agent Execution"
        S->>T: "is_successful(env)"
        T->>E: "Get device state"
        T->>S: "Success score (0.0-1.0)"
    end
    
    S->>T: "tear_down(env)"
    T->>T: "_initialize_apps()"
    T->>D: "Close recent apps"
    T->>S: "Task cleaned up"
```

**Sources:** [android_world/task_evals/task_eval.py:142-191]()

## Task Development Process

### Required Abstract Methods

When creating a new task, you must implement these abstract methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `complexity` | `float` | Difficulty score (1-10) used for step budget allocation |
| `app_names` | `tuple[str, ...]` | Apps that will be used during task execution |
| `schema` | `dict[str, Any]` | JSON Schema for parameter validation |
| `generate_random_params()` | `dict[str, Any]` | Generate random parameters for task instantiation |

**Sources:** [android_world/task_evals/task_eval.py:51-114]()

### Task Parameter System

Tasks use JSON Schema validation for parameters and template-based goal generation:

```mermaid
flowchart TD
    A["generate_random_params()"] --> B["Parameter Dict"]
    B --> C["JSON Schema Validation"]
    C --> D["TaskEval Constructor"]
    D --> E["Template + Params"]
    E --> F["Generated Goal String"]
    
    G["schema Property"] --> C
    H["template Property"] --> E
    
    style B fill:#f9f9f9
    style F fill:#e8f5e8
```

Example from browser tasks:
```python
schema = {
    'type': 'object',
    'properties': {
        'browser_task_seed': {'type': 'number'},
    },
    'required': ['browser_task_seed'],
}

@classmethod
def generate_random_params(cls) -> dict[str, Any]:
    return {'browser_task_seed': random.randint(0, 2**32 - 1)}
```

**Sources:** [android_world/task_evals/single/browser.py:34-113]()

### App Integration Pattern

Tasks specify required apps through the `app_names` property and use app snapshots for consistent initialization:

```mermaid
flowchart LR
    A["app_names Property"] --> B["App Installation Check"]
    B --> C["App Snapshot Restore"]
    C --> D["App Permissions Setup"]
    D --> E["Task-Specific Initialization"]
    
    F["install_apps_if_not_installed()"] --> B
    G["_initialize_apps()"] --> C
    H["setup.install_app_if_not_installed()"] --> B
```

**Sources:** [android_world/task_evals/task_eval.py:71-129]()

## Validation Framework

### Success Evaluation Patterns

The `is_successful()` method returns a float between 0.0 and 1.0, enabling both binary and graduated success metrics:

```mermaid
graph TD
    A["is_successful(env)"] --> B["Get Device State"]
    B --> C["Check Success Criteria"]
    C --> D{"Success Type?"}
    
    D -->|"Binary"| E["Return 0.0 or 1.0"]
    D -->|"Composite"| F["Return sum/total"]
    D -->|"Graduated"| G["Return percentage"]
    
    H["UI Element Check"] --> C
    I["File System Check"] --> C
    J["Database Query"] --> C
    K["App State Check"] --> C
```

**Sources:** [android_world/task_evals/task_eval.py:166-180]()

### Common Validation Patterns

Different task types use specific validation approaches:

| Validation Type | Pattern | Example |
|----------------|---------|---------|
| UI State | Check for specific text/elements | `element.text == 'Success!'` |
| File Operations | Verify file existence/content | `file_utils.check_file_exists()` |
| Database State | Query app databases | SQL queries on app data |
| App Activity | Check current activity | `adb_utils.get_current_activity()` |

**Sources:** [android_world/task_evals/single/browser.py:98-109](), [android_world/task_evals/common_validators/file_validators_test.py:38-85]()

## Synthetic Data Generation

AndroidWorld provides comprehensive utilities for generating realistic test data to populate tasks and create varied testing scenarios.

### Data Generation Architecture

```mermaid
flowchart TB
    subgraph "Core Generation"
        A["user_data_generation.py"]
        B["receipt_generator.py"]
    end
    
    subgraph "Text Data"
        C["generate_random_name()"]
        D["generate_random_address()"]
        E["generate_random_number()"]
        F["RANDOM_SENTENCES"]
    end
    
    subgraph "Media Generation"
        G["write_to_gallery()"]
        H["write_video_file_to_device()"]
        I["write_mp3_file_to_device()"]
        J["create_receipt()"]
    end
    
    subgraph "File Operations"
        K["generate_noise_files()"]
        L["write_to_markor()"]
        M["clear_device_storage()"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> K
    A --> L
    A --> M
    B --> J
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:59-961](), [android_world/task_evals/utils/receipt_generator.py:67-111]()

### Text and Name Generation

The system provides culturally diverse name generation and realistic text content:

```python
# Generate diverse names
name = user_data_generation.generate_random_name(excluding="John Smith")

# Generate phone numbers
phone = user_data_generation.generate_random_number()  # Returns +1XXXXXXXXXX

# Get random sentences for content
sentence = random.choice(user_data_generation.RANDOM_SENTENCES)
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:622-726]()

### Media File Generation

The framework can generate various media types for testing multimedia applications:

```mermaid
graph LR
    A["Media Generation"] --> B["Images"]
    A --> C["Videos"]
    A --> D["Audio"]
    
    B --> E["_draw_text()"]
    B --> F["write_to_gallery()"]
    B --> G["create_receipt()"]
    
    C --> H["_create_mpeg_with_messages()"]
    C --> I["write_video_file_to_device()"]
    
    D --> J["_create_test_mp3()"]
    D --> K["write_mp3_file_to_device()"]
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:219-360](), [android_world/task_evals/utils/receipt_generator.py:25-111]()

### Device Storage Management

The system provides utilities for managing device storage state across task executions:

```python
# Clear all device storage
user_data_generation.clear_device_storage(env)

# Clear specific storage areas
user_data_generation.clear_internal_storage(env)
user_data_generation._clear_external_downloads(env)

# Generate noise files for testing
user_data_generation.generate_noise_files(
    base_file_name="document.pdf",
    directory_path="/storage/emulated/0/Documents",
    env=env,
    variant_names=["report.pdf", "notes.pdf"],
    n=10
)
```

**Sources:** [android_world/task_evals/utils/user_data_generation.py:458-486](), [android_world/task_evals/utils/user_data_generation.py:71-106]()

## Task Types and Implementation Examples

### Browser-Based Tasks

Browser tasks use HTML/JavaScript content served through the Chrome app:

```mermaid
flowchart TD
    A["BrowserTask Base"] --> B["Generate HTML Content"]
    B --> C["Replace %%SEED%% with random seed"]
    C --> D["Write to task.html"]
    D --> E["Copy to Device Downloads"]
    E --> F["Agent opens in Chrome"]
    F --> G["Validate Success Element"]
    
    H["BrowserMaze"] --> A
    I["BrowserMultiply"] --> A
    J["BrowserDraw"] --> A
```

**Sources:** [android_world/task_evals/single/browser.py:29-689]()

### MiniWoB Integration

MiniWoB tasks leverage existing web-based task definitions:

```python
class MiniWoBTask(task_eval.TaskEval):
    template = "Follow the instructions shown on the top of the screen: {utterance}"
    app_names = ("com.google.androidenv.miniwob",)
    
    def initialize_task(self, env):
        task_name = self.params["task_name"]
        task_config = f'{{"task":"{task_name}"}}'
        adb_utils.start_activity(_MAIN_ACTIVITY, 
                               ["--es", "RL_TASK_APP_CONFIG", f"'{task_config}'"],
                               env.controller)
        self._params["utterance"] = _get_episode_utterance(env.controller)
```

**Sources:** [android_world/task_evals/miniwob/miniwob_base.py:67-142]()

### File Operation Validators

File-based tasks use common validation patterns for file system operations:

```mermaid
classDiagram
    class FileValidator {
        +data_directory: str
        +initialize_task(env)
        +is_successful(env): float
    }
    
    class CreateFile {
        +file_name: str
        +text: str
        +validate_file_content()
    }
    
    class DeleteFile {
        +file_name: str
        +noise_candidates: list
        +create_target_file()
        +validate_file_deleted()
    }
    
    class MoveFile {
        +source_folder: str
        +destination_folder: str
        +validate_file_moved()
    }
    
    FileValidator <|-- CreateFile
    FileValidator <|-- DeleteFile
    FileValidator <|-- MoveFile
```

**Sources:** [android_world/task_evals/common_validators/file_validators_test.py:24-189]()

---

