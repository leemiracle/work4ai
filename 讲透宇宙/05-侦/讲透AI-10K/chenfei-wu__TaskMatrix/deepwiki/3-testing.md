<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · page 3 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/test/test_execute.py](LowCodeLLM/src/test/test_execute.py)
- [LowCodeLLM/src/test/test_extend_workflow.py](LowCodeLLM/src/test/test_extend_workflow.py)
- [LowCodeLLM/src/test/test_get_workflow.py](LowCodeLLM/src/test/test_get_workflow.py)

</details>



This document provides a comprehensive overview of the testing infrastructure and methodologies used in the TaskMatrix repository. It focuses on the automated tests for verifying the functionality of the LowCodeLLM system. For information about setting up the components for testing, see [Installation and Setup](#2).

## 1. Testing Overview

TaskMatrix employs a straightforward testing approach for validating the core functionality of the LowCodeLLM system. The testing infrastructure uses Python's standard testing practices with JSON-based test cases and direct assertion validation.

```mermaid
flowchart TD
    A["Test Files"] --> B["JSON Test Cases"]
    B --> C["lowCodeLLM Instance"]
    C --> D["Function Under Test"]
    D --> E["Result Validation"]
    E --> F["Assertions"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:1-16](), [LowCodeLLM/src/test/test_execute.py:1-22](), [LowCodeLLM/src/test/test_extend_workflow.py:1-20]()

## 2. Test Structure and Organization

The tests in TaskMatrix are organized in a modular structure, with separate test files for each core functionality of the LowCodeLLM system.

```mermaid
graph TD
    subgraph "LowCodeLLM/src/test"
        A["test_get_workflow.py"] --> D["get_workflow_test_cases.json"]
        B["test_extend_workflow.py"] --> E["extend_workflow_test_cases.json"]
        C["test_execute.py"] --> F["execute_test_cases.json"]
    end

    subgraph "LowCodeLLM Core Functions"
        G["get_workflow()"]
        H["extend_workflow()"]
        I["execute()"]
    end

    A --> G
    B --> H
    C --> I
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16](), [LowCodeLLM/src/test/test_extend_workflow.py:10-20](), [LowCodeLLM/src/test/test_execute.py:10-22]()

## 3. Test Case Format

Test cases are stored in JSON files and follow a consistent structure based on the function being tested. Each test case contains the necessary input parameters for the corresponding function.

### 3.1 Workflow Generation Test Cases

```json
[
  {
    "task_prompt": "Description of the task to generate a workflow for"
  }
]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:11-15]()

### 3.2 Workflow Extension Test Cases

```json
[
  {
    "task_prompt": "Description of the task",
    "current_workflow": "JSON representation of the current workflow",
    "step": "The step to extend"
  }
]
```

Sources: [LowCodeLLM/src/test/test_extend_workflow.py:12-18]()

### 3.3 Workflow Execution Test Cases

```json
[
  {
    "task_prompt": "Description of the task",
    "confirmed_workflow": "JSON representation of the confirmed workflow",
    "history": "Conversation history",
    "curr_input": "Current user input"
  }
]
```

Sources: [LowCodeLLM/src/test/test_execute.py:12-19]()

## 4. Test Execution Flow

The following sequence diagram illustrates the execution flow of tests in the TaskMatrix LowCodeLLM system:

```mermaid
sequenceDiagram
    participant TF as "Test Function"
    participant TC as "Test Cases (JSON)"
    participant LCLLM as "lowCodeLLM Instance"
    participant API as "LLM API (OpenAI)"
    
    TF->>TC: Load test cases
    loop For each test case
        TF->>LCLLM: Initialize with parameters (0.5, 0)
        TF->>LCLLM: Call function under test with case data
        LCLLM->>API: Make API request
        API-->>LCLLM: Return response
        LCLLM-->>TF: Return processed result
        TF->>TF: Validate result with assertions
    end
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16](), [LowCodeLLM/src/test/test_extend_workflow.py:10-20](), [LowCodeLLM/src/test/test_execute.py:10-22]()

## 5. Core Test Functions

TaskMatrix includes three primary test functions that validate the core functionality of the LowCodeLLM system.

### 5.1 Testing Workflow Generation

The `test_get_workflow` function verifies that the system can generate valid workflows from task descriptions.

```mermaid
flowchart LR
    A["test_get_workflow()"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["get_workflow(task_prompt)"]
    C --> D["JSON Workflow"]
    D --> E["Validate: len(json.loads(result)) >= 1"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:9-16]()

### 5.2 Testing Workflow Extension

The `test_extend_workflow` function verifies that the system can extend existing workflows with new steps.

```mermaid
flowchart LR
    A["test_extend_workflow()"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["extend_workflow(task_prompt, current_workflow, step)"]
    C --> D["Extended JSON Workflow"]
    D --> E["Validate: len(json.loads(result)) >= 1"]
```

Sources: [LowCodeLLM/src/test/test_extend_workflow.py:10-20]()

### 5.3 Testing Workflow Execution

The `test_extend_workflow` function in `test_execute.py` (despite its name) verifies that the system can execute workflows.

```mermaid
flowchart LR
    A["test_extend_workflow() in test_execute.py"] --> B["lowCodeLLM(0.5, 0)"]
    B --> C["execute(task_prompt, confirmed_workflow, history, curr_input)"]
    C --> D["Execution Result (string)"]
    D --> E["Validate: type(result) == str && len(result) > 0"]
```

Sources: [LowCodeLLM/src/test/test_execute.py:10-22]()

## 6. Test Assertions

Each test function includes specific assertions to validate the output:

| Test Function | Assertions | Purpose |
|---------------|------------|---------|
| `test_get_workflow` | `assert len(json.loads(result)) >= 1` | Verifies that the generated workflow contains at least one step |
| `test_extend_workflow` | `assert len(json.loads(result)) >= 1` | Verifies that the extended workflow contains at least one step |
| `test_execute` | `assert type(result) == str` <br> `assert len(result) > 0` | Verifies that the execution result is a non-empty string |

Sources: [LowCodeLLM/src/test/test_get_workflow.py:16](), [LowCodeLLM/src/test/test_extend_workflow.py:20](), [LowCodeLLM/src/test/test_execute.py:21-22]()

## 7. Running Tests

To run the tests for TaskMatrix's LowCodeLLM component, you need to:

1. Navigate to the LowCodeLLM directory
2. Ensure Python dependencies are installed
3. Run the individual test files using Python

```
# From the LowCodeLLM directory
python src/test/test_get_workflow.py
python src/test/test_extend_workflow.py
python src/test/test_execute.py
```

Note that these tests make actual API calls to OpenAI services and include a 5-second delay between test cases to avoid rate limiting issues.

Sources: [LowCodeLLM/src/test/test_execute.py:20](), [LowCodeLLM/src/test/test_extend_workflow.py:19]()

## 8. LowCodeLLM Test Parameters

When initializing the `lowCodeLLM` instance for testing, two parameters are consistently used:

```python
llm = lowCodeLLM(0.5, 0)
```

The first parameter (`0.5`) likely represents the temperature setting for the LLM, controlling the randomness of outputs. The second parameter (`0`) may represent a specific model version or configuration setting.

Sources: [LowCodeLLM/src/test/test_get_workflow.py:13](), [LowCodeLLM/src/test/test_extend_workflow.py:13](), [LowCodeLLM/src/test/test_execute.py:13]()

## 9. Test Dependencies

The TaskMatrix testing framework has the following dependencies:

```mermaid
graph TD
    A["Python Test Files"] --> B["JSON Module"]
    A --> C["System Module"]
    A --> D["OS Module"]
    A --> E["Time Module"]
    A --> F["lowCodeLLM Module"]
    F --> G["OpenAI API"]
```

Sources: [LowCodeLLM/src/test/test_get_workflow.py:4-10](), [LowCodeLLM/src/test/test_extend_workflow.py:4-11](), [LowCodeLLM/src/test/test_execute.py:4-11]()

## 10. Conclusion

The testing framework for TaskMatrix's LowCodeLLM component provides a straightforward approach to validating core functionality. The tests focus on ensuring that the system can correctly generate, extend, and execute workflows based on user inputs. While the testing approach is minimalistic, it effectively verifies the critical functionality of the LowCodeLLM system.

For information on setting up and running the components, see [Installation and Setup](#2).

---

