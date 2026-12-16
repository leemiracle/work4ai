<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 6 Power System Analysis · fetched 2026-11-22 -->

# Power System Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/itools/security-analysis.md](docs/user/itools/security-analysis.md)
- [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java](loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java)
- [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java](security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java)
- [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java](security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java)

</details>



## Purpose and scope

This section introduces the power-system analysis capabilities exposed by powsybl-core and how they fit together. It is a parent page: each study area is summarized here, with implementation and usage details delegated to its child page.

The available code shows load-flow configuration in `LoadFlowParameters` and security-analysis result handling in `Security`; the security-analysis iTools command documents how a case, optional contingencies, parameters, and outputs are assembled. [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java:56-85](), [docs/user/itools/security-analysis.md:3-15]()

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java:56-85](), [docs/user/itools/security-analysis.md:3-15]()

## Overview

Analysis workflows use a network case as their subject and may combine a base-state calculation with studies of contingencies or faults. Load-flow parameters include voltage initialization, active-power balancing, connected-component scope, and DC-related options. Security-analysis results can represent pre-contingency and post-contingency violations, while the iTools command accepts contingency, strategy, action, and parameter files. [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:36-87](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:106-121](), [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107](), [docs/user/itools/security-analysis.md:23-54]()

The diagram maps study concepts to code entities that are visible in the provided source. It is an orientation aid, not a complete dependency or execution-flow diagram.

**Diagram: Analysis concepts and code entities**

```mermaid
flowchart LR
    CASE["Network case"] --> LF["Load-flow configuration"]
    LF --> LFP["LoadFlowParameters"]
    CASE --> SA["Security analysis"]
    SA --> SEC["Security"]
    SA --> PRE["LimitViolationsResult"]
    SA --> POST["PostContingencyResult"]
    POST --> CONT["Contingency"]
    SA --> CLI["itools security-analysis"]
    CLI --> CASEARG["--case-file"]
    CLI --> CONTARG["--contingencies-file"]
    CLI --> PARAMARG["--parameters-file"]
```

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java:36-57](), [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107](), [docs/user/itools/security-analysis.md:23-54]()

### Analysis areas

| Study area | High-level role | Details |
|---|---|---|
| Computation framework | Common execution concerns for analysis tasks. | For details, see [Computation Framework](#6.1). |
| Load flow | Configures steady-state network calculations; `LoadFlowParameters` includes initialization and balancing options. [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34]() [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:36-87]() | For details, see [Load Flow](#6.2). |
| Contingency management | Supplies events considered in security studies; the security-analysis command supports contingency inputs. [docs/user/itools/security-analysis.md:62-74]() | For details, see [Contingency Management](#6.3). |
| Security analysis | Organizes base-state and post-contingency results, including limit violations and operator-strategy results. [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107]() | For details, see [Security Analysis](#6.4). |
| Sensitivity analysis | A separate analysis area in this section’s scope; details are covered by the child page. | For details, see [Sensitivity and Short-Circuit Analysis](#6.5). |
| Short-circuit analysis | A separate analysis area in this section’s scope; details are covered by the child page. | For details, see [Sensitivity and Short-Circuit Analysis](#6.5). |
| Dynamic simulation | A separate analysis area in this section’s scope; details are covered by the child page. | For details, see [Dynamic Simulation](#6.6). |

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:36-87](), [docs/user/itools/security-analysis.md:62-74](), [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107]()

### Security-analysis workflow in code

The documented command takes a case file and can additionally take contingency, parameter, strategy, and action files. Its documented results can be printed or written to a file; the security result model exercised in the test includes pre-contingency violations, post-contingency results, and operator-strategy results. [docs/user/itools/security-analysis.md:23-54](), [docs/user/itools/security-analysis.md:62-74](), [docs/user/itools/security-analysis.md:90-126](), [docs/user/itools/security-analysis.md:143-150](), [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107]()

**Diagram: Security-analysis inputs and result entities**

```mermaid
flowchart LR
    CASE["--case-file"] --> CMD["itools security-analysis"]
    CONT["--contingencies-file"] --> CMD
    PARAM["--parameters-file"] --> CMD
    ACTIONS["--actions-file"] --> CMD
    STRATEGIES["--strategies-file"] --> CMD
    CMD --> BASE["LimitViolationsResult"]
    CMD --> POST["PostContingencyResult"]
    POST --> STATUS["PostContingencyComputationStatus"]
    CMD --> OPS["OperatorStrategyResult"]
    BASE --> VIOL["LimitViolation"]
    POST --> VIOL
```

Sources: [docs/user/itools/security-analysis.md:23-54](), [docs/user/itools/security-analysis.md:62-74](), [docs/user/itools/security-analysis.md:90-126](), [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107]()

## Computation Framework

The computation framework is a cross-cutting topic for analysis execution. This page leaves its API, execution environments, local configuration, and iTools command framework to the child page.

For details, see [Computation Framework](#6.1).

Sources: [docs/user/itools/security-analysis.md:23-54]()

## Load Flow

`LoadFlowParameters` is the visible configuration entry point in the provided load-flow source. It defines options including voltage initialization mode, active-power balance type, component mode, and defaults for DC-related behavior. Parameters can be loaded from the default platform configuration or from a supplied `PlatformConfig`. [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:36-87](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:106-140]()

For provider APIs, parameter loaders, validation tools, and results completion, see [Load Flow](#6.2).

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:36-87](), [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:106-140]()

## Contingency Management

Contingency inputs connect event definitions to security analysis. The iTools security-analysis documentation describes configurable contingency providers and accepts a contingency file; it identifies JSON and Groovy DSL as supported input forms in the documented command configuration. [docs/user/itools/security-analysis.md:9-19](), [docs/user/itools/security-analysis.md:62-88]()

For contingency elements, list-selection approaches, and the Groovy DSL, see [Contingency Management](#6.3).

Sources: [docs/user/itools/security-analysis.md:9-19](), [docs/user/itools/security-analysis.md:62-88]()

## Security Analysis

Security analysis brings together a base case, contingencies, and optional operator strategies. The security-analysis test constructs results containing pre-contingency violations, a post-contingency result with a computation status, and operator-strategy results. The `Security` utility also exposes limit-checking methods for a network and limit configuration. [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107](), [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java:56-103]()

The iTools command can print results or write them to an output file, and supports options for filtering limit types and supplying monitoring, actions, strategies, and parameter files. [docs/user/itools/security-analysis.md:23-54](), [docs/user/itools/security-analysis.md:90-153]()

For providers, result serialization, violations, interceptors, preprocessors, monitors, and the command implementation, see [Security Analysis](#6.4).

Sources: [security-analysis/security-analysis-api/src/test/java/com/powsybl/security/SecurityTest.java:59-107](), [security-analysis/security-analysis-api/src/main/java/com/powsybl/security/Security.java:56-103](), [docs/user/itools/security-analysis.md:23-54](), [docs/user/itools/security-analysis.md:90-153]()

## Sensitivity and Short-Circuit Analysis

Sensitivity analysis and short-circuit analysis are grouped here as complementary study areas. The supplied source excerpts do not provide implementation details for these APIs, so this parent page leaves their concepts and usage to the child page.

For sensitivity factors, providers, results writers, faults, parameters, and fault results, see [Sensitivity and Short-Circuit Analysis](#6.5).

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34]()

## Dynamic Simulation

Dynamic simulation is part of the analysis scope and is documented in its own child page. The supplied source excerpts do not provide implementation details for the dynamic-simulation API.

For providers, run parameters, curves and event models, scripting, iTools commands, and dynamic-security analysis, see [Dynamic Simulation](#6.6).

Sources: [loadflow/loadflow-api/src/main/java/com/powsybl/loadflow/LoadFlowParameters.java:28-34]()

---

