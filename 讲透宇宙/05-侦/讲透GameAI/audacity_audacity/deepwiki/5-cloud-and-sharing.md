<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 5 Cloud and Sharing · fetched 2026-11-12 -->

# Cloud and Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/au3cloud/CMakeLists.txt
- src/au3cloud/au3clouderrors.h
- src/au3cloud/au3cloudmodule.cpp
- src/au3cloud/au3cloudmodule.h
- src/au3cloud/cloudcommands.h
- src/au3cloud/iau3audiocomservice.h
- src/au3cloud/internal/au3audiocomservice.cpp
- src/au3cloud/internal/au3audiocomservice.h
- src/au3cloud/internal/au3cloudactionscontroller.cpp
- src/au3cloud/internal/au3cloudactionscontroller.h
- src/au3cloud/internal/cloudcommandsregister.cpp
- src/au3cloud/internal/cloudcommandsregister.h
- src/au3cloud/internal/cloudcommandsstate.cpp
- src/au3cloud/internal/cloudcommandsstate.h
- src/au3cloud/internal/clouduiactions.cpp
- src/project/internal/projectactionscontroller.cpp
- src/project/internal/projectactionscontroller.h
- src/project/iprojectfilescontroller.h
- src/project/tests/mocks/projectfilescontrollermock.h
- src/stubs/au3cloud/au3audiocomservicestub.cpp
- src/stubs/au3cloud/au3audiocomservicestub.h
- src/stubs/au3cloud/authorizationstub.cpp
- src/stubs/au3cloud/authorizationstub.h

</details>



Audacity provides deep integration with the **Audio.com** service, enabling users to save projects to the cloud, sync changes across devices, and share audio publicly. This functionality is primarily encapsulated in the `au3cloud` module [src/au3cloud/CMakeLists.txt:5](), which bridges the Qt-based frontend with the legacy Audacity 3 cloud synchronization libraries located in the `au3/` directory.

### High-Level Architecture

The cloud system is built on a layered architecture where the frontend triggers actions that are processed by a dedicated cloud controller, which in turn utilizes a service layer to communicate with the Audio.com backend.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **UI Layer** | QML Views for sign-in, account management, and cloud file browsing. | `AccountModel` [src/au3cloud/view/accountmodel.h](), `SigninAudiocomPage.qml` [src/appshell/qml/Audacity/AppShell/FirstLaunchSetup/SigninAudiocomPage.qml](), `HomePage.qml` |
| **Action Layer** | Dispatches cloud-specific commands (save, open, share). | `ProjectActionsController` [src/project/internal/projectactionscontroller.h:36](), `Au3CloudActionsController` [src/au3cloud/internal/au3cloudactionscontroller.h:24]() |
| **Service Layer** | Handles OAuth2, user profiles, and project synchronization logic. | `Au3CloudService` [src/au3cloud/internal/au3cloudservice.h](), `Au3AudioComService` [src/au3cloud/internal/au3audiocomservice.h:33]() |
| **Backend (au3)** | Low-level C++ libraries for network protocols and snapshot management. | `audacity::cloud::audiocom::CloudSyncService` [src/au3cloud/internal/au3audiocomservice.cpp:23]() |

Sources: [src/au3cloud/au3cloudmodule.cpp:32-46](), [src/au3cloud/internal/au3cloudactionscontroller.cpp:25-36](), [src/project/internal/projectactionscontroller.cpp:143-172]()

---

### AudioCom Service Integration

The `Au3AudioComService` acts as the primary interface for cloud operations [src/au3cloud/iau3audiocomservice.h:38-78](). It handles the complexities of project uploads, downloading project lists, and managing local-to-cloud synchronization.

*   **Authentication**: Managed via `Au3CloudService` (exported as `IAuthorization` [src/au3cloud/au3cloudmodule.cpp:42-43]()), which supports user state tracking and clearing caches upon logout.
*   **Synchronization**: Uses snapshots to track project versions. The service manages the lifecycle of `ProjectCloudExtension` objects attached to the underlying `Au3Project` to handle cancellation and sync state [src/au3cloud/internal/au3audiocomservice.cpp:78-90]().
*   **Project I/O**: Integrates with the `ProjectActionsController` to handle `openCloudProject` and `saveProjectToCloud` workflows, mapping cloud project IDs to local file paths [src/project/internal/projectactionscontroller.h:68-75]().

For details on the synchronization logic and API interaction, see **[AudioCom Service Integration](#5.1)**.

#### Cloud Service Entity Map
This diagram maps the high-level service interfaces to their internal implementations and the backend libraries they wrap.

```mermaid
graph TD
    subgraph "Interface Space (au3cloud)"
        IAuth["IAuthorization (iau3authorization.h)"]
        IAudioCom["IAu3AudioComService (iau3audiocomservice.h)"]
    end

    subgraph "Implementation Space (au3cloud/internal)"
        ACS["Au3CloudService (au3cloudservice.h)"]
        AACS["Au3AudioComService (au3audiocomservice.h)"]
        DownloadMgr["DownloadManager (downloadmanager.h)"]
    end

    subgraph "Backend Space (au3/libraries/au3-cloud-audiocom)"
        CSS["CloudSyncService::Get()"]
        CPDB["CloudProjectsDatabase::Get()"]
        OAuthSvc["OAuthService"]
    end

    IAuth --> ACS
    IAudioCom --> AACS
    
    AACS --> DownloadMgr
    AACS --> CSS
    AACS --> CPDB
    ACS --> OAuthSvc
```
Sources: [src/au3cloud/internal/au3audiocomservice.h:33-47](), [src/au3cloud/internal/au3audiocomservice.cpp:22-31](), [src/au3cloud/au3cloudmodule.cpp:39-46]()

---

### Cloud Projects UI

The user interface for cloud features is integrated into the Audacity "Home" page and various dialogs, using the Muse Framework action system for navigation.

*   **Sign-in Flow**: Triggered via `Au3CloudActionsController`, which opens the sign-in dialog and can optionally redirect to a "tour" page on Audio.com [src/au3cloud/internal/au3cloudactionscontroller.cpp:97-107]().
*   **Project Management**: Handled by `AccountModel` [src/au3cloud/view/accountmodel.h]() for user-specific data and view models that interface with `IAu3AudioComService::downloadProjectList` [src/au3cloud/iau3audiocomservice.h:47-48]().
*   **Cloud Save**: The `ProjectActionsController` manages the `saveProjectToCloud` logic [src/project/internal/projectactionscontroller.h:74-75](), which includes handling potential version conflicts or storage limit errors.

For details on the QML components and view models, see **[Cloud Projects UI](#5.2)**.

#### Cloud Action Dispatch Flow
This diagram illustrates how a user action in the UI flows through the dispatch system to the cloud services.

```mermaid
sequenceDiagram
    participant UI as "UI (e.g., SaveToCloudDialog.qml)"
    participant PAC as "ProjectActionsController (projectactionscontroller.h)"
    participant AACS as "Au3AudioComService (au3audiocomservice.h)"
    participant Backend as "CloudSyncService (au3-cloud-audiocom)"

    UI->>PAC: Action: "file-save-to-cloud"
    PAC->>PAC: saveProject(SaveMode::Save, SaveLocationType::Cloud) [src/project/internal/projectactionscontroller.cpp:159]()
    PAC->>PAC: saveProjectToCloud(cloudInfo, uploadMode) [src/project/internal/projectactionscontroller.h:74]()
    PAC->>AACS: uploadProject(project, name, callback, uploadMode) [src/au3cloud/iau3audiocomservice.h:56]()
    AACS->>Backend: CloudSyncService::Get().UploadProject(...) [src/au3cloud/internal/au3audiocomservice.cpp:23]()
    Backend-->>AACS: Result (e.g., ProjectUploadOperation)
    AACS-->>PAC: muse::RetVal<muse::ProgressPtr>
```
Sources: [src/project/internal/projectactionscontroller.cpp:159](), [src/project/internal/projectactionscontroller.h:74-75](), [src/au3cloud/iau3audiocomservice.h:56-58](), [src/au3cloud/internal/au3audiocomservice.cpp:22-24]()

---

### Key Features and Capabilities

| Feature | Implementation Detail |
| :--- | :--- |
| **Pagination Support** | `downloadProjectList` fetches projects in batches to optimize performance [src/au3cloud/iau3audiocomservice.h:47-48](). |
| **Progress Tracking** | Cloud operations return `muse::ProgressPtr` to provide UI feedback during long-running uploads/downloads [src/au3cloud/iau3audiocomservice.h:13-16](). |
| **Error Handling** | Maps backend errors (Forbidden, LimitReached, Conflict) to `au::au3cloud::Err` codes for UI display [src/au3cloud/au3clouderrors.h:12-59](). |
| **Snapshot Sync** | Resumes interrupted uploads using `resumeProjectSync` [src/au3cloud/iau3audiocomservice.h:64]() and `ResumedSnaphotUploadOperation` [src/au3cloud/internal/au3audiocomservice.cpp:36](). |

Sources: [src/au3cloud/iau3audiocomservice.h:45-78](), [src/au3cloud/au3clouderrors.h:10-72]()

---

