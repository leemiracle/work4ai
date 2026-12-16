<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 8 Documentation and Learning Resources · fetched 2026-11-22 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cproject](.cproject)
- [.gitignore](.gitignore)
- [.nedfolders](.nedfolders)
- [.oppbuildspec](.oppbuildspec)
- [.oppfeatures](.oppfeatures)
- [Makefile](Makefile)
- [setenv](setenv)
- [showcases/index.rst](showcases/index.rst)
- [showcases/quic/index.rst](showcases/quic/index.rst)
- [showcases/quic/linksharing/LinkSharing.anf](showcases/quic/linksharing/LinkSharing.anf)
- [showcases/quic/linksharing/QuicLinkSharingShowcase.ned](showcases/quic/linksharing/QuicLinkSharingShowcase.ned)
- [showcases/quic/linksharing/doc/index.rst](showcases/quic/linksharing/doc/index.rst)
- [showcases/quic/linksharing/omnetpp.ini](showcases/quic/linksharing/omnetpp.ini)
- [showcases/wireless/index.rst](showcases/wireless/index.rst)
- [src/inet/common/Compat.h](src/inet/common/Compat.h)
- [src/inet/common/INETDefs.h](src/inet/common/INETDefs.h)
- [src/inet/common/precompiled_debug.h](src/inet/common/precompiled_debug.h)
- [src/inet/common/precompiled_release.h](src/inet/common/precompiled_release.h)
- [src/makefrag](src/makefrag)
- [tests/features/FeatureTest.ned](tests/features/FeatureTest.ned)
- [tests/features/featuretest](tests/features/featuretest)
- [tests/features/omnetpp.ini](tests/features/omnetpp.ini)
- [tests/fingerprint/TenBase-T1S-CSMACD.csv](tests/fingerprint/TenBase-T1S-CSMACD.csv)
- [tests/fingerprint/TenBase-T1S-HalfDuplex.csv](tests/fingerprint/TenBase-T1S-HalfDuplex.csv)
- [tests/fingerprint/TenBase-T1S-PLCA.csv](tests/fingerprint/TenBase-T1S-PLCA.csv)
- [tests/fingerprint/TenBase-T1S.csv](tests/fingerprint/TenBase-T1S.csv)
- [tests/fingerprint/eigrp.csv](tests/fingerprint/eigrp.csv)
- [tests/fingerprint/ethernet.csv](tests/fingerprint/ethernet.csv)
- [tests/fingerprint/examples-TODO.csv_off](tests/fingerprint/examples-TODO.csv_off)
- [tests/fingerprint/examples.csv](tests/fingerprint/examples.csv)
- [tests/fingerprint/examples.csv.unstable](tests/fingerprint/examples.csv.unstable)
- [tests/fingerprint/external-tcpip.csv](tests/fingerprint/external-tcpip.csv)
- [tests/fingerprint/showcases.csv](tests/fingerprint/showcases.csv)
- [tests/fingerprint/tutorials.csv](tests/fingerprint/tutorials.csv)
- [tests/fingerprint/voipstream.csv](tests/fingerprint/voipstream.csv)
- [tutorials/index.rst](tutorials/index.rst)

</details>



This page provides an overview of the development tools available in the INET Framework for simulation development, testing, and documentation. These tools are primarily implemented as Python modules that facilitate simulation management, automated testing, results analysis, and documentation generation. For information about build tools and feature management, see [Building and Extending INET](#5).

## Overview of Development Tool Architecture

The INET Framework includes a comprehensive set of Python-based development tools that help with simulation project management, testing, and analysis. These tools are organized into modules that handle different aspects of the development workflow.

```mermaid
graph TD
    subgraph "Core Utilities"
        task["Task System"]
        util["Utility Functions"]
        proj["Project Management"]
    end
    
    subgraph "Simulation Tools"
        sim["Simulation Runner"]
        config["Configuration Management"]
        build["Build System"]
    end
    
    subgraph "Testing Framework"
        fingerprint["Fingerprint Testing"]
        statistical["Statistical Testing"]
        chart["Chart Testing"]
        validation["Validation Testing"]
        unit["Unit Testing"]
        module["Module Testing"]
        packet["Packet Testing"]
    end
    
    subgraph "Documentation & Analysis"
        sphinx["Sphinx Documentation"]
        plotters["Result Plotting"]
        html["HTML Generation"]
    end
    
    subgraph "IDE & CLI"
        ide["IDE Integration"]
        repl["Python REPL"]
        cli["Command-line Tools"]
    end
    
    task --- sim
    task --- fingerprint
    task --- statistical
    task --- chart
    
    util --- task
    util --- sim
    util --- build
    
    proj --- sim
    proj --- config
    
    sim --- cli
    fingerprint --- cli
    statistical --- cli
    chart --- cli
    
    plotters --- chart
    sphinx --- html
```

Sources: [python/inet/common/task.py](), [python/inet/common/util.py](), [python/inet/simulation/project.py](), [python/inet/simulation/task.py](), [python/inet/test/fingerprint/task.py](), [python/inet/test/statistical.py](), [python/inet/test/chart.py](), [python/inet/main.py]()

## Task System

The task system provides the foundation for most development tools in INET. It defines abstractions for tasks that can be created, passed around, and executed, which enables running the same tasks multiple times.

### Task Hierarchy

```mermaid
classDiagram
    class Task {
        +name: string
        +action: string
        +run(): TaskResult
        +run_protected(): TaskResult
        +get_hash(): bytes
        +get_parameters_string(): string
    }
    
    class TaskResult {
        +task: Task
        +result: string
        +expected_result: string
        +reason: string
        +error_message: string
        +print_result()
        +get_description(): string
        +rerun(): TaskResult
    }
    
    class MultipleTasks {
        +tasks: List[Task]
        +run(): MultipleTaskResults
        +build_before_run()
    }
    
    class MultipleTaskResults {
        +results: List[TaskResult]
        +is_all_results_done(): bool
        +is_all_results_expected(): bool
        +get_summary(): string
        +filter_results(): MultipleTaskResults
    }
    
    Task --> TaskResult : produces
    MultipleTasks --> MultipleTaskResults : produces
    MultipleTasks o-- Task : contains
    MultipleTaskResults o-- TaskResult : contains
```

The task system allows running tasks synchronously or asynchronously, either as single tasks or groups of tasks. It supports multiple scheduler options including threads, processes, and SSH clusters.

Sources: [python/inet/common/task.py:325-750](), [python/inet/common/task.py:39-324]()

### Key Task Types

| Task Type | Description | Source |
|-----------|-------------|--------|
| `Task` | Base class for generic tasks | [python/inet/common/task.py:325]() |
| `SimulationTask` | Represents a simulation that can be run | [python/inet/simulation/task.py:169]() |
| `TestTask` | Base class for test tasks | [python/inet/test/task.py]() |
| `FingerprintTestTask` | Checks if simulations match fingerprints | [python/inet/test/fingerprint/task.py:78]() |
| `ChartTestTask` | Validates chart generation | [python/inet/test/chart.py:40]() |
| `StatisticalTestTask` | Validates statistical results | [python/inet/test/statistical.py:65]() |
| `UpdateTask` | Updates test data (fingerprints, charts) | [python/inet/test/task.py]() |
| `BuildTask` | Compiles simulation code | [python/inet/simulation/build.py]() |

Sources: [python/inet/common/task.py](), [python/inet/simulation/task.py](), [python/inet/test/fingerprint/task.py](), [python/inet/test/chart.py](), [python/inet/test/statistical.py]()

## Project Management

The project management tools handle simulation project configuration, building, and execution. They provide abstractions for different simulation projects, their configurations, and how to run them.

### Simulation Project Structure

```mermaid
classDiagram
    class SimulationProject {
        +name: string
        +version: string
        +folder_environment_variable: string
        +folder: string
        +ned_folders: List[string]
        +ini_file_folders: List[string]
        +python_folders: List[string]
        +get_full_path(path): string
        +get_executable(mode): string
        +get_default_args(): List[string]
        +get_simulation_configs(): List[SimulationConfig]
        +collect_ini_file_simulation_configs(ini_path): List[SimulationConfig]
    }
    
    class SimulationConfig {
        +simulation_project: SimulationProject
        +working_directory: string
        +ini_file: string
        +config: string
        +num_runs: int
        +sim_time_limit: string
        +abstract: bool
        +emulation: bool
        +matches_filter(): bool
        +get_ini_file_full_path(): string
    }
    
    SimulationProject --> SimulationConfig : contains
```

Projects are identified by their name and version, and they specify their folder structure, libraries, and executables. The `SimulationProject` class provides methods to find all available simulation configurations defined in INI files.

Sources: [python/inet/simulation/project.py:35-483](), [python/inet/simulation/config.py:21-150]()

### Project Management Functions

The following functions are available for project management:

| Function | Description |
|----------|-------------|
| `get_simulation_project(name, version)` | Returns a defined simulation project |
| `define_simulation_project(name, version, ...)` | Defines a new simulation project |
| `get_default_simulation_project()` | Returns the current default project |
| `set_default_simulation_project(project)` | Sets the default project |
| `determine_default_simulation_project(...)` | Determines the default project from context |
| `find_simulation_project_from_current_working_directory()` | Finds a project based on the current directory |

Sources: [python/inet/simulation/project.py:493-595]()

## Simulation Tools

Simulation tools are used to configure and run simulations, manage their results, and analyze output data. These tools are built on top of the task system and project management tools.

### Simulation Task Architecture

```mermaid
classDiagram
    class Task {
        +run(): TaskResult
    }
    
    class SimulationTask {
        +simulation_config: SimulationConfig
        +run_number: int
        +mode: string
        +user_interface: string
        +sim_time_limit: string
        +run(): SimulationTaskResult
        +get_parameters_string(): string
    }
    
    class MultipleSimulationTasks {
        +simulation_project: SimulationProject
        +mode: string
        +build: bool
        +run(): MultipleTaskResults
        +build_before_run()
    }
    
    class SimulationTaskResult {
        +task: SimulationTask
        +result: string
        +last_event_number: int
        +last_simulation_time: string
        +error_message: string
        +get_error_message(): string
        +get_fingerprint_trajectory(): FingerprintTrajectory
        +get_stdout_trajectory(): StdoutTrajectory
    }
    
    Task <|-- SimulationTask
    MultipleTasks <|-- MultipleSimulationTasks
    TaskResult <|-- SimulationTaskResult
    SimulationTask --> SimulationTaskResult : produces
    MultipleSimulationTasks --> SimulationTaskResult : produces
```

The simulation tools allow running simulations as tasks, either individually or in groups. They can be configured with different modes, time limits, and other parameters.

Sources: [python/inet/simulation/task.py:60-443](), [python/inet/simulation/task.py:445-609]()

### Key Simulation Functions

| Function | Description |
|----------|-------------|
| `get_simulation_tasks(...)` | Returns multiple simulation tasks matching criteria |
| `get_simulation_task(...)` | Returns a single simulation task matching criteria |
| `run_simulations(...)` | Runs simulations matching filter criteria |
| `clean_simulation_results(...)` | Cleans result folders for matching simulation configs |

Sources: [python/inet/simulation/task.py:493-634]()

## Testing Framework

The testing framework provides multiple specialized test types for validating different aspects of INET simulations. These tests help ensure the correctness of simulation models and detect regressions.

### Test Types

```mermaid
graph TD
    subgraph "Testing Framework"
        test["TestTask"]
        
        subgraph "Simulation Testing"
            simtest["SimulationTestTask"]
            speed["SpeedTestTask"]
            fingerprint["FingerprintTestTask"]
            statistical["StatisticalTestTask"]
        end
        
        subgraph "Results Testing"
            chart["ChartTestTask"]
            validation["ValidationTestTask"]
        end
        
        subgraph "Code Testing"
            unit["UnitTestTask"]
            packet["PacketTestTask"]
            module["ModuleTestTask"]
            feature["FeatureTestTask"]
        end
    end
    
    test --> simtest
    test --> chart
    test --> unit
    test --> feature
    
    simtest --> speed
    simtest --> fingerprint
    simtest --> statistical
    simtest --> validation
```

Sources: [python/inet/test/simulation.py](), [python/inet/test/fingerprint/task.py](), [python/inet/test/statistical.py](), [python/inet/test/chart.py](), [python/inet/test/validation.py](), [python/inet/test/feature.py]()

### Test Types and Their Purpose

| Test Type | Purpose | Key Functions |
|-----------|---------|---------------|
| Fingerprint Tests | Detect regressions in simulation behavior | `run_fingerprint_tests()` |
| Statistical Tests | Validate statistical properties of results | `run_statistical_tests()` |
| Chart Tests | Ensure charts are generated correctly | `run_chart_tests()` |
| Speed Tests | Monitor simulation performance | `run_speed_tests()` |
| Validation Tests | Compare results to analytical models | `run_validation_tests()` |
| Unit Tests | Test individual components | `run_unit_tests()` |
| Module Tests | Test simulation modules | `run_module_tests()` |
| Packet Tests | Test packet serialization | `run_packet_tests()` |
| Feature Tests | Test feature dependencies | `run_feature_tests()` |

Sources: [python/inet/test/all.py](), [python/inet/test/fingerprint/task.py:285-297](), [python/inet/test/statistical.py:144-156](), [python/inet/test/chart.py:135-147](), [python/inet/test/speed/task.py:46-48](), [python/inet/test/validation.py]()

### Fingerprint Testing

Fingerprint tests are a particularly important type of test in INET. They detect regressions in simulation behavior by comparing a hash (fingerprint) of the simulation state at various points.

```mermaid
sequenceDiagram
    participant User
    participant FingerprintTestTask
    participant SimulationTask
    participant FingerprintStore
    
    User->>FingerprintTestTask: run_fingerprint_tests()
    FingerprintTestTask->>FingerprintStore: get_correct_fingerprint_store()
    FingerprintStore-->>FingerprintTestTask: stored fingerprints
    FingerprintTestTask->>SimulationTask: run with fingerprint args
    SimulationTask-->>FingerprintTestTask: simulation result
    FingerprintTestTask->>FingerprintTestTask: get_calculated_fingerprint()
    FingerprintTestTask->>FingerprintTestTask: compare fingerprints
    FingerprintTestTask-->>User: test result
```

Sources: [python/inet/test/fingerprint/task.py:78-133](), [python/inet/test/fingerprint/task.py:285-297]()

## Documentation Tools

INET includes tools for generating documentation, including Sphinx configuration for building HTML and PDF documentation, and tools for generating and validating charts used in documentation.

### Documentation Generation Process

```mermaid
graph TD
    subgraph "Documentation Source"
        rst["RST Files"]
        conf["conf.py"]
        css["CSS/Theme"]
        macros["Macros"]
    end
    
    subgraph "Build Process"
        sphinx["Sphinx Builder"]
        doxy["Doxygen"]
        extensions["Sphinx Extensions"]
    end
    
    subgraph "Output"
        html["HTML Documentation"]
        pdf["PDF Documentation"]
        api["API Documentation"]
    end
    
    rst --> sphinx
    conf --> sphinx
    css --> sphinx
    macros --> sphinx
    
    sphinx --> html
    sphinx --> pdf
    doxy --> api
    extensions --> sphinx
```

Sources: [doc/src/conf.py](), [doc/src/Makefile](), [python/inet/documentation/html.py]()

### Documentation Tools

| Tool | Purpose | Key Functions |
|------|---------|---------------|
| Sphinx | Generate HTML/PDF documentation | `make html`, `make pdf` |
| Chart Testing | Validate documentation charts | `run_chart_tests()` |
| HTML Generation | Generate and upload documentation | `generate_html_documentation()` |
| Doxygen | Generate API documentation | via doxylink extension |

Sources: [doc/src/conf.py](), [doc/src/Makefile](), [python/inet/documentation/html.py](), [python/inet/test/chart.py]()

## Python Utilities and Command-line Tools

INET provides numerous Python utilities and command-line tools to aid in development tasks.

### Common Utilities

```mermaid
graph TD
    subgraph "File Operations"
        read["read_file()"]
        hash["get_file_hash()"]
        dep["read_dependency_file()"]
    end
    
    subgraph "Process Management"
        run["run_command_with_logging()"]
        keyboard["KeyboardInterruptHandler"]
    end
    
    subgraph "Logging"
        init["initialize_logging()"]
        log["Logger Classes"]
        format["ColoredLoggingFormatter"]
    end
    
    subgraph "String Handling"
        filter["matches_filter()"]
        convert["convert_to_seconds()"]
        flatten["flatten()"]
    end
```

Sources: [python/inet/common/util.py]()

### Command-line Tools

The INET framework provides command-line tools for various development tasks, implemented in the `main.py` module.

| Command | Purpose | Implementation |
|---------|---------|----------------|
| Run simulations | Execute simulations matching criteria | `run_simulations_main()` |
| Run fingerprint tests | Run fingerprint tests | `run_fingerprint_tests_main()` |
| Run chart tests | Run chart tests | `run_chart_tests_main()` |
| Run statistical tests | Run statistical tests | `run_statistical_tests_main()` |
| Run other tests | Run various other test types | `run_*_tests_main()` |
| Build project | Build the project | `build_project_main()` |
| Update fingerprints | Update stored fingerprints | `update_correct_fingerprints_main()` |
| Python REPL | Start interactive Python session | `run_repl_main()` |

Sources: [python/inet/main.py:98-190](), [python/inet/repl.py:33-54]()

### Launching the Python REPL

The Python REPL (Read-Eval-Print-Loop) provides an interactive Python shell with INET libraries pre-loaded. It can be launched with:

```
python -m inet.repl
```

This starts an IPython session with INET modules imported, auto-reload enabled, and the correct simulation project detected from the current working directory.

Sources: [python/inet/repl.py:33-54]()

## IDE Integration

INET includes integration with the Eclipse-based OMNeT++ IDE, allowing Python scripts to interact with the IDE through a Java-Python bridge using py4j.

### IDE Integration Architecture

```mermaid
graph TD
    subgraph "Python Environment"
        py["Python Script"]
        py4j["py4j Library"]
        handlers["KeyboardInterruptHandler"]
        ide_tools["IDE Integration Tools"]
    end
    
    subgraph "Java/Eclipse Environment"
        java["Java Bridge"]
        eclipse["Eclipse Platform"]
        actions["OMNeT++ IDE Actions"]
        debugger["Debugger"]
    end
    
    py --> py4j
    py4j --> java
    java --> eclipse
    eclipse --> actions
    eclipse --> debugger
    
    ide_tools --> py4j
```

Sources: [python/inet/common/ide.py]()

### IDE Integration Functions

| Function | Purpose |
|----------|---------|
| `open_editor(path_name)` | Open a file in the Eclipse editor |
| `goto_event_number(editor, event_number)` | Navigate to a specific event in a sequence chart |
| `launch_program(name, program, args, working_directory)` | Run a program in the IDE |
| `debug_program(name, program, args, working_directory)` | Debug a program in the IDE |
| `register_key_bindings()` | Register IDE key bindings in the Python REPL |

Sources: [python/inet/common/ide.py:27-70]()

## Conclusion

The INET Framework provides a comprehensive set of development tools for simulation project management, testing, documentation, and IDE integration. These tools are primarily implemented as Python modules that can be used programmatically or through command-line interfaces.

The task system provides the foundation for most of these tools, enabling consistent execution and result handling. The testing framework offers specialized test types for validating different aspects of INET simulations, while the documentation tools help generate and maintain documentation.

By leveraging these development tools, INET users can automate common development tasks, ensure simulation correctness, and maintain high-quality documentation.

---

