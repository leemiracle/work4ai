<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 7 Privacy and Legal · fetched 2026-11-12 -->

# Privacy and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/core/controller/google-analytics-monitor.js
- js/plugin/info/view/info-view-presenter.js
- js/plugin/info/view/info.hbs
- privacy.html

</details>



This document outlines the privacy policy and legal aspects of the 'afterwriting-labs application, including how user data is handled, what information is collected, and the third-party services integrated with the application. For information about using the command-line interface, see [CLI](#6).

## Overview

'Afterwriting is designed with privacy in mind. It functions primarily as a client-side application, processing screenplay files directly in the browser without sending them to external servers. This section describes the privacy measures, data handling practices, and legal considerations of the application.

Sources: [privacy.html:1-62]()

## Data Collection and Usage

### Client-Side Processing

'Afterwriting is a front-end only application that processes screenplay files entirely in the browser. This architectural choice provides several privacy benefits:

```mermaid
flowchart TD
    subgraph "User Device"
        UserFiles["User's Screenplay Files"]
        Browser["Browser Runtime"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "Third-Party Services (Optional)"
        Dropbox["Dropbox Storage"]
        GoogleDrive["Google Drive Storage"]
        Analytics["Google Analytics"]
    end
    
    UserFiles --> Browser
    Browser --> LocalStorage
    Browser -- "Optional User-Initiated Storage" --> Dropbox
    Browser -- "Optional User-Initiated Storage" --> GoogleDrive
    Browser -- "Anonymous Usage Data" --> Analytics
```

Key privacy features:
- Screenplay content never leaves the user's device unless explicitly saved to a third-party service
- No server-side processing of screenplay content
- No user account system or personal data collection
- No database storage of user content

Sources: [privacy.html:37-41]()

### Third-Party Integrations

While the core application processes data locally, users can choose to save their screenplays to third-party storage providers:

1. **Dropbox Integration**: Users can manually save to and load files from their Dropbox accounts
2. **Google Drive Integration**: Users can manually save to and load files from their Google Drive accounts

When using these services, users should be aware that their data handling is governed by the respective privacy policies of these providers.

```mermaid
flowchart LR
    subgraph "User Flow"
        Start["Start Writing"] --> Edit["Edit Screenplay"]
        Edit --> LocalSave["Save Locally"]
        Edit --> CloudSave["Save to Cloud"]
    end
    
    subgraph "Data Storage Options"
        LocalSave --> Browser["Browser Storage"]
        CloudSave --> DropboxStorage["Dropbox"]
        CloudSave --> GDriveStorage["Google Drive"]
    end
    
    Browser --> NoDataLeaves["No Data Leaves Device"]
    DropboxStorage --> ThirdPartyPolicy["Third-Party Privacy Policy Applies"]
    GDriveStorage --> ThirdPartyPolicy
```

Sources: [privacy.html:37-51]()

### Analytics Implementation

The application uses Google Analytics to collect anonymous usage data. The analytics tracking is implemented in the `GoogleAnalyticsMonitor` class, which is only activated when the application is running in a web browser (not in the offline mode or file protocol).

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "'afterwriting App"
    participant GAMonitor as "GoogleAnalyticsMonitor"
    participant GA as "Google Analytics"
    
    User->>App: Perform action
    App->>GAMonitor: track(category, action, label)
    Note over GAMonitor: Only active when not in file:// protocol
    alt Analytics Loaded
        GAMonitor->>GA: Send event data
    else Analytics Not Loaded
        GAMonitor-->>App: Event not sent
    end
```

The analytics implementation:
- Is disabled when using the offline version of the application
- Only tracks general usage patterns, not screenplay content
- Uses standard Google Analytics event tracking with category, action, and label parameters

Sources: [js/core/controller/google-analytics-monitor.js:1-44]()

## User Rights and Control

### Offline Usage

Users have the option to use 'afterwriting completely offline by:
1. Downloading the offline version (afterwriting.zip)
2. Unzipping the package
3. Opening the afterwriting.html file locally

When using the offline version, no internet connection is required, and no data is sent outside the user's device, including analytics tracking.

Sources: [js/plugin/info/view/info.hbs:4-10](), [js/core/controller/google-analytics-monitor.js:14-30]()

### Data Control

Users maintain complete control over their screenplay data:

1. **Local Storage**: Data is saved only in the browser's local storage by default
2. **Third-Party Storage**: Explicitly initiated by user actions
3. **No Server Storage**: The application does not maintain its own database of user scripts

```mermaid
flowchart TD
    subgraph "User Control"
        UserDecision["User Decision Points"]
        CreateContent["Create Content"]
        SaveOptions["Save Options"]
    end
    
    subgraph "Storage Options"
        LocalFilesystem["Local Filesystem"]
        BrowserStorage["Browser Storage"]
        ThirdParty["Third-Party Storage"]
    end
    
    UserDecision --> CreateContent
    CreateContent --> SaveOptions
    SaveOptions --> LocalFilesystem
    SaveOptions --> BrowserStorage
    SaveOptions --> ThirdParty
    
    ThirdParty --> UserConsent["Requires Explicit User Consent"]
```

Sources: [privacy.html:37-41]()

## Privacy Policy Details

### Policy Scope

The privacy policy of 'afterwriting covers:
1. How the application handles user data
2. What third-party services are used
3. What information might be collected during application usage

### Third-Party Privacy Policies

When using integrated third-party services, users are subject to their respective privacy policies:

| Service | Purpose | Privacy Policy Link |
|---------|---------|---------------------|
| Google Analytics | Usage tracking | https://policies.google.com/privacy |
| Google Drive | File storage (optional) | https://policies.google.com/privacy |
| Dropbox | File storage (optional) | https://www.dropbox.com/privacy |

Sources: [privacy.html:45-51]()

## Legal Information

### Licensing

'Afterwriting is provided as an Open Source application under the MIT license by Piotr Jamróz. The application is offered at no cost and with all the freedoms and limitations specified in the MIT license.

### Acknowledgments

The application uses various third-party libraries and resources, each with their own licensing terms:

- Font libraries (Day Roman, Courier Prime)
- JavaScript libraries (Fountain.js, FileSaver.js, PDFKit, etc.)
- Sample scripts for demonstration purposes

A comprehensive list of acknowledgments is available in the information section of the application.

Sources: [js/plugin/info/view/info.hbs:25-63](), [privacy.html:29-31]()

## Contact Information

For questions or concerns regarding privacy and legal matters:

- Email: contact@afterwriting.com or pm.jamroz@gmail.com
- Twitter: @afterwriting
- Blog: blog.afterwriting.com

Sources: [privacy.html:56-59](), [js/plugin/info/view/info.hbs:16-23]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system, highlighting the privacy-focused design:

```mermaid
flowchart TD
    subgraph "User Interface"
        Editor["Editor Plugin"]
        Preview["Preview Plugin"]
        Stats["Stats Plugin"]
    end
    
    subgraph "Core Data Processing"
        ScriptModel["Script Model"]
        FountainParser["Fountain Parser"]
        PdfMaker["PDF Maker"]
    end
    
    subgraph "Storage Options"
        LocalIO["Local Storage"]
        DropboxIO["Dropbox Integration"]
        GDriveIO["Google Drive Integration"]
    end
    
    subgraph "Analytics"
        GAMonitor["GoogleAnalyticsMonitor"]
    end
    
    Editor -->|"Update script content"| ScriptModel
    ScriptModel -->|"Parse content"| FountainParser
    FountainParser -->|"Return parsed structure"| ScriptModel
    ScriptModel -->|"Generate PDF"| PdfMaker
    PdfMaker -->|"Show preview"| Preview
    ScriptModel -->|"Calculate statistics"| Stats
    
    ScriptModel -.->|"Save (user-initiated)"| LocalIO
    ScriptModel -.->|"Save (user-initiated)"| DropboxIO
    ScriptModel -.->|"Save (user-initiated)"| GDriveIO
    
    Editor -.->|"Track usage events"| GAMonitor
    Preview -.->|"Track usage events"| GAMonitor
    Stats -.->|"Track usage events"| GAMonitor
    
    classDef storageClass stroke-dasharray: 5 5;
    class DropboxIO,GDriveIO storageClass;
```

This diagram illustrates:
1. How script content stays within the client-side application
2. The optional nature of third-party storage integrations (shown with dashed lines)
3. The separation between content processing and analytics tracking

Sources: [privacy.html:37-41](), [js/core/controller/google-analytics-monitor.js:1-44]()