<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 6 Web, JavaScript and Runtime Observation · fetched 2026-11-19 -->

# Web, JavaScript and Runtime Observation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/CdpCaptureEventBodyShapes.ts](src/browser/CdpCaptureEventBodyShapes.ts)
- [src/browser/CdpCaptureEventHandlers.ts](src/browser/CdpCaptureEventHandlers.ts)
- [src/browser/CdpCaptureEventState.ts](src/browser/CdpCaptureEventState.ts)
- [src/browser/CdpCaptureEvents.eventBudget.test.ts](src/browser/CdpCaptureEvents.eventBudget.test.ts)
- [src/browser/CdpCaptureEvents.redirectBodyShape.test.ts](src/browser/CdpCaptureEvents.redirectBodyShape.test.ts)
- [src/browser/CdpCaptureEvents.shapeBudget.test.ts](src/browser/CdpCaptureEvents.shapeBudget.test.ts)
- [src/browser/CdpCaptureEvents.ts](src/browser/CdpCaptureEvents.ts)
- [src/browser/CdpConnection.ts](src/browser/CdpConnection.ts)
- [src/browser/CdpObservationSession.ts](src/browser/CdpObservationSession.ts)
- [src/browser/CdpSafeMetadata.test.ts](src/browser/CdpSafeMetadata.test.ts)
- [src/browser/CdpSafeMetadata.ts](src/browser/CdpSafeMetadata.ts)
- [src/domain/browserSession.ts](src/domain/browserSession.ts)
- [src/domain/javascript/electronStaticAnalysisIdentity.test.ts](src/domain/javascript/electronStaticAnalysisIdentity.test.ts)
- [src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts](src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts)
- [src/domain/javascript/javascriptCommonJsExportReceivers.ts](src/domain/javascript/javascriptCommonJsExportReceivers.ts)
- [src/domain/javascript/javascriptElectronAppPathChanges.ts](src/domain/javascript/javascriptElectronAppPathChanges.ts)
- [src/domain/javascript/javascriptElectronMemberWrites.ts](src/domain/javascript/javascriptElectronMemberWrites.ts)
- [src/domain/javascript/javascriptMemberMutationCoverage.test.ts](src/domain/javascript/javascriptMemberMutationCoverage.test.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.test.ts](src/domain/javascript/javascriptSemanticAmbientWrites.test.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.ts](src/domain/javascript/javascriptSemanticAmbientWrites.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts](src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts](src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts](src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts](src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.ts](src/domain/javascript/javascriptSemanticAnalysis.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts](src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts](src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.test.ts](src/domain/javascript/javascriptSemanticCallResolution.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.ts](src/domain/javascript/javascriptSemanticCallResolution.ts)
- [src/domain/javascript/javascriptSemanticChildProcesses.test.ts](src/domain/javascript/javascriptSemanticChildProcesses.test.ts)
- [src/domain/javascript/javascriptSemanticIr.ts](src/domain/javascript/javascriptSemanticIr.ts)
- [src/domain/javascript/javascriptSemanticMemberMutations.ts](src/domain/javascript/javascriptSemanticMemberMutations.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.test.ts](src/domain/javascript/javascriptSemanticMutationInitializers.test.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.ts](src/domain/javascript/javascriptSemanticMutationInitializers.ts)
- [src/domain/javascript/javascriptSemanticProjection.ts](src/domain/javascript/javascriptSemanticProjection.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.test.ts](src/domain/javascript/javascriptSemanticPropertyPaths.test.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.ts](src/domain/javascript/javascriptSemanticPropertyPaths.ts)
- [src/domain/javascript/javascriptSemanticReturnedReferences.ts](src/domain/javascript/javascriptSemanticReturnedReferences.ts)
- [src/domain/javascript/javascriptSemanticReturns.ts](src/domain/javascript/javascriptSemanticReturns.ts)
- [src/domain/javascript/javascriptSemanticState.ts](src/domain/javascript/javascriptSemanticState.ts)
- [src/domain/javascript/javascriptSemanticTypedArrays.ts](src/domain/javascript/javascriptSemanticTypedArrays.ts)
- [src/domain/javascript/javascriptSemanticValues.ts](src/domain/javascript/javascriptSemanticValues.ts)
- [src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts](src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts)
- [src/domain/jsonShape.admission.test.ts](src/domain/jsonShape.admission.test.ts)
- [src/domain/jsonShape.test.ts](src/domain/jsonShape.test.ts)
- [src/domain/jsonShape.ts](src/domain/jsonShape.ts)
- [src/domain/webMcpDiscovery.ts](src/domain/webMcpDiscovery.ts)
- [src/domain/webScreenshot.ts](src/domain/webScreenshot.ts)
- [tests/acceptance/applications/exportedFunctionBindingsCli.test.ts](tests/acceptance/applications/exportedFunctionBindingsCli.test.ts)
- [tests/acceptance/applications/javascriptChildHandleOwnership.test.ts](tests/acceptance/applications/javascriptChildHandleOwnership.test.ts)
- [tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts](tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts)
- [tests/acceptance/applications/javascriptWorkerUrlCli.test.ts](tests/acceptance/applications/javascriptWorkerUrlCli.test.ts)
- [tests/boundary/browser/browserLifecycleFollowup.test.ts](tests/boundary/browser/browserLifecycleFollowup.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts](tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts](tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.network.test.ts](tests/boundary/browser/cdpBrowserProvider.network.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts](tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts](tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts](tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts)
- [tests/boundary/browser/cdpConnection.test.ts](tests/boundary/browser/cdpConnection.test.ts)
- [tests/boundary/browser/cdpJsonShapeComparison.test.ts](tests/boundary/browser/cdpJsonShapeComparison.test.ts)
- [tests/boundary/browser/cdpObservationResourceTypes.test.ts](tests/boundary/browser/cdpObservationResourceTypes.test.ts)
- [tests/boundary/browser/cdpObservationWindowBuffer.test.ts](tests/boundary/browser/cdpObservationWindowBuffer.test.ts)
- [tests/boundary/browser/cdpObservationWindowScope.test.ts](tests/boundary/browser/cdpObservationWindowScope.test.ts)
- [tests/boundary/cli/javascriptLogicalChainScaling.test.ts](tests/boundary/cli/javascriptLogicalChainScaling.test.ts)
- [tests/fixtures/fakeCdpBrowser.ts](tests/fixtures/fakeCdpBrowser.ts)
- [tests/fixtures/fakeCdpBrowserEvents.ts](tests/fixtures/fakeCdpBrowserEvents.ts)
- [tests/fixtures/fakeCdpBrowserResults.ts](tests/fixtures/fakeCdpBrowserResults.ts)
- [tests/fixtures/fakeCdpBrowserTypes.ts](tests/fixtures/fakeCdpBrowserTypes.ts)

</details>



## Purpose and scope

This parent page maps REA’s web and runtime analysis lane: CDP browser observation, Playwright and Electron scenarios, JavaScript static and semantic analysis, application workflows, network captures and script export, and agent environments. It connects observations from running applications with analysis of their JavaScript artifacts; the child pages cover implementation details. [src/browser/CdpObservationSession.ts:74-90]() [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]()

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]()

## CDP Browser Observation

REA’s CDP observation path uses `CdpConnection` to send protocol commands and receive events. `observeCdpSession` enables page, network, and performance events, then records a bounded observation window and returns a timeline, completeness information, and limitations. [src/browser/CdpConnection.ts:25-33]() [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:96-116]() [src/browser/CdpObservationSession.ts:165-190]()

Capture-event handling also records sanitized script metadata, including declared source-map URLs. `safeResponseMetadata` projects an allowlisted subset of response metadata rather than retaining raw headers. For details, see [CDP Browser Observation](#6.1). [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

### Diagram: CDP Browser Observation Pipeline

```mermaid
graph TD
    BrowserObservation["Natural language: observe a running browser"] -->|"attaches through"| CdpConnection["CdpConnection"]
    CdpConnection -->|"commands and events"| ObserveSession["observeCdpSession"]
    ObserveSession -->|"arms and collects"| CaptureTimeline["TimelineCapture"]
    CaptureTimeline -->|"returns"| WebObservationSession["WebObservationSession"]
    CaptureEvents["CDP scriptParsed and response events"] -->|"projects safe metadata"| SafeResponseMetadata["safeResponseMetadata"]
```

Sources: [src/browser/CdpConnection.ts:25-33]() [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:96-116]() [src/browser/CdpObservationSession.ts:165-190]() [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

## Scenario Capture (Playwright and Electron)

Scenario capture is the active counterpart to CDP observation: it is the lane for reproducible browser and Electron interactions, sessions, events, and artifacts. For implementation details, including the Playwright provider and Electron inspection boundary, see [Scenario Capture (Playwright and Electron)](#6.2).

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:145-179]()

### Diagram: Scenario Capture and Runtime Observation

```mermaid
graph TD
    UserScenario["Natural language: reproduce an application workflow"] -->|"browser scenario"| PlaywrightProvider["PlaywrightBrowserScenarioProvider"]
    UserScenario -->|"Electron scenario"| ElectronProvider["Electron active provider and hook"]
    PlaywrightProvider -->|"records"| ScenarioSession["Scenario sessions, events, and artifacts"]
    ElectronProvider -->|"inspects"| ElectronScope["Electron file scope"]
    ScenarioSession -->|"can inform"| RuntimeObservation["Runtime evidence"]
```

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:145-179]()

## JavaScript Static and Semantic Analysis

REA’s JavaScript semantic analysis recovers bindings, aliases, and module links from parsed source. Its semantic projection collects callable identities and import/export relationships; the analysis state tracks scopes, bindings, member effects, and resource limits. Semantic value evaluation and mutation handling support reasoning about values and writes without treating the analysis as runtime execution. [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]() [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:53-73]() [src/domain/javascript/javascriptSemanticState.ts:89-117]() [src/domain/javascript/javascriptSemanticValues.ts:82-90]()

This lane complements browser and scenario observations: static analysis describes relationships recoverable from source, while runtime observation records bounded evidence from a live target. For details, including AST inspection, semantic IR, bundler adapters, source maps, and analysis worker isolation, see [JavaScript Static and Semantic Analysis](#6.3). [src/browser/CdpObservationSession.ts:165-190]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]()

### Diagram: JavaScript Source to Semantic Entities

```mermaid
graph TD
    JavaScriptSource["Natural language: inspect a JavaScript artifact"] -->|"parsed and traversed by"| SemanticAnalysis["JavaScript semantic analysis"]
    SemanticAnalysis -->|"recovers"| SemanticBindings["JavaScriptSemanticBinding"]
    SemanticAnalysis -->|"collects"| SemanticCallables["JavaScriptSemanticCallable"]
    SemanticAnalysis -->|"projects"| ModuleLinks["JavaScriptSemanticModuleLink"]
    SemanticAnalysis -->|"tracks"| MemberEffects["JavaScriptSemanticMemberEffect"]
```

Sources: [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]() [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:53-73]() [src/domain/javascript/javascriptSemanticState.ts:89-117]()

## Application Workflows and Version Comparison

Application workflows connect artifact-level analysis and runtime evidence to higher-level questions about features and version changes. This is the lane for application graph projection, feature tracing, source-to-bundle comparison, reference-source classification, and Electron boundary call paths. For details, see [Application Workflows and Version Comparison](#6.4).

Sources: [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:151-163]()

### Diagram: Application Questions and Code Entities

```mermaid
graph TD
    ApplicationQuestion["Natural language: trace a feature across builds"] -->|"projects"| ApplicationGraph["Application graph projection"]
    ApplicationGraph -->|"connects"| ModuleLinks["JavaScriptSemanticModuleLink"]
    ApplicationGraph -->|"relates"| Callables["JavaScriptSemanticCallable"]
    VersionQuestion["Natural language: compare source and bundle"] -->|"uses"| SourceBundleComparison["compare_source_to_bundle"]
    SourceBundleComparison -->|"informs"| FeatureTrace["trace_application_feature"]
    VersionQuestion -->|"uses"| VersionComparison["compare_application_versions"]
```

Sources: [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]()

## Web Network Captures and Script Export

Network capture ingestion and script export provide another route from observed traffic to JavaScript artifacts for analysis. This child page covers historical HAR/qlog ingestion, the mitmproxy bridge, packet-capture outputs, publication and export services, source-map fetching, and the wakaru recovery provider. For details, see [Web Network Captures and Script Export](#6.5).

Sources: [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

## Agent Environments and Environment State

Agent environments connect recorded sessions and application/API state to tools and evaluation environments. The child page covers environment state storage and views, write rules and gates, `EnvironmentStateExtraction`, and desktop task environments. For details, see [Agent Environments and Environment State](#6.6).

Sources: [src/browser/CdpObservationSession.ts:165-190]() [src/domain/javascript/javascriptSemanticState.ts:151-163]()

---

