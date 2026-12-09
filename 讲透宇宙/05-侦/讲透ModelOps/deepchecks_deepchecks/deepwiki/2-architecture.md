<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 2 Architecture · fetched 2026-11-28 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/core/check_result.py](deepchecks/core/check_result.py)
- [deepchecks/core/checks.py](deepchecks/core/checks.py)
- [deepchecks/core/condition.py](deepchecks/core/condition.py)
- [deepchecks/core/suite.py](deepchecks/core/suite.py)
- [deepchecks/utils/function.py](deepchecks/utils/function.py)
- [deepchecks/utils/ipython.py](deepchecks/utils/ipython.py)
- [deepchecks/utils/strings.py](deepchecks/utils/strings.py)
- [tests/base/check_suite_test.py](tests/base/check_suite_test.py)
- [tests/base/check_test.py](tests/base/check_test.py)
- [tests/base/utils.py](tests/base/utils.py)
- [tests/utils/test_functions.py](tests/utils/test_functions.py)
- [tests/utils/test_ipython.py](tests/utils/test_ipython.py)
- [tests/utils/test_string_utils.py](tests/utils/test_string_utils.py)

</details>



This page provides an overview of the Deepchecks library architecture, explaining its core components and relationships. It describes the high-level structure that enables data validation across different data types and model checking scenarios. For specific implementation details of checks and suites, see [Check and Suite Framework](#2.1), and for details on how results are displayed, see [Result Visualization System](#2.2).

## Core System Components

The Deepchecks architecture is built around several key components that work together to provide data validation capabilities:

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseCheck"] --> B["CheckResult"]
        C["BaseSuite"] --> D["SuiteResult"]
        C --> A
        D --> B
        A --> E["Conditions"]
        B --> F["Display Components"]
        B --> E
    end
    
    subgraph "Data Interfaces"
        G["Context"] --> H["Datasets"]
        G --> I["Model"]
    end
    
    subgraph "Visualization"
        J["Serialization"] --> K["HTML/Widget"]
        J --> L["JSON"]
        J --> M["WandB"]
    end
    
    A --> G
    B --> J
    D --> J
```

Sources:
- [deepchecks/core/checks.py:59-302]()
- [deepchecks/core/check_result.py:62-103]()
- [deepchecks/core/suite.py:42-52]()

The architecture follows a modular design where:
1. **Checks** perform individual validations on data or models
2. **Suites** group related checks together for batch execution
3. **Results** store validation outcomes and can be displayed in various formats
4. **Conditions** define pass/fail criteria for check results

## Check Hierarchy

Deepchecks provides specialized check classes for different validation scenarios:

```mermaid
classDiagram
    BaseCheck <|-- SingleDatasetBaseCheck
    BaseCheck <|-- TrainTestBaseCheck
    BaseCheck <|-- ModelOnlyBaseCheck
    
    class BaseCheck {
        +run()*
        +add_condition()
        +conditions_decision()
        +clean_conditions()
        +params()
        +metadata()
    }
    
    class SingleDatasetBaseCheck {
        +run(dataset, **kwargs)*
    }
    
    class TrainTestBaseCheck {
        +run(train_dataset, test_dataset, **kwargs)*
    }
    
    class ModelOnlyBaseCheck {
        +run(model, **kwargs)*
    }
```

Sources:
- [deepchecks/core/checks.py:59-153]()
- [deepchecks/core/checks.py:268-301]()

The check hierarchy supports different validation scenarios:
- `SingleDatasetBaseCheck`: Validates a single dataset (train or test)
- `TrainTestBaseCheck`: Compares train and test datasets (e.g., for drift detection)
- `ModelOnlyBaseCheck`: Validates model properties without requiring datasets

## Result System

Results capture check and suite execution outcomes:

```mermaid
classDiagram
    BaseCheckResult <|-- CheckResult
    BaseCheckResult <|-- CheckFailure
    
    class BaseCheckResult {
        +check: BaseCheck
        +header: str
        +get_header()
        +get_metadata()
    }
    
    class CheckResult {
        +value: Any
        +display: List
        +conditions_results: List[ConditionResult]
        +have_conditions()
        +passed_conditions()
        +show()
        +to_widget()
        +to_json()
    }
    
    class CheckFailure {
        +exception: Exception
        +print_traceback()
    }
    
    class SuiteResult {
        +name: str
        +results: List[BaseCheckResult]
        +extra_info: List[str]
        +select_results()
        +passed()
        +get_not_passed_checks()
    }
```

Sources:
- [deepchecks/core/check_result.py:62-612]()
- [deepchecks/core/suite.py:52-526]()

The result system provides:
- `BaseCheckResult`: Common base for successful and failed checks
- `CheckResult`: Stores successful check results with values and conditions
- `CheckFailure`: Captures exceptions that occur during check execution
- `SuiteResult`: Aggregates multiple check results with filtering capabilities

## Execution Flow

The following diagram illustrates how these components interact during a typical validation workflow:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant Check
    participant Context
    participant Dataset
    participant Model
    
    User->>Suite: run(train_dataset, test_dataset, model)
    Suite->>Context: create(train_dataset, test_dataset, model)
    
    loop For each check in suite
        Suite->>Check: run(context)
        Check->>Context: get datasets, model
        Context->>Dataset: get features, labels
        Context->>Model: predict
        Check->>Check: compute metrics/validations
        Check-->>Suite: return CheckResult
    end
    
    Suite-->>User: return SuiteResult
    User->>SuiteResult: show()/save_as_html()
```

Sources:
- [deepchecks/core/suite.py:529-687]()
- [tests/base/check_suite_test.py:93-126]()

This execution flow shows:
1. User initiates validation by running a suite
2. Suite creates a context with datasets and model
3. Each check in the suite is executed with this context
4. Checks perform computations and return results
5. Results are aggregated into a suite result
6. User displays or saves the results

## Condition System

Conditions provide a way to evaluate check results against criteria:

```mermaid
classDiagram
    class Condition {
        +name: str
        +function: Callable
        +params: Dict
        +__call__() ConditionResult
    }
    
    class ConditionResult {
        +category: ConditionCategory
        +details: str
        +name: str
        +is_pass()
        +get_icon()
    }
    
    class ConditionCategory {
        <<enumeration>>
        PASS
        FAIL
        WARN
        ERROR
    }
    
    Condition --> ConditionResult: produces
    ConditionResult --> ConditionCategory: has
```

Sources:
- [deepchecks/core/condition.py:24-138]()
- [deepchecks/core/checks.py:75-91]()

The condition system allows:
- Defining pass/fail criteria for checks
- Adding multiple conditions to a single check
- Evaluating results against these conditions
- Categorizing results as PASS, FAIL, WARN, or ERROR

## Display and Serialization

Deepchecks provides multiple ways to display and export results:

```mermaid
graph TD
    subgraph "Result Objects"
        A["CheckResult"]
        B["SuiteResult"]
    end
    
    subgraph "Serialization"
        C["HTMLFormatter"]
        D["IPythonSerializer"]
        E["JsonSerializer"]
        F["WidgetSerializer"]
        G["WandbSerializer"]
    end
    
    subgraph "Output Formats"
        H["HTML"]
        I["Jupyter Widget"]
        J["JSON"]
        K["Weights & Biases"]
        L["Markdown"]
    end
    
    A --> C & D & E & F & G
    B --> C & D & E & F & G
    
    C --> H
    D --> I
    E --> J
    F --> I
    G --> K
    H --> L
```

Sources:
- [deepchecks/core/check_result.py:210-429]()
- [deepchecks/core/suite.py:166-432]()
- [deepchecks/utils/strings.py:114-165]()

The display system:
- Adapts to different environments (Jupyter, terminal)
- Provides interactive widgets in notebooks
- Supports exporting to various formats (HTML, JSON, W&B)
- Handles both successful checks and failures consistently

## Environment Detection and Adaptation

Deepchecks detects the execution environment to optimize the display of results:

```mermaid
graph TD
    A["Environment Detection"] --> B["is_notebook()"]
    A --> C["is_terminal_interactive_shell()"]
    A --> D["is_zmq_interactive_shell()"]
    A --> E["is_colab_env()"]
    A --> F["is_kaggle_env()"]
    A --> G["is_databricks_env()"]
    A --> H["is_sagemaker_env()"]
    
    B & C & D & E & F & G & H --> I["Display Adaptation"]
    
    I --> J["Widget Display"]
    I --> K["HTML Display"]
    I --> L["Terminal Display"]
    I --> M["Progress Tracking"]
    
    M --> N["HtmlProgressBar"]
    M --> O["tqdm_notebook"]
    M --> P["tqdm"]
```

Sources:
- [deepchecks/utils/ipython.py:44-105]()
- [deepchecks/utils/ipython.py:303-346]()

The environment detection system:
- Identifies the execution context (notebook, terminal, specific platforms)
- Adapts visualization and progress tracking to the environment
- Provides appropriate progress bars for different contexts
- Ensures consistent user experience across environments

## Error Handling and Graceful Degradation

Deepchecks handles failures gracefully to ensure that a single failing check doesn't interrupt the entire suite:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant Check
    participant CheckResult
    participant CheckFailure
    
    User->>Suite: run(...)
    
    Suite->>Check: run(context)
    
    alt Successful execution
        Check-->>Suite: return CheckResult
    else Exception occurs
        Check-->>Suite: return CheckFailure
    end
    
    Suite-->>User: return SuiteResult
    
    User->>SuiteResult: get_not_ran_checks()
    User->>SuiteResult: passed(fail_if_check_not_run=False)
```

Sources:
- [deepchecks/core/check_result.py:449-604]()
- [deepchecks/core/suite.py:434-505]()

This approach ensures:
- Suite execution continues even if individual checks fail
- Failed checks are captured and reported
- Users can distinguish between passing, failing, and errored checks
- Suite results can be evaluated with or without considering failed checks

## Extension Points

The architecture provides several extension points:

1. **Custom Checks**: Create new checks by extending base check classes
2. **Custom Conditions**: Define custom validation criteria
3. **Custom Serializers**: Create new output formats
4. **Custom Suites**: Group checks in domain-specific collections

Sources:
- [deepchecks/core/checks.py:186-239]()
- [deepchecks/core/suite.py:604-687]()

## Configuration and Serialization

Checks and suites can be serialized to and from configuration:

```mermaid
graph TD
    A["BaseCheck"] --> B["config()"]
    B --> C["CheckConfig"]
    C --> D["from_config()"]
    D --> A
    
    E["BaseSuite"] --> F["config()"]
    F --> G["SuiteConfig"]
    G --> H["from_config()"]
    H --> E
    
    I["to_json()"] --> J["JSON String"]
    J --> K["from_json()"]
```

Sources:
- [deepchecks/core/checks.py:156-239]()
- [deepchecks/core/suite.py:604-672]()
- [tests/base/check_test.py:162-172]()

This configuration system enables:
- Saving and loading check configurations
- Sharing validation workflows
- Integration with CI/CD pipelines
- Versioning of checks and suites

## Summary

The Deepchecks architecture is designed around checks, suites, and results, with support for multiple data types and display formats. The system provides a flexible framework for data validation with comprehensive result visualization and environment adaptation capabilities.

---

