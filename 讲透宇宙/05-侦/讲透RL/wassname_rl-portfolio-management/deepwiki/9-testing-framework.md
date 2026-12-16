<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 9 Testing Framework · fetched 2026-12-07 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements/requirements.test.txt](requirements/requirements.test.txt)
- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [rl_portfolio_management/wrappers/transpose_history.py](rl_portfolio_management/wrappers/transpose_history.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_env.py](test/test_env.py)
- [test/test_utils.py](test/test_utils.py)
- [test/test_wrappers.py](test/test_wrappers.py)

</details>



This document covers the comprehensive testing infrastructure for the rl-portfolio-management system. The testing framework validates core environment functionality, financial calculations, data integrity, and system integration through automated test suites.

For information about the core environment being tested, see [Core Environment System](#3). For details about the specific utility functions being validated, see [Utilities and Financial Metrics](#5).

## Test Organization and Structure

The testing framework is organized into four main test modules, each targeting specific system components:

```mermaid
graph TD
    subgraph "Test Organization"
        A["test_env.py"] --> B["PortfolioEnv Validation"]
        A --> C["Data Integrity Checks"] 
        A --> D["Gym Compliance Testing"]
        
        E["test_utils.py"] --> F["Financial Metrics Testing"]
        E --> G["Data Processing Validation"]
        
        H["test_wrappers.py"] --> I["Environment Wrapper Testing"]
        
        J["test_callbacks.py"] --> K["Visualization Component Testing"]
    end
    
    subgraph "Core Validations"
        B --> L["Action/Observation Spaces"]
        C --> M["No Future Data Leakage"]
        D --> N["OpenAI Gym Standards"]
        F --> O["Sharpe Ratio, MDD Calculations"]
        G --> P["Normalization, Scaling Functions"]
        I --> Q["ConcatStates, SoftmaxActions, TransposeHistory"]
        K --> R["LivePlotNotebook Functionality"]
    end
```

**Sources:** [test/test_env.py:1-202](), [test/test_utils.py:1-60](), [test/test_wrappers.py:1-43](), [test/test_callbacks.py:1-19]()

## Core Environment Testing

The `test_env.py` module implements comprehensive validation of the portfolio environment system through parametrized tests across all registered environment specifications.

### Data Integrity and Temporal Validation

The most critical test ensures no future information leakage, which would invalidate the reinforcement learning setup:

| Test Function | Purpose | Key Validation |
|---------------|---------|----------------|
| `test_src_outputs` | Prevent data leakage | Verifies `y(t) = v(t)/v(t-1)` relationship |
| `test_scaled` | Data normalization | Confirms last prices normalized to 1.0 |
| `test_scaled_non_price_cols` | Feature scaling | Validates mean=0, std=1 for non-price features |

```mermaid
graph LR
    subgraph "Data Leak Prevention"
        A["X0_data_t_minus_1"] --> B["y0_returns_t"]
        A --> C["y1_returns_t_plus_1"]
        B --> D["test: 1/X0[:,-2,0] == y0[1:]"]
        C --> E["test: 1/X0[:,-2,0] != y1[1:]"]
        D --> F["PASS: No Future Data"]
        E --> F
    end
    
    subgraph "Price Normalization Test"
        G["obs_history"] --> H["X[:,-1,0] == 1"]
        H --> I["PASS: Last Price Scaled"]
    end
```

**Sources:** [test/test_env.py:16-38](), [test/test_env.py:135-154](), [test/test_env.py:113-133]()

### Environment Compliance and Behavior Testing

The framework validates that environments conform to OpenAI Gym standards and exhibit expected portfolio management behaviors:

```mermaid
graph TD
    subgraph "Gym Compliance Testing"
        A["test_gym_env"] --> B["gym.envs.tests.test_env"]
        B --> C["Repeatability Validation"]
        B --> D["Observation Space Compliance"] 
        B --> E["Action Space Validation"]
    end
    
    subgraph "Portfolio Behavior Testing"
        F["test_portfolio_env_random_agent"] --> G["20 Random Steps"]
        G --> H["Portfolio vs Market Value Check"]
        
        I["test_portfolio_env_hold"] --> J["Hold Cash Strategy"]
        J --> K["Value Retention Validation"]
        
        L["test_invalid_actions"] --> M["Action Validation"]
        M --> N["Invalid Sum, Shape, Values"]
        
        O["test_costs"] --> P["Transaction Cost Verification"]
        P --> Q["Trading Cost Calculations"]
    end
```

**Sources:** [test/test_env.py:42-45](), [test/test_env.py:73-95](), [test/test_env.py:98-111](), [test/test_env.py:157-184](), [test/test_env.py:188-202]()

## Financial Metrics and Utilities Testing

The `test_utils.py` module validates critical financial calculations and data processing utilities used throughout the system.

### Financial Metric Validation

```mermaid
graph LR
    subgraph "Financial Metrics Testing"
        A["test_sharpe"] --> B["Normal Distribution Input"]
        B --> C["Expected Sharpe Ratio ~1.0"]
        
        D["test_maxdrawdown"] --> E["MDD Function Validation"]
        E --> F["Peak-to-Trough Calculations"]
        
        G["test_softmax"] --> H["Probability Distribution"]
        H --> I["Sum to 1.0 Validation"]
    end
    
    subgraph "Data Processing Testing"
        J["test_random_shift"] --> K["Price Augmentation"]
        K --> L["Mean=1.0, Max=1.05 Bounds"]
        
        M["test_normalize"] --> N["Standard Normalization"]
        N --> O["Mean=0, Std=1 Validation"]
        
        P["test_scale_to_start"] --> Q["Price Series Scaling"]
        Q --> R["First Value = 1.0"]
    end
```

| Function Under Test | Test Validation | Expected Behavior |
|-------------------|-----------------|-------------------|
| `sharpe(returns, freq=30)` | Normal distribution with mean=1, std=1 | Sharpe ratio ≈ 1.0 |
| `MDD(portfolio_values)` | Peak-to-trough drawdown scenarios | Correct maximum drawdown calculation |
| `softmax(weights)` | Weight normalization | Sum equals 1.0, all positive values |

**Sources:** [test/test_utils.py:27-35](), [test/test_utils.py:20-25](), [test/test_utils.py:8-18](), [rl_portfolio_management/util.py:4-28]()

## Environment Wrapper Testing

The `test_wrappers.py` module validates the environment wrappers that transform observation and action spaces for different model architectures.

```mermaid
graph TD
    subgraph "Wrapper Testing Architecture"
        A["CryptoPortfolioEIIE-v0"] --> B["Base Environment"]
        
        B --> C["ConcatStates Wrapper"]
        C --> D["test_concat"]
        D --> E["3D Observation Shape"]
        
        B --> F["SoftmaxActions Wrapper"] 
        F --> G["test_softmax"]
        G --> H["Action Normalization"]
        
        B --> I["TransposeHistory Wrapper"]
        I --> J["test_transpose"] 
        J --> K["Transposed History Shape"]
    end
    
    subgraph "Wrapper Validations"
        E --> L["obs.shape validation"]
        H --> M["Invalid action handling"]
        K --> N["Axes permutation check"]
    end
```

### Wrapper Functionality Matrix

| Wrapper Class | Input Transformation | Test Validation | Output Verification |
|---------------|---------------------|-----------------|-------------------|
| `ConcatStates` | Dict → 3D Array | `test_concat` | `len(obs.shape) == 3` |
| `SoftmaxActions` | Raw Actions → Normalized | `test_softmax` | Actions don't need to sum to 1 |
| `TransposeHistory` | History axis permutation | `test_transpose` | `obs["history"].shape == transposed_shape` |

**Sources:** [test/test_wrappers.py:8-16](), [test/test_wrappers.py:19-26](), [test/test_wrappers.py:28-42](), [rl_portfolio_management/wrappers/transpose_history.py:5-31]()

## Visualization and Callback Testing

The testing framework includes validation for visualization components used during training and evaluation.

```mermaid
graph LR
    subgraph "Visualization Testing"
        A["test_live_plot_notebook"] --> B["LivePlotNotebook Instantiation"]
        B --> C["Update Loop Testing"]
        C --> D["Real-time Plot Updates"]
        D --> E["Multi-series Data Handling"]
    end
    
    subgraph "Test Data Flow"
        F["Random X Data"] --> G["Random Y Series"]
        G --> H["liveplot.update()"]
        H --> I["10 Update Iterations"]
        I --> J["Visualization Stability"]
    end
```

**Sources:** [test/test_callbacks.py:8-18](), [rl_portfolio_management/callbacks/notebook_plot.py]()

## Test Execution Framework

The testing system uses `pytest` with parametrized testing to validate multiple environment configurations simultaneously:

### Parametrized Environment Testing

All environment-specific tests use the `@pytest.mark.parametrize("spec_id", env_specs)` decorator to test across registered environment specifications:

- `CryptoPortfolioEIIE-v0`
- `CryptoPortfolioMLP-v0` 
- `CryptoPortfolioAtari-v0`

This ensures consistent behavior across different observation space configurations optimized for various model architectures (CNNs, MLPs, etc.).

### Critical Test Categories

| Test Category | Purpose | Failure Impact |
|---------------|---------|----------------|
| Data Leakage Prevention | Temporal integrity | Invalid RL results |
| Gym Compliance | Standard interface | Integration failures |
| Financial Calculations | Metric accuracy | Incorrect performance evaluation |
| Wrapper Functionality | Model compatibility | Architecture-specific failures |

**Sources:** [test/test_env.py:15](), [requirements/requirements.test.txt:1](), [rl_portfolio_management/environments/__init__.py]()

---

