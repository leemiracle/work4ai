<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 6 Audit & Assurance · fetched 2026-11-16 -->

# Audit & Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)

</details>



## Purpose and Scope
The Audit & Assurance subsystem in Dexcalibur provides automated security, privacy, and compliance assessment workflows for mobile applications and binaries. It evaluates codebase entities against predefined assurance models, security policies, and threat taxonomies using static analysis (SAST), dynamic analysis (DAST), and interactive application security testing (IAST) principles. 

For comprehensive details on specific components, refer to the child pages:
- [Assurance Models, Controls & Threats](#6.1)
- [Scanners, Scheduling & Reports](#6.2)

---

## 6.1. Assurance Models, Controls & Threats

Assurance models serve as the structural framework for evaluation, defining hierarchies of security and privacy controls, assets, constraints, and threat models. The core data structures are managed through `AssuranceModel`, `Control`, and `ControlAssessment` classes, which interact with remote signature servers to synchronize baseline control definitions.

For deep technical details, implementation specifics, and signature server synchronization flows, see [Assurance Models, Controls & Threats](#6.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        AM["Assurance Model"] --> C["Security Control"]
        C --> CA["Control Assessment / Rules"]
        AM --> AS["Primary/Secondary Assets"]
        AM --> TH["Global Threats"]
    end
    subgraph "Code Entity Space"
        AM_cls["AssuranceModel src/audit/common/AssuranceModel.ts"] --> C_cls["Control src/audit/common/Control.ts"]
        C_cls --> CA_cls["ControlAssessment src/audit/common/ControlAssessment.ts"]
        AM_cls --> AST_cls["Asset src/audit/common/Asset.ts"]
        AM_cls --> THR_cls["Threat src/audit/common/Threat.ts"]
    end
    AM -.-> AM_cls
    C -.-> C_cls
    CA -.-> CA_cls
    AS -.-> AST_cls
    TH -.-> THR_cls
```
*Sources: `src/audit/common/AssuranceModel.ts:105-186]`, `src/audit/common/Control.ts:59-97]`, `src/audit/common/ControlAssessment.ts:133-161]`, `src/audit/common/Asset.ts:38-59]*

---

## 6.2. Scanners, Scheduling & Reports

The scanning subsystem coordinates static and dynamic execution flows via `AuditManager`, orchestrating scan orders and invoking concrete scanners such as `PrivacyScanner` and `GenericScanner`. Scan findings are compiled into `AssuranceReport` instances, producing key performance indicators (KPIs), metrics, and Bills of Materials (BOM).

For deep technical details on scan lifecycles, rule execution engines, and reporting schemas, see [Scanners, Scheduling & Reports](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        MGR["Audit Manager"] --> SC["Privacy / Generic Scanners"]
        SC --> REP["Assurance Report"]
        REP --> KPI["Indicators & KPIs"]
        MGR --> SIG["Signature Server API"]
    end
    subgraph "Code Entity Space"
        AMgr_cls["AuditManager src/audit/AuditManager.ts"] --> PS_cls["PrivacyScanner src/audit/scanner/PrivacyScanner.ts"]
        PS_cls --> AR_cls["AssuranceReport src/audit/common/AssuranceReport.ts"]
        AR_cls --> IND_cls["Indicator src/audit/common/Indicator.ts"]
        AMgr_cls --> SSA_cls["SignatureServerAPI src/audit/SignatureServerAPI.ts"]
    end
    MGR -.-> AMgr_cls
    SC -.-> PS_cls
    REP -.-> AR_cls
    KPI -.-> IND_cls
    SIG -.-> SSA_cls
```
*Sources: `src/audit/AuditManager.ts:92-106]`, `src/audit/scanner/PrivacyScanner.ts:105-131]`, `src/audit/common/AssuranceReport.ts:136-176]`, `src/audit/SignatureServerAPI.ts:53-64]*

---

