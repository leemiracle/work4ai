<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 6 Testing and Validation · fetched 2026-11-22 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/inet/__init__.py](python/inet/__init__.py)
- [python/inet/cffi/__init__.py](python/inet/cffi/__init__.py)
- [python/inet/cffi/event.py](python/inet/cffi/event.py)
- [python/inet/cffi/inprocess.py](python/inet/cffi/inprocess.py)
- [python/inet/cffi/libinet.py](python/inet/cffi/libinet.py)
- [python/inet/common/__init__.py](python/inet/common/__init__.py)
- [python/inet/common/cluster.py](python/inet/common/cluster.py)
- [python/inet/common/compile.py](python/inet/common/compile.py)
- [python/inet/common/github.py](python/inet/common/github.py)
- [python/inet/common/ide.py](python/inet/common/ide.py)
- [python/inet/common/summary.py](python/inet/common/summary.py)
- [python/inet/common/task.py](python/inet/common/task.py)
- [python/inet/common/util.py](python/inet/common/util.py)
- [python/inet/documentation/__init__.py](python/inet/documentation/__init__.py)
- [python/inet/documentation/chart.py](python/inet/documentation/chart.py)
- [python/inet/documentation/html.py](python/inet/documentation/html.py)
- [python/inet/documentation/ned.py](python/inet/documentation/ned.py)
- [python/inet/main.py](python/inet/main.py)
- [python/inet/project/__init__.py](python/inet/project/__init__.py)
- [python/inet/project/omnetpp.py](python/inet/project/omnetpp.py)
- [python/inet/repl.py](python/inet/repl.py)
- [python/inet/scave/__init__.py](python/inet/scave/__init__.py)
- [python/inet/scave/plot.py](python/inet/scave/plot.py)
- [python/inet/simulation/__init__.py](python/inet/simulation/__init__.py)
- [python/inet/simulation/build.py](python/inet/simulation/build.py)
- [python/inet/simulation/compare.py](python/inet/simulation/compare.py)
- [python/inet/simulation/config.py](python/inet/simulation/config.py)
- [python/inet/simulation/optimize.py](python/inet/simulation/optimize.py)
- [python/inet/simulation/project.py](python/inet/simulation/project.py)
- [python/inet/simulation/subprocess.py](python/inet/simulation/subprocess.py)
- [python/inet/simulation/task.py](python/inet/simulation/task.py)
- [python/inet/test/__init__.py](python/inet/test/__init__.py)
- [python/inet/test/all.py](python/inet/test/all.py)
- [python/inet/test/chart.py](python/inet/test/chart.py)
- [python/inet/test/feature.py](python/inet/test/feature.py)
- [python/inet/test/fingerprint/__init__.py](python/inet/test/fingerprint/__init__.py)
- [python/inet/test/fingerprint/old.py](python/inet/test/fingerprint/old.py)
- [python/inet/test/fingerprint/store.py](python/inet/test/fingerprint/store.py)
- [python/inet/test/fingerprint/task.py](python/inet/test/fingerprint/task.py)
- [python/inet/test/opp.py](python/inet/test/opp.py)
- [python/inet/test/sanitizer.py](python/inet/test/sanitizer.py)
- [python/inet/test/self.py](python/inet/test/self.py)
- [python/inet/test/simulation.py](python/inet/test/simulation.py)
- [python/inet/test/smoke.py](python/inet/test/smoke.py)
- [python/inet/test/speed/__init__.py](python/inet/test/speed/__init__.py)
- [python/inet/test/speed/store.py](python/inet/test/speed/store.py)
- [python/inet/test/speed/task.py](python/inet/test/speed/task.py)
- [python/inet/test/statistical.py](python/inet/test/statistical.py)
- [python/inet/test/validation.py](python/inet/test/validation.py)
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



This page describes INET's comprehensive testing infrastructure, which ensures code quality through automated regression detection, result validation, and performance monitoring. The testing system comprises multiple test types (fingerprint, statistical, chart, speed, validation, smoke, feature, and unit tests) organized in CSV files and executed through a Python-based task framework.

For information about building INET with different feature combinations, see the Feature Management System (page 6.1). For details on simulation execution itself, see Simulation Execution and Analysis Pipeline (Diagram 5 in the high-level overview).

## Test Suite Organization

INET's test scenarios are defined in CSV files that specify simulation parameters and expected results. The largest test suites are:

- **examples.csv** - 500+ test scenarios from `/examples` directory
- **showcases.csv** - TSN, wireless, mobility, and visualization demonstrations  
- **tutorials.csv** - step-by-step tutorial configurations
- **voipstream.csv** - VoIP codec validation tests
- **eigrp.csv** - EIGRP routing protocol tests
- **ethernet.csv** - Ethernet MAC variant tests

Each CSV row defines a test with the following structure:

[tests/fingerprint/examples.csv:1-4]()

```csv
working directory, command line arguments, simulation time limit, fingerprint, expected result, tags
/examples/adhoc/hostautoconf/, -f omnetpp.ini -c General -r 0, 100s, 87cf-952a/tplx;..., PASS, wireless adhoc Ipv4
```

The CSV format includes:
- **Working directory** - relative path from project root
- **Command line arguments** - INI file, config section, run number
- **Simulation time limit** - maximum simulated time
- **Fingerprint** - expected hash for each ingredient set (tplx, ~tNl, ~tND, tyf)
- **Expected result** - PASS, FAIL, ERROR, SKIP
- **Tags** - categories for filtering (wireless, Ipv4, EthernetMac, etc.)

### CSV Processing Architecture

```mermaid
graph TB
    subgraph "Test_Definition_Files"
        ExamplesCSV["tests/fingerprint/examples.csv<br/>464.59 importance<br/>500+ test cases"]
        ShowcasesCSV["tests/fingerprint/showcases.csv<br/>197.65 importance<br/>TSN/Wireless demos"]
        TutorialsCSV["tests/fingerprint/tutorials.csv<br/>52.91 importance"]
        OtherCSV["voipstream.csv<br/>eigrp.csv<br/>ethernet.csv"]
    end
    
    subgraph "Python_Test_Framework"
        CSVReader["read_csv_test_file()<br/>FingerprintStore class<br/>inet/test/fingerprint/store.py"]
        TaskFactory["get_fingerprint_test_tasks()<br/>inet/test/fingerprint/task.py<br/>Returns MultipleFingerprintTestTasks"]
        FilterEngine["matches_filter()<br/>working_directory_filter<br/>config_filter<br/>run_number_filter<br/>tag_filter"]
    end
    
    subgraph "Task_Objects"
        TestTask["FingerprintTestTask<br/>ingredients, fingerprint<br/>sim_time_limit, test_result"]
        SimTask["SimulationTask<br/>simulation_config<br/>run_number, mode<br/>user_interface"]
        SimConfig["SimulationConfig<br/>simulation_project<br/>working_directory<br/>ini_file, config"]
    end
    
    subgraph "Execution"
        Scheduler["MultipleTasks.run()<br/>scheduler: thread/process/cluster<br/>TaskProgress tracking"]
        Runner["run_task_in_environment()<br/>SubprocessRunner / InProcessRunner"]
    end
    
    ExamplesCSV --> CSVReader
    ShowcasesCSV --> CSVReader
    TutorialsCSV --> CSVReader
    OtherCSV --> CSVReader
    
    CSVReader --> TaskFactory
    TaskFactory --> FilterEngine
    FilterEngine --> TestTask
    
    TestTask --> SimTask
    SimTask --> SimConfig
    
    TestTask --> Scheduler
    Scheduler --> Runner
```

Sources: [tests/fingerprint/examples.csv:1-10](), [tests/fingerprint/showcases.csv:1-10](), [python/inet/test/fingerprint/store.py](), [python/inet/test/fingerprint/task.py:159-172](), [python/inet/common/task.py:150-400]()

The `read_csv_test_file()` function in [python/inet/test/fingerprint/store.py]() parses CSV files and returns a list of dictionaries with test parameters. The `get_fingerprint_test_tasks()` function in [python/inet/test/fingerprint/task.py:159-172]() instantiates `FingerprintTestTask` objects that encapsulate both simulation execution and fingerprint validation logic.

## Fingerprint Testing

Fingerprint testing is INET's primary regression detection mechanism. It computes a hash of the simulation's event trajectory and compares it against stored expected values. Any change in simulation behavior causes a fingerprint mismatch.

### Fingerprint Ingredients

INET extends OMNeT++'s standard fingerprint ingredients (t, p, l, x) with custom ingredients that capture additional simulation state:

[python/inet/test/fingerprint/task.py:21-35]()

```python
all_fingerprint_ingredients = ["tplx", "~tNl", "~tND", "tyf"]
all_fingerprint_ingredients_append_args = {
    "~tNl": {},
    "~tND": {"--**.checksumMode=\"computed\"",
             "--**.crcMode=\"computed\"",
             "--**.fcsMode=\"computed\""},
    "tyf" : {"--cmdenv-fake-gui=true",
             "--cmdenv-fake-gui-before-event-probability=0.1",
             ...}}
```

**Ingredient Meanings:**
- **tplx** - OMNeT++ standard: (t)ime, (p)acket data, (l)ength, e(x)tra data
- **~tNl** - INET network layer: includes computed checksums in "declarative" mode
- **~tND** - INET network layer with forced checksum computation
- **tyf** - INET with fake GUI events to test animation/visualization code paths

The tilde (~) prefix indicates use of `inet::FingerprintCalculator` instead of OMNeT++'s default calculator.

### Fingerprint Computation Flow

```mermaid
graph TB
    subgraph "Test_Task_Execution"
        FPTestTask["FingerprintTestTask<br/>self.ingredients='~tNl'<br/>self.fingerprint='87cf-952a'<br/>self.simulation_task"]
        AppendArgs["get_ingredients_append_args()<br/>Returns list of --cmdenv flags"]
        SimTask["SimulationTask.run()<br/>Spawns opp_run process<br/>with --fingerprint-calculator-class"]
    end
    
    subgraph "Simulation_Runtime"
        FPCalc["inet::FingerprintCalculator<br/>src/inet/common/FingerprintCalculator.cc<br/>addEvent() per event"]
        EventLoop["cSimulation::executeEvent()<br/>scheduleAt, send, deliver"]
        Ingredients["Ingredient collection:<br/>~: checksumMode<br/>U: updateDescriptor<br/>N: networkNode<br/>I: interfaceEntry<br/>D: packetData"]
        HashFunc["fingerprint.addUInt32()<br/>SHA1 accumulator"]
    end
    
    subgraph "Output_Validation"
        StdOut["SimulationTaskResult.subprocess_result.stdout<br/>'Fingerprint: 87cf-952a/~tNl'"]
        EventLogFile["results/config-#0.elog<br/>Event #N f hash/ingredients"]
        ParseFP["re.search() regex parsing<br/>Extract calculated fingerprint"]
        Compare["FingerprintTestTask.check_simulation_task_result()<br/>expected vs calculated"]
        Result["FingerprintTestTaskResult<br/>self.fingerprint_mismatch bool<br/>self.result PASS/FAIL"]
    end
    
    FPTestTask --> AppendArgs
    AppendArgs --> SimTask
    SimTask --> FPCalc
    
    FPCalc --> EventLoop
    EventLoop --> Ingredients
    Ingredients --> HashFunc
    
    HashFunc --> StdOut
    HashFunc --> EventLogFile
    
    StdOut --> ParseFP
    ParseFP --> Compare
    Compare --> Result
```

Sources: [python/inet/test/fingerprint/task.py:79-107](), [python/inet/test/fingerprint/task.py:21-40](), [python/inet/simulation/task.py:60-150](), [python/inet/simulation/task.py:172-295]()

The fingerprint is computed incrementally after each event and printed to stdout. The test task parses the output and compares against the expected value:

[python/inet/test/fingerprint/task.py:42-56]()

The `FingerprintTestTaskResult` class stores both expected and calculated fingerprints, enabling detailed failure analysis.

### Fingerprint Store Management

Expected fingerprints are stored in `fingerprint.json` at the project root:

```mermaid
graph LR
    subgraph "Baseline Storage"
        StoreFile["fingerprint.json<br/>FingerprintStore"]
        StoreData["JSON structure:<br/>{hash: {ingredients: fingerprint}}"]
    end
    
    subgraph "Store Operations"
        Load["load()<br/>Read from file"]
        Lookup["lookup_fingerprint()<br/>Get expected value"]
        Update["update_fingerprint()<br/>Store new value"]
        Save["save()<br/>Write to file"]
    end
    
    subgraph "Hash Computation"
        TaskHash["Task.get_hash()<br/>SHA256 of:<br/>- project binary hash<br/>- config hash<br/>- run number<br/>- sim_time_limit"]
    end
    
    StoreFile --> Load
    Load --> StoreData
    StoreData --> Lookup
    Lookup --> Update
    Update --> Save
    Save --> StoreFile
    
    TaskHash --> Lookup
    TaskHash --> Update
    
    style StoreFile fill:#f9f9f9
    style Lookup fill:#e8f4f8
    style Update fill:#fff4e6
```

Sources: [python/inet/test/fingerprint/store.py:1-150](), [python/inet/simulation/task.py:276-295]()

The store uses task hashes as keys to enable precise matching of test configurations. When test parameters change, a new hash is generated, requiring a new baseline entry.

### Running Fingerprint Tests

```python
# Run all fingerprint tests
from inet.test.fingerprint import *
run_fingerprint_tests()

# Run filtered tests
run_fingerprint_tests(
    working_directory_filter="examples/adhoc",
    ingredients_list=["tplx", "~tNl"],
    config_filter="General"
)

# Update fingerprints after intentional code changes
update_fingerprints(working_directory_filter="examples/adhoc")
```

The Python API is defined in [python/inet/test/fingerprint/__init__.py]() and wraps the task-based execution system.

Sources: [python/inet/test/fingerprint/__init__.py](), [python/inet/test/fingerprint/task.py:103-200]()

## Statistical Testing

Statistical tests compare scalar simulation results against baseline files stored in a separate repository. This validates that simulation statistics remain consistent across code changes.

### Statistical Test Architecture

```mermaid
graph TB
    subgraph "Test_Execution"
        StatTestTask["StatisticalTestTask<br/>self.simulation_task<br/>get_result_file_name()"]
        RunSim["SimulationTask.run()<br/>append_args includes<br/>--output-scalar-precision=17"]
        ProcessResults["run_command_with_logging()<br/>opp_scavetool x --type sth<br/>_remove_attr_lines()"]
    end
    
    subgraph "Result_Files"
        CurrentSCA["working_directory/results/<br/>ini_file-config-#run.sca<br/>Current simulation output"]
        BaselineSCA["simulation_project.statistics_folder/<br/>working_directory/ini_file-config-#run.sca"]
    end
    
    subgraph "Comparison"
        ReadCurrent["_read_scalar_result_file()<br/>read_result_files() from omnetpp.scave<br/>get_scalars() returns DataFrame"]
        ReadBaseline["_read_scalar_result_file()<br/>columns: experiment, measurement,<br/>replication, module, name, value"]
        Merge["stored_df.merge(current_df)<br/>how='outer'<br/>suffixes=('_stored', '_current')"]
        CalcError["_unbounded_relative_error()<br/>2.0 * math.atanh(e/2.0)<br/>lambda row applied to df"]
        Filter["matches_filter()<br/>result_name_filter<br/>result_module_filter<br/>full_match bool"]
    end
    
    subgraph "Output"
        DiffFile["scalar_result_diff_file_name<br/>subprocess.call(['diff', ...])"]
        CSVFile["scalar_result_csv_file_name<br/>sorted_df.to_csv()"]
        Result["SimulationTestTaskResult<br/>self.result PASS/FAIL<br/>self.reason with max error row"]
    end
    
    StatTestTask --> RunSim
    RunSim --> CurrentSCA
    RunSim --> ProcessResults
    ProcessResults --> ReadCurrent
    
    BaselineSCA --> ReadBaseline
    
    ReadCurrent --> Merge
    ReadBaseline --> Merge
    Merge --> CalcError
    CalcError --> Filter
    
    Filter --> DiffFile
    Filter --> CSVFile
    Filter --> Result
```

Sources: [python/inet/test/statistical.py:86-154](), [python/inet/test/statistical.py:35-39](), [python/inet/test/statistical.py:46-59](), [python/inet/test/statistical.py:26-33]()

### Result Comparison Methods

The statistical test system uses specialized error metrics for comparing floating-point results:

[python/inet/test/statistical.py:46-59]()

```python
def _symmetric_relative_error(old, new):
    denom = abs(old) + abs(new)
    if denom == 0:
        return 0.0
    return 2 * (new - old) / denom

def _unbounded_relative_error(old, new):
    e = _symmetric_relative_error(old, new)
    if e >= 2:
        return float("inf")
    if e <= -2:
        return float("-inf")
    return 2.0 * math.atanh(e / 2.0)
```

The unbounded relative error function maps the symmetric error through `atanh`, producing infinite values for large discrepancies, which makes sorting and identifying the worst mismatches straightforward.

### Statistical Test Workflow

1. **Run simulation** with high-precision scalar recording:
   [python/inet/test/statistical.py:26-33]()
   ```python
   _append_args = [
       "--output-scalar-precision=17",
       "--output-vector-precision=17",
       "--**.param-recording=false"
   ]
   ```

2. **Export statistics** from vector files to scalar format using `opp_scavetool`:
   [python/inet/test/statistical.py:104-111]()

3. **Compare DataFrames** by merging on key columns and computing relative errors:
   [python/inet/test/statistical.py:128-147]()

4. **Generate reports** showing differences sorted by error magnitude:
   - `.diff` file with line-by-line comparison
   - `.csv` file with computed relative errors
   - Test result with worst mismatch details

Sources: [python/inet/test/statistical.py:86-154]()

### Statistics Repository

Baseline statistical results are stored in a separate Git repository at `https://github.com/inet-framework/statistics`. This keeps the main INET repository size manageable while preserving full result history.

[python/inet/simulation/project.py:182]()

The `statistics_folder` attribute in `SimulationProject` specifies the path to this repository clone.

## Chart Testing

Chart tests validate visualization output by comparing generated PNG images against stored baselines. This ensures that analysis charts remain consistent as the codebase evolves.

### Chart Test Process

```mermaid
graph TB
    subgraph "Analysis_Files"
        ANFFile["*.anf file<br/>XML chart definitions<br/>Python data scripts"]
        ChartDef["chart.properties dict<br/>chart.id<br/>image_export_filename<br/>chart.collect_charts()"]
    end
    
    subgraph "Chart_Generation"
        LoadANF["omnetpp.scave.analysis.load_anf_file()<br/>Returns Analysis object"]
        Workspace["omnetpp.scave.analysis.Workspace<br/>get_workspace_path()"]
        ExportImage["analysis.export_image(chart)<br/>format='png', dpi=150<br/>target_folder=media_folder"]
        NewPNG["folder/image_export_filename-new.png"]
    end
    
    subgraph "Baseline_Comparison"
        OldPNG["folder/image_export_filename.png<br/>Baseline from media repo"]
        ReadImages["matplotlib.image.imread(file_name)<br/>Returns numpy.ndarray"]
        Pad["pad_to_size_centered(img, h, w)<br/>np.pad() with zeros"]
        ComputeMetric["sewar_rmse(old_image, new_image)<br/>numpy.sqrt(numpy.mean((a-b)**2))"]
        GenerateDiff["matplotlib.image.imsave(diff_file_name)<br/>numpy.abs(new_image - old_image)"]
    end
    
    subgraph "Result"
        Metric["metric value float<br/>0.0 = identical"]
        TestResult["TestTaskResult<br/>self.result PASS/FAIL<br/>self.reason with metric"]
    end
    
    ANFFile --> LoadANF
    LoadANF --> ChartDef
    ChartDef --> ExportImage
    Workspace --> ExportImage
    ExportImage --> NewPNG
    
    NewPNG --> ReadImages
    OldPNG --> ReadImages
    ReadImages --> Pad
    Pad --> ComputeMetric
    ComputeMetric --> GenerateDiff
    
    ComputeMetric --> Metric
    Metric --> TestResult
```

Sources: [python/inet/test/chart.py:62-111](), [python/inet/test/chart.py:30-60](), [python/inet/test/chart.py:76-111]()

### Image Comparison Implementation

Chart testing uses a custom RMSE (Root Mean Square Error) implementation to handle images of different sizes:

[python/inet/test/chart.py:30-60]()

```python
def sewar_rmse(a, b):
    assert a.shape == b.shape
    if len(a.shape) == 2:
        a = a[:,:,numpy.newaxis]
        b = b[:,:,numpy.newaxis]
    a = a.astype(numpy.float64)
    b = b.astype(numpy.float64)
    return numpy.sqrt(numpy.mean((a-b)**2))

def pad_to_size_centered(img, height, width):
    """Pad image to (height, width) centered."""
    h, w = img.shape[:2]
    top = (height - h) // 2
    bottom = height - h - top
    left = (width - w) // 2
    right = width - w - left
    return np.pad(img, ((top, bottom), (left, right), (0, 0)))
```

Images are padded with zeros to match dimensions before computing RMSE. A difference image is saved for visual inspection when tests fail.

### Chart Test Task Structure

[python/inet/test/chart.py:62-111]()

The `ChartTestTask` class:
1. Loads the `.anf` analysis file
2. Finds the chart by ID
3. Exports to PNG using matplotlib
4. Compares against baseline
5. Returns PASS/FAIL with metric

Chart tests require running simulations first to generate result files. The `MultipleChartTestTasks` class coordinates this:

[python/inet/test/chart.py:116-130]()

Sources: [python/inet/test/chart.py:62-155]()

### Media Repository

Baseline chart images are stored at `https://github.com/inet-framework/media` in PNG format. The repository structure mirrors the INET source tree:

```
media/
├── showcases/
│   ├── tsn/
│   │   ├── gatescheduling/
│   │   │   └── chart-eager-schedule.png
│   └── wireless/
│       └── aggregation/
│           └── chart-throughput.png
```

[python/inet/simulation/project.py:181]()

## Speed Testing

Speed tests measure simulation performance by counting CPU instructions executed. This enables detection of performance regressions independent of hardware variations.

### Speed Measurement Architecture

```mermaid
graph TB
    subgraph "Test_Configuration"
        SpeedTask["SpeedTestTask<br/>Inherits SimulationTestTask<br/>self.expected_instructions"]
        AppendArgs["_speed_test_append_args list<br/>--measure-cpu-usage=true<br/>--cmdenv-express-mode=true<br/>--record-eventlog=false"]
    end
    
    subgraph "Runtime_Measurement"
        SimRun["SimulationTask.run()<br/>Executes opp_run"]
        PerfCounter["libperf C library<br/>PERF_COUNT_HW_INSTRUCTIONS<br/>PERF_COUNT_HW_CPU_CYCLES"]
        StdOut["subprocess_result.stdout<br/>'Simulation CPU usage:<br/>numInstructions = 12345678'"]
    end
    
    subgraph "Result_Extraction"
        ParseOutput["SimulationTaskResult.__init__()<br/>re.search() for pattern"]
        Extract["self.num_cpu_instructions<br/>self.elapsed_cpu_time<br/>self.num_cpu_cycles"]
    end
    
    subgraph "Baseline_Storage"
        SpeedStore["SpeedMeasurementStore class<br/>simulation_project.speed_store<br/>JSON file at project root"]
        Lookup["store.lookup_speed(task_hash)<br/>Returns expected instructions"]
        Compare["check_simulation_task_result()<br/>Calculate relative difference"]
    end
    
    subgraph "Result"
        TestResult["SpeedTestTaskResult<br/>self.result PASS/FAIL<br/>self.reason with % difference"]
        Update["store.update_speed(task_hash, value)<br/>store.save()"]
    end
    
    SpeedTask --> AppendArgs
    AppendArgs --> SimRun
    SimRun --> PerfCounter
    PerfCounter --> StdOut
    
    StdOut --> ParseOutput
    ParseOutput --> Extract
    
    Extract --> Lookup
    SpeedStore --> Lookup
    Lookup --> Compare
    
    Compare --> TestResult
    Compare --> Update
    Update --> SpeedStore
```

Sources: [python/inet/test/speed/task.py:1-150](), [python/inet/simulation/task.py:111-114](), [python/inet/test/speed/store.py]()

### CPU Instruction Counting

The simulation result parsing extracts performance metrics from stdout:

[python/inet/simulation/task.py:111-114]()

```python
match = re.search(r"Simulation CPU usage: elapsedTime = (.*?), numCycles = (.*?), numInstructions = (.*?)\n", subprocess_result.stdout)
self.elapsed_cpu_time = float(match.group(1)) if match else None
self.num_cpu_cycles = int(match.group(2)) if match else None
self.num_cpu_instructions = int(match.group(3)) if match else None
```

Instruction counts provide a hardware-independent performance metric that reliably detects algorithmic changes.

### Speed Store Management

[python/inet/test/speed/store.py]()

The `SpeedMeasurementStore` class manages baseline performance data:
- Stores instruction counts keyed by task hash
- Supports lookup and update operations
- Persists to JSON file at project root
- Tracks performance across code changes

Sources: [python/inet/test/speed/task.py](), [python/inet/test/speed/store.py]()

## Additional Test Types

### Validation Tests

Validation tests compare simulation results against analytical models or results from other simulation frameworks. This verifies correctness rather than just detecting regressions.

[python/inet/test/validation.py:25-31]()

```python
class ValidationTestTask(TaskTestTask):
    def __init__(self, check_function=None, **kwargs):
        super().__init__(**kwargs)
        self.check_function = check_function
    
    def check_task_result(self, **kwargs):
        return self.check_function(**kwargs)
```

Example validation tests include:
- **TSN frame replication** - analytical probability vs simulation success rate
- **CSMA/CA throughput** - Bianchi model vs 802.11 DCF simulation
- **Queueing delay** - M/M/1 model vs packet queue statistics

[python/inet/test/validation.py:38-61]()

Sources: [python/inet/test/validation.py:1-300]()

### Smoke Tests

Smoke tests verify that simulations terminate successfully without errors. They run with minimal sim-time-limit to quickly detect basic failures.

[python/inet/test/smoke.py]()

```python
class SmokeTestTask(SimulationTestTask):
    def check_simulation_task_result(self, simulation_task_result, **kwargs):
        if simulation_task_result.error_message:
            return self.task_result_class(self, simulation_task_result, result="FAIL")
        return self.task_result_class(self, simulation_task_result, result="PASS")
```

Smoke tests use the same CSV definitions as fingerprint tests but ignore fingerprint values and only check for successful termination.

### Feature Tests

Feature tests validate that all combinations of INET's optional features compile successfully. This ensures modular independence.

[python/inet/test/feature.py]()

```mermaid
graph TB
    subgraph "Feature Definition"
        OppFeatures[".oppfeatures<br/>80+ feature definitions<br/>Dependencies, NED packages"]
        FeatureList["Feature combinations:<br/>- All enabled<br/>- All disabled<br/>- Random subsets"]
    end
    
    subgraph "Test Execution"
        FeatureTool["opp_featuretool<br/>enable/disable features"]
        BuildTest["make clean && make<br/>Test compilation"]
        RunTest["Run smoke test<br/>Verify execution"]
    end
    
    subgraph "Result"
        BuildResult["Build: PASS/FAIL<br/>Compilation errors"]
        RunResult["Run: PASS/FAIL<br/>Runtime errors"]
        FeatureReport["Feature compatibility matrix"]
    end
    
    OppFeatures --> FeatureList
    FeatureList --> FeatureTool
    FeatureTool --> BuildTest
    BuildTest --> RunTest
    
    BuildTest --> BuildResult
    RunTest --> RunResult
    BuildResult --> FeatureReport
    RunResult --> FeatureReport
    
    style OppFeatures fill:#f9f9f9
    style BuildTest fill:#e8f4f8
    style FeatureReport fill:#e8f8e8
```

Sources: [python/inet/test/feature.py:1-300]()

### Opp Tests

Opp tests use OMNeT++'s `opp_test` tool for unit and module testing. Test files (`.test`) specify expected output patterns.

[python/inet/test/opp.py:50-120]()

```python
class OppTestTask(TestTask):
    def __init__(self, simulation_project, working_directory, test_file_name, **kwargs):
        self.test_file_name = test_file_name
        
    def run_protected(self, **kwargs):
        args = ["opp_test", "gen", self.test_file_name]
        subprocess_result = run_command_with_logging(args, ...)
```

Opp tests support:
- Unit tests for individual classes
- Module tests for compound modules
- Output pattern matching with regex
- Integration with IDE debugger

Sources: [python/inet/test/opp.py:1-200]()

## Test Execution Framework

INET's test execution is built on a generic task abstraction that supports various execution strategies.

### Task Abstraction Hierarchy

```mermaid
graph TB
    subgraph "Base_Classes"
        Task["Task class<br/>run_protected() abstract<br/>get_hash() for caching<br/>task_result_class attribute"]
        TaskResult["TaskResult class<br/>self.result PASS/FAIL/ERROR<br/>self.reason string<br/>self.elapsed_wall_time"]
        MultipleTasks["MultipleTasks class<br/>self.tasks list<br/>run() with scheduler param<br/>count_tasks() method"]
    end
    
    subgraph "Simulation_Tasks"
        SimulationTask["SimulationTask class<br/>self.simulation_config<br/>self.run_number<br/>self.mode debug/release<br/>inet/simulation/task.py:172-295"]
        SimulationTaskResult["SimulationTaskResult class<br/>self.subprocess_result<br/>self.error_module<br/>self.last_event_number<br/>inet/simulation/task.py:60-150"]
    end
    
    subgraph "Test_Tasks"
        TestTask["TestTask class<br/>self.expected_result<br/>inet/test/task.py"]
        SimulationTestTask["SimulationTestTask class<br/>self.simulation_task<br/>check_simulation_task_result()<br/>inet/test/simulation.py:52-150"]
        FingerprintTestTask["FingerprintTestTask class<br/>self.ingredients<br/>self.fingerprint<br/>inet/test/fingerprint/task.py:79-150"]
        StatisticalTestTask["StatisticalTestTask class<br/>get_result_file_name()<br/>inet/test/statistical.py:86-154"]
        ChartTestTask["ChartTestTask class<br/>self.analysis_file_name<br/>self.chart_name<br/>inet/test/chart.py:62-111"]
    end
    
    Task --> TaskResult
    Task --> MultipleTasks
    Task --> SimulationTask
    Task --> TestTask
    
    SimulationTask --> SimulationTaskResult
    SimulationTask --> SimulationTestTask
    
    TestTask --> SimulationTestTask
    
    SimulationTestTask --> FingerprintTestTask
    SimulationTestTask --> StatisticalTestTask
    
    TestTask --> ChartTestTask
```

Sources: [python/inet/common/task.py:150-400](), [python/inet/simulation/task.py:60-350](), [python/inet/test/simulation.py:1-200](), [python/inet/test/fingerprint/task.py:79-150](), [python/inet/test/statistical.py:86-154](), [python/inet/test/chart.py:62-111]()

### Task Execution Strategies

Tasks can be executed using different schedulers:

[python/inet/common/task.py:40-120]()

**Thread Scheduler:**
- Uses Python's `multiprocessing.pool.ThreadPool`
- Shared memory, low overhead
- Limited by GIL for CPU-bound tasks

**Process Scheduler:**
- Uses `multiprocessing.pool.Pool`
- Full CPU utilization
- Tasks must be pickleable

**Cluster Scheduler:**
- Distributes tasks across multiple machines
- SSH-based remote execution
- Automatic host load balancing

[python/inet/common/cluster.py]()

### Parallel Execution Flow

```mermaid
graph TB
    subgraph "Task_Collection"
        MultipleTasks["MultipleTasks.run(**kwargs)<br/>self.tasks list of Task objects<br/>scheduler param: thread/process/cluster"]
        Config["kwargs dict:<br/>num_processes int<br/>maxtasksperchild int<br/>include_context_progress bool"]
    end
    
    subgraph "Scheduler_Selection"
        ThreadPool["concurrent.futures.ThreadPoolExecutor<br/>max_workers=num_processes<br/>executor.map(run_task_in_environment)"]
        ProcessPool["multiprocessing.pool.Pool<br/>processes=num_processes<br/>pool.imap_unordered()"]
        ClusterPool["ClusterPool class<br/>get_ssh_cluster_pool()<br/>dask.distributed.Client"]
    end
    
    subgraph "Execution"
        TaskProgress["TaskProgress class<br/>scheduler='thread': threading.Lock<br/>scheduler='process': Manager.Value<br/>increment_num_finished()"]
        Worker["run_task_in_environment(task, kwargs)<br/>Sets environment variables<br/>Calls task.run()"]
        Context["TaskContext class<br/>self.elements list<br/>self.indices list<br/>extend(element, index)"]
    end
    
    subgraph "Result_Collection"
        Results["MultipleTaskResults class<br/>self.results list<br/>self.multiple_tasks ref"]
        Summary["print_results_summary()<br/>Count by result type<br/>Calculate success_ratio"]
    end
    
    MultipleTasks --> Config
    Config --> ThreadPool
    Config --> ProcessPool
    Config --> ClusterPool
    
    ThreadPool --> TaskProgress
    ProcessPool --> TaskProgress
    ClusterPool --> TaskProgress
    
    TaskProgress --> Worker
    Worker --> Context
    
    Worker --> Results
    Results --> Summary
```

Sources: [python/inet/common/task.py:400-800](), [python/inet/common/task.py:41-149](), [python/inet/common/task.py:122-148]()

### Progress Tracking

Progress tracking adapts to the execution scheduler. The `TaskProgress` class in [python/inet/common/task.py:41-120]() maintains a shared counter that is thread-safe or process-safe depending on the scheduler type. For thread-based execution, it uses `threading.Lock()` to protect a local integer. For process-based execution, it uses `multiprocessing.Manager()` to create shared proxy objects that can be safely accessed from worker processes. The `increment_num_finished()` method atomically updates the counter and returns a new `TaskProgress` instance with the updated count. The `get_progress()` method formats the counter as `"[finished/total]"` for display in test output.

Sources: [python/inet/common/task.py:41-120]()

## Baseline Management

Test baselines are stored in separate repositories and JSON files to keep the main INET repository focused on source code.

### Baseline Storage Locations

| Test Type | Storage Location | Format | Repository |
|-----------|-----------------|--------|------------|
| Fingerprints | `fingerprint.json` | JSON | inet-framework/inet |
| Statistics | `statistics/` | .sca files | inet-framework/statistics |
| Charts | `media/` | .png files | inet-framework/media |
| Speed | `speed.json` | JSON | inet-framework/inet |

[python/inet/simulation/project.py:181-184]()

### Updating Baselines

When intentional code changes affect test results, baselines must be updated:

**Fingerprints:**
```python
from inet.test.fingerprint import *
update_fingerprints(working_directory_filter="examples/adhoc")
```

**Statistical results:**
```python
from inet.test.statistical import *
update_statistical_results(working_directory_filter="showcases/tsn")
```

**Chart images:**
```python
from inet.test.chart import *
update_charts(filter="showcases")
```

[python/inet/test/fingerprint/store.py](), [python/inet/test/statistical.py:188-272](), [python/inet/test/chart.py:152-200]()

### Baseline Commit Workflow

1. Run tests to identify differences
2. Review changes to confirm they're intentional
3. Update baselines using update functions
4. Commit updated baseline files
5. Push to separate repositories (statistics, media)
6. Update submodule references in main repo

This separation prevents baseline updates from polluting the main repository's git history.

Sources: [python/inet/simulation/project.py:148-190](), [python/inet/test/fingerprint/store.py]()

## Running Tests

### Command-Line Interface

INET provides command-line scripts for running different test types:

```bash
# Run fingerprint tests
inet fingerprinttest -f examples/adhoc -c General

# Run statistical tests
inet statisticaltest -f showcases/tsn

# Run chart tests  
inet charttest -f showcases --filter=showcases

# Run all tests
inet test
```

[python/inet/main.py:1-200]()

### Python API

Tests can also be run programmatically:

```python
from inet.test import *

# Get test tasks with filters
tasks = get_fingerprint_test_tasks(
    working_directory_filter="examples/adhoc",
    config_filter="General",
    ingredients_list=["tplx"]
)

# Execute tasks
results = tasks.run(
    scheduler="process",
    num_processes=8
)

# Print summary
results.print_results_summary()
```

[python/inet/test/fingerprint/__init__.py]()

### Filtering Options

Tests support extensive filtering to run specific subsets:

| Filter Type | Parameter | Example |
|-------------|-----------|---------|
| Working directory | `working_directory_filter` | `"examples/adhoc"` |
| INI file | `ini_file_filter` | `"omnetpp.ini"` |
| Config section | `config_filter` | `"General"` |
| Run number | `run_number_filter` | `"0"` |
| Tag | `tag_filter` | `"wireless"` |
| Exclude patterns | `exclude_*_filter` | `".*Qtenv.*"` |
| Full match | `full_match=True` | Exact string match |

Filters use Python regex patterns for flexible matching.

[python/inet/simulation/config.py:50-150](), [python/inet/common/util.py:279-281]()

Sources: [python/inet/main.py:16-120](), [python/inet/test/fingerprint/__init__.py](), [python/inet/common/util.py:279-281]()

---

