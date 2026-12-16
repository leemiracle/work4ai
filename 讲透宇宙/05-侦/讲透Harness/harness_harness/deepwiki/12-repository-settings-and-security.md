<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 12 Repository Settings and Security · fetched 2026-11-13 -->

# Repository Settings and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx)
- [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx](web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss](web/src/pages/RepositorySettings/RepositorySettings.module.scss)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts](web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/RepositorySettings.tsx](web/src/pages/RepositorySettings/RepositorySettings.tsx)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx)
- [web/src/pages/WebhookNew/WehookForm.module.scss](web/src/pages/WebhookNew/WehookForm.module.scss)

</details>



The Repository Settings and Security module provides the administrative interface for managing individual Gitness repositories. This subsystem handles repository lifecycle operations (rename, archive, delete), visibility controls, security scanning configurations, and branch protection policies. The UI is structured as a tabbed interface within the `RepositorySettings` component, centralizing all repository-level configurations.

### System Overview and UI Structure

The repository settings are primarily managed through the `RepositorySettings` component [web/src/pages/RepositorySettings/RepositorySettings.tsx:37-114](). It utilizes a tabbed layout to organize different administrative domains:

| Tab ID | Component | Responsibility |
| :--- | :--- | :--- |
| `general` | `GeneralSettingsContent` | Lifecycle, name, description, and visibility. |
| `labels` | `LabelsListing` | Management of repository-specific labels. |
| `protection-rules` | `ProtectionRulesListing` | Branch protection and merge restrictions. |
| `security` | `SecurityScanSettings` | Secret scanning and vulnerability detection. |

**Code Entity Mapping**

```mermaid
graph TD
    subgraph "Frontend Components"
        RS["RepositorySettings (RepositorySettings.tsx)"]
        GSC["GeneralSettingsContent (GeneralSettingsContent.tsx)"]
        SSS["SecurityScanSettings (SecurityScanSettings.tsx)"]
        PRL["ProtectionRulesListing (ProtectionRulesListing.tsx)"]
    end

    subgraph "Backend API Endpoints"
        R_GEN["/api/v1/repos/{path}/+/settings/general"]
        R_SEC["/api/v1/repos/{path}/+/settings/security"]
        R_PUB["/api/v1/repos/{path}/+/public-access"]
        R_PATCH["PATCH /api/v1/repos/{path}/+/"]
    end

    RS --> GSC
    RS --> SSS
    RS --> PRL
    GSC --> R_GEN
    GSC --> R_PUB
    GSC --> R_PATCH
    SSS --> R_SEC
```
Sources: [web/src/pages/RepositorySettings/RepositorySettings.tsx:50-80](), [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:76-96](), [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:73-82]()

---

### General Repository Settings

The `GeneralSettingsContent` component handles the core identity and lifecycle of a repository [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:59](). It allows administrators to modify the repository name, description, and default branch. It also manages the transition between `Public` and `Private` visibility states through a confirmation modal [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:119-188]().

Key functionalities include:
*   **Default Branch Management**: Changing the primary branch for the repository via `useDefaultBranchModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:65]().
*   **Archiving**: Marking a repository as read-only using `useArchiveRepoModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:73]().
*   **Deletion**: Permanent removal of the repository via `useDeleteRepoModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:61]().
*   **Public Access**: Toggling visibility via the `/public-access` endpoint [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:81-84]().

For details, see [General Repository Settings](#12.1).

---

### Security Scan Settings

Security configurations are handled by the `SecurityScanSettings` component [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:56](). This section allows users to toggle automated security features that run during the Git push lifecycle.

The system supports several security modes:
*   **Secret Scanning**: Detects hardcoded credentials and secrets in the codebase [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:142-151]().
*   **Vulnerability Scanning**: Identifies known vulnerabilities in dependencies. It supports modes defined in `VulnerabilityScanningType` such as `DETECT` or `DISABLED` [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:91-93]().
*   **Committer Identity Verification**: Ensures that the `Principal` pushing the code matches the committer identity in the Git history via `principal_committer_match` [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:94]().

**Security Configuration Flow**

```mermaid
sequenceDiagram
    participant User
    participant SSS as SecurityScanSettings
    participant API as Backend API
    
    User->>SSS: Toggle Secret Scanning
    SSS->>API: PATCH /settings/security (secret_scanning_enabled: true)
    API-->>SSS: Return updated SecuritySettings
    SSS->>SSS: handleSubmit() calls resetForm(updatedValues)
```
Sources: [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:84-112](), [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:38-40]()

---

### Repository Summary

The `RepositorySummary` component provides a high-level overview of the repository's state, displayed in the folder content view [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:50](). It serves as a dashboard for administrative quick-links.

Key metrics displayed:
*   **Creation Date**: Formatted via `formatDate` [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:126]().
*   **Resource Counts**: Aggregated counts for commits, branches, tags, and open Pull Requests from `repoSummaryData` [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:152-164]().
*   **Metadata Navigation**: Uses `useHistory` to route users to branches, tags, or commit history pages [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:59-88]().

Sources: [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:120-168](), [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss:17-78]()

---

### Branch Protection Rules

Branch protection is a critical security feature managed under the `SettingsTab.PROTECTION_RULES` tab [web/src/pages/RepositorySettings/RepositorySettings.tsx:71](). It interfaces with the `ProtectionRulesListing` component to define requirements for merging code, such as mandatory reviews, status checks, and restricted push access.

For details, see [Branch Protection Rules UI](#12.2).

---

