<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 7 Testing and Validation · fetched 2026-11-12 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/generate_regression_output.py](tests/data/generate_regression_output.py)
- [tests/data/regression_input.csv](tests/data/regression_input.csv)
- [tests/data/regression_output_256.csv](tests/data/regression_output_256.csv)
- [tests/data/regression_output_512.csv](tests/data/regression_output_512.csv)
- [tests/test_kronos_regression.py](tests/test_kronos_regression.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the Kronos system, including regression tests, accuracy validation, and test data management. The testing suite ensures model output consistency and prediction accuracy across different configurations and model versions.

For information about backtesting trading strategies with Qlib, see [Backtesting with Qlib](#4.9). For general usage examples, see [Examples and Tutorials](#6).

---

## Testing Overview

The Kronos testing infrastructure consists of two primary validation mechanisms:

| Test Type | Purpose | Implementation | Key Metrics |
|-----------|---------|----------------|-------------|
| **Regression Tests** | Output consistency verification | `test_kronos_predictor_regression` | Relative tolerance (1e-5) |
| **MSE Validation Tests** | Prediction accuracy measurement | `test_kronos_predictor_mse` | Mean Squared Error |

Both test types use deterministic seeding and pinned model revisions to ensure reproducible results across test runs and environments. For details on implementation, see [Regression Tests](#7.1).

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Data Management"
        InputData["regression_input.csv<br/>520 rows of OHLCV data"]
        FixtureGen["generate_regression_output.py<br/>Creates reference outputs"]
        Fixtures["regression_output_512.csv<br/>regression_output_256.csv<br/>Expected predictions"]
    end
    
    subgraph "Test Suite (pytest)"
        RegTest["test_kronos_predictor_regression<br/>@pytest.mark.parametrize<br/>context_len=[512, 256]"]
        MSETest["test_kronos_predictor_mse<br/>@pytest.mark.parametrize<br/>context_len, expected_mse"]
    end
    
    subgraph "Shared Test Infrastructure"
        Seed["set_seed(SEED=123)<br/>Deterministic RNG"]
        Models["Pinned Model Revisions<br/>MODEL_REVISION=901c26c<br/>TOKENIZER_REVISION=0e01173"]
        Predictor["KronosPredictor<br/>device='cpu'<br/>max_context=512"]
    end
    
    subgraph "Validation Logic"
        RegValidation["np.testing.assert_allclose<br/>rtol=1e-5"]
        MSEValidation["MSE calculation<br/>tolerance=0.000001"]
    end
    
    InputData -->|used by| FixtureGen
    FixtureGen -->|generates| Fixtures
    
    InputData -->|test input| RegTest
    InputData -->|test input| MSETest
    Fixtures -->|reference| RegTest
    
    Seed -->|initializes| RegTest
    Seed -->|initializes| MSETest
    Models -->|loads| Predictor
    Predictor -->|inference| RegTest
    Predictor -->|inference| MSETest
    
    RegTest -->|compares| RegValidation
    MSETest -->|computes| MSEValidation
```

**Sources:** [tests/test_kronos_regression.py:1-141](), [tests/data/generate_regression_output.py:1-92]()

---

## Regression Tests

Regression tests verify that model predictions remain consistent across code changes, ensuring that refactoring or optimizations do not inadvertently alter model behavior. The suite uses a specific set of features: `open`, `high`, `low`, `close`, `volume`, and `amount` [tests/test_kronos_regression.py:20]().

For a deep dive into the regression suite and MSE validation, see [Regression Tests](#7.1).

### Test Execution Flow

```mermaid
graph TB
    Start["test_kronos_predictor_regression<br/>(context_len)"]
    
    SetSeed["set_seed(123)<br/>Fix random state"]
    LoadData["Load regression_input.csv<br/>Load regression_output_{context_len}.csv"]
    
    ExtractCtx["Extract context window<br/>df.iloc[:context_len]"]
    ExtractFuture["Extract future timestamps<br/>df.iloc[context_len:context_len+PRED_LEN]"]
    
    InitModels["Initialize tokenizer and model<br/>from_pretrained with pinned revisions"]
    CreatePredictor["KronosPredictor<br/>device='cpu', max_context=512"]
    
    Predict["predictor.predict<br/>T=1.0, top_k=1, top_p=1.0<br/>sample_count=1"]
    
    Compare["np.testing.assert_allclose<br/>obtained vs expected<br/>rtol=1e-5"]
    
    Pass["Test Pass"]
    Fail["Test Fail:<br/>Output differs from fixture"]
    
    Start --> SetSeed
    SetSeed --> LoadData
    LoadData --> ExtractCtx
    LoadData --> ExtractFuture
    ExtractCtx --> InitModels
    ExtractFuture --> InitModels
    InitModels --> CreatePredictor
    CreatePredictor --> Predict
    Predict --> Compare
    Compare -->|within tolerance| Pass
    Compare -->|exceeds tolerance| Fail
```

**Sources:** [tests/test_kronos_regression.py:45-89]()

---

## MSE Validation Tests

MSE (Mean Squared Error) tests measure the prediction accuracy of the model by comparing predicted values against actual future values in the test dataset. Unlike regression tests that check for output consistency, MSE tests validate that the model achieves expected accuracy levels.

The MSE test samples `MSE_SAMPLE_SIZE = 4` random positions [tests/test_kronos_regression.py:23]() and evaluates them over a prediction horizon of `MSE_PRED_LEN = 30` timesteps [tests/test_kronos_regression.py:26]().

### MSE Test Workflow

```mermaid
graph TB
    Start["test_kronos_predictor_mse<br/>(context_len, expected_mse)"]
    
    Init["set_seed(123)<br/>Load data"]
    Models["Load tokenizer and model<br/>Pinned revisions"]
    
    Sample["Sample MSE_SAMPLE_SIZE=4 random positions<br/>from valid_region<br/>using random_state=SEED"]
    
    Loop["For each sampled position"]
    
    ExtractCtx["Extract context:<br/>df[row_idx-context_len:row_idx]"]
    ExtractFuture["Extract ground truth:<br/>df[row_idx:row_idx+MSE_PRED_LEN]"]
    
    Predict["predictor.predict<br/>MSE_PRED_LEN=30 timesteps"]
    
    CalcMSE["Calculate MSE:<br/>mean((predicted - actual)²)<br/>for MSE_FEATURE_NAMES"]
    
    StoreResult["Append MSE to list"]
    
    CheckMore{More samples?}
    
    AvgMSE["Calculate average MSE<br/>across all samples"]
    
    Validate["Compare to expected_mse<br/>abs(diff) <= MSE_TOLERANCE"]
    
    Pass["Test Pass"]
    Fail["Test Fail:<br/>MSE outside tolerance"]
    
    Start --> Init
    Init --> Models
    Models --> Sample
    Sample --> Loop
    Loop --> ExtractCtx
    ExtractCtx --> ExtractFuture
    ExtractFuture --> Predict
    Predict --> CalcMSE
    CalcMSE --> StoreResult
    StoreResult --> CheckMore
    CheckMore -->|Yes| Loop
    CheckMore -->|No| AvgMSE
    AvgMSE --> Validate
    Validate -->|within tolerance| Pass
    Validate -->|exceeds tolerance| Fail
```

**Sources:** [tests/test_kronos_regression.py:90-141]()

---

## Test Data and Fixtures

### Input Data Structure

The regression test suite uses `regression_input.csv` [tests/test_kronos_regression.py:13]() as the primary test dataset. It contains minute-level financial time series data including `timestamps`, `open`, `high`, `low`, `close`, `volume`, and `amount` [tests/data/regression_input.csv:1]().

### Fixture Generation Process

Regression fixtures are pre-generated reference outputs (e.g., `regression_output_512.csv` [tests/data/regression_output_512.csv:1]()) that serve as ground truth. These are generated by `generate_regression_output.py` [tests/data/generate_regression_output.py:35-77]().

For detailed documentation on the data formats and how to generate new fixtures, see [Test Data and Fixtures](#7.2).

### Deterministic Testing Requirements

To ensure reproducibility, the testing infrastructure enforces several deterministic behaviors:

1. **Random Seed Control**: All RNG sources are initialized with `SEED=123` [tests/test_kronos_regression.py:36-42]().
2. **Model Version Pinning**: Specific Git revisions are hardcoded, such as `MODEL_REVISION = "901c26c1332695a2a8f243eb2f37243a37bea320"` [tests/test_kronos_regression.py:30]().
3. **Deterministic Sampling**: Prediction uses greedy decoding with `top_k=1` [tests/test_kronos_regression.py:77]().
4. **Fixed Device**: All tests run on CPU [tests/test_kronos_regression.py:34]() to avoid GPU non-determinism.

**Sources:** [tests/test_kronos_regression.py:30-43](), [tests/data/generate_regression_output.py:26-32]()

---

