<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 4 Five-Phase Workflow · fetched 2026-11-16 -->

# Five-Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md)

</details>



This document describes the complete workflow orchestration defined in `SKILL.md` that coordinates the reverse engineering process from initial dependency verification through final API documentation. The workflow implements a sequential 5-phase pipeline where each phase builds upon the outputs of previous phases. For detailed information about individual phases, see [Phase 1: Dependency Verification](#4.1), [Phase 2: Decompilation](#4.2), [Phase 3: Structure Analysis](#4.3), [Phase 4: Call Flow Tracing](#4.4), and [Phase 5: API Extraction and Documentation](#4.5).

## Workflow Overview

The five-phase workflow orchestrates the complete reverse engineering process through a strictly sequential pipeline. Each phase must complete successfully before the next phase begins. The workflow is defined in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-193]() and executed when a user invokes the `/decompile` command or uses natural language triggers.

The phases are:

| Phase | Name | Primary Function | Automation Level |
|-------|------|------------------|------------------|
| 1 | Dependency Verification | Verify and install required tools | Automated (`check-deps.sh`, `install-dep.sh`) |
| 2 | Decompilation | Convert binary formats to Java source | Automated (`decompile.sh`) |
| 3 | Structure Analysis | Understand app architecture and organization | Manual (guided by SKILL.md) |
| 4 | Call Flow Tracing | Map execution paths from UI to network | Manual (guided by SKILL.md) |
| 5 | API Extraction | Document HTTP endpoints and parameters | Semi-automated (`find-api-calls.sh` + manual) |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-193](), [README.md:5-11]()

## Workflow Execution Model

The following diagram shows the complete execution flow through all five phases, including the scripts invoked and the outputs produced at each stage:

```mermaid
graph TB
    UserInput["User Input<br/>/decompile app.apk"]
    
    subgraph Phase1["Phase 1: Dependency Verification"]
        CheckDeps["check-deps.sh<br/>Verify Java, jadx,<br/>vineflower, dex2jar"]
        ParseOutput["Parse Output<br/>INSTALL_REQUIRED<br/>INSTALL_OPTIONAL"]
        InstallMissing["install-dep.sh<br/>Auto-install tools"]
        UserPrompt["Prompt User<br/>Install optional deps?"]
        Recheck["Re-run check-deps.sh<br/>Confirm installation"]
    end
    
    subgraph Phase2["Phase 2: Decompilation"]
        DecompileScript["decompile.sh<br/>--engine jadx|fernflower|both<br/>--deobf --no-res"]
        EngineSelect["Engine Selection<br/>jadx: APK/JAR/AAR<br/>fernflower: JAR only<br/>both: comparison"]
        XAPKHandle["XAPK Handler<br/>Extract + decompile each APK"]
        Dex2JarConv["dex2jar Integration<br/>APK→JAR for fernflower"]
        DecompOutput["Decompiled Output<br/>output/sources/<br/>output/resources/"]
    end
    
    subgraph Phase3["Phase 3: Structure Analysis"]
        ReadManifest["Read AndroidManifest.xml<br/>Activities, Services,<br/>permissions, app class"]
        SurveyPackages["Survey Package Structure<br/>Main app vs libraries<br/>api, network, data packages"]
        DetectArch["Detect Architecture<br/>MVP, MVVM, Clean Arch"]
        ArchSummary["Architecture Summary<br/>Document"]
    end
    
    subgraph Phase4["Phase 4: Call Flow Tracing"]
        FindEntry["Find Entry Points<br/>Main Activity,<br/>Application.onCreate()"]
        TraceInit["Trace Initialization<br/>DI setup, HTTP client<br/>base URL config"]
        TraceUI["Trace User Actions<br/>Activity→ViewModel<br/>→Repository→API"]
        MapDI["Map DI Bindings<br/>@Module classes"]
        FlowMap["Call Flow Map<br/>Document"]
    end
    
    subgraph Phase5["Phase 5: API Extraction"]
        FindAPIs["find-api-calls.sh<br/>--retrofit --urls --auth"]
        GrepPatterns["grep Patterns<br/>@GET, @POST, OkHttp,<br/>HttpURLConnection"]
        ReadSource["Read Source Context<br/>Extract params, headers,<br/>response types"]
        DocAPIs["Document APIs<br/>METHOD /path format"]
        APIDocs["API Documentation<br/>Complete"]
    end
    
    UserInput --> CheckDeps
    CheckDeps --> ParseOutput
    ParseOutput -->|"Required missing<br/>(exit code 1)"| InstallMissing
    ParseOutput -->|"Optional missing"| UserPrompt
    UserPrompt -->|"User accepts"| InstallMissing
    UserPrompt -->|"User declines"| DecompileScript
    InstallMissing --> Recheck
    Recheck -->|"All required OK"| DecompileScript
    Recheck -->|"Still missing"| ErrorExit["Error: Cannot proceed<br/>Show manual instructions"]
    
    ParseOutput -->|"All required OK"| DecompileScript
    
    DecompileScript --> EngineSelect
    EngineSelect -->|"XAPK input"| XAPKHandle
    EngineSelect -->|"APK + fernflower"| Dex2JarConv
    EngineSelect -->|"JAR/AAR"| DecompOutput
    XAPKHandle --> DecompOutput
    Dex2JarConv --> DecompOutput
    
    DecompOutput --> ReadManifest
    ReadManifest --> SurveyPackages
    SurveyPackages --> DetectArch
    DetectArch --> ArchSummary
    
    ArchSummary --> FindEntry
    FindEntry --> TraceInit
    TraceInit --> TraceUI
    TraceUI --> MapDI
    MapDI --> FlowMap
    
    FlowMap --> FindAPIs
    FindAPIs --> GrepPatterns
    GrepPatterns --> ReadSource
    ReadSource --> DocAPIs
    DocAPIs --> APIDocs
    
    APIDocs --> FinalOutput["Complete Output<br/>1. Decompiled source<br/>2. Architecture summary<br/>3. API documentation<br/>4. Call flow map"]
    ErrorExit --> End["End"]
    FinalOutput --> End
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-185]()

## Phase Dependencies and Prerequisites

Each phase has specific input requirements and produces outputs consumed by subsequent phases. The following diagram shows these dependencies:

```mermaid
graph LR
    subgraph Inputs
        UserFile["Input File<br/>app.apk<br/>app.xapk<br/>library.jar<br/>library.aar"]
        UserOptions["User Options<br/>--engine<br/>--deobf<br/>--no-res"]
    end
    
    subgraph P1Outputs["Phase 1 Outputs"]
        ToolsVerified["Tools Verified<br/>java -version<br/>jadx --version<br/>vineflower.jar<br/>dex2jar"]
        EnvReady["Environment Ready<br/>PATH configured<br/>~/.local/bin symlinks"]
    end
    
    subgraph P2Outputs["Phase 2 Outputs"]
        SourceTree["Source Tree<br/>output/sources/<br/>com/example/app/"]
        ResourceTree["Resource Tree<br/>output/resources/<br/>AndroidManifest.xml"]
        DeobfMap["Deobfuscation Map<br/>output/deobf-mapping.txt"]
    end
    
    subgraph P3Outputs["Phase 3 Outputs"]
        ManifestInfo["Manifest Analysis<br/>Activities list<br/>Services list<br/>Permissions"]
        PackageMap["Package Map<br/>Main app package<br/>Library packages<br/>API packages"]
        ArchPattern["Architecture Pattern<br/>MVP/MVVM/Clean"]
    end
    
    subgraph P4Outputs["Phase 4 Outputs"]
        EntryPoints["Entry Points<br/>MainActivity<br/>Application class"]
        CallChains["Call Chains<br/>Activity→ViewModel<br/>→Repository→API"]
        DIGraph["DI Graph<br/>@Module bindings<br/>@Provides methods"]
    end
    
    subgraph P5Outputs["Phase 5 Outputs"]
        EndpointList["Endpoint List<br/>grep results from<br/>find-api-calls.sh"]
        APISpecs["API Specifications<br/>METHOD /path<br/>params, headers<br/>request/response"]
    end
    
    UserFile --> Phase1["Phase 1<br/>check-deps.sh<br/>install-dep.sh"]
    UserOptions --> Phase1
    
    Phase1 --> ToolsVerified
    Phase1 --> EnvReady
    
    ToolsVerified --> Phase2["Phase 2<br/>decompile.sh"]
    EnvReady --> Phase2
    UserFile --> Phase2
    UserOptions --> Phase2
    
    Phase2 --> SourceTree
    Phase2 --> ResourceTree
    Phase2 --> DeobfMap
    
    ResourceTree --> Phase3["Phase 3<br/>Manual Analysis"]
    SourceTree --> Phase3
    
    Phase3 --> ManifestInfo
    Phase3 --> PackageMap
    Phase3 --> ArchPattern
    
    ManifestInfo --> Phase4["Phase 4<br/>Manual Tracing"]
    PackageMap --> Phase4
    ArchPattern --> Phase4
    SourceTree --> Phase4
    
    Phase4 --> EntryPoints
    Phase4 --> CallChains
    Phase4 --> DIGraph
    
    SourceTree --> Phase5["Phase 5<br/>find-api-calls.sh<br/>Manual Documentation"]
    CallChains --> Phase5
    DIGraph --> Phase5
    
    Phase5 --> EndpointList
    Phase5 --> APISpecs
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-185]()

## Script-to-Phase Mapping

The workflow delegates specific tasks to shell scripts in the `scripts/` directory. The following table maps phases to their automation level and associated scripts:

| Phase | Automation | Primary Script | Additional Scripts | Key Functions |
|-------|------------|----------------|-------------------|---------------|
| Phase 1 | Fully Automated | `check-deps.sh` | `install-dep.sh` | Verify Java, jadx, vineflower, dex2jar; auto-install missing dependencies |
| Phase 2 | Fully Automated | `decompile.sh` | None | Execute jadx/fernflower; handle XAPK extraction; run dex2jar conversion |
| Phase 3 | Manual | None | None | Read `AndroidManifest.xml`, survey package structure, identify architecture |
| Phase 4 | Manual | None | None | Trace from `Application.onCreate()`, follow click handlers, map DI bindings |
| Phase 5 | Semi-Automated | `find-api-calls.sh` | None | grep for `@GET`/`@POST`/`OkHttp`; manual source reading for full API specs |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:20-176](), [README.md:101-129]()

## Workflow State Machine

The workflow implements a state machine with error handling and retry logic. The following diagram shows all possible state transitions:

```mermaid
stateDiagram-v2
    [*] --> Init: User invokes /decompile
    
    Init --> CheckDeps: Run check-deps.sh
    
    state CheckDeps {
        [*] --> VerifyRequired
        VerifyRequired --> CheckJava: Verify java
        CheckJava --> CheckJadx: Verify jadx
        CheckJadx --> CheckOptional: All required OK
        CheckJava --> RequiredMissing: java not found
        CheckJadx --> RequiredMissing: jadx not found
        
        CheckOptional --> VerifyVineflower
        VerifyVineflower --> VerifyDex2jar
        VerifyDex2jar --> AllOK: All optional present
        VerifyDex2jar --> OptionalMissing: Some optional missing
        
        RequiredMissing --> AttemptInstall: Call install-dep.sh
        AttemptInstall --> VerifyRequired: Re-check
        AttemptInstall --> InstallFailed: Exit code 2 (sudo needed)
    }
    
    CheckDeps --> PromptOptional: Exit with INSTALL_OPTIONAL
    PromptOptional --> InstallOptional: User accepts
    PromptOptional --> Decompile: User declines
    InstallOptional --> CheckDeps: Re-verify
    
    CheckDeps --> Decompile: Exit code 0 (all OK)
    CheckDeps --> ErrorRequired: Exit code 1 + install failed
    
    state Decompile {
        [*] --> ParseArgs
        ParseArgs --> DetectFormat: Analyze file extension
        DetectFormat --> HandleXAPK: .xapk detected
        DetectFormat --> SelectEngine: .apk/.jar/.aar
        
        HandleXAPK --> ExtractXAPK: unzip to temp dir
        ExtractXAPK --> FindAPKs: Find all .apk files
        FindAPKs --> DecompileEach: Decompile each APK
        
        SelectEngine --> UseJadx: --engine jadx (default)
        SelectEngine --> UseFernflower: --engine fernflower
        SelectEngine --> UseBoth: --engine both
        
        UseFernflower --> CheckFormat: Check file format
        CheckFormat --> RunDex2jar: .apk or .aar
        CheckFormat --> RunFernflower: .jar
        RunDex2jar --> RunFernflower
        
        UseJadx --> RunJadx
        UseBoth --> RunJadx
        UseBoth --> RunFernflower
        
        RunJadx --> [*]: Output to jadx/
        RunFernflower --> [*]: Output to fernflower/
        DecompileEach --> [*]: Output to xapk/base.apk/, xapk/split.*.apk/
    }
    
    Decompile --> AnalyzeStructure: Decompilation complete
    
    state AnalyzeStructure {
        [*] --> ReadManifest: Parse AndroidManifest.xml
        ReadManifest --> ExtractComponents: Activities, Services, etc
        ExtractComponents --> SurveyPackages: List directories in sources/
        SurveyPackages --> IdentifyAppCode: Separate app from libraries
        IdentifyAppCode --> DetectPattern: Look for MVP/MVVM classes
        DetectPattern --> [*]: Generate summary
    }
    
    AnalyzeStructure --> TraceFlows: Structure documented
    
    state TraceFlows {
        [*] --> FindApplication: Locate Application class
        FindApplication --> ReadOnCreate: Read Application.onCreate()
        ReadOnCreate --> FindMainActivity: Locate launcher Activity
        FindMainActivity --> TraceOnClick: Follow click listeners
        TraceOnClick --> TraceViewModel: Follow to ViewModel
        TraceViewModel --> TraceRepository: Follow to Repository
        TraceRepository --> TraceAPIService: Find API interface
        TraceAPIService --> [*]: Document call chain
    }
    
    TraceFlows --> ExtractAPIs: Call flows mapped
    
    state ExtractAPIs {
        [*] --> RunFindAPIs: Execute find-api-calls.sh
        RunFindAPIs --> GrepRetrofit: Search @GET, @POST
        GrepRetrofit --> GrepOkHttp: Search OkHttpClient
        GrepOkHttp --> GrepURLs: Search http:// https://
        GrepURLs --> ReadContext: Open each file, read surrounding code
        ReadContext --> ExtractParams: Parse method signature
        ExtractParams --> DocumentEndpoint: Write API spec
        DocumentEndpoint --> [*]: All endpoints documented
    }
    
    ExtractAPIs --> Complete: All phases done
    
    Complete --> [*]: Deliver outputs
    ErrorRequired --> [*]: Exit with error
    InstallFailed --> [*]: Show manual instructions
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-185]()

## Phase 1: Dependency Gate

Phase 1 implements a blocking gate that prevents execution of later phases until all required tools are verified. The phase distinguishes between required dependencies (blocking) and optional dependencies (recommended but not blocking).

### Dependency Classification

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:12-18]() defines:

- **Required (exit code 1 if missing):**
  - `java` (JDK 17+)
  - `jadx` (CLI)

- **Optional (exit code 0 with warnings):**
  - `vineflower` or `fernflower`
  - `dex2jar`
  - `apktool`
  - `adb`

### Verification Output Format

The `check-deps.sh` script produces machine-readable output lines that the orchestrator parses:

```
INSTALL_REQUIRED:java
INSTALL_REQUIRED:jadx
INSTALL_OPTIONAL:vineflower
INSTALL_OPTIONAL:dex2jar
```

The orchestrator reads these lines and takes action based on the prefix. See [Phase 1: Dependency Verification](#4.1) for complete details.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:22-49]()

## Phase 2: Decompilation Engine Selection

Phase 2 implements three distinct execution paths based on the `--engine` option. The following table shows the decision matrix:

| Input Format | Engine | Requires dex2jar? | Output Location | Use Case |
|--------------|--------|-------------------|-----------------|----------|
| APK | jadx | No | `output/sources/` | Default, fastest, includes resources |
| APK | fernflower | Yes | `output/sources/` | Better Java quality, no resources |
| APK | both | Yes (for fernflower) | `output/jadx/sources/`, `output/fernflower/sources/` | Compare outputs, pick best per class |
| XAPK | jadx | No | `output/xapk/base.apk/`, `output/xapk/split.*.apk/` | Auto-extract and decompile each APK |
| JAR/AAR | jadx | No | `output/sources/` | Library analysis, quick |
| JAR/AAR | fernflower | No | `output/sources/` | Library analysis, high quality |

### XAPK Special Handling

When the input file has extension `.xapk`, the `decompile.sh` script automatically:

1. Extracts the XAPK archive (it's a ZIP file)
2. Identifies all APK files inside (base APK + split APKs)
3. Copies the XAPK manifest JSON to the output directory
4. Decompiles each APK into a separate subdirectory

See [XAPK Bundles](#8.2) for details on XAPK structure and [Phase 2: Decompilation](#4.2) for the complete decompilation process.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:51-84](), [README.md:86-87]()

## Phase 3-4: Manual Analysis Workflow

Phases 3 and 4 are manual analysis tasks guided by instructions in `SKILL.md` but not automated by scripts. The workflow provides specific steps and search patterns to follow:

### Phase 3 Analysis Steps

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-106]() instructs:

1. Read `output/resources/AndroidManifest.xml` to extract:
   - Launcher Activity (`<intent-filter>` with `android.intent.action.MAIN`)
   - All components (`<activity>`, `<service>`, `<receiver>`, `<provider>`)
   - Permissions (`<uses-permission>` tags)
   - Application class (`<application android:name>`)

2. Survey `output/sources/` package structure to identify:
   - Main application package (typically matches package name from manifest)
   - Third-party libraries (common packages: `retrofit2`, `okhttp3`, `com.google`, `androidx`)
   - API-related packages (look for names: `api`, `network`, `data`, `repository`, `service`, `retrofit`, `http`)

3. Detect architecture pattern by searching for class name suffixes:
   - MVP: `*Presenter.java` classes
   - MVVM: `*ViewModel.java` classes, imports of `LiveData` or `StateFlow`
   - Clean Architecture: `domain/`, `data/`, `presentation/` package structure

### Phase 4 Tracing Steps

[plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:109-129]() instructs:

1. Start from `Application.onCreate()` to find:
   - HTTP client initialization (`OkHttpClient.Builder()`)
   - Base URL configuration (often stored in constants or BuildConfig)
   - DI framework setup (`Dagger`, `Hilt`, `Koin` initialization)

2. Trace user action from Activity:
   - `Activity.onCreate()` → `findViewById()` or view binding → `setOnClickListener()`
   - Click handler → `viewModel.someMethod()` or `presenter.someMethod()`
   - ViewModel/Presenter → `repository.someMethod()`
   - Repository → `apiService.someEndpoint()`

3. Map DI bindings by finding `@Module` classes and reading `@Provides` methods

See [Phase 3: Structure Analysis](#4.3) and [Phase 4: Call Flow Tracing](#4.4) for complete analysis techniques.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:86-129]()

## Phase 5: Semi-Automated API Extraction

Phase 5 combines automated pattern searching with manual source code reading. The `find-api-calls.sh` script performs broad grep searches, then the analyst reads the surrounding source to extract complete API specifications.

### Automated Search Patterns

The script searches for:

| Pattern Type | Search Flag | grep Pattern | Example Match |
|--------------|-------------|--------------|---------------|
| Retrofit | `--retrofit` | `@GET`, `@POST`, `@PUT`, `@DELETE`, `@PATCH` | `@GET("users/{id}")` |
| OkHttp | (default) | `OkHttpClient`, `Request.Builder` | `new Request.Builder().url()` |
| Volley | (default) | `StringRequest`, `JsonObjectRequest` | `new StringRequest(Method.GET, url, ...)` |
| URLs | `--urls` | `http://`, `https://` | `"https://api.example.com/v1/users"` |
| Auth | `--auth` | `Authorization`, `Bearer`, `api_key`, `X-Auth-Token` | `.addHeader("Authorization", "Bearer " + token)` |

### Manual Documentation

For each discovered endpoint, [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:152-173]() specifies this documentation format:

```markdown
### `METHOD /path`

- **Source**: `com.example.api.ApiService` (ApiService.java:42)
- **Base URL**: `https://api.example.com/v1`
- **Path params**: `id` (String)
- **Query params**: `page` (int), `limit` (int)
- **Headers**: `Authorization: Bearer <token>`
- **Request body**: `{ "email": "string", "password": "string" }`
- **Response**: `ApiResponse<User>`
- **Called from**: `LoginActivity → LoginViewModel → UserRepository → ApiService`
```

See [Phase 5: API Extraction and Documentation](#4.5) for complete extraction patterns and [API Extraction Patterns](#7.1) for library-specific search techniques.

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:131-175]()

## Workflow Outputs

The workflow produces four distinct deliverables, as specified in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]():

1. **Decompiled Source Code**
   - Location: `output/sources/` (or `output/jadx/sources/` and `output/fernflower/sources/` in comparison mode)
   - Contains: Java source files reconstructed from DEX bytecode
   - Format: Standard Java package structure

2. **Architecture Summary**
   - Contents: App structure, main packages, architecture pattern (MVP/MVVM/Clean)
   - Derived from: Phase 3 analysis
   - Format: Structured text document

3. **API Documentation**
   - Contents: All discovered endpoints with methods, paths, parameters, headers, request/response types
   - Derived from: Phase 5 extraction
   - Format: Markdown using the template above

4. **Call Flow Map**
   - Contents: Key execution paths from UI components through business logic to network calls
   - Focus: Authentication flow and main features
   - Derived from: Phase 4 tracing
   - Format: Call chain notation (e.g., `LoginActivity → LoginViewModel → UserRepository → ApiService`)

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:177-185]()

## Interactive Decision Points

The workflow includes several points where user input determines the execution path:

### Optional Dependency Installation

When `check-deps.sh` outputs `INSTALL_OPTIONAL:vineflower` or `INSTALL_OPTIONAL:dex2jar`, the orchestrator should prompt:

```
Optional dependency 'vineflower' is not installed.
Vineflower provides better decompilation quality for complex Java code.
Install now? (y/n)
```

If the user accepts, the workflow calls `install-dep.sh vineflower` and re-runs verification. If declined, the workflow proceeds in degraded mode (jadx only).

### Engine Selection

When the user doesn't specify `--engine`, the orchestrator can prompt based on file type:

- **For APK files**: Default to `jadx` (fastest, includes resources)
- **For JAR/AAR files**: Suggest `fernflower` (better Java quality)
- **When jadx produces warnings**: Suggest re-running with `--engine both` to compare

### Deobfuscation Decision

After initial decompilation, if the source contains many single-letter class names (e.g., `a.b.c.A`), the workflow should suggest:

```
The code appears to be obfuscated.
Re-run with --deobf to attempt automatic deobfuscation? (y/n)
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:36-49](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:64-79]()

## Error Handling and Recovery

The workflow implements these error handling strategies:

### Phase 1 Errors: Missing Required Dependencies

**Exit Code 1 from check-deps.sh:**
- Attempt automatic installation via `install-dep.sh`
- Re-run verification
- If still failing, exit with error and show manual installation instructions

**Exit Code 2 from install-dep.sh (sudo needed but unavailable):**
- Print the exact manual command (e.g., `sudo apt install openjdk-17-jdk`)
- Exit workflow
- Do not proceed to Phase 2

### Phase 2 Errors: Decompilation Failures

**jadx exits with non-zero:**
- If `--engine both` was used: Continue with fernflower output only
- Otherwise: Exit with error, suggest trying different engine

**dex2jar fails:**
- Cannot proceed with fernflower on APK/AAR input
- Suggest using `--engine jadx` instead

**XAPK extraction fails:**
- Verify the file is a valid ZIP archive
- Check for corrupted download

### Phase 5 Errors: No APIs Found

**find-api-calls.sh returns no results:**
- Suggest searching for obfuscated networking code
- Look for `HttpURLConnection`, `URL`, `Socket` as fallback patterns
- Check if the app uses native code (JNI) for network calls

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md:36-49]()

---

