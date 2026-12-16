<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Test Configuration and Registry · fetched 2026-11-19 -->

# Test Configuration and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [platforms/cpus/egis_et171.repl](platforms/cpus/egis_et171.repl)
- [platforms/cpus/opentitan-earlgrey-cw310.repl](platforms/cpus/opentitan-earlgrey-cw310.repl)
- [platforms/cpus/opentitan-earlgrey.repl](platforms/cpus/opentitan-earlgrey.repl)
- [renode](renode)
- [scripts/single-node/opentitan-earlgrey.resc](scripts/single-node/opentitan-earlgrey.resc)
- [tests/nunit_tests_provider.py](tests/nunit_tests_provider.py)
- [tests/peripherals/AndesATCGPIO100.robot](tests/peripherals/AndesATCGPIO100.robot)
- [tests/peripherals/AndesATCPIT100.robot](tests/peripherals/AndesATCPIT100.robot)
- [tests/peripherals/AndesATCRTC100.robot](tests/peripherals/AndesATCRTC100.robot)
- [tests/peripherals/AndesNCEPLIC100.robot](tests/peripherals/AndesNCEPLIC100.robot)
- [tests/platforms/OpenTitan-EarlGrey.robot](tests/platforms/OpenTitan-EarlGrey.robot)
- [tests/platforms/egis_et171.robot](tests/platforms/egis_et171.robot)
- [tests/renode-keywords.robot](tests/renode-keywords.robot)
- [tests/retry_and_timeout_listener.py](tests/retry_and_timeout_listener.py)
- [tests/robot_tests_provider.py](tests/robot_tests_provider.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tests.yaml](tests/tests.yaml)
- [tests/tests_engine.py](tests/tests_engine.py)
- [tests/unit-tests/external-mmu.py](tests/unit-tests/external-mmu.py)
- [tests/unit-tests/external-mmu.robot](tests/unit-tests/external-mmu.robot)
- [tests/unit-tests/gdb/armv8.robot](tests/unit-tests/gdb/armv8.robot)
- [tests/unit-tests/gdb/gdb_reverse_execution_resd.robot](tests/unit-tests/gdb/gdb_reverse_execution_resd.robot)
- [tools/building/fetch_libraries.sh](tools/building/fetch_libraries.sh)
- [tools/common.sh](tools/common.sh)
- [tools/packaging/macos/macos_run.command](tools/packaging/macos/macos_run.command)

</details>



## Purpose and Scope

This document describes the test configuration and registry system in Renode, specifically focusing on the `tests.yaml` file structure and how tests are organized, categorized, and discovered for execution. For information about the test execution mechanics and retry handling, see [Retry and Timeout Handling](#3.2.2). For details on the Robot Framework integration that executes these tests, see [Robot Framework Integration](#3.1).

The test registry system serves as the central manifest that:
- Lists all available test files (both Robot Framework and NUnit)
- Organizes tests into sequential groups to manage port conflicts
- Categorizes heavy tests that require special handling
- Enables parallel test execution through port allocation strategies

## Test Registry File Structure

The primary test configuration file is `tests/tests.yaml`, which acts as a manifest for all test files in the Renode repository. The registry supports two test frameworks: NUnit (for C# unit tests) and Robot Framework (for integration and platform tests).

```mermaid
graph TB
    subgraph "tests.yaml Structure"
        TestsYAML["tests/tests.yaml"]
        
        subgraph "Test Types"
            NUnitProjects["NUnit Test Projects<br/>.csproj files"]
            HeavyTests["heavy_tests:<br/>Long-running tests"]
            RegularTests["Regular Robot Tests<br/>.robot files"]
            PortGroups["Port-Specific Groups<br/>port_XXXX:"]
        end
        
        TestsYAML --> NUnitProjects
        TestsYAML --> HeavyTests
        TestsYAML --> RegularTests
        TestsYAML --> PortGroups
        
        subgraph "Port Groups"
            Port3334["port_3334:<br/>GDB tests"]
            Ports3335_3336["ports_3335_3336:<br/>AXI tests"]
            Port3337["port_3337:<br/>ARM VFP GDB tests"]
            Port3338["port_3338:<br/>ARMv8 GDB tests"]
        end
        
        PortGroups --> Port3334
        PortGroups --> Ports3335_3336
        PortGroups --> Port3337
        PortGroups --> Port3338
    end
    
    subgraph "Processing"
        Parser["parse_tests_file()"]
        IncludeLoader["IncludeLoader<br/>YAML Parser"]
        TestGroupSplitter["split_tests_into_groups()"]
    end
    
    TestsYAML --> Parser
    Parser --> IncludeLoader
    IncludeLoader --> TestGroupSplitter
    
    subgraph "Output"
        TestGroups["Test Groups Dictionary<br/>group_name -> [test_suite]"]
        ParallelGroups["Parallel Groups<br/>__NONE_N__"]
        SequentialGroups["Sequential Groups<br/>Named groups"]
    end
    
    TestGroupSplitter --> TestGroups
    TestGroups --> ParallelGroups
    TestGroups --> SequentialGroups
```

Sources: [tests/tests.yaml:1-239](), [tests/tests_engine.py:201-218](), [tests/tests_engine.py:272-305]()

### NUnit Test Projects

The first section of `tests.yaml` lists NUnit test project files that contain C# unit tests:

| Project | Purpose |
|---------|---------|
| `MonitorTests.csproj` | Tests for the Monitor command system |
| `UnitTests.csproj` | Core infrastructure unit tests |
| `PeripheralsTests.csproj` | Peripheral model unit tests |
| `RenodeTests.csproj` | Top-level Renode functionality tests |
| `OptionsParserTests.csproj` | Command-line options parsing tests |

Sources: [tests/tests.yaml:1-5]()

### Heavy Tests Category

Heavy tests are long-running tests that require special handling during test execution. They are marked separately to enable different execution strategies (e.g., reduced parallelism, longer timeouts):

```yaml
heavy_tests:
  - tests/peripherals/MCAN.robot
  - tests/platforms/Zedboard.robot
  - tests/platforms/LiteX/LiteX_Linux_VexRiscv.robot
  - tests/platforms/BeagleV-StarLight.robot
  - tests/platforms/NRF52840.robot
```

Sources: [tests/tests.yaml:7-17]()

### Regular Robot Tests

The majority of the registry consists of regular Robot Framework test files, listed individually:

```yaml
- tests/platforms/zynqmp.robot
- tests/example.robot
- tests/platforms/CC2538/cc2538_cryptoprocessor.robot
- tests/unit-tests/arm-signals-unit.robot
```

These tests can execute in parallel by default, as they don't have specific port requirements.

Sources: [tests/tests.yaml:19-224]()

## Port Allocation Strategy

To enable parallel test execution while avoiding port conflicts, the test registry uses a sophisticated port grouping mechanism. Tests that require specific GDB or remote debugging ports are grouped together to run sequentially.

```mermaid
graph LR
    subgraph "Port Allocation Flow"
        DefaultPort["Default Port Allocation<br/>remote_server_port=0<br/>(auto-select)"]
        
        subgraph "Named Port Groups"
            Group3334["port_3334:<br/>tests/unit-tests/gdb/gdb.robot"]
            Group3335["ports_3335_3336:<br/>tests/platforms/verilated/axi.robot"]
            Group3337["port_3337:<br/>tests/unit-tests/gdb/ArmVfpGDB.robot"]
            Group3338["port_3338:<br/>tests/unit-tests/gdb/armv8.robot"]
        end
        
        DefaultPort --> ParallelExec["Parallel Execution<br/>Each suite gets unique port"]
        
        Group3334 --> SequentialExec["Sequential Execution<br/>Fixed port=3334"]
        Group3335 --> SequentialExec2["Sequential Execution<br/>Fixed ports 3335-3336"]
        Group3337 --> SequentialExec3["Sequential Execution<br/>Fixed port=3337"]
        Group3338 --> SequentialExec4["Sequential Execution<br/>Fixed port=3338"]
    end
    
    subgraph "Port Validation"
        Validation["verify_cli_arguments()"]
        PortCheck["Check port != remote_server_port"]
        ParallelCheck["Check jobs==1 if fixed port"]
    end
    
    SequentialExec --> Validation
    SequentialExec2 --> Validation
    SequentialExec3 --> Validation
    SequentialExec4 --> Validation
    Validation --> PortCheck
    Validation --> ParallelCheck
```

Sources: [tests/tests.yaml:226-238](), [tests/robot_tests_provider.py:167-183]()

### Port Group Rationale

Port 3333 is explicitly avoided in unit tests as noted in the registry:

```yaml
# Do not use port 3333 in unit tests
```

This is because port 3333 is commonly used as the default GDB remote debugging port, and conflicts could occur with external debugging sessions.

The port groups ensure that:
1. Tests requiring specific GDB ports run sequentially within their group
2. Tests in different port groups can run in parallel
3. Tests without port requirements can run fully in parallel

Sources: [tests/tests.yaml:226](), [tests/robot_tests_provider.py:169-171]()

## Test Discovery and Parsing

The test discovery process transforms the YAML registry into executable test suites through a multi-stage parsing pipeline.

```mermaid
graph TB
    subgraph "Test Discovery Pipeline"
        CLIArgs["Command Line Arguments<br/>--tests / positional args"]
        TestsFile["tests.yaml File"]
        
        Decision{"Test files<br/>specified?"}
        
        CLIArgs --> Decision
        Decision -->|Yes| DirectList["tests_collection = args.tests"]
        Decision -->|No| ParseYAML["parse_tests_file(tests.yaml)"]
        
        TestsFile --> ParseYAML
        
        ParseYAML --> IncludeLoader["IncludeLoader(yaml.SafeLoader)<br/>Handle !include directives"]
        
        IncludeLoader --> ProcessData["_process(data, result)<br/>Flatten nested lists"]
        
        DirectList --> SplitGroups["split_tests_into_groups()"]
        ProcessData --> SplitGroups
        
        subgraph "Group Creation"
            SplitGroups --> HandleEntry["_handle_entry(test_type, path)"]
            HandleEntry --> CheckHandler{"Handler<br/>matches?"}
            
            CheckHandler -->|".csproj"| CreateNUnit["NUnitTestSuite(path)"]
            CheckHandler -->|".robot"| CreateRobot["RobotTestSuite(path)"]
            
            CreateNUnit --> TestGroups["test_groups[group_name]"]
            CreateRobot --> TestGroups
        end
        
        subgraph "Group Types"
            TestGroups --> DictGroup["Dict Entry<br/>{group_name: [tests]}<br/>→ Sequential group"]
            TestGroups --> StringEntry["String Entry<br/>test_path<br/>→ __NONE_N__ group"]
        end
        
        DictGroup --> FinalGroups["options.tests<br/>Dict[str, List[TestSuite]]"]
        StringEntry --> FinalGroups
    end
```

Sources: [tests/tests_engine.py:221-241](), [tests/tests_engine.py:201-218](), [tests/tests_engine.py:272-305]()

### IncludeLoader for YAML Parsing

The test registry supports modular organization through the `!include` directive, implemented by the `IncludeLoader` class:

```python
class IncludeLoader(yaml.SafeLoader):
    def include(self, node):
        config = self.construct_mapping(node)
        filename = os.path.join(self._root, config['path'])
        
        # Support optional prefix for included paths
        if 'prefix' in config:
            _append_prefix(data, config['prefix'])
```

This allows test files to be organized hierarchically while maintaining a single source of truth in `tests.yaml`.

Sources: [tests/tests_engine.py:17-46]()

### Handler Registration

Test providers register themselves with the test engine to handle specific file types:

| Handler Type | Extension | Creator | Provider Module |
|--------------|-----------|---------|-----------------|
| `'robot'` | `'.robot'` | `RobotTestSuite` | `robot_tests_provider` |
| `'nunit'` | `'.csproj'` | `NUnitTestSuite` | `nunit_tests_provider` |

The registration occurs in `run_tests.py`:

```python
tests_engine.register_handler('nunit', 'csproj', 
                             nunit_tests_provider.NUnitTestSuite, 
                             nunit_tests_provider.install_cli_arguments)

tests_engine.register_handler('robot', 'robot', 
                             robot_tests_provider.RobotTestSuite, 
                             robot_tests_provider.install_cli_arguments, 
                             robot_tests_provider.verify_cli_arguments)
```

Sources: [tests/run_tests.py:40-41](), [tests/tests_engine.py:268-269]()

## Test Grouping Logic

The `split_tests_into_groups()` function transforms the parsed test list into a dictionary of test groups, where each group determines whether tests run sequentially or in parallel.

```mermaid
stateDiagram-v2
    [*] --> ProcessEntry
    
    ProcessEntry --> CheckType: Entry from tests.yaml
    
    CheckType --> DictEntry: isinstance(entry, dict)
    CheckType --> StringEntry: isinstance(entry, str)
    
    state DictEntry {
        [*] --> ExtractGroupName: entry = {group_name: [tests]}
        ExtractGroupName --> CreateGroup: group_name = list(entry.keys())[0]
        CreateGroup --> AddToGroup: test_groups[group_name] = []
        AddToGroup --> ProcessInner: For each test in entry[group_name]
        ProcessInner --> CreateSuite: handler.creator(path)
        CreateSuite --> AppendToGroup: test_groups[group_name].append(suite)
        AppendToGroup --> [*]
    }
    
    state StringEntry {
        [*] --> GenerateGroupName: entry = "path/to/test.robot"
        GenerateGroupName --> CreateAutoGroup: group_name = '__NONE_' + str(counter) + '__'
        CreateAutoGroup --> IncrementCounter: parallel_group_counter += 1
        IncrementCounter --> CreateSingleSuite: handler.creator(path)
        CreateSingleSuite --> AddAsSingleMember: test_groups[group_name] = [suite]
        AddAsSingleMember --> [*]
    }
    
    DictEntry --> ProcessEntry: Next entry
    StringEntry --> ProcessEntry: Next entry
    
    ProcessEntry --> ReturnGroups: All entries processed
    ReturnGroups --> [*]
```

Sources: [tests/tests_engine.py:272-305]()

### Group Naming Convention

The test grouping logic uses specific naming patterns:

| Group Name Pattern | Execution Mode | Purpose |
|-------------------|----------------|---------|
| Named groups (e.g., `port_3334`) | Sequential | Tests requiring specific ports run one at a time |
| `__NONE_N__` (auto-generated) | Parallel | Ungrouped tests that can run simultaneously |

The `__NONE_` prefix with double underscores indicates an automatically-generated parallel group that doesn't require sequential execution.

Sources: [tests/tests_engine.py:295]()

## Integration with Test Execution

The test groups created by the registry are consumed by the test execution engine through the `run_test_group()` function.

```mermaid
graph TB
    subgraph "Registry to Execution Flow"
        Registry["tests.yaml<br/>Test Registry"]
        
        ParsedGroups["options.tests<br/>Dict[group_name, List[TestSuite]]"]
        
        Registry --> ParsedGroups
        
        subgraph "Execution Preparation"
            PrepareArgs["prepare_args()<br/>Create (group, options) tuples"]
            ParsedGroups --> PrepareArgs
            
            PreparePhase["suite.prepare(options)<br/>For each suite"]
            PrepareArgs --> PreparePhase
        end
        
        subgraph "Parallel Execution"
            PoolMap["pool.map_async(run_test_group)<br/>or map() if jobs==1"]
            
            PreparePhase --> PoolMap
            
            RunGroup["run_test_group(args)<br/>Execute one group"]
            PoolMap --> RunGroup
            
            IterationLoop["Iteration Loop<br/>repeat N times"]
            RetryLoop["Retry Loop<br/>up to retry_count"]
            
            RunGroup --> IterationLoop
            IterationLoop --> RetryLoop
            
            SuiteRun["suite.run(options)<br/>Execute single suite"]
            RetryLoop --> SuiteRun
            
            CheckRetry["suite.should_retry_suite()"]
            SuiteRun --> CheckRetry
            CheckRetry -->|True| RetryLoop
            CheckRetry -->|False| NextSuite
        end
        
        subgraph "Result Collection"
            NextSuite["Next suite in group"]
            NextSuite --> SuiteRun
            NextSuite --> GroupResult["Return (group_failed, log_files)"]
            GroupResult --> AggregateResults["Aggregate all group results"]
        end
        
        subgraph "Cleanup"
            AggregateResults --> CleanupSuites["suite.cleanup(options)<br/>For each suite"]
            CleanupSuites --> GenerateReports["robot.rebot()<br/>Aggregate logs"]
        end
    end
```

Sources: [tests/tests_engine.py:317-377](), [tests/tests_engine.py:466-549]()

### Port Assignment During Execution

For Robot Framework tests, the port allocation determined by the registry is applied during suite execution:

**Sequential Execution (Named Groups):**
```python
# In prepare() for sequential runs
if options.jobs == 1 and not options.keep_renode_output:
    if not RobotTestSuite._is_frontend_running():
        RobotTestSuite.robot_frontend_process = self._run_remote_server(options)
        RobotTestSuite.remote_server_port = self.remote_server_port
    else:
        self.remote_server_port = RobotTestSuite.remote_server_port
```

**Parallel Execution (Automatic Port Selection):**
```python
# In run() for parallel runs
if options.jobs != 1 or options.keep_renode_output:
    RobotTestSuite.robot_frontend_process = self._run_remote_server(options)
    RobotTestSuite.remote_server_port = self.remote_server_port
```

The port is automatically selected (when `remote_server_port=0`) by having Renode write its allocated port to a temporary file that the test provider reads:

```python
renode_port_file = os.path.join(temp_dir, f'renode-{self.renode_pid}', 'robot_port')
while countdown > 0:
    try:
        with open(renode_port_file, 'r') as f:
            port_num = f.readline()
            if port_num == '':
                continue
            self.remote_server_port = int(port_num)
        break
```

Sources: [tests/robot_tests_provider.py:316-338](), [tests/robot_tests_provider.py:609-613](), [tests/robot_tests_provider.py:478-498]()

## Test Type Filtering

The test registry supports filtering by test type through the `--type` command-line argument:

```mermaid
graph LR
    subgraph "Test Type Filter Application"
        TypeArg["--type argument<br/>(default: 'all')"]
        
        HandleEntry["_handle_entry(test_type, path, result)"]
        
        TypeArg --> HandleEntry
        
        CheckMatch{"(test_type == 'all'<br/>OR<br/>handler['type'] == test_type)<br/>AND<br/>path.endswith(handler['extension'])"}
        
        HandleEntry --> CheckMatch
        
        CheckMatch -->|True| CreateSuite["handler['creator'](path)"]
        CheckMatch -->|False| Skip["Skip this test"]
        
        CreateSuite --> AddToResult["result.append(suite)"]
    end
```

Available test types:
- `'all'` (default): Execute both Robot and NUnit tests
- `'robot'`: Execute only Robot Framework tests (`.robot` files)
- `'nunit'`: Execute only NUnit tests (`.csproj` files)

Sources: [tests/tests_engine.py:274-282](), [tests/tests_engine.py:103-107]()

---

