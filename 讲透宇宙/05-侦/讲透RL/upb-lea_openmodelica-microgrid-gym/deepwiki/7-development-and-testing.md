<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 7 Development and Testing · fetched 2026-12-07 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_main.hd5](tests/test_main.hd5)
- [tests/test_main2.hd5](tests/test_main2.hd5)
- [tests/test_main3.hd5](tests/test_main3.hd5)
- [tests/test_main4.hd5](tests/test_main4.hd5)
- [tests/test_modelica.py](tests/test_modelica.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This page covers the testing infrastructure, development workflow, and build system for the OpenModelica Microgrid Gym project. For information about the core simulation framework, see [Core Components](#2). For details about running examples and tutorials, see [Examples and Tutorials](#5).

## Testing Framework

The project uses pytest as its primary testing framework, organized into multiple test categories that ensure system reliability across different levels of integration.

### Test Structure

```mermaid
graph TB
    TestSuite["Test Suite"]
    TestSuite --> UnitTests["Unit Tests"]
    TestSuite --> IntegrationTests["Integration Tests"] 
    TestSuite --> RegressionTests["Regression Tests"]
    
    UnitTests --> test_modelica["test_modelica.py"]
    IntegrationTests --> test_runner["test_runner.py"]
    RegressionTests --> TestData["HDF5 Test Data"]
    
    test_modelica --> ModelicaEnv["ModelicaEnv Testing"]
    test_modelica --> EnvFixtures["Environment Fixtures"]
    
    test_runner --> RunnerClass["Runner Class Testing"]
    test_runner --> AgentTesting["Agent Integration"]
    test_runner --> ParameterTests["Parameter Variation"]
    
    TestData --> test_main_hd5["test_main.hd5"]
    TestData --> test_main2_hd5["test_main2.hd5"]
```

**Test Framework Architecture**

Sources: [tests/test_modelica.py:1-92](), [tests/test_runner.py:1-183]()

## Test Types

### Unit Tests

The unit test suite focuses on testing individual components of the simulation environment in isolation:

| Test Function | Purpose | Key Assertions |
|---------------|---------|----------------|
| `test_reset()` | Validates environment reset functionality | Checks exact initial state values |
| `test_step()` | Tests single simulation step execution | Verifies observation, reward, done status |
| `test_proper_reset()` | Ensures reproducible simulations | Compares state after identical action sequences |

The unit tests use pytest fixtures to create standardized test environments:

```mermaid
graph LR
    Fixtures["Test Fixtures"] --> env["env()"]
    Fixtures --> initialized_env["initialized_env()"]
    
    env --> ModelicaEnv_test["ModelicaEnv_test-v1"]
    initialized_env --> InitialConditions["Pre-set Initial Conditions"]
    
    ModelicaEnv_test --> TestFMU["test.fmu"]
    ModelicaEnv_test --> NetConfig["net_test.yaml"]
    
    InitialConditions --> CapacitorVoltages["lc1.capacitor*.v = 200"]
    InitialConditions --> InductorCurrents["lc1.inductor*.i = 5"]
```

**Unit Test Fixture Architecture**

Sources: [tests/test_modelica.py:11-34]()

### Integration Tests

Integration tests validate complete simulation workflows using the `Runner` class with various agent configurations:

```mermaid
graph TB
    IntegrationTests["Integration Tests"]
    IntegrationTests --> AgentFixtures["Agent Fixtures"]
    IntegrationTests --> TestScenarios["Test Scenarios"]
    
    AgentFixtures --> agent["agent()"]
    AgentFixtures --> agent_undersample["agent_undersample()"]
    AgentFixtures --> env_fixture["env()"]
    
    agent --> StaticControlAgent["StaticControlAgent"]
    agent --> ControllerConfig["Controller Configuration"]
    
    ControllerConfig --> PIControllers["PI Controllers"]
    ControllerConfig --> DroopControl["Droop Control"]
    ControllerConfig --> PLLParams["PLL Parameters"]
    
    TestScenarios --> test_main["test_main()"]
    TestScenarios --> test_main_paramchange["test_main_paramchange()"]
    TestScenarios --> test_main_undersample["test_main_undersample()"]
    TestScenarios --> test_simpleagent["test_simpleagent()"]
```

**Integration Test Structure**

Sources: [tests/test_runner.py:21-107](), [tests/test_runner.py:121-183]()

### Regression Testing

The project employs HDF5-based regression testing to ensure simulation results remain consistent across code changes:

| Test Data File | Purpose | Contains |
|----------------|---------|----------|
| `test_main.hd5` | Baseline simulation results | Complete simulation trajectories |
| `test_main2.hd5` | Parameter change validation | Modified parameter simulation results |
| `test_main3.hd5` | Random agent baseline | Random action sequence results |
| `test_main4.hd5` | Undersampling validation | Undersampled controller results |

Sources: [tests/test_main.hd5:1-10](), [tests/test_main2.hd5:1-10]()

## Running Tests

### Test Execution Commands

The test suite can be executed using standard pytest commands:

```bash
# Run all tests
pytest tests/

# Run specific test files
pytest tests/test_modelica.py
pytest tests/test_runner.py

# Run with verbose output
pytest -v tests/

# Run specific test functions
pytest tests/test_modelica.py::test_reset
pytest tests/test_runner.py::test_main
```

### Test Configuration

Tests are configured through pytest fixtures that provide standardized environments and agent configurations. Key configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `delta_t` | 1e-4 | Simulation time step |
| `nomFreq` | 50 | Nominal frequency (Hz) |
| `nomVoltPeak` | 230 * 1.414 | Nominal peak voltage |
| `iLimit` | 30 | Current limit |
| `max_episode_steps` | 100 | Maximum simulation steps |

Sources: [tests/test_runner.py:23-29](), [tests/test_runner.py:110-118]()

## Test Data Management

### HDF5 Test Data Format

The regression tests store simulation data in HDF5 format using pandas DataFrames. The test data structure includes:

```mermaid
graph TB
    HDF5Data["HDF5 Test Data"]
    HDF5Data --> DataFrames["Pandas DataFrames"]
    HDF5Data --> Metadata["Test Metadata"]
    
    DataFrames --> SimulationStates["Simulation States"]
    DataFrames --> ControlOutputs["Control Outputs"]
    DataFrames --> SystemOutputs["System Outputs"]
    
    SimulationStates --> CapacitorVoltages["lc1.capacitor*.v"]
    SimulationStates --> InductorCurrents["lc1.inductor*.i"]
    
    ControlOutputs --> MasterController["master.*"]
    ControlOutputs --> SlaveController["slave.*"]
    
    SystemOutputs --> InverterOutputs["inverter*.i_ref.*"]
    SystemOutputs --> PhaseData["Phase information"]
```

**Test Data Structure**

### Data Validation Process

The regression testing process follows this workflow:

1. **Execute Simulation**: Run test scenario with current codebase
2. **Extract Results**: Store simulation trajectory in DataFrame
3. **Compare with Baseline**: Load expected results from HDF5 file
4. **Assert Equivalence**: Use `approx()` with specified tolerance
5. **Report Differences**: Flag any deviations beyond acceptable thresholds

Sources: [tests/test_runner.py:125-131](), [tests/test_runner.py:140-150]()

## Build System

### Development Dependencies

The project requires several key dependencies for development and testing:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| pytest | Test framework | Standard configuration |
| numpy | Numerical computations | Used in test assertions |
| pandas | Data manipulation | HDF5 test data handling |
| gym | Environment interface | OpenAI Gym compatibility |

### Development Tasks

Development workflows are managed through standard Python tooling:

```mermaid
graph LR
    DevWorkflow["Development Workflow"]
    DevWorkflow --> CodeChanges["Code Changes"]
    DevWorkflow --> TestExecution["Test Execution"]
    DevWorkflow --> ValidationCheck["Validation Check"]
    
    CodeChanges --> ModifyCode["Modify Source Code"]
    CodeChanges --> UpdateTests["Update Tests"]
    
    TestExecution --> RunTests["pytest tests/"]
    TestExecution --> CheckCoverage["Coverage Analysis"]
    
    ValidationCheck --> PassingTests["All Tests Pass"]
    ValidationCheck --> RegressionCheck["Regression Validation"]
    
    PassingTests --> Commit["Commit Changes"]
    RegressionCheck --> UpdateBaseline["Update Test Data"]
```

**Development Workflow**

## Quality Assurance

### Test Coverage Strategy

The testing strategy ensures comprehensive coverage across multiple dimensions:

| Test Category | Coverage Scope | Validation Method |
|---------------|----------------|-------------------|
| Unit Tests | Individual components | Direct assertion |
| Integration Tests | Complete workflows | End-to-end validation |
| Regression Tests | Result consistency | Historical comparison |
| Parameter Tests | Configuration robustness | Parameter variation |

### Continuous Validation

The test suite supports continuous validation through:

- **Deterministic Testing**: Fixed random seeds ensure reproducible results
- **Precision Validation**: Numerical comparisons with appropriate tolerances
- **State Consistency**: Complete simulation state validation
- **Parameter Sensitivity**: Testing across different parameter configurations

Sources: [tests/test_modelica.py:43-44](), [tests/test_runner.py:166-167]()

---

