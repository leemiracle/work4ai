<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 10 Econometrics Module · fetched 2026-11-12 -->

# Econometrics Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [financetoolkit/econometrics/causal_inference_model.py](financetoolkit/econometrics/causal_inference_model.py)
- [financetoolkit/econometrics/econometrics_controller.py](financetoolkit/econometrics/econometrics_controller.py)
- [financetoolkit/econometrics/event_study_model.py](financetoolkit/econometrics/event_study_model.py)
- [financetoolkit/econometrics/fama_macbeth_model.py](financetoolkit/econometrics/fama_macbeth_model.py)
- [financetoolkit/econometrics/forecast_evaluation_model.py](financetoolkit/econometrics/forecast_evaluation_model.py)
- [financetoolkit/econometrics/panel_data_model.py](financetoolkit/econometrics/panel_data_model.py)
- [financetoolkit/econometrics/regression_model.py](financetoolkit/econometrics/regression_model.py)
- [financetoolkit/econometrics/specification_tests_model.py](financetoolkit/econometrics/specification_tests_model.py)
- [pyproject.toml](pyproject.toml)
- [tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv](tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv](tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv)
- [tests/econometrics/test_econometrics_controller.py](tests/econometrics/test_econometrics_controller.py)
- [uv.lock](uv.lock)

</details>



The Econometrics module is an optional extension for the FinanceToolkit designed for the statistical analysis of financial time series. It provides tools for testing stationarity, identifying long-run equilibrium relationships (cointegration), determining predictive lead-lag relationships (Granger causality), and performing causal inference. These methods are foundational for strategies such as pairs trading, spread modeling, and structural break analysis.

The module is accessed via the `toolkit.econometrics` property and requires the `financetoolkit[econometrics]` extra, which installs `statsmodels` and `linearmodels` [pyproject.toml:57-60]().

## Module Architecture

The `Econometrics` controller orchestrates various specialized models, ranging from simple OLS regressions to complex panel data estimators and causal inference methods.

### Econometrics System Map

```mermaid
graph TD
    subgraph "Econometrics Controller"
        EC["Econometrics Class<br/>financetoolkit/econometrics/econometrics_controller.py"]
    end

    subgraph "Regression & Testing"
        RM["Regression Model<br/>regression_model.py"]
        HTM["Hypothesis Testing Model<br/>hypothesis_testing_model.py"]
        FMM["Fama-MacBeth Model<br/>fama_macbeth_model.py"]
    end

    subgraph "Time Series & Dynamics"
        URM["Unit Root Model<br/>unitroot_model.py"]
        CM["Cointegration Model<br/>cointegration_model.py"]
        TSM["Time Series Model<br/>time_series_model.py"]
        CSM["Causality Model<br/>causality_model.py"]
    end

    subgraph "Causal & Structural"
        CIM["Causal Inference Model<br/>causal_inference_model.py"]
        ESM["Event Study Model<br/>event_study_model.py"]
        PDM["Panel Data Model<br/>panel_data_model.py"]
    end

    EC --> RM
    EC --> HTM
    EC --> FMM
    EC --> URM
    EC --> CM
    EC --> TSM
    EC --> CSM
    EC --> CIM
    EC --> ESM
    EC --> PDM
```
Sources: [financetoolkit/econometrics/econometrics_controller.py:11-25]()

## Sub-Topic Overview

### Regression and Hypothesis Testing
This area covers the estimation of linear relationships and the diagnostic testing of those models. It includes standard Ordinary Least Squares (OLS), Weighted Least Squares (WLS), and Generalized Least Squares (GLS). It also provides the Fama-MacBeth procedure for cross-sectional asset pricing tests and panel data models (Fixed and Random Effects). Diagnostics include tests for heteroskedasticity (Breusch-Pagan), autocorrelation (Durbin-Watson), and ARCH effects.

For details, see [Regression and Hypothesis Testing](#10.1).

Sources: [financetoolkit/econometrics/regression_model.py:116-137](), [financetoolkit/econometrics/panel_data_model.py:162-178](), [financetoolkit/econometrics/econometrics_controller.py:117-142]()

### Time Series and Causality Analysis
Focuses on the dynamic properties of financial data over time. This includes Unit Root tests (ADF, KPSS, Phillips-Perron) to determine if a series is stationary, Cointegration tests (Engle-Granger, Johansen) to find stable long-term relationships between non-stationary assets, and Granger Causality to see if one series helps predict another. It also supports Vector Autoregression (VAR) and forecast evaluation using the Diebold-Mariano test.

For details, see [Time Series and Causality Analysis](#10.2).

Sources: [financetoolkit/econometrics/unitroot_model.py](), [financetoolkit/econometrics/causality_model.py](), [financetoolkit/econometrics/forecast_evaluation_model.py:41-82]()

### Causal Inference and Event Studies
These methods isolate the impact of specific "treatments" or events on financial assets. The module supports Instrumental Variables (2SLS) to handle endogeneity, Difference-in-Differences (DiD) for policy impact, and Synthetic Control methods. The Event Study implementation follows the MacKinlay (1997) methodology to calculate Abnormal Returns (AR) and Cumulative Abnormal Returns (CAR) around corporate events like earnings calls or M&A announcements.

For details, see [Causal Inference and Event Studies](#10.3).

Sources: [financetoolkit/econometrics/causal_inference_model.py:27-68](), [financetoolkit/econometrics/event_study_model.py:12-52]()

## Code Entity Association

The following table maps common econometric concepts to their specific implementations within the toolkit.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **OLS Regression** | `get_ols` | [financetoolkit/econometrics/regression_model.py]() |
| **Fixed Effects** | `get_fixed_effects` | [financetoolkit/econometrics/panel_data_model.py]() |
| **Unit Root (ADF)** | `get_augmented_dickey_fuller` | [financetoolkit/econometrics/unitroot_model.py]() |
| **Event Study** | `get_event_study` | [financetoolkit/econometrics/event_study_model.py]() |
| **2SLS IV** | `get_iv_2sls` | [financetoolkit/econometrics/causal_inference_model.py]() |
| **Diebold-Mariano** | `get_diebold_mariano_test` | [financetoolkit/econometrics/forecast_evaluation_model.py]() |

## Initialization and Usage

The module is typically initialized through the main `Toolkit` class. It utilizes the historical data already fetched by the controller to perform statistical tests.

```python
from financetoolkit import Toolkit

# Initialize with desired tickers
companies = Toolkit(["AAPL", "MSFT", "GOOGL"], api_key="YOUR_API_KEY")

# Access econometrics methods
# Example: Perform an ARCH-LM test for volatility clustering
arch_test = companies.econometrics.get_arch_lm_test(period="daily", lags=5)
```
Sources: [financetoolkit/econometrics/econometrics_controller.py:80-87](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-98]()

---

