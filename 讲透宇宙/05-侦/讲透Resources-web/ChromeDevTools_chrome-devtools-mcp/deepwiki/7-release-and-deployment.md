<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 7 Release and Deployment · fetched 2026-11-16 -->

# Release and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/presubmit.yml](.github/workflows/presubmit.yml)
- [.github/workflows/publish-to-mcp-registry-on-tag.yml](.github/workflows/publish-to-mcp-registry-on-tag.yml)
- [.github/workflows/publish-to-npm-on-tag.yml](.github/workflows/publish-to-npm-on-tag.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.nvmrc](.nvmrc)
- [scripts/verify-server-json-version.ts](scripts/verify-server-json-version.ts)

</details>



This parent section covers the end-to-end release and deployment lifecycle for `chrome-devtools-mcp`, including the compilation and bundling pipeline, continuous integration workflows, publishing to npm and the MCP registry, version management, and changelog maintenance. 

As a parent page, this document provides a high-level overview. For deep technical details, see the child pages:
- [Build and Bundle Pipeline](#7.1)
- [CI Workflows and Publishing](#7.2)
- [Version Management and Changelog](#7.3)

---

## Overview

The release and deployment subsystem ensures that source changes are validated, bundled, versioned, and published reliably across target distribution channels. The pipeline relies on automated GitHub Actions workflows, pre-release verification scripts, and release-please automation.

Title: Release and Verification Workflow Mapping
```mermaid
flowchart TD
    CodeMerge["CodeMerge[\"MainBranchPush\"]"] --> ReleasePleaseBot["ReleasePleaseBot[\"release-please\"]"]
    ReleasePleaseBot --> PreReleaseWorkflow["PreReleaseWorkflow[\".github/workflows/pre-release.yml\"]"]
    PreReleaseWorkflow --> VerifyScript["VerifyScript[\"scripts/verify-server-json-version.ts\"]"]
    VerifyScript --> TagPush["TagPush[\"chrome-devtools-mcp-v*\"]"]
    TagPush --> PublishWorkflow["PublishWorkflow[\".github/workflows/publish-to-npm-on-tag.yml\"]"]
```
Sources: [.github/workflows/publish-to-npm-on-tag.yml:1-7](), [.github/workflows/pre-release.yml:1-11](), [scripts/verify-server-json-version.ts:1-14]()

---

## Build and Bundle Pipeline

Before distribution, TypeScript code must be compiled, DevTools mocks must be generated for Node.js compatibility, third-party licenses collected, and all assets bundled via Rollup. 

For full details on how `npm run bundle` compiles sources, handles post-build mocks, and bundles dependencies, see [Build and Bundle Pipeline](#7.1).

Sources: [.github/workflows/run-tests.yml:52-56]()

---

## CI Workflows and Publishing

Continuous integration workflows validate correctness across multiple operating systems and Node.js versions (`run-tests.yml`, `presubmit.yml`), while pre-release verifications ensure artifact integrity (`pre-release.yml`). Upon tagging, workflows publish the package to npm with provenance attestation and to the Model Context Protocol registry.

Title: Publishing and Registry Integration Mapping
```mermaid
flowchart LR
    TagEvent["TagTrigger[\".github/workflows/publish-to-npm-on-tag.yml\"]"] --> BundleStep["NpmBundle[\"npm run bundle\"]"]
    BundleStep --> NpmPublish["NpmPublishStep[\"npm publish --provenance\"]"]
    NpmPublish --> McpPublish["McpPublisherJob[\".github/workflows/publish-to-mcp-registry-on-tag.yml\"]"]
    McpPublish --> ServerJsonVerify["ServerJsonValidation[\"scripts/verify-server-json-version.ts\"]"]
```
Sources: [.github/workflows/publish-to-npm-on-tag.yml:40-42](), [.github/workflows/publish-to-mcp-registry-on-tag.yml:1-91](), [scripts/verify-server-json-version.ts:12-14]()

For complete documentation on GitHub Actions workflows, OIDC authentication, npm provenance, and registry publishing, see [CI Workflows and Publishing](#7.2).

---

## Version Management and Changelog

Version synchronization across configuration manifests, package files, and runtime constants is managed automatically via `release-please`. Additionally, `server.json` schema validation is enforced programmatically to guarantee registry compliance.

For detailed information on `src/version.ts`, `server.json` schema validation rules, manifest versions, and changelog milestone conventions, see [Version Management and Changelog](#7.3).

Sources: [.release-please-manifest.json:1-3](), [scripts/verify-server-json-version.ts:58-74]()

---

