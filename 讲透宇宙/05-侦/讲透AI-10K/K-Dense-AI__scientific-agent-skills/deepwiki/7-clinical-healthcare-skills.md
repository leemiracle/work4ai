<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 7 Clinical & Healthcare Skills · fetched 2026-11-19 -->

# Clinical & Healthcare Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/SKILL.md](skills/clinical-decision-support/SKILL.md)
- [skills/clinical-reports/SKILL.md](skills/clinical-reports/SKILL.md)
- [skills/hypothesis-generation/SKILL.md](skills/hypothesis-generation/SKILL.md)
- [skills/peer-review/SKILL.md](skills/peer-review/SKILL.md)
- [skills/pptx-posters/SKILL.md](skills/pptx-posters/SKILL.md)
- [skills/pydicom/SKILL.md](skills/pydicom/SKILL.md)
- [skills/pydicom/references/common_tags.md](skills/pydicom/references/common_tags.md)
- [skills/pydicom/references/transfer_syntaxes.md](skills/pydicom/references/transfer_syntaxes.md)
- [skills/pydicom/scripts/__init__.py](skills/pydicom/scripts/__init__.py)
- [skills/pydicom/scripts/_common.py](skills/pydicom/scripts/_common.py)
- [skills/pydicom/scripts/anonymize_dicom.py](skills/pydicom/scripts/anonymize_dicom.py)
- [skills/pydicom/scripts/deidentification_audit.py](skills/pydicom/scripts/deidentification_audit.py)
- [skills/pydicom/scripts/dicom_inventory.py](skills/pydicom/scripts/dicom_inventory.py)
- [skills/pydicom/scripts/dicom_to_image.py](skills/pydicom/scripts/dicom_to_image.py)
- [skills/pydicom/scripts/extract_metadata.py](skills/pydicom/scripts/extract_metadata.py)
- [skills/pydicom/scripts/pixel_frame_planner.py](skills/pydicom/scripts/pixel_frame_planner.py)
- [skills/scholar-evaluation/SKILL.md](skills/scholar-evaluation/SKILL.md)

</details>



This section provides an overview of the skills designed for clinical practice, pharmaceutical research, healthcare AI, and regulatory compliance. These tools enable AI agents to generate structured medical documentation, perform precision medicine analytics, and navigate complex regulatory frameworks while maintaining strict adherence to international standards like HIPAA, GDPR, and ICH-GCP.

## 7.1 Clinical Documentation & Reporting

The clinical documentation suite focuses on the precise generation of medical records and evidence-based decision support. These skills prioritize regulatory compliance and standardized reporting guidelines (e.g., CARE, SOAP, ICH-E3) to ensure data integrity and patient safety.

*   **Clinical Reports**: Supports the creation of CARE-compliant case reports, diagnostic reports (radiology/pathology), and clinical trial documentation such as Serious Adverse Event (SAE) reports [skills/clinical-reports/SKILL.md:1-20](). It includes automated validation for HIPAA de-identification through dedicated scanning protocols [skills/clinical-reports/SKILL.md:40-50]().
*   **Clinical Decision Support (CDS)**: Specialized for pharmaceutical and clinical research settings. It generates biomarker-stratified patient cohort analyses and evidence-based treatment recommendations using the GRADE methodology [skills/clinical-decision-support/SKILL.md:1-15]().
*   **Peer Review & Audit**: Provides a rigorous framework for manuscript assessment, claim-evidence mapping, and statistical reproducibility audits [skills/peer-review/SKILL.md:2-13](). It uses specialized scripts like `validate_claim_evidence.py` [skills/peer-review/SKILL.md:141-141]() and `audit_statistics_reproducibility.py` [skills/peer-review/SKILL.md:165-165]() to verify research integrity.

For details, see [Clinical Documentation & Reporting](#7.1).

**Sources:** [skills/clinical-reports/SKILL.md:1-50](), [skills/clinical-decision-support/SKILL.md:1-15](), [skills/peer-review/SKILL.md:2-167]()

## 7.2 Healthcare AI & Precision Medicine

These skills bridge the gap between raw healthcare data and actionable insights using advanced machine learning, specialized imaging tools, and biological knowledge graphs.

*   **Medical Imaging (pydicom)**: Integration for reading, inspecting, and transforming local DICOM datasets [skills/pydicom/SKILL.md:2-3](). It supports 30+ transfer syntaxes and provides safety-bounded CLIs like `dicom_inventory.py` [skills/pydicom/scripts/dicom_inventory.py:40-41]() and `dicom_to_image.py` [skills/pydicom/scripts/dicom_to_image.py:35-35]() for non-diagnostic review.
*   **Precision Medicine Knowledge Graphs**: Utilizing **PrimeKG** for drug repurposing and disease-mechanism exploration.
*   **De-identification**: Specialized tools for pseudonymizing clinical datasets. The `anonymize_dicom.py` script applies profile-based actions (remove, empty, pseudonym) to sensitive tags like `PatientName` or `PatientID` [skills/pydicom/scripts/anonymize_dicom.py:59-107]() while auditing for residual risks via `deidentification_audit.py` [skills/pydicom/scripts/deidentification_audit.py:43-43]().
*   **EHR & Therapeutics**: Predictive modeling on Electronic Health Records (EHR) and drug discovery benchmarks via Therapeutics Data Commons (TDC).

For details, see [Healthcare AI & Precision Medicine](#7.2).

**Sources:** [skills/pydicom/SKILL.md:2-93](), [skills/pydicom/scripts/anonymize_dicom.py:59-107](), [skills/pydicom/scripts/dicom_inventory.py:40-41](), [skills/pydicom/scripts/deidentification_audit.py:43-43]()

## 7.3 Regulatory & Compliance Skills

Navigating the legal and quality requirements of the healthcare industry is supported through dedicated regulatory intelligence and documentation skills.

*   **ISO Standards Readiness**: Frameworks for ISO 13485 (Medical Devices), ISO 14971 (Risk Management), and ISO 15189 (Medical Labs) to ensure quality management system readiness.
*   **Analytical Method Validation**: Support for ICH Q2(R2)/Q14 and USP <1225> standards in laboratory validation workflows.
*   **Animal Welfare (RELSA)**: Automated severity assessment for animal research following EU Directive 2010/63/EU.
*   **Regulatory Intelligence**: Real-time tracking of regulatory changes and market research for healthcare investment due diligence.

For details, see [Regulatory, Quality & Compliance Skills](#7.3).

## Clinical Entity Mapping

The following diagrams illustrate the relationship between clinical reporting standards and the underlying code entities used to generate and validate them.

### DICOM Safety & Processing Pipeline
This diagram maps the technical inspection of medical imaging data to the specific validation scripts and privacy boundaries defined in the `pydicom` skill.

```mermaid
graph TD
    ["Authorized_Local_DICOM"] --> ["dicom_inventory.py"]
    ["dicom_inventory.py"] --> ["inspect_dataset"]
    
    subgraph "Safety_Check_Logic"
        ["inspect_dataset"] --> ["validate_file_meta"]
        ["inspect_dataset"] --> ["valid_uid_check"]
        ["inspect_dataset"] --> ["pixel_plan_evaluation"]
    end
    
    ["pixel_plan_evaluation"] --> ["pixel_frame_planner.py"]
    ["Safety_Check_Logic"] --> ["deidentification_audit.py"]
    ["deidentification_audit.py"] --> ["high_risk_findings_report"]
```
**Sources:** [skills/pydicom/scripts/dicom_inventory.py:51-182](), [skills/pydicom/scripts/pixel_frame_planner.py:29-35](), [skills/pydicom/scripts/deidentification_audit.py:80-177]()

### Peer Review Evidence Synthesis
This diagram bridges the natural language assessment of a manuscript to the code entities that perform structured audits of statistics and claims.

```mermaid
graph LR
    ["Manuscript_Intake"] --> ["validate_review_intake.py"]
    ["validate_review_intake.py"] --> ["READY_FOR_LOCAL_REVIEW"]
    
    subgraph "Code_Audit_Space"
        ["READY_FOR_LOCAL_REVIEW"] --> ["select_reporting_guidelines.py"]
        ["READY_FOR_LOCAL_REVIEW"] --> ["validate_claim_evidence.py"]
        ["READY_FOR_LOCAL_REVIEW"] --> ["audit_statistics_reproducibility.py"]
    end
    
    ["select_reporting_guidelines.py"] --> ["Reporting_Standard_Checklist"]
    ["validate_claim_evidence.py"] --> ["Claim_Evidence_Matrix"]
    ["audit_statistics_reproducibility.py"] --> ["Statistical_Audit_Report"]
```
**Sources:** [skills/peer-review/SKILL.md:59-62](), [skills/peer-review/SKILL.md:111-111](), [skills/peer-review/SKILL.md:141-141](), [skills/peer-review/SKILL.md:165-165]()

## Summary of Clinical Standards Support

| Standard | Skill / Tool | Purpose |
| :--- | :--- | :--- |
| **CARE** | `clinical-reports` | Case report structure and completeness. |
| **GRADE** | `clinical-decision-support` | Evidence quality and recommendation strength [skills/peer-review/SKILL.md:3](). |
| **HIPAA** | `anonymize_dicom.py` | De-identification of 18 identifiers in DICOM metadata [skills/pydicom/scripts/anonymize_dicom.py:2-8](). |
| **ICH Q2(R2)** | `method-validation` | Validation of analytical procedures. |
| **ISO 13485** | `iso-standards-readiness` | Medical device Quality Management Systems (QMS). |
| **DICOM PS3.15** | `deidentification_audit.py` | Attribute confidentiality profiles and risk review [skills/pydicom/references/common_tags.md:16-19](). |

**Sources:** [skills/pydicom/scripts/anonymize_dicom.py:2-8](), [skills/pydicom/references/common_tags.md:1-19](), [skills/peer-review/SKILL.md:2-10]()

---

