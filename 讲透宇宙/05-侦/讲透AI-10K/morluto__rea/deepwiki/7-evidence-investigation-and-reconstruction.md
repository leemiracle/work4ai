<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 7 Evidence, Investigation and Reconstruction · fetched 2026-11-19 -->

# Evidence, Investigation and Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)

</details>



This section provides a high-level overview of REA's epistemic model, which underpins how REA collects, stores, and reasons about information across analysis workflows. It covers the core concepts of immutable evidence records, unknown evidence management, obligation ledgers, and the mechanisms for verifying reconstructions and evaluating coverage. Detailed technical specifications for each topic are provided in the linked child pages.

## Evidence Model and Ledger

REA operates on a foundation of immutable evidence records. Each record captures a specific observation or derived fact about a binary target, including its provenance, parameters, and normalized results [src/domain/evidence.ts:1-20](). These records are stored and managed by an evidence ledger (`EvidenceLedger`), which ensures ledger integrity, deduplication, and atomic import of `EvidenceBundle` instances via `createImmutableEvidenceBundle` [src/domain/evidenceBundle.ts:81-100](), [src/application/investigation/EvidenceLedger.ts:66-114](). The system also tracks residual unknown evidence (`ResidualUnknown`) representing gaps in understanding or contradictions that require further investigation. Evidence bundles can be exported, imported, and compared across sessions.

For details, see [Evidence Model and Ledger](#7.1).

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:81-100]()
- [src/application/investigation/EvidenceLedger.ts:66-114]()

## Reconstruction Verification and Obligations

REA provides tools to verify the accuracy and completeness of a reconstruction—a synthesized model or understanding of a binary's behavior or structure. This involves comparing observed execution behavior (such as process captures) with static analysis results, and evaluating correlation metrics via `verifyReconstruction` [src/domain/reconstructionVerification.ts:49-113](). The system tracks changed behavior via `findChangedBehavior` [src/domain/changedBehavior.ts:127-190]() to highlight differences between versions or observed states, correlating static hypotheses with runtime realities. Furthermore, application-layer reconstruction obligation ledgers govern required claims, ownership, and proof applicability.

For details, see [Reconstruction Verification and Obligations](#7.2).

Sources:
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/domain/changedBehavior.ts:127-190]()

## Process Capture and Ownership

The process capture subsystem observes dynamic binary behavior, recording detailed process execution telemetry including filesystem interactions, network traffic, and inter-process communication. REA maintains process ownership and command identity during captures. Filesystem snapshots record state before and after execution to enable precise comparisons. The subsystem handles cancellation and lifecycle management, including Windows owned processes and native addons.

For details, see [Process Capture and Ownership](#7.3).

Sources:
- [src/domain/evidenceBundle.ts:142-150]()

### Epistemic Model Overview

REA's epistemic model bridges high-level analysis concepts in Natural Language Space to concrete functions and classes in Code Entity Space.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Evidence Records"]
        B["Unknowns"]
        C["Obligation Ledger"]
        D["Reconstruction Verification"]
        E["Changed Behavior"]
        F["Static/Runtime Correlation"]
        G["Process Capture"]
    end

    subgraph "Code Entity Space"
        H[/"Evidence" <br/> `src/domain/evidence.ts` /]
        I[/"EvidenceBundle" <br/> `src/domain/evidenceBundle.ts` /]
        J[/"ResidualUnknown" <br/> `src/domain/residualUnknown.ts` /]
        K[/"verifyReconstruction" <br/> `src/domain/reconstructionVerification.ts` /]
        L[/"findChangedBehavior" <br/> `src/domain/changedBehavior.ts` /]
        M[/"EvidenceLedger" <br/> `src/application/investigation/EvidenceLedger.ts` /]
    end

    A --> H
    B --> J
    C --> M
    D --> K
    E --> L
    F --> H
    G --> H

    H -- "bundled in" --> I
    J -- "referenced by" --> I
    K -- "uses" --> I
    K -- "uses" --> J
    L -- "uses" --> H
    M -- "manages" --> H
```

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:45-55]()
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/domain/changedBehavior.ts:127-190]()
- [src/application/investigation/EvidenceLedger.ts:66-114]()

### Evidence Flow and Unknown Management

The lifecycle of evidence, bundles, and obligation evaluation flows from collection to validation and ledger synthesis, bridging abstract analysis state to concrete codebase routines.

```mermaid
graph TD
    subgraph "Evidence Collection Space"
        A_NL["Raw Observations / Derived Facts"]
        B_CE["createEvidence() <br/> `src/domain/evidence.ts`"]
        C_E["Evidence Record"]
    end

    subgraph "Ledger and Bundle Space"
        D_EB["createImmutableEvidenceBundle() <br/> `src/domain/evidenceBundle.ts`"]
        F_EB["EvidenceBundle"]
        I_EL["EvidenceLedger.record() <br/> `src/application/investigation/EvidenceLedger.ts`"]
    end

    subgraph "Verification Space"
        G_CB["findChangedBehavior() <br/> `src/domain/changedBehavior.ts`"]
        H_RV["verifyReconstruction() <br/> `src/domain/reconstructionVerification.ts`"]
    end

    A_NL --> B_CE
    B_CE --> C_E
    C_E --> D_EB
    D_EB --> F_EB

    C_E -- "input to" --> G_CB
    C_E -- "added to" --> I_EL
    F_EB -- "input to" --> H_RV
```

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:81-100]()
- [src/domain/evidenceBundle.ts:161-164]()
- [src/domain/changedBehavior.ts:127-190]()
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/application/investigation/EvidenceLedger.ts:92-114]()

---

