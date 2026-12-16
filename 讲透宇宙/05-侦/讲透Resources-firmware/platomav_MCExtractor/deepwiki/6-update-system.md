<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 6 Update System · fetched 2026-11-16 -->

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)

</details>



This page documents how MCExtractor (MCE) checks for and applies updates to both itself and its database. The update system ensures users always have access to the latest features and microcode definitions, which are crucial for accurate microcode analysis and extraction.

## Overview

MCExtractor's update system works by automatically checking for new versions of both the application and its database from the GitHub repository. This check runs in the background when the tool starts, allowing users to continue their work uninterrupted while the system determines if updates are available.

```mermaid
flowchart TD
    Start["Program Start"] --> InitThread["Initialize Update Thread"]
    InitThread --> CheckDisabled{"Check if\nupdate disabled\n(-duc flag)"}
    CheckDisabled -->|No| StartThread["Start Background Thread\nfor Update Check"]
    CheckDisabled -->|Yes| SkipUpdate["Skip Update Check"]
    StartThread --> ContinueProgram["Continue Program Execution"]
    ContinueProgram --> ProgramEnd["Program End"]
    ProgramEnd --> CheckThread{"Is Thread\nComplete?"}
    CheckThread -->|Yes| DisplayResult["Display Update\nCheck Results"]
    CheckThread -->|No| NoDisplay["No Message\nDisplayed"]
    DisplayResult --> Exit["Exit Program"]
    NoDisplay --> Exit
    SkipUpdate --> ContinueProgram
```

Sources: [MCE.py:1031-1033](), [MCE.py:689-692](), [MCE.py:807-847]()

## Update Check Process

The update system performs the following steps to check for updates:

1. Retrieves the latest MCE.py file from GitHub
2. Extracts the version number from the downloaded file
3. Compares it with the current version
4. Downloads the latest MCE.db database file
5. Creates a temporary local copy to check its integrity
6. Compares the database revision with the current local database
7. Generates an appropriate update message if newer versions are available

```mermaid
flowchart TD
    Start["Begin Update Check"] --> FetchMCE["Fetch Latest MCE.py\nfrom GitHub"]
    FetchMCE --> ExtractVer["Extract Version Number"]
    ExtractVer --> CompareVer["Compare with Current Version"]
    CompareVer --> FetchDB["Fetch Latest MCE.db\nfrom GitHub"]
    FetchDB --> CreateTemp["Create Temporary DB Copy"]
    CreateTemp --> CheckDB["Check DB Integrity"]
    CheckDB --> ExtractRev["Extract DB Revision"]
    ExtractRev --> CompareRev["Compare with Current Revision"]
    CompareRev --> BuildMsg["Build Update Message"]
    BuildMsg --> ReturnResult["Return Result"]
```

Sources: [MCE.py:807-847]()

### Version Comparison Logic

The update system uses semantic versioning (X.Y.Z) to determine if an update is available. The comparison logic checks major, minor, and patch versions in sequence.

```mermaid
flowchart TD
    Start["Version Comparison"] --> CompareMajor{"Is Current Major >\nGitHub Major?"}
    CompareMajor -->|Yes| NoUpdate["No Update Needed"]
    CompareMajor -->|No| CheckMajorEqual{"Is Current Major =\nGitHub Major?"}
    CheckMajorEqual -->|No| UpdateNeeded["Update Needed"]
    CheckMajorEqual -->|Yes| CompareMinor{"Is Current Minor >\nGitHub Minor?"}
    CompareMinor -->|Yes| NoUpdate
    CompareMinor -->|No| CheckMinorEqual{"Is Current Minor =\nGitHub Minor?"}
    CheckMinorEqual -->|No| UpdateNeeded
    CheckMinorEqual -->|Yes| ComparePatch{"Is Current Patch >=\nGitHub Patch?"}
    ComparePatch -->|Yes| NoUpdate
    ComparePatch -->|No| UpdateNeeded
```

Sources: [MCE.py:848-855]()

## Database Compatibility Check

When MCExtractor starts, it also checks if the local database is compatible with the current version of the application. This ensures that the database structure and content align with the application's expectations.

```mermaid
flowchart TD
    Start["Program Start"] --> CheckDBExists{"Does MCE.db\nExist?"}
    CheckDBExists -->|No| ErrorMsg["Display Error:\nDatabase Missing"]
    CheckDBExists -->|Yes| ConnectDB["Connect to Database"]
    ConnectDB --> ValidateHealth["Validate DB Health"]
    ValidateHealth --> CheckEmpty{"Is DB Empty?"}
    CheckEmpty -->|Yes| InitializeDB["Initialize DB Tables"]
    CheckEmpty -->|No| Continue1["Continue"]
    InitializeDB --> Continue1
    Continue1 --> CheckCompatibility{"Check MCE-DB\nCompatibility"}
    CheckCompatibility -->|Compatible| Continue2["Continue Program"]
    CheckCompatibility -->|Not Compatible| DisplayError["Display Error:\nIncompatible Version"]
```

Sources: [MCE.py:1042-1086]()

## Multithreaded Update Process

The update check runs in a separate thread, allowing the main program to continue execution without waiting for network operations to complete.

```mermaid
sequenceDiagram
    participant M as "Main Thread"
    participant U as "Update Thread"
    participant G as "GitHub Repository"
    
    M->>M: Initialize Program
    M->>U: Create Thread with mce_upd_check
    M->>U: Start Thread (if not disabled)
    M->>M: Continue Program Execution
    
    U->>G: Request Latest MCE.py
    G-->>U: Return MCE.py
    U->>U: Extract Version Number
    
    U->>G: Request Latest MCE.db
    G-->>U: Return MCE.db
    U->>U: Create Temporary DB
    U->>U: Extract DB Revision
    U->>U: Compare Versions
    U->>U: Store Result
    
    M->>M: Complete Program Tasks
    M->>U: Check if Thread Complete
    U-->>M: Return Update Status (if complete)
    M->>M: Display Update Message (if available)
    M->>M: Exit Program
```

Sources: [MCE.py:131-140](), [MCE.py:1031-1033](), [MCE.py:689-692]()

## Code Implementation

### Thread Implementation

MCExtractor uses a custom thread class `Thread_With_Result` to capture the result of the update check operation:

```python
class Thread_With_Result(threading.Thread):
    def __init__(self, group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None):
        self.result = None
        if kwargs is None: kwargs = {}

        def function():
            self.result = target(*args, **kwargs)

        super().__init__(group=group, target=function, name=name, daemon=daemon)
```

This allows the main thread to access the result of the update check when the program is about to exit.

Sources: [MCE.py:131-140]()

### Update Parameters

The update system can be disabled using the `-duc` command line parameter (Disable Update Check). This parameter is processed by the `MCE_Param` class:

```python
class MCE_Param:
    def __init__(self, source):
        # ... other parameters ...
        self.upd_dis = False
        # ... parameter processing ...
        if '-duc' in source: self.upd_dis = True
```

When this parameter is provided, the update thread is not started.

Sources: [MCE.py:97-127]()

### Update Check Function

The main update check function `mce_upd_check` performs the following operations:

1. Fetches the latest MCE.py from GitHub
2. Extracts the version number
3. Compares it with the current version
4. Downloads the latest MCE.db
5. Creates a temporary database file
6. Extracts the database revision
7. Compares it with the current revision
8. Returns an appropriate message if updates are available

Sources: [MCE.py:807-847]()

### Version Comparison

The version comparison function `mce_is_latest` determines if an update is needed:

```python
def mce_is_latest(ver_before, ver_after):
    # ver_before/ver_after = [X.X.X]
    
    if int(ver_before[0]) > int(ver_after[0]) or (int(ver_before[0]) == int(ver_after[0]) and (int(ver_before[1]) > int(ver_after[1])
    or (int(ver_before[1]) == int(ver_after[1]) and int(ver_before[2]) >= int(ver_after[2])))) :
        return True
    
    return False
```

This function returns `True` if no update is needed and `False` if an update is available.

Sources: [MCE.py:848-855]()

## Update System Integration

The update system is integrated into the program's startup and shutdown processes:

### Startup Integration

```mermaid
flowchart TD
    Start["Program Start"] --> GetParams["Get Command Line Parameters"]
    GetParams --> InitializeThread["Initialize Update Thread"]
    InitializeThread --> CheckDUC{"Is -duc\nParameter Set?"}
    CheckDUC -->|No| StartThread["Start Update Thread"]
    CheckDUC -->|Yes| SkipThread["Skip Update Check"]
    StartThread --> MainProgram["Continue to Main Program"]
    SkipThread --> MainProgram
```

Sources: [MCE.py:1031-1033]()

### Shutdown Integration

```mermaid
flowchart TD
    ShutdownStart["Program Shutdown Initiated"] --> ThreadCheck{"Is Update Thread\nComplete?"}
    ThreadCheck -->|Yes| ResultCheck{"Is Result\nAvailable?"}
    ThreadCheck -->|No| SkipDisplay["Skip Result Display"]
    ResultCheck -->|Yes| DisplayUpdate["Display Update Message"]
    ResultCheck -->|No| SkipDisplay
    DisplayUpdate --> CleanupTemp["Clean Temporary Files"]
    SkipDisplay --> CleanupTemp
    CleanupTemp --> CloseDB["Close Database Connection"]
    CloseDB --> Exit["Exit Program"]
```

Sources: [MCE.py:688-712]()

## User Experience

When an update is available, the user will see a message like this at the end of program execution:

For application updates:
```
Warning: Outdated MC Extractor (v1.101.0 --> v1.102.0)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

For database updates:
```
Warning: Outdated Database (r330 --> r331)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

Or for both:
```
Warning: Outdated MC Extractor (v1.101.0 --> v1.102.0) & Database (r330 --> r331)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

Sources: [MCE.py:840-842]()

## Summary

The MCExtractor Update System provides a user-friendly way to alert users about new versions of both the application and its database. By running the update check in a background thread, the system avoids disrupting the user's workflow while still ensuring they are informed about available updates. The update check is performed against the official GitHub repository, allowing users to easily find and download the latest versions.

---

