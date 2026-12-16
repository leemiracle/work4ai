<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 9 Testing Framework · fetched 2026-11-12 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs](Algorithm.CSharp/BasicTemplateFrameworkAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesAlgorithm.cs)
- [Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs](Algorithm.CSharp/BasicTemplateFuturesConsolidationAlgorithm.cs)
- [Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/BlackLittermanPortfolioOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs](Algorithm.CSharp/CoarseFineFundamentalRegressionAlgorithm.cs)
- [Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs](Algorithm.CSharp/CoarseFundamentalTop3Algorithm.cs)
- [Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/CompositeAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs](Algorithm.CSharp/MeanVarianceOptimizationFrameworkAlgorithm.cs)
- [Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs](Algorithm.CSharp/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.cs)
- [Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs](Algorithm.CSharp/ScheduledUniverseSelectionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs](Algorithm.CSharp/SectorExposureRiskFrameworkAlgorithm.cs)
- [Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/StandardDeviationExecutionModelRegressionAlgorithm.cs)
- [Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs](Algorithm.CSharp/VolumeWeightedAveragePriceExecutionModelRegressionAlgorithm.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py](Algorithm.Framework/Alphas/BasePairsTradingAlphaModel.py)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.cs)
- [Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py](Algorithm.Framework/Alphas/PearsonCorrelationPairsTradingAlphaModel.py)
- [Algorithm.Python/BasicTemplateFrameworkAlgorithm.py](Algorithm.Python/BasicTemplateFrameworkAlgorithm.py)
- [Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py](Algorithm.Python/ManuallyRemovedConsolidatorsAlgorithm.py)
- [Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py](Algorithm.Python/PearsonCorrelationPairsTradingAlphaModelFrameworkAlgorithm.py)
- [Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj](Algorithm.Python/QuantConnect.Algorithm.PythonTools.pyproj)
- [Common/Python/BasePythonWrapper.cs](Common/Python/BasePythonWrapper.cs)
- [Engine/Results/RegressionResultHandler.cs](Engine/Results/RegressionResultHandler.cs)
- [Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs](Tests/Algorithm/Framework/Alphas/BasePairsTradingAlphaModelTests.cs)
- [Tests/AlgorithmRunner.cs](Tests/AlgorithmRunner.cs)
- [Tests/Python/BasePythonWrapperTests.cs](Tests/Python/BasePythonWrapperTests.cs)
- [Tests/RegressionTests.cs](Tests/RegressionTests.cs)

</details>



The LEAN Testing Framework provides a high-level, automated infrastructure for validating the trading engine's core logic, brokerage integrations, and algorithm performance. With a suite of over 12,000 unit tests and 140+ regression algorithms, it ensures that changes to the codebase do not introduce regressions in mathematical calculations, data processing, or trade execution.

Sources: [Tests/RegressionTests.cs:25-29](), [Tests/AlgorithmRunner.cs:45-58]()

## Testing Ecosystem Overview

The framework is primarily built on **NUnit** and is integrated into the LEAN solution via the `QuantConnect.Tests` project. It spans from low-level unit tests of technical indicators to full-scale backtesting of complex algorithms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Validate Engine Stability & Correctness"]
    end

    subgraph "Code Entity Space"
        QT["QuantConnect.Tests"]
        RT["RegressionTests.cs"]
        AR["AlgorithmRunner.cs"]
        PP["PythonPackagesTests.cs"]
    end

    Req --> QT
    QT --> RT
    QT --> PP
    RT -- "invokes" --> AR

    style Req fill:none,stroke-dasharray: 5 5
    style AR fill:none,stroke-width:2px
```

Sources: [Tests/RegressionTests.cs:27-32](), [Tests/AlgorithmRunner.cs:45-58]()

---

## Test Architecture

The structural organization of LEAN's testing suite relies on NUnit test fixtures, custom categories, test data management, and automated continuous integration pipelines via GitHub Actions. These architectures ensure that tests can be partitioned, run locally, or distributed across sharded CI/CD workflows.

For detailed information on test project layouts, categories (`TravisExclude`, `RegressionTests`), data setups, and CI/CD pipeline definitions, see [Test Architecture](#9.1).

Sources: [Tests/RegressionTests.cs:27-28]()

---

## Unit Testing

LEAN employs extensive unit testing to verify the mathematical integrity of its over 200 technical indicators, custom data types, and Python interoperability components (`Python.NET`). These tests run independently of full engine execution to validate individual methods and helper structures quickly.

For details on component-level testing organizations, indicator test helpers, and Python package validation suites, see [Unit Testing](#9.2).

Sources: [Tests/Python/BasePythonWrapperTests.cs]()

---

## Regression Testing

Regression testing is the cornerstone of LEAN's stability. It uses the `IRegressionAlgorithmDefinition` interface to define expected outcomes for specific algorithms. When a regression test runs, `AlgorithmRunner` executes the strategy and validates the resulting statistics against expected values defined in the algorithm class using `RegressionResultHandler`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Strat["Algorithm Strategy Expected Outcomes"]
    end

    subgraph "Code Entity Space"
        IRAD["IRegressionAlgorithmDefinition"]
        AR["AlgorithmRunner.cs"]
        RRH["RegressionResultHandler.cs"]
        AM["AlgorithmManager"]
        RT["RegressionTests.cs"]
    end

    Strat --> IRAD
    IRAD --> RT
    RT -- "invokes" --> AR
    AR -- "configures" --> RRH
    AR -- "executes" --> AM
    AM -- "outputs statistics" --> RT

    style Strat fill:none,stroke-dasharray: 5 5
    style RRH fill:none,stroke-width:2px
```

For details on `AlgorithmRunner`, `IRegressionAlgorithmDefinition`, statistics validation, and regression workflows, see [Regression Testing](#9.3).

Sources: [Tests/RegressionTests.cs:30-63](), [Tests/AlgorithmRunner.cs:47-59](), [Engine/Results/RegressionResultHandler.cs:39-64]()

---

