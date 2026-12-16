<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 8 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/test_angr_gui.py](tests/test_angr_gui.py)

</details>



This document provides resources and guides for contributors to BinSync, covering testing infrastructure, release processes, and development workflows. For detailed testing framework documentation, see [Testing Framework](#8.1). For comprehensive release process information, see [Release Process](#8.2).

## Development Environment Setup

BinSync development requires a multi-decompiler environment for comprehensive testing and validation. The codebase supports development across multiple reverse engineering platforms through its plugin architecture.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_ENV["Developer Workstation"]
        PYTHON["Python 3.8+"]
        GIT["Git Repository"]
        VENV["Virtual Environment"]
    end
    
    subgraph "Testing Infrastructure"
        PYTEST["pytest Framework"]
        QTBOT["pytestqt.QtBot"]
        TEMP_DIRS["tempfile.TemporaryDirectory"]
        TEST_BINS["tests/binaries/"]
    end
    
    subgraph "Decompiler Instances"
        IDA_TEST["IDA Pro Testing"]
        BN_TEST["Binary Ninja Testing"]
        ANGR_TEST["angr-management Testing"]
        GHIDRA_TEST["Ghidra Testing"]
    end
    
    subgraph "CI/CD Pipeline"
        GH_ACTIONS["GitHub Actions"]
        RELEASE_WF["release.yml"]
        PYPI_PUB["PyPI Publishing"]
        GH_RELEASE["GitHub Releases"]
    end
    
    DEV_ENV --> PYTHON
    DEV_ENV --> GIT
    DEV_ENV --> VENV
    
    PYTHON --> PYTEST
    PYTEST --> QTBOT
    PYTEST --> TEMP_DIRS
    PYTEST --> TEST_BINS
    
    QTBOT --> IDA_TEST
    QTBOT --> BN_TEST
    QTBOT --> ANGR_TEST
    QTBOT --> GHIDRA_TEST
    
    GIT --> GH_ACTIONS
    GH_ACTIONS --> RELEASE_WF
    RELEASE_WF --> PYPI_PUB
    RELEASE_WF --> GH_RELEASE
```

Sources: [tests/test_angr_gui.py:1-28](), [.github/workflows/release.yml:1-41]()

## Testing Infrastructure Overview

BinSync employs a comprehensive testing strategy centered around GUI integration testing using QtBot for validating cross-decompiler synchronization scenarios.

### GUI Testing Architecture

```mermaid
graph TD
    subgraph "Test Classes"
        TEST_CLASS["TestBinsyncGUI"]
        QT_FIXTURE["run_around_tests fixture"]
        QAPP["QApplication instance"]
    end
    
    subgraph "Test Scenarios"
        FUNC_RENAME["test_function_rename"]
        STACK_VAR["test_stack_variable_rename"]
        MULTI_USER["Multi-user Sync Tests"]
    end
    
    subgraph "Test Utilities"
        START_AM["start_am_gui()"]
        GET_PLUGIN["get_binsync_am_plugin()"]
        CONFIG_CONNECT["configure_and_connect()"]
        CLICK_SYNC["click_sync_menu()"]
        RENAME_FUNC["rename_function()"]
        RENAME_VAR["rename_stack_variable()"]
    end
    
    subgraph "Test Infrastructure"
        QTBOT_PARAM["qtbot: QtBot parameter"]
        TEMP_DIR["tempfile.TemporaryDirectory"]
        MAIN_WIN["angrmanagement.MainWindow"]
        BS_PLUGIN["BinsyncPlugin instance"]
    end
    
    subgraph "Assertion Patterns"
        SYNC_STATUS["SyncControlStatus.CONNECTED_NO_REMOTE"]
        TABLE_UPDATES["control_panel table validation"]
        ARTIFACT_SYNC["Cross-user artifact verification"]
    end
    
    TEST_CLASS --> QT_FIXTURE
    QT_FIXTURE --> QAPP
    
    TEST_CLASS --> FUNC_RENAME
    TEST_CLASS --> STACK_VAR
    FUNC_RENAME --> MULTI_USER
    STACK_VAR --> MULTI_USER
    
    FUNC_RENAME --> START_AM
    FUNC_RENAME --> GET_PLUGIN
    FUNC_RENAME --> CONFIG_CONNECT
    FUNC_RENAME --> CLICK_SYNC
    FUNC_RENAME --> RENAME_FUNC
    
    STACK_VAR --> START_AM
    STACK_VAR --> GET_PLUGIN
    STACK_VAR --> CONFIG_CONNECT
    STACK_VAR --> CLICK_SYNC
    STACK_VAR --> RENAME_VAR
    
    START_AM --> QTBOT_PARAM
    START_AM --> TEMP_DIR
    START_AM --> MAIN_WIN
    GET_PLUGIN --> BS_PLUGIN
    
    CONFIG_CONNECT --> SYNC_STATUS
    CLICK_SYNC --> TABLE_UPDATES
    RENAME_FUNC --> ARTIFACT_SYNC
    RENAME_VAR --> ARTIFACT_SYNC
```

Sources: [tests/test_angr_gui.py:157-172](), [tests/test_angr_gui.py:173-280](), [tests/test_angr_gui.py:281-401]()

### Test Execution Patterns

The testing framework implements specific patterns for multi-user synchronization validation:

| Test Component | Implementation | Purpose |
|----------------|----------------|---------|
| `qWait()` | [tests/test_angr_gui.py:37-40]() | Custom Qt event processing with timeout |
| `BINSYNC_RELOAD_TIME` | [tests/test_angr_gui.py:30]() | Synchronization polling interval (10000ms) |
| `get_timestamp()` | [tests/test_angr_gui.py:33-34]() | UTC timestamp generation for test logging |
| `closeShim()` | [tests/test_angr_gui.py:42-43]() | Event handler to prevent window closure during tests |

Sources: [tests/test_angr_gui.py:30-50]()

### Multi-User Test Workflow

```mermaid
sequenceDiagram
    participant TF as "Test Framework"
    participant U1 as "User1 (angr-management)"
    participant REPO as "Git Repository"
    participant U2 as "User2 (angr-management)"
    
    TF->>U1: "start_am_gui(binpath, app)"
    TF->>U1: "get_binsync_am_plugin(main)"
    TF->>U1: "configure_and_connect(qtbot, plugin, sync_dir, user_1, init=True)"
    
    U1->>U1: "rename_function(qtbot, main, func, new_name)"
    U1->>REPO: "Commit artifact changes"
    
    TF->>TF: "Validate table updates with polling loop"
    TF->>U1: "Stop worker routines and close"
    TF->>TF: "Remove .git/binsync.lock"
    
    TF->>U2: "start_am_gui(binpath, app)"
    TF->>U2: "get_binsync_am_plugin(main)"
    TF->>U2: "configure_and_connect(qtbot, plugin, sync_dir, user_2, init=False)"
    
    REPO->>U2: "Pull changes from user1 branch"
    TF->>U2: "click_sync_menu(qtbot, control_panel._func_table)"
    U2->>U2: "Apply synchronized artifacts"
    
    TF->>TF: "Assert func.name == new_function_name"
    TF->>U2: "Stop worker routines and close"
```

Sources: [tests/test_angr_gui.py:173-280](), [tests/test_angr_gui.py:281-401]()

## Release Process Overview

BinSync uses GitHub Actions for automated releases triggered by version tags, with dual publishing to PyPI and GitHub Releases.

### Release Workflow Components

```mermaid
graph LR
    subgraph "Trigger Events"
        TAG_PUSH["git push tag v**"]
        VERSION_TAG["Version Tag Pattern"]
    end
    
    subgraph "GitHub Actions Jobs"
        GH_RELEASE_JOB["release-github job"]
        PYPI_RELEASE_JOB["release-pypi job"]
    end
    
    subgraph "GitHub Release Steps"
        CHECKOUT_GH["actions/checkout@v2"]
        CREATE_RELEASE["ncipollo/release-action@v1"]
        RELEASE_NOTES["generateReleaseNotes: true"]
    end
    
    subgraph "PyPI Release Steps"
        CHECKOUT_PYPI["actions/checkout@v2"]
        SETUP_PYTHON["actions/setup-python@v2"]
        INSTALL_BUILD["pip install build"]
        BUILD_DISTS["python -m build"]
        PYPI_PUBLISH["pypa/gh-action-pypi-publish"]
    end
    
    subgraph "Secrets and Configuration"
        PYPI_TOKEN["secrets.PYPI_API_TOKEN"]
        PYTHON_VERSION["Python 3.10"]
        UBUNTU_RUNNER["ubuntu-latest"]
    end
    
    TAG_PUSH --> VERSION_TAG
    VERSION_TAG --> GH_RELEASE_JOB
    VERSION_TAG --> PYPI_RELEASE_JOB
    
    GH_RELEASE_JOB --> CHECKOUT_GH
    CHECKOUT_GH --> CREATE_RELEASE
    CREATE_RELEASE --> RELEASE_NOTES
    
    PYPI_RELEASE_JOB --> CHECKOUT_PYPI
    CHECKOUT_PYPI --> SETUP_PYTHON
    SETUP_PYTHON --> INSTALL_BUILD
    INSTALL_BUILD --> BUILD_DISTS
    BUILD_DISTS --> PYPI_PUBLISH
    
    SETUP_PYTHON --> PYTHON_VERSION
    PYPI_PUBLISH --> PYPI_TOKEN
    GH_RELEASE_JOB --> UBUNTU_RUNNER
    PYPI_RELEASE_JOB --> UBUNTU_RUNNER
```

Sources: [.github/workflows/release.yml:1-41]()

### Release Configuration Details

| Component | Configuration | File Reference |
|-----------|---------------|----------------|
| Trigger Pattern | `tags: - "v**"` | [.github/workflows/release.yml:4-6]() |
| Python Version | `python-version: '3.10'` | [.github/workflows/release.yml:31]() |
| Build Tool | `pip install build` | [.github/workflows/release.yml:33]() |
| Build Command | `python -m build` | [.github/workflows/release.yml:35]() |
| PyPI Authentication | `user: __token__` | [.github/workflows/release.yml:39]() |
| Release Notes | `generateReleaseNotes: true` | [.github/workflows/release.yml:20]() |

Sources: [.github/workflows/release.yml:22-41]()

## Testing Patterns and Utilities

### Context Menu Testing

The testing framework provides utilities for simulating user interactions with Qt context menus:

```mermaid
graph TB
    subgraph "Context Menu Testing Flow"
        CONTEXT_EVENT["QContextMenuEvent creation"]
        MENU_FILTER["QApplication.topLevelWidgets() filter"]
        MENU_VALIDATION["Menu objectName validation"]
        ACTION_TRIGGER["sync_action.trigger()"]
        MENU_CLOSE["context_menu.close()"]
    end
    
    subgraph "Function Parameters"
        QTBOT_PARAM["qtbot: QtBot"]
        TABLE_PARAM["table widget"]
        OBJ_NAME["obj_name string"]
    end
    
    subgraph "Target Elements"
        FUNC_TABLE["control_panel._func_table.table"]
        CONTEXT_MENU["binsync_function_table_context_menu"]
        SYNC_ACTION["Sync menu action"]
    end
    
    QTBOT_PARAM --> CONTEXT_EVENT
    TABLE_PARAM --> CONTEXT_EVENT
    OBJ_NAME --> MENU_FILTER
    
    CONTEXT_EVENT --> MENU_FILTER
    MENU_FILTER --> MENU_VALIDATION
    MENU_VALIDATION --> ACTION_TRIGGER
    ACTION_TRIGGER --> MENU_CLOSE
    
    FUNC_TABLE --> TABLE_PARAM
    CONTEXT_MENU --> OBJ_NAME
    SYNC_ACTION --> ACTION_TRIGGER
```

Sources: [tests/test_angr_gui.py:84-98]()

### Artifact Validation Patterns

Testing includes comprehensive validation of synchronized artifacts across decompiler instances:

| Validation Type | Implementation | Test Location |
|-----------------|----------------|---------------|
| Function Name Sync | `assert func.name == new_function_name` | [tests/test_angr_gui.py:267]() |
| Table Data Validation | `control_panel._func_table.table.model.row_data` | [tests/test_angr_gui.py:208]() |
| Activity Tracking | `control_panel._activity_table.table.model.row_data` | [tests/test_angr_gui.py:210]() |
| Stack Variable Sync | `get_stack_variable(main, func, var_offset)` | [tests/test_angr_gui.py:387]() |
| Connection Status | `SyncControlStatus.CONNECTED_NO_REMOTE` | [tests/test_angr_gui.py:81]() |

Sources: [tests/test_angr_gui.py:200-280](), [tests/test_angr_gui.py:380-395]()

---

