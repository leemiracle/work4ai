<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Two-Pass Security Analysis · fetched 2026-11-22 -->

# Two-Pass Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution-core/pom.xml](distribution-core/pom.xml)
- [security-analysis/pom.xml](security-analysis/pom.xml)
- [security-analysis/twopass-security-analysis/pom.xml](security-analysis/twopass-security-analysis/pom.xml)
- [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java](security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java)
- [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java](security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java)
- [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java](security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java)
- [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java](security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java)
- [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java](security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java)
- [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReportsTest.java](security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReportsTest.java)
- [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java](security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java)
- [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java](security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java)
- [security-analysis/twopass-security-analysis/src/test/resources/config.yml](security-analysis/twopass-security-analysis/src/test/resources/config.yml)

</details>



## Purpose and scope

The `twopass-security-analysis` module provides a `SecurityAnalysisProvider` that runs a first security-analysis pass over all contingencies, then selectively re-runs contingencies that did not converge or changed a phase tap changer. It merges the pass results into a `SecurityAnalysisReport` and records workflow events in a `ReportNode` tree. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:32-38]()

This page covers the module’s provider integration, configuration parameters, execution flow, selection and result handling, and reporting. The module is included in the `powsybl-security-analysis` Maven aggregator and depends on the security-analysis API, contingency API, IIDM API, and commons. [security-analysis/pom.xml:21-29]() [security-analysis/twopass-security-analysis/pom.xml:18-20]() [security-analysis/twopass-security-analysis/pom.xml:38-67]()

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:32-38]() [security-analysis/pom.xml:21-29]() [security-analysis/twopass-security-analysis/pom.xml:18-20]() [security-analysis/twopass-security-analysis/pom.xml:38-67]()

## Module and code-entity map

The user-facing concept of “two-pass security analysis” maps to three primary implementation entities: `TwoPassSecurityAnalysisProvider` is the service entry point, `TwoPassSecurityAnalysisParameters` holds the provider names, and `TwoPassSecurityAnalysis` implements the workflow. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:28-45]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:17-34]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:32-50]()

**Diagram: Concept-to-implementation map**

```mermaid
flowchart LR
    UserConcept["Two-pass security analysis"] --> Provider["TwoPassSecurityAnalysisProvider"]
    Provider --> Entry["SecurityAnalysisProvider.run"]
    Entry --> Parameters["TwoPassSecurityAnalysisParameters"]
    Entry --> Workflow["TwoPassSecurityAnalysis.run"]
    Workflow --> First["firstProvider.run"]
    Workflow --> Select["selectContingenciesForSecondPass"]
    Select --> Second["runSecondPassAnalysis"]
    Second --> Merge["mergeResults"]
    Workflow --> Reports["TwoPassSecurityAnalysisReports"]
```

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:28-45]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:79-120]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:16-54]()

At the build level, the artifact is `powsybl-twopass-security-analysis`, with the Java module name `com.powsybl.iidm.twopass.security.analysis`. [security-analysis/twopass-security-analysis/pom.xml:18-35]()

| Concern | Code entity | Role |
|---|---|---|
| Provider discovery and invocation | `TwoPassSecurityAnalysisProvider` | Implements `SecurityAnalysisProvider`; annotated for automatic service registration. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:34-45]() |
| Workflow orchestration | `TwoPassSecurityAnalysis` | Fetches contingencies, runs passes, selects second-pass work, and combines reports. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:79-120]() |
| Configuration | `TwoPassSecurityAnalysisParameters` | Stores the first- and second-pass provider names as a `SecurityAnalysisParameters` extension. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:22-52]() |
| Workflow reporting | `TwoPassSecurityAnalysisReports` | Adds named workflow events and values to `ReportNode`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:16-54]() |

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:34-45]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:79-120]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:22-52]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:16-54]() [security-analysis/twopass-security-analysis/pom.xml:18-35]()

## Provider and invocation

`TwoPassSecurityAnalysisProvider` implements `SecurityAnalysisProvider`, exposes the name `TwoPassSecurityAnalysis`, and returns the current `PowsyblCoreVersion` as its version. Its `@AutoService(SecurityAnalysisProvider.class)` annotation enables service discovery. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:34-50]()

The provider’s `run` method requires non-null network, working variant ID, contingency provider, and run parameters. It obtains `TwoPassSecurityAnalysisParameters` from the run parameters’ `SecurityAnalysisParameters` extension; if the extension is absent, it attempts to load the parameters from `PlatformConfig.defaultConfig()`. It then constructs `TwoPassSecurityAnalysis` and returns the future from `analysis.run()`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:59-90]()

The analysis constructor resolves provider names using `SecurityAnalysisProvider.findAll()` and matches by `getName()`. It rejects either selected provider if its name is `TwoPassSecurityAnalysis`, preventing the two-pass provider from being nested as one of its own passes. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:50-77]()

**Diagram: Provider call path**

```mermaid
sequenceDiagram
    participant Caller as "Security-analysis caller"
    participant Provider as "TwoPassSecurityAnalysisProvider.run"
    participant Config as "TwoPassSecurityAnalysisParameters"
    participant Workflow as "TwoPassSecurityAnalysis.run"
    participant First as "firstProvider.run"
    participant Second as "secondProvider.run"

    Caller->>Provider: "run(network, workingVariantId, contingenciesProvider, runParameters)"
    Provider->>Config: "getExtension(TwoPassSecurityAnalysisParameters.class)"
    alt "Extension absent"
        Provider->>Config: "load(PlatformConfig.defaultConfig())"
    end
    Provider->>Workflow: "construct with configured providers"
    Workflow->>First: "run all contingencies"
    First-->>Workflow: "CompletableFuture<SecurityAnalysisReport>"
    Workflow->>Second: "run selected contingencies when needed"
    Second-->>Workflow: "CompletableFuture<SecurityAnalysisReport>"
    Workflow-->>Caller: "CompletableFuture<SecurityAnalysisReport>"
```

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisProvider.java:59-90]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:50-77]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:82-120]()

## Parameters and configuration

`TwoPassSecurityAnalysisParameters` extends `AbstractExtension<SecurityAnalysisParameters>` and has the extension name `twopass-security-analysis-parameters`. Its two settings are `firstProviderName` and `secondProviderName`, exposed through getters and fluent setters. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:10-52]()

The parameter class supports loading from `PlatformConfig`, loading from a `Map<String, String>`, and updating an existing instance from a property map. Platform configuration reads the two properties from the module config named by `NAME`; map updates change only properties present in the map. The fields are initially unset, so provider names must be supplied through configuration or setters before the analysis can resolve them. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:24-34]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:59-80]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java:28-37]()

The test configuration demonstrates the expected property names and an example pairing: `LoadFlow` for the first pass and `DynaFlow` for the second. [security-analysis/twopass-security-analysis/src/test/resources/config.yml:1-3]() The configuration-loading test verifies that those names are loaded from YAML. [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java:42-55]()

| Property | Meaning | Example |
|---|---|---|
| `firstProviderName` | Name resolved for the first-pass `SecurityAnalysisProvider`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:26-42]() | `LoadFlow` [security-analysis/twopass-security-analysis/src/test/resources/config.yml:1-3]() |
| `secondProviderName` | Name resolved for the second-pass `SecurityAnalysisProvider`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:32-52]() | `DynaFlow` [security-analysis/twopass-security-analysis/src/test/resources/config.yml:1-3]() |

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParameters.java:10-80]() [security-analysis/twopass-security-analysis/src/test/resources/config.yml:1-3]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java:42-55]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java:28-37]()

## Two-pass algorithm and data flow

`TwoPassSecurityAnalysis.run()` creates a two-pass report node, obtains all contingencies from `ContingenciesProvider`, reports their count, and starts the first provider with the network, working variant ID, contingency provider, and original run parameters. The asynchronous continuation passes the first report to `processFirstPassResults`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:82-102]()

`processFirstPassResults` calls `selectContingenciesForSecondPass` using the first-pass `SecurityAnalysisResult` and the previously fetched contingency list. If the selected list is empty, it returns the first report directly. Otherwise, it runs the second provider on the selected contingencies and combines the reports through `mergeResults`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:104-120]()

The workflow selects contingencies whose first-pass result did not converge or changed a phase tap changer. The selection method maps all contingencies by ID and filters the first-pass post-contingency results using `requiresSecondPass`; the class documentation states the selection criteria. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:32-35]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:123-134]()

**Diagram: Two-pass data flow**

```mermaid
flowchart TD
    Start["TwoPassSecurityAnalysis.run"] --> GetAll["ContingenciesProvider.getContingencies(network)"]
    GetAll --> First["firstProvider.run(network, workingVariantId, contingenciesProvider, runParameters)"]
    First --> FirstResults["SecurityAnalysisReport.getResult"]
    FirstResults --> Select["selectContingenciesForSecondPass"]
    Select --> Decision{"Selected contingencies empty?"}
    Decision -->|"Yes"| ReturnFirst["Return firstReport"]
    Decision -->|"No"| RunSecond["runSecondPassAnalysis(contingenciesForSecondPass)"]
    RunSecond --> SecondReport["secondReport"]
    SecondReport --> Merge["mergeResults(firstReport, secondReport)"]
    ReturnFirst --> Output["SecurityAnalysisReport"]
    Merge --> Output
```

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:82-120]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:123-134]()

The tests exercise a first-pass post-contingency result that is not converged and a second-pass result that is converged with two limit violations; the returned report contains the second-pass result for that contingency. Another test checks that a contingency not requiring a second pass remains represented alongside a contingency reprocessed in pass two. [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:77-113]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:115-144]()

If the asynchronous workflow completes exceptionally in the `run()` chain, the handler logs the error and returns a `SecurityAnalysisReport` containing `SecurityAnalysisResult.empty()`. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:96-101]()

Sources: [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:77-113]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:115-144]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:96-101]()

## Reporting

The workflow uses `TwoPassSecurityAnalysisReports` to add child nodes to the supplied `ReportNode`. `createTwoPassSecurityAnalysisReportNode` creates the workflow node with message template `core.securityAnalysis.twoPass.start` and a typed `networkId` value. Subsequent methods report the total contingency count, first-pass provider, number of contingencies requiring pass two, and second-pass provider. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:21-54]()

`TwoPassSecurityAnalysis.run()` obtains the parent report node from `runParameters.getReportNode()` and attaches the two-pass workflow node beneath it. It reports the total count before starting the first pass, reports the first-pass provider, then records the second-pass-required count and, when applicable, the second-pass provider. [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:82-95]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:104-120]()

| Report event | Message template | Values |
|---|---|---|
| Workflow started | `core.securityAnalysis.twoPass.start` | `networkId` (typed as `TypedValue.ID`) [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:21-25]() |
| Contingencies counted | `core.securityAnalysis.twoPass.totalContingencies` | `count` [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:28-33]() |
| First pass started | `core.securityAnalysis.twoPass.firstPassStarted` | `providerName` [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:35-40]() |
| Second-pass requirement recorded | `core.securityAnalysis.twoPass.secondPassRequired` | `count` [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:42-47]() |
| Second pass started | `core.securityAnalysis.twoPass.secondPassStarted` | `providerName` [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:49-54]() |

Sources: [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisReports.java:21-54]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:82-95]() [security-analysis/twopass-security-analysis/src/main/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysis.java:104-120]()

## Testing and behavioral checks

`TwoPassSecurityAnalysisTest` constructs the analysis with mocked first and second providers, a mocked `ContingenciesProvider`, and a `ReportNode` attached to `SecurityAnalysisRunParameters`. Its tests verify selective pass-two execution and result combination for sample contingency results. [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:41-75]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:77-144]()

The parameter tests check unset initial provider names, the extension name, setters, and partial map updates. The provider test checks the provider name and version and confirms YAML loading of the configured provider names. [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java:28-86]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java:32-55]()

Sources: [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisTest.java:41-144]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/parameters/TwoPassSecurityAnalysisParametersTest.java:28-86]() [security-analysis/twopass-security-analysis/src/test/java/com/powsybl/twopasssecurity/security/analysis/TwoPassSecurityAnalysisHandlerProviderTest.java:32-55]()

---

