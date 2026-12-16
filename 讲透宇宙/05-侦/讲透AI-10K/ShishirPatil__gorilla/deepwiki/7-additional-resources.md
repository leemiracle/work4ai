<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 7 Additional Resources · fetched 2026-11-19 -->

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/apibench.md](.github/ISSUE_TEMPLATE/apibench.md)
- [.github/ISSUE_TEMPLATE/custom-template.md](.github/ISSUE_TEMPLATE/custom-template.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/hosted-gorilla-.md](.github/ISSUE_TEMPLATE/hosted-gorilla-.md)
- [.github/workflows/bfcl-pipy-release.yml](.github/workflows/bfcl-pipy-release.yml)
- [berkeley-function-call-leaderboard/LOG_GUIDE.md](berkeley-function-call-leaderboard/LOG_GUIDE.md)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py)

</details>



This page provides an overview of supporting documentation, utilities, and processes that complement the core BFCL evaluation framework. These resources assist with debugging, development workflows, and understanding system components.

For detailed information about logging and debugging tools, see [Logging and Debugging](#7.1). For information about release workflows and CI/CD processes, see [CI/CD and Release Process](#7.2).

## Supporting Resources Overview

The Gorilla repository includes several categories of supporting resources:

| Resource Category | Components | Primary Purpose |
|------------------|------------|----------------|
| **Logging & Debugging** | Inference logs, visualization scripts, log structure documentation | Analyze model behavior and debug evaluation results |
| **Release Automation** | GitHub Actions workflow, CalVer versioning, PyPI publishing | Automated package distribution |
| **Parsing Utilities** | Java parser, JavaScript parser | Extract function calls from multi-language code |
| **Issue Templates** | Bug reports, Feature requests, APIBench reports | Standardized communication for repository maintenance |

The following diagram shows how these resources integrate with the core BFCL system:

```mermaid
graph TB
    subgraph "Core BFCL System"
        GenPipeline["Response Generation<br/>_llm_response_generation.py"]
        EvalPipeline["Evaluation Pipeline<br/>eval_runner.py"]
        Results["result/model/category/"]
    end
    
    subgraph "Logging Infrastructure"
        InferenceLogs["Inference Logs<br/>Embedded in results"]
        LogGuide["LOG_GUIDE.md<br/>Documentation"]
        VisScript["visualize_multi_turn_ground_truth_conversation.py"]
        
        InferenceLogs --> LogRoles["Log Roles:<br/>user, assistant, tool<br/>state_info, inference_input<br/>handler_log"]
        LogRoles --> Events["Handler Events:<br/>decode_success<br/>decode_failure<br/>empty_response<br/>force_quit"]
    end
    
    subgraph "Parsing Utilities"
        JavaParser["java_parser.py<br/>parse_java_function_call"]
        JSParser["js_parser.py<br/>parse_javascript_function_call"]
        
        JavaParser --> TreeSitterJava["tree_sitter_java<br/>JAVA_LANGUAGE"]
        JSParser --> TreeSitterJS["tree_sitter_javascript<br/>JS_LANGUAGE"]
    end
    
    subgraph "Release Automation"
        GHWorkflow["bfcl-pipy-release.yml<br/>GitHub Actions"]
        CalVer["CalVer Versioning<br/>YYYY.MM.DD.SERIAL"]
        PyPI["PyPI Package<br/>Trusted Publishing"]
        
        GHWorkflow --> VersionCompute["Compute version:<br/>commits since 00:00 UTC"]
        VersionCompute --> BuildStep["Build wheel & sdist<br/>setuptools-scm"]
        BuildStep --> PyPI
    end
    
    GenPipeline --> InferenceLogs
    Results --> InferenceLogs
    InferenceLogs --> LogGuide
    LogGuide --> VisScript
    
    EvalPipeline --> JavaParser
    EvalPipeline --> JSParser
    
    GHWorkflow -.->|publishes| BFCL["bfcl PyPI package"]
```
Sources: [.github/workflows/bfcl-pipy-release.yml:1-57](), [berkeley-function-call-leaderboard/LOG_GUIDE.md:1-38](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:1-136](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:1-64]()

## Inference Log Structure

BFCL includes comprehensive logging of the inference process to facilitate debugging. Logs are structured as a list representing conversational interactions between the model, system, and user [berkeley-function-call-leaderboard/LOG_GUIDE.md:7-8]().

### Log Role Types

The inference log structure uses the following roles [berkeley-function-call-leaderboard/LOG_GUIDE.md:9-22]():

| Role | Description |
|------|-------------|
| `user` | User's input or query |
| `assistant` | Model's raw response |
| `tool` | Output of a function execution |
| `state_info` | State of the backend API system at the end of each turn |
| `inference_input` | Snapshot of fully-transformed input before model API call |
| `handler_log` | Internal logs from the inference pipeline (e.g., `decode_success`, `decode_failure`) |

For details on analyzing these logs, see [Logging and Debugging](#7.1).

Sources: [berkeley-function-call-leaderboard/LOG_GUIDE.md:1-38]()

## Multi-Language Function Call Parsing

BFCL includes specialized parsers for extracting function calls from Java and JavaScript code. These utilize `tree-sitter` to navigate the abstract syntax tree of the model's output.

### Java Parser
The `java_parser.py` implements `parse_java_function_call` which handles complex Java structures including `method_invocation`, `array_creation_expression`, and `object_creation_expression` [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:10-50](). It specifically extracts method names and maps arguments, supporting both named and unnamed parameters [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:82-106]().

### JavaScript Parser
The `js_parser.py` implements `parse_javascript_function_call` which identifies `call_expression` nodes within a JavaScript program [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:10-55](). It recursively extracts arguments from the syntax tree and strips quotation marks from string literals [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:19-46]().

```mermaid
graph LR
    subgraph "Parser Logic"
        Input["Source Code"] --> TS["tree-sitter<br/>Language Parser"]
        TS --> Root["Root Node"]
        Root --> Traverse["Recursive Traversal"]
        Traverse --> Extract["Argument Mapping"]
    end
    
    subgraph "Language Entities"
        Extract --> Java["java_parser.py:<br/>method_invocation<br/>object_creation"]
        Extract --> JS["js_parser.py:<br/>call_expression<br/>assignment_expression"]
    end
```
Sources: [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:1-136](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:1-64]()

## CI/CD and Release Process

The project uses GitHub Actions for automated releases to PyPI. The workflow `bfcl-pipy-release.yml` computes a version based on CalVer (Calendar Versioning) and the number of commits made that day [.github/workflows/bfcl-pipy-release.yml:21-41]().

Key steps in the release pipeline:
1. **Version Computation**: Uses `date -u` and `git rev-list` to generate a `YYYY.MM.DD[.SERIAL]` string [.github/workflows/bfcl-pipy-release.yml:24-38]().
2. **Build**: Uses `python -m build` to create wheels and source distributions [.github/workflows/bfcl-pipy-release.yml:43-51]().
3. **Publish**: Deploys to PyPI using Trusted Publishing via `pypa/gh-action-pypi-publish` [.github/workflows/bfcl-pipy-release.yml:53-57]().

For more details, see [CI/CD and Release Process](#7.2).

Sources: [.github/workflows/bfcl-pipy-release.yml:1-57]()

## Ground Truth Visualization

For multi-turn categories, the repository provides a utility script `visualize_multi_turn_ground_truth_conversation.py` to simulate conversations between the ground truth and the system [berkeley-function-call-leaderboard/LOG_GUIDE.md:30-34](). This is essential for debugging multi-step logic where context might otherwise be unclear.

Sources: [berkeley-function-call-leaderboard/LOG_GUIDE.md:28-38]()

---

