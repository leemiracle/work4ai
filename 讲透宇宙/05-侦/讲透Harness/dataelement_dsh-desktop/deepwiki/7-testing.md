<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 7 Testing · fetched 2026-11-13 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/install-brand-assets.mjs](scripts/install-brand-assets.mjs)
- [test/branding-patch.test.ts](test/branding-patch.test.ts)
- [test/release.test.ts](test/release.test.ts)
- [test/runtime.test.ts](test/runtime.test.ts)

</details>



The DSH Desktop test suite is built using `vitest` and focuses on verifying the integration between the Electron host, the patched guest application, and the specialized runtime environment. The suite ensures that security boundaries remain intact, patches are correctly applied to upstream packages, and the release artifacts meet the deployment contract.

### Test Architecture

The testing strategy is divided into three primary domains: core runtime/security, mobile/patch verification, and release integrity.

"Test Domain to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RTS["Runtime & Security"]
        MPS["Mobile & Patches"]
        URS["Updates & Releases"]
    end

    subgraph "Code Entity Space"
        RTS --- T_RT["test/runtime.test.ts"]
        RTS --- T_LR["test/launch-root.test.ts"]
        
        MPS --- T_MB["test/lan-mobile-bridge.test.ts"]
        MPS --- T_BP["test/branding-patch.test.ts"]
        MPS --- T_PP["test/preset-transfer-patch.test.ts"]
        
        URS --- T_US["test/update-state.test.ts"]
        URS --- T_REL["test/release.test.ts"]
    end
```

Sources: [test/runtime.test.ts:1-12](), [test/release.test.ts:1-5]()

---

## 7.1 Runtime and Security Tests
These tests validate the low-level orchestration of the Harness child process and the enforcement of the Electron security model.

Key coverage areas include:
*   **Harness Launch Contract**: Verifies that `buildHarnessArguments` correctly binds to loopback ports and applies the desktop composition patch [test/runtime.test.ts:15-35]().
*   **Process Isolation**: Ensures `buildHarnessSpawnOptions` strips sensitive environment variables like `ELECTRON_RUN_AS_NODE` [test/runtime.test.ts:37-60]().
*   **Navigation Trust**: Validates `isTrustedAppUrl` to ensure only local loopback and internal `file://` protocols are permitted [test/runtime.test.ts:91-99]().
*   **Permission Guarding**: Tests `canGrantWindowPermission` to ensure clipboard access is restricted to the trusted main frame [test/runtime.test.ts:101-136]().

For details, see [Runtime and Security Tests](#7.1).

Sources: [test/runtime.test.ts:15-167]()

---

## 7.2 Mobile and Patch Tests
This domain verifies the modifications made to the `@deepseek-ai` upstream packages via `patch-package` and the functionality of the LAN mobile bridge.

Key coverage areas include:
*   **Branding Verification**: Ensures `DshDesktopLogo` and `DshDesktopBrand` are correctly injected into the sidebar via patches [test/branding-patch.test.ts:26-49]().
*   **UI Layout**: Validates that the macOS traffic-light clearing logic (80px rail) is active in the layout patch [test/branding-patch.test.ts:51-59]().
*   **Mobile Bridge**: Tests the RPC proxy and pairing flow within `test/lan-mobile-bridge.test.ts`.
*   **Feature Patches**: Verifies the native directory picker is pinned and the preset transfer trust warnings are implemented [test/release.test.ts:78-93]().

For details, see [Mobile and Patch Tests](#7.2).

Sources: [test/branding-patch.test.ts:7-77](), [test/release.test.ts:78-93]()

---

## 7.3 Update and Release Tests
These tests ensure the integrity of the build pipeline and the reliability of the auto-update mechanism.

"Release Contract Verification"
```mermaid
graph LR
    subgraph "CI Contract"
        T_REL["test/release.test.ts"]
    end

    subgraph "Build Artifacts"
        PKG["package.json"]
        WKF[".github/workflows/release.yml"]
        META["latest.yml"]
    end

    T_REL -- "Validates Version" --> PKG
    T_REL -- "Checks Asset Names" --> WKF
    T_REL -- "Verifies Update URL" --> PKG
    T_REL -- "Ensures Blockmaps" --> WKF
```

Key coverage areas include:
*   **Version Alignment**: Confirms `package.json` and `package-lock.json` versions are synchronized [test/release.test.ts:14-24]().
*   **Artifact Naming**: Validates stable naming conventions for `.dmg` and `.exe` installers [test/release.test.ts:45-76]().
*   **Update State**: Tests the `reduceUpdateStatus` reducer to ensure the UI correctly reflects the download and installation progress.
*   **Release Pipeline**: Verifies that the GitHub Actions workflow contains all necessary metadata files (e.g., `latest-mac.yml`, `.blockmap`) [test/release.test.ts:95-127]().

For details, see [Update and Release Tests](#7.3).

Sources: [test/release.test.ts:7-170]()

---

