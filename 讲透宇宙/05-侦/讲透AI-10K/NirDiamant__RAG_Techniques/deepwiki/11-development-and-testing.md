<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/RAG_Techniques · page 11 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-test.yml](.github/workflows/github-test.yml)
- [.github/workflows/local-test.yml](.github/workflows/local-test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports.py](tests/test_imports.py)

</details>



## Purpose and Scope

This document describes the development workflow, testing infrastructure, and quality assurance mechanisms that ensure code reliability and consistency across the RAG Techniques repository. It covers the overall testing philosophy, automated validation pipelines, and development best practices that contributors must follow.

For detailed information about specific testing components, see [Testing Infrastructure](#11.1). For step-by-step contribution procedures, see [Contributing to RAG Techniques](#11.2). For evaluation of RAG system outputs (as opposed to code testing), see [Evaluation and Quality Assurance](#10).

## Development Philosophy

The repository employs a **multi-layered quality assurance strategy** that validates both code correctness and educational value. This dual focus reflects the repository's mission as both a learning resource and a production-ready toolkit.

### Key Principles

1. **Automated Validation**: All code changes trigger automated tests to catch import errors and dependency issues before merge
2. **Path-Based Efficiency**: CI/CD workflows only run full test suites when dependency files change, optimizing resource usage
3. **Educational Standards**: Notebooks must include clear descriptions, visual diagrams, and cleaned outputs
4. **Community-Driven**: Development occurs through Discord discussions, GitHub issues, and pull request reviews
5. **Shared Infrastructure**: Common fixtures and utilities ensure consistent testing across 40+ techniques

Sources: [CONTRIBUTING.md:1-156](), [.github/workflows/github-test.yml:1-35]()

## Testing Strategy Overview

The testing infrastructure comprises three primary validation layers, each serving a distinct purpose in the quality assurance pipeline:

### Testing Architecture

```mermaid
graph TB
    subgraph "Code Sources"
        NB["all_rag_techniques/<br/>Jupyter Notebooks"]
        SC["all_rag_techniques_runnable_scripts/<br/>Python Scripts"]
    end
    
    subgraph "Test Discovery Layer"
        CF["conftest.py<br/>pytest fixtures"]
        NB_FIX["notebook_paths fixture<br/>lines 22-35"]
        SC_FIX["script_paths fixture<br/>lines 38-51"]
    end
    
    subgraph "Validation Layer"
        IMP_TEST["test_imports.py"]
        NB_TEST["test_notebook_imports<br/>lines 73-82"]
        SC_TEST["test_script_imports<br/>lines 84-93"]
        EXEC_NB["execute_imports_from_notebook<br/>lines 8-40"]
        EXEC_SC["execute_imports_from_script_files<br/>lines 42-71"]
    end
    
    subgraph "Shared Test Resources"
        LLM["llm fixture<br/>gpt-4-turbo-preview<br/>lines 54-60"]
        EMB["embeddings fixture<br/>OpenAIEmbeddings<br/>lines 63-65"]
        VSPLIT["text_splitter fixture<br/>CharacterTextSplitter<br/>lines 68-73"]
        TEXTS["sample_texts fixture<br/>lines 76-82"]
        VSTORE["vector_store fixture<br/>FAISS<br/>lines 85-88"]
        RET["retriever fixture<br/>lines 91-93"]
        PROMPT["basic_prompt fixture<br/>PromptTemplate<br/>lines 96-105"]
    end
    
    subgraph "CI/CD Execution"
        GH["github-test.yml<br/>PR validation"]
        LOCAL["local-test.yml<br/>act container"]
    end
    
    NB --> NB_FIX
    SC --> SC_FIX
    
    CF --> NB_FIX
    CF --> SC_FIX
    CF --> LLM
    CF --> EMB
    CF --> VSPLIT
    CF --> TEXTS
    
    NB_FIX --> NB_TEST
    SC_FIX --> SC_TEST
    
    NB_TEST --> EXEC_NB
    SC_TEST --> EXEC_SC
    
    EMB --> VSTORE
    VSPLIT --> VSTORE
    TEXTS --> VSTORE
    
    VSTORE --> RET
    
    IMP_TEST --> GH
    IMP_TEST --> LOCAL
    
    LLM -.provides.-> NB
    EMB -.provides.-> NB
    RET -.provides.-> NB
    PROMPT -.provides.-> NB
    
    style IMP_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CF fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Import Validation**: The `test_imports.py` module extracts and executes all import statements from notebooks and scripts, catching missing dependencies before they reach production. It uses regex pattern matching to identify import lines [tests/test_imports.py:22]() and executes them in isolation [tests/test_imports.py:32]().

**Fixture-Based Testing**: The `conftest.py` module provides session-scoped fixtures for common RAG components (LLM, embeddings, vector store), eliminating redundant setup across tests [tests/conftest.py:54-105]().

**CI/CD Integration**: GitHub Actions workflows trigger on pull requests, with path-based filtering to optimize test execution [.github/workflows/github-test.yml:8-9]().

Sources: [tests/test_imports.py:1-93](), [tests/conftest.py:1-105](), [.github/workflows/github-test.yml:1-35]()

## Quality Assurance Layers

### Layer 1: Local Development

Contributors validate their code locally before submission:

| Validation Type | Tool/Method | Purpose |
|----------------|-------------|---------|
| Import Testing | `pytest` | Verify all dependencies are installed |
| Notebook Outputs | Manual clearing | Reduce file size, avoid stale results |
| Code Formatting | LLM review (optional) | Improve readability |
| Cell Descriptions | Manual markdown | Document code purpose |

The optional `--exclude` parameter allows selective test execution during development [tests/conftest.py:16-19]():

```python
pytest --exclude="notebook1.ipynb,script2.py"
```

Sources: [CONTRIBUTING.md:127-144](), [tests/conftest.py:16-19]()

### Layer 2: Automated CI/CD Validation

Two GitHub Actions workflows provide automated testing:

#### PR Validation Workflow (github-test.yml)

```mermaid
graph LR
    subgraph "Trigger Conditions"
        PR["Pull Request<br/>opened/synchronize/reopened"]
        BRANCH["Target: main"]
        PATH["Path: requirements.txt"]
    end
    
    subgraph "Execution Environment"
        UBUNTU["ubuntu-latest"]
        PY["Python 3.12.6"]
        ENV["OPENAI_API_KEY=123"]
    end
    
    subgraph "Execution Steps"
        CHECKOUT["actions/checkout@v3"]
        SETUP["actions/setup-python@v4<br/>with pip cache"]
        INSTALL["pip install -r requirements.txt"]
        PYTEST["pytest<br/>all tests"]
    end
    
    PR --> CHECKOUT
    BRANCH --> CHECKOUT
    PATH --> CHECKOUT
    
    CHECKOUT --> SETUP
    UBUNTU -.runs on.-> SETUP
    PY -.version.-> SETUP
    ENV -.provides.-> SETUP
    
    SETUP --> INSTALL
    INSTALL --> PYTEST
    
    style PYTEST fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The workflow **only triggers on `requirements.txt` changes** [.github/workflows/github-test.yml:8-9](), preventing unnecessary test runs for documentation or notebook updates. This path-based filtering optimizes CI resource usage while ensuring dependency changes are validated.

The `OPENAI_API_KEY` environment variable is set to a placeholder value `"123"` [.github/workflows/github-test.yml:16](), sufficient for import validation which doesn't make actual API calls.

Sources: [.github/workflows/github-test.yml:1-35]()

#### Local Testing Workflow (local-test.yml)

For contributors without CI access, the `local-test.yml` workflow enables local CI simulation using `act`:

```bash
act -W .github/workflows/local-test.yml
```

This workflow uses the `catthehacker/ubuntu:act-latest` container image [.github/workflows/local-test.yml:9](), providing a consistent execution environment that mirrors GitHub's runners.

Sources: [.github/workflows/local-test.yml:1-30]()

### Layer 3: Documentation and Visual Standards

Beyond code validation, contributions must meet documentation standards:

**Required Components**:
- Title and overview
- Detailed explanation with motivation and benefits
- Visual diagram in Mermaid syntax, converted to SVG and stored in `images/` folder
- Step-by-step implementation with comments
- Usage example
- Comparison with basic RAG
- References (if applicable)

**README Synchronization**: New techniques require updates to **both** the numbered list and the comparison table in `README.md`, with matching technique numbers [CONTRIBUTING.md:46-92]().

Sources: [CONTRIBUTING.md:94-126]()

## Development Workflow

### Complete Contribution Pipeline

```mermaid
graph TB
    subgraph "Initiation"
        IDEA["Contributor Idea"]
        DISCORD["Discord Discussion<br/>discord.gg/cA6Aa4uyDX"]
        ISSUE["GitHub Issue"]
    end
    
    subgraph "Repository Setup"
        FORK["Fork Repository"]
        BRANCH["Create Branch from main"]
    end
    
    subgraph "Implementation Phase"
        NB["Create Notebook<br/>all_rag_techniques/"]
        SCRIPT["Create Runnable Script<br/>all_rag_techniques_runnable_scripts/"]
        DIAGRAM["Create Mermaid Diagram"]
        SVG["Convert to SVG<br/>mermaid.live"]
        IMG["Store in images/ folder"]
    end
    
    subgraph "Documentation Phase"
        LIST["Update README list<br/>with number and emoji"]
        TABLE["Update README table<br/>with category and links"]
        RENUM["Renumber subsequent techniques<br/>in both list and table"]
    end
    
    subgraph "Quality Phase"
        CLEAR["Clear notebook outputs"]
        DESC["Add cell descriptions"]
        FORMAT["Format code"]
        LLM_REV["Optional: LLM review"]
    end
    
    subgraph "Local Validation"
        L_TEST["pytest locally"]
        L_IMP["test_imports.py"]
        L_FIX["conftest.py fixtures"]
    end
    
    subgraph "Submission"
        SYNC["Sync with main branch"]
        COMMIT["Commit with clear message"]
        PUSH["Push to fork"]
        PR_SUB["Submit Pull Request"]
    end
    
    subgraph "CI/CD Validation"
        GH_TRIG["GitHub Actions trigger"]
        PATH_CHK["Check paths filter"]
        PY_SETUP["Setup Python 3.12.6"]
        INST_DEP["Install requirements.txt"]
        RUN_TEST["Run pytest"]
    end
    
    subgraph "Review and Merge"
        CODE_REV["Code Review"]
        DISCUSS["PR Discussion"]
        APPROVE["Approval"]
        MERGE["Merge to main"]
    end
    
    IDEA --> DISCORD
    IDEA --> ISSUE
    DISCORD --> FORK
    ISSUE --> FORK
    
    FORK --> BRANCH
    BRANCH --> NB
    BRANCH --> SCRIPT
    
    NB --> DIAGRAM
    DIAGRAM --> SVG
    SVG --> IMG
    
    NB --> LIST
    SCRIPT --> TABLE
    LIST --> RENUM
    TABLE --> RENUM
    
    NB --> CLEAR
    CLEAR --> DESC
    DESC --> FORMAT
    FORMAT --> LLM_REV
    
    LLM_REV --> L_TEST
    L_TEST --> L_IMP
    L_IMP --> L_FIX
    
    L_FIX --> SYNC
    SYNC --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR_SUB
    
    PR_SUB --> GH_TRIG
    GH_TRIG --> PATH_CHK
    PATH_CHK --> PY_SETUP
    PY_SETUP --> INST_DEP
    INST_DEP --> RUN_TEST
    
    RUN_TEST --> CODE_REV
    CODE_REV --> DISCUSS
    DISCUSS --> APPROVE
    APPROVE --> MERGE
    
    style L_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RUN_TEST fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MERGE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [CONTRIBUTING.md:30-92]()

### Test Fixture Dependency Graph

The `conftest.py` module establishes a dependency hierarchy for shared test resources:

```mermaid
graph TB
    subgraph "Base Fixtures - No Dependencies"
        LLM["llm<br/>ChatOpenAI<br/>scope=session<br/>lines 54-60"]
        EMB["embeddings<br/>OpenAIEmbeddings<br/>scope=session<br/>lines 63-65"]
        SPLITTER["text_splitter<br/>CharacterTextSplitter<br/>chunk_size=1000<br/>overlap=200<br/>lines 68-73"]
        TEXTS["sample_texts<br/>3 test documents<br/>lines 76-82"]
    end
    
    subgraph "Intermediate Fixtures"
        VSTORE["vector_store<br/>FAISS.from_documents<br/>depends: embeddings, sample_texts, text_splitter<br/>lines 85-88"]
    end
    
    subgraph "Derived Fixtures"
        RET["retriever<br/>as_retriever(k=2)<br/>depends: vector_store<br/>lines 91-93"]
        PROMPT["basic_prompt<br/>PromptTemplate<br/>context + question<br/>lines 96-105"]
    end
    
    subgraph "Dynamic Fixtures"
        NB_PATHS["notebook_paths<br/>discovers all_rag_techniques/<br/>supports --exclude<br/>lines 22-35"]
        SC_PATHS["script_paths<br/>discovers all_rag_techniques_runnable_scripts/<br/>supports --exclude<br/>lines 38-51"]
    end
    
    EMB --> VSTORE
    TEXTS --> VSTORE
    SPLITTER --> VSTORE
    
    VSTORE --> RET
    
    NB_PATHS -.used by.-> TEST_NB["test_notebook_imports"]
    SC_PATHS -.used by.-> TEST_SC["test_script_imports"]
    
    LLM -.available to.-> NB_PATHS
    EMB -.available to.-> NB_PATHS
    RET -.available to.-> NB_PATHS
    PROMPT -.available to.-> NB_PATHS
    
    style VSTORE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Session Scope**: All fixtures use `scope="session"` [tests/conftest.py:53-67](), creating resources once per test session to minimize overhead.

**Composition Pattern**: The `vector_store` fixture depends on three other fixtures (`embeddings`, `sample_texts`, `text_splitter`) [tests/conftest.py:85-88](), demonstrating pytest's dependency injection.

**Dynamic Discovery**: The `notebook_paths` and `script_paths` fixtures dynamically discover test targets from their respective directories [tests/conftest.py:24-25](), [tests/conftest.py:40]().

Sources: [tests/conftest.py:22-105]()

## Integration with Repository Structure

### Directory-Based Test Organization

The testing infrastructure maps directly to the repository's dual-implementation strategy:

| Directory | Content | Test Method | Pytest Fixture |
|-----------|---------|-------------|----------------|
| `all_rag_techniques/` | Jupyter notebooks (40+ techniques) | Import extraction via `nbformat` | `notebook_paths` |
| `all_rag_techniques_runnable_scripts/` | Production Python scripts | Direct import execution | `script_paths` |
| `tests/` | Test modules and fixtures | Pytest discovery | Built-in |
| `helper_functions.py` | Shared utilities (19.09 importance) | Imported by techniques | N/A |
| `requirements.txt` | Dependency specifications (27.88 importance) | CI/CD trigger | N/A |

**Exclusion Mechanism**: Both fixture types support selective testing via command-line exclusion [tests/conftest.py:18-19]():

```python
pytest --exclude="technique1.ipynb,script2.py"
```

This enables rapid iteration when working on specific techniques without running the full test suite.

Sources: [tests/conftest.py:22-51](), [CONTRIBUTING.md:1-156]()

### Import Validation Strategy

The `test_imports.py` module implements regex-based import extraction for both notebooks and scripts:

**Notebook Processing**:
1. Load notebook using `nbformat.read()` [tests/test_imports.py:16-17]()
2. Iterate through code cells [tests/test_imports.py:26]()
3. Match import lines with regex pattern [tests/test_imports.py:22-30]()
4. Execute each import in isolation [tests/test_imports.py:32]()
5. Collect errors with detailed location information [tests/test_imports.py:34-39]()

**Script Processing**:
1. Read script as text lines [tests/test_imports.py:50-51]()
2. Match import lines with same regex pattern [tests/test_imports.py:56-61]()
3. Execute each import [tests/test_imports.py:63]()
4. Collect errors with line numbers [tests/test_imports.py:65-70]()

The regex pattern captures both standard imports and multi-line from-imports [tests/test_imports.py:22]():
```python
r'^\s*(import\s+[\w.]+|from\s+[\w.]+\s+import\s+(\([\w\s,\n()]+\)|[\w\s,]+))'
```

Sources: [tests/test_imports.py:8-93]()

## CI/CD Optimization Strategies

### Path-Based Filtering

The GitHub Actions workflow employs intelligent path filtering to minimize unnecessary test runs:

```yaml
on:
  pull_request:
    paths:
      - "requirements.txt"
```

This configuration ensures tests only run when dependency changes occur [.github/workflows/github-test.yml:8-9](). Changes to notebooks, documentation, or other files bypass CI, reducing resource consumption and speeding up the development cycle.

**Rationale**: Import validation tests verify that dependencies are correctly specified in `requirements.txt`. If that file doesn't change, the import tests will produce identical results to the previous run.

### Pip Caching

The workflow uses `setup-python` action's built-in pip caching [.github/workflows/github-test.yml:26]():

```yaml
- name: Set up Python
  uses: actions/setup-python@v4
  with:
    python-version: '3.12.6'
    cache: 'pip'
```

This caches installed packages between workflow runs, reducing installation time from minutes to seconds for unchanged dependencies.

### Mock API Keys

Test environments use placeholder API keys [.github/workflows/github-test.yml:16]():

```yaml
env:
  OPENAI_API_KEY: "123"
```

This approach works because import validation doesn't make actual API calls—it only verifies that packages can be imported successfully.

Sources: [.github/workflows/github-test.yml:1-35]()

## Testing Best Practices

### For Notebook Contributors

1. **Clear All Outputs**: Before committing, clear all cell outputs to reduce file size and prevent stale results from being committed [CONTRIBUTING.md:134]()

2. **Add Cell Descriptions**: Every code cell should have a preceding markdown cell describing its purpose [CONTRIBUTING.md:131]()

3. **Run Local Tests**: Execute `pytest` locally before pushing to catch import issues early [CONTRIBUTING.md:34]()

4. **Use Fixtures**: Leverage shared fixtures from `conftest.py` rather than recreating common resources [tests/conftest.py:54-105]()

### For Script Contributors

1. **Match Notebook Structure**: Runnable scripts should implement the same technique as their corresponding notebook but in production-ready form [CONTRIBUTING.md:45]()

2. **Include Error Handling**: Scripts should handle missing dependencies gracefully with informative error messages

3. **Document Parameters**: Use argparse or similar to expose configurable parameters

4. **Test Import Patterns**: Verify that all imports follow the patterns recognized by the regex in `test_imports.py` [tests/test_imports.py:22]()

### For Framework Maintainers

1. **Update Fixtures Sparingly**: Changes to `conftest.py` fixtures affect all tests—coordinate through Discord before major modifications

2. **Extend Exclusion Carefully**: The `--exclude` mechanism should remain simple—complex filtering logic should go in individual test files

3. **Document CI Changes**: Any modifications to GitHub Actions workflows should include rationale comments

Sources: [CONTRIBUTING.md:127-144](), [tests/conftest.py:1-105]()

## Common Testing Scenarios

### Testing a New Technique Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Test specific notebook
pytest tests/test_imports.py::test_notebook_imports \
  --exclude="other_notebook1.ipynb,other_notebook2.ipynb"

# Test specific script
pytest tests/test_imports.py::test_script_imports \
  --exclude="other_script1.py,other_script2.py"
```

### Debugging Import Failures

When import tests fail, the error message includes:
- File path (notebook or script)
- Cell number (notebooks) or line number (scripts)
- The failing import statement
- The Python exception

Example error format [tests/test_imports.py:34-39]():
```
Notebook: all_rag_techniques/new_technique.ipynb, Cell: 5, Line: 2
Failed to execute import: from new_library import NewClass
Exception: ModuleNotFoundError: No module named 'new_library'
```

**Resolution Steps**:
1. Add missing package to `requirements.txt`
2. Install locally: `pip install <package>`
3. Rerun tests to verify fix
4. Commit both code changes and `requirements.txt` update

### Running CI Locally with Act

For contributors who want to test the full CI pipeline before pushing:

```bash
# Install act (GitHub Actions local runner)
# See: https://github.com/nektos/act

# Run the PR test workflow
act pull_request -W .github/workflows/github-test.yml

# Run the local test workflow
act workflow_dispatch -W .github/workflows/local-test.yml
```

The `local-test.yml` workflow is specifically designed for `act` execution [.github/workflows/local-test.yml:1-30](), using compatible container images and simplified triggers.

Sources: [tests/test_imports.py:34-39](), [.github/workflows/local-test.yml:1-30]()

## Future Testing Enhancements

### Planned Improvements

While the current testing infrastructure focuses on import validation, the framework supports future expansion:

**Potential Test Additions**:
- Output validation: Verify notebook execution produces expected results
- Performance benchmarks: Track retrieval latency and memory usage
- Integration tests: End-to-end RAG pipeline validation using fixtures from `conftest.py`
- Documentation tests: Verify README synchronization automatically
- Visual regression: Validate generated Mermaid diagrams

**Infrastructure Extensions**:
- Multiple Python version testing (currently pinned to 3.12.6)
- Dependency matrix testing (test with multiple LangChain/LlamaIndex versions)
- Scheduled test runs for dependency updates
- Code coverage reporting

The existing fixture architecture [tests/conftest.py:54-105]() provides the foundation for these enhancements—new test modules can leverage the same shared resources (LLM, embeddings, vector stores) without modification.

Sources: [tests/conftest.py:54-105](), [.github/workflows/github-test.yml:23-26]()

---

