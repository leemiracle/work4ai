<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 4 Findings Import, Publication, and Integrations · fetched 2026-11-19 -->

# Findings Import, Publication, and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scanner-imports/README.md](docs/scanner-imports/README.md)
- [docs/scanner-imports/schema-guide.md](docs/scanner-imports/schema-guide.md)
- [plugins/codex-security/skills/publish-findings/SKILL.md](plugins/codex-security/skills/publish-findings/SKILL.md)
- [sdk/typescript/scripts/package-dist-files.mjs](sdk/typescript/scripts/package-dist-files.mjs)
- [sdk/typescript/src/external-findings-local.ts](sdk/typescript/src/external-findings-local.ts)
- [sdk/typescript/src/external-findings-publish.ts](sdk/typescript/src/external-findings-publish.ts)
- [sdk/typescript/src/external-findings-read.ts](sdk/typescript/src/external-findings-read.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/linear.ts](sdk/typescript/src/linear.ts)
- [sdk/typescript/src/publication-events.ts](sdk/typescript/src/publication-events.ts)
- [sdk/typescript/src/publication-store.ts](sdk/typescript/src/publication-store.ts)
- [sdk/typescript/src/publication.ts](sdk/typescript/src/publication.ts)
- [sdk/typescript/src/publish.ts](sdk/typescript/src/publish.ts)
- [sdk/typescript/tests-ts/cli-publish.test.ts](sdk/typescript/tests-ts/cli-publish.test.ts)
- [sdk/typescript/tests-ts/external-findings-publish.test.ts](sdk/typescript/tests-ts/external-findings-publish.test.ts)
- [sdk/typescript/tests-ts/linear.test.ts](sdk/typescript/tests-ts/linear.test.ts)
- [sdk/typescript/tests-ts/publication-check.test.ts](sdk/typescript/tests-ts/publication-check.test.ts)
- [sdk/typescript/tests-ts/publication-events.test.ts](sdk/typescript/tests-ts/publication-events.test.ts)
- [sdk/typescript/tests-ts/publication-integration.test.ts](sdk/typescript/tests-ts/publication-integration.test.ts)
- [sdk/typescript/tests-ts/publication-store.test.ts](sdk/typescript/tests-ts/publication-store.test.ts)
- [sdk/typescript/tests-ts/publication.test.ts](sdk/typescript/tests-ts/publication.test.ts)
- [sdk/typescript/tests-ts/publish.test.ts](sdk/typescript/tests-ts/publish.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how security findings move into, through, and out of Codex Security. The subsystem handles ingesting third-party scanner reports, normalizing them into canonical contracts, persisting them in local workbenches, publishing them to Codex Security Cloud or issue trackers like Linear, and executing remediation. 

For deep technical specifications, refer to the child pages:
- [Scanner Imports and Normalization](#4.1)
- [Publication to Cloud and Issue Trackers](#4.2)
- [Remediation and Patching](#4.3)

Sources: [sdk/typescript/scripts/package-dist-files.mjs:34-79](), [sdk/typescript/src/index.ts:134-222]()

---

## 4.1 Scanner Imports and Normalization

Codex Security ingests findings from a wide variety of third-party SAST, SCA, container, and infrastructure-as-code (IaC) scanners. The entrypoint function `readExternalFindings()` dispatches incoming reports based on the requested vendor provider [sdk/typescript/src/external-findings-read.ts:190-191](). 

Per-vendor normalizers translate native formats (such as Semgrep, Snyk, Endor Labs, Wiz, Veracode, AWS Inspector, OpenGrep, AWS Continuum, GitHub Code Scanning/Dependabot/Advisories, Tenable, and CrowdStrike) into a unified internal representation defined by the external import contract (`validateImportRequest`, `validateExternalEvidence`) [sdk/typescript/src/external-import-contract.ts:110-119](). Each imported dataset is tracked via a stable `sourceKey` and verified against repository boundary checks [sdk/typescript/src/external-findings-local.ts:118-131]().

For details, see [Scanner Imports and Normalization](#4.1).

### Diagram: Scanner Ingestion and Normalization Flow

```mermaid
graph TD
    A["RawScannerReport"] -->|readExternalFindings| B["readExternalFindings()"]
    B -->|Dispatch| C{Provider}
    C -->|Semgrep| D["normalizeSemgrepFindings()"]
    C -->|Snyk| E["normalizeSnykFile()"]
    C -->|Endor| F["normalizeEndorFindings()"]
    C -->|Wiz| G["readWizSelection()"]
    D --> H["ExternalFindingsContract"]
    E --> H
    F --> H
    G --> H
    H -->|validateImportRequest| I["LocalWorkbenchStorage"]
```
Sources: [sdk/typescript/src/external-findings-read.ts:190-191](), [sdk/typescript/src/external-findings-local.ts:118-131]()

Sources: [sdk/typescript/scripts/package-dist-files.mjs:38-79](), [sdk/typescript/src/external-findings-read.ts:190-191](), [sdk/typescript/src/external-import-contract.ts:110-119]()

---

## 4.2 Publication to Cloud and Issue Trackers

Once findings reside in the local workbench or are parsed from a scan session, they can be published to Codex Security Cloud or synchronized with issue tracking systems [plugins/codex-security/skills/publish-findings/SKILL.md:1-29](). 

The publishing pipeline is orchestrated via `prepareExternalPublication()` [sdk/typescript/src/external-findings-publish.ts:220-221]() and `publishScan()` [sdk/typescript/src/publish.ts:239-242](). It verifies user credentials, performs repository lookup against Cloud endpoints, enforces import policies, manages import locks, and supports saved submission resumes. Issue-tracker integrations (such as the Linear client created by `createLinearClient()`) map canonical security findings to remote issues via `prepareScanPublication()` and `recordPublishedIssues()` [sdk/typescript/src/linear.ts:41-44](), [sdk/typescript/src/publication-store.ts:65-68]().

For details, see [Publication to Cloud and Issue Trackers](#4.2).

### Diagram: Cloud and Issue-Tracker Publication Architecture

```mermaid
graph TD
    A["StoredWorkbenchFindings"] -->|prepareExternalPublication| B["prepareExternalPublication()"]
    B -->|CloudEndpoint| C["CodexCloudPublisher"]
    A -->|publishScan| D["publishScan()"]
    D -->|createLinearClient| E["LinearAPIClient"]
    E -->|recordPublishedIssues| F["RemoteTrackerIssues"]
```
Sources: [sdk/typescript/src/external-findings-publish.ts:220-221](), [sdk/typescript/src/publish.ts:239-242](), [sdk/typescript/src/linear.ts:41-44](), [sdk/typescript/src/publication-store.ts:65-68]()

Sources: [plugins/codex-security/skills/publish-findings/SKILL.md:1-29](), [sdk/typescript/src/external-findings-publish.ts:220-221](), [sdk/typescript/src/publish.ts:239-242]()

---

## 4.3 Remediation and Patching

Remediation bridges the gap between identified vulnerabilities and applied code modifications. The framework supports both local and hosted remediation pathways managed by `remediation.ts` and `hosted-remediation.ts` (`runHostedRemediation()`) [sdk/typescript/src/index.ts:8-11]().

The pipeline executes through defined stages: patch generation, risk assessment (`FindingPatch`, `FindingVerification`), trust prompts, and execution. The workbench maintains a remediation state machine that tracks whether a finding has an unassessed patch, a verified fix (via the `verify-fix` skill), or a failed application attempt.

For details, see [Remediation and Patching](#4.3).

Sources: [sdk/typescript/src/index.ts:8-22](), [sdk/typescript/scripts/package-dist-files.mjs:141-141]()

---

