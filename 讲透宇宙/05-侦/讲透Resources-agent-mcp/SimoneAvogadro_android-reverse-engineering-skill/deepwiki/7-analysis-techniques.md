<!-- source: DeepWiki mcp.deepwiki.com · repo SimoneAvogadro/android-reverse-engineering-skill · page 7 Analysis Techniques · fetched 2026-11-16 -->

# Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md)
- [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md](plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md)

</details>



## Purpose and Scope

This page provides an overview of techniques for extracting meaningful information from decompiled Android applications. After decompilation (Phase 2), the system applies three progressive analysis phases to understand the application's structure, trace execution flows, and document API endpoints. These techniques transform raw Java source code into actionable documentation and insights.

For detailed instructions on specific analysis methods:
- **API endpoint discovery patterns**: See [API Extraction Patterns](#7.1)
- **Execution flow tracing methods**: See [Call Flow Analysis](#7.2)
- **Handling obfuscated applications**: See [Working with Obfuscated Code](#7.3)

For tool-specific usage and decompilation options, see [Tool Dependencies](#6).

---

## The Three Analysis Phases

The system implements a three-phase analysis workflow as defined in [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md](), building progressively from static structure to dynamic behavior:

| Phase | Name | Input | Output | Automation |
|-------|------|-------|--------|------------|
| **Phase 3** | Structure Analysis | `AndroidManifest.xml`, package hierarchy | Architecture summary, component catalog | Manual inspection |
| **Phase 4** | Call Flow Tracing | Entry points, lifecycle methods, DI bindings | Execution path documentation | Manual tracing |
| **Phase 5** | API Extraction | Retrofit interfaces, OkHttp calls, URL strings | API endpoint documentation | Automated via `find-api-calls.sh` |

```mermaid
graph TB
    DecompiledCode["Decompiled Java Source<br/>output/sources/"]
    
    subgraph Phase3["Phase 3: Structure Analysis"]
        Manifest["AndroidManifest.xml<br/>Component declarations"]
        Packages["Package Structure<br/>com.example.app.*"]
        Architecture["Architecture Patterns<br/>MVVM, Repository, etc."]
    end
    
    subgraph Phase4["Phase 4: Call Flow Tracing"]
        EntryPoints["Entry Points<br/>Activity.onCreate()"]
        Lifecycle["Lifecycle Methods<br/>onResume(), onViewCreated()"]
        DIBindings["DI Bindings<br/>@Inject, @Provides"]
        NetworkLayer["Network Layer<br/>Retrofit, OkHttp"]
    end
    
    subgraph Phase5["Phase 5: API Extraction"]
        RetrofitAnnotations["@GET, @POST, @PUT<br/>Retrofit annotations"]
        OkHttpPatterns["Request.Builder<br/>OkHttp patterns"]
        HardcodedURLs["Hardcoded URLs<br/>String literals"]
        AuthHeaders["Authorization Headers<br/>Interceptors"]
    end
    
    subgraph Outputs["Analysis Outputs"]
        ArchSummary["Architecture Summary<br/>Components, patterns"]
        CallFlowDocs["Call Flow Maps<br/>UI → ViewModel → API"]
        APIDocs["API Documentation<br/>Endpoints, methods, params"]
    end
    
    DecompiledCode --> Phase3
    DecompiledCode --> Phase4
    DecompiledCode --> Phase5
    
    Manifest --> Architecture
    Packages --> Architecture
    
    EntryPoints --> Lifecycle
    Lifecycle --> DIBindings
    DIBindings --> NetworkLayer
    
    RetrofitAnnotations --> APIDocs
    OkHttpPatterns --> APIDocs
    HardcodedURLs --> APIDocs
    AuthHeaders --> APIDocs
    
    Architecture --> ArchSummary
    NetworkLayer --> CallFlowDocs
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md]()

---

## Analysis Strategy: From Static to Dynamic

Analysis progresses from static structure to dynamic behavior, each phase building on the previous:

### Phase 3: Structure Analysis (Manual)

Examines the application's static organization to understand its architectural components:

1. **Manifest inspection**: Identify declared Activities, Services, BroadcastReceivers, ContentProviders
2. **Package surveying**: Map the package structure (`com.example.app.ui`, `.data`, `.domain`)
3. **Architecture detection**: Recognize MVVM, MVP, Clean Architecture, or other patterns
4. **Component cataloging**: Document Activities, Fragments, ViewModels, Repositories

**Key files examined:**
- `output/resources/AndroidManifest.xml` - Component declarations
- `output/sources/com/example/app/` - Package hierarchy

```mermaid
graph LR
    AndroidManifest["AndroidManifest.xml"]
    
    subgraph Components["Component Types"]
        Activities["Activities<br/>UI screens"]
        Services["Services<br/>Background tasks"]
        Receivers["BroadcastReceivers<br/>System events"]
        Providers["ContentProviders<br/>Data sharing"]
    end
    
    subgraph Packages["Package Organization"]
        UIPackage["ui/<br/>Presentation layer"]
        DataPackage["data/<br/>Data sources"]
        DomainPackage["domain/<br/>Business logic"]
        DIPackage["di/<br/>Dependency injection"]
    end
    
    subgraph ArchPattern["Architecture Patterns"]
        MVVM["MVVM<br/>ViewModel + LiveData"]
        Repository["Repository Pattern<br/>Data abstraction"]
        CleanArch["Clean Architecture<br/>Use cases"]
    end
    
    AndroidManifest --> Components
    Components --> Packages
    Packages --> ArchPattern
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:1-30]()

---

### Phase 4: Call Flow Tracing (Manual)

Traces execution paths from user interactions to network requests:

1. **Entry point identification**: Find launcher Activities, deep link handlers
2. **Lifecycle tracing**: Follow `onCreate()` → `onResume()` → UI initialization
3. **Event handler mapping**: Locate click listeners, navigation actions
4. **Dependency resolution**: Trace DI injections (`@Inject`, `@Provides`) to find implementations
5. **Network layer mapping**: Connect UI actions to API calls

**Common lifecycle methods searched:**
- `onCreate()`, `onResume()`, `onStart()`, `onPause()`, `onDestroy()`
- `onViewCreated()`, `onCreateView()` (Fragments)
- `onBind()`, `onStartCommand()` (Services)

```mermaid
graph TD
    LauncherActivity["LauncherActivity<br/>android:name in manifest"]
    
    OnCreate["onCreate()<br/>Lifecycle entry"]
    SetContentView["setContentView()<br/>Layout inflation"]
    FindViews["findViewById()<br/>View references"]
    ClickListener["setOnClickListener()<br/>Event handler"]
    
    ViewModel["LoginViewModel<br/>@HiltViewModel"]
    Repository["AuthRepository<br/>@Inject"]
    ApiService["ApiService<br/>Retrofit interface"]
    
    HTTPRequest["@POST('auth/login')<br/>Network call"]
    
    LauncherActivity --> OnCreate
    OnCreate --> SetContentView
    SetContentView --> FindViews
    FindViews --> ClickListener
    
    ClickListener --> ViewModel
    ViewModel --> Repository
    Repository --> ApiService
    ApiService --> HTTPRequest
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:32-67]()

---

### Phase 5: API Extraction (Automated)

Uses pattern matching to discover and document HTTP API endpoints:

1. **Retrofit interface scanning**: Search for `@GET`, `@POST`, `@PUT`, `@DELETE`, `@PATCH` annotations
2. **OkHttp direct call detection**: Find `Request.Builder`, `.url()`, `.post()` patterns
3. **Legacy HTTP identification**: Locate `HttpURLConnection`, `HttpsURLConnection` usage
4. **Base URL extraction**: Find `BASE_URL`, `API_URL`, `baseUrl()` constants
5. **Authentication analysis**: Identify interceptors, auth headers, API keys

The [scripts/find-api-calls.sh]() script automates this phase using grep patterns from [references/api-extraction-patterns.md]().

**Retrofit annotations searched:**

| Annotation | Purpose | Example |
|------------|---------|---------|
| `@GET` | HTTP GET request | `@GET("users/{id}")` |
| `@POST` | HTTP POST request | `@POST("auth/login")` |
| `@PUT` | HTTP PUT request | `@PUT("users/{id}")` |
| `@DELETE` | HTTP DELETE request | `@DELETE("users/{id}")` |
| `@Path` | URL path parameter | `@Path("id") String userId` |
| `@Query` | URL query parameter | `@Query("page") int page` |
| `@Body` | Request body | `@Body LoginRequest request` |
| `@Header` | HTTP header | `@Header("Authorization") String token` |

```mermaid
graph TB
    subgraph RetrofitInterface["Retrofit Interface<br/>(ApiService.java)"]
        GetAnnotation["@GET('users/{id}')<br/>HTTP method"]
        PathParam["@Path('id')<br/>URL parameter"]
        QueryParam["@Query('page')<br/>Query string"]
        BodyParam["@Body LoginRequest<br/>Request payload"]
    end
    
    subgraph OkHttpDirect["OkHttp Direct Usage<br/>(NetworkClient.java)"]
        RequestBuilder["Request.Builder()<br/>Request construction"]
        URLMethod[".url('https://...')<br/>Endpoint URL"]
        PostMethod[".post(body)<br/>HTTP method"]
        HeaderMethod[".addHeader('Auth')<br/>Headers"]
    end
    
    subgraph BaseURLConfig["Base URL Configuration<br/>(Constants.java)"]
        BaseURLConst["BASE_URL<br/>String constant"]
        RetrofitBuilder["Retrofit.Builder()<br/>Client setup"]
        Interceptors["addInterceptor()<br/>Auth headers"]
    end
    
    subgraph Documentation["Generated API Docs"]
        EndpointDoc["GET /users/{id}<br/>Endpoint signature"]
        ParamsDoc["Parameters:<br/>id (path), page (query)"]
        AuthDoc["Authorization:<br/>Bearer token"]
    end
    
    RetrofitInterface --> Documentation
    OkHttpDirect --> Documentation
    BaseURLConfig --> Documentation
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:1-120](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh]()

---

## grep Command Reference

The analysis techniques rely heavily on pattern matching using `grep`. The following table summarizes key search patterns:

| Goal | Pattern | Example Command |
|------|---------|-----------------|
| Retrofit HTTP methods | `@GET\|@POST\|@PUT\|@DELETE\|@PATCH` | `grep -rn '@GET\|@POST' sources/` |
| Retrofit parameters | `@Query\|@Path\|@Body\|@Header` | `grep -rn '@Query\|@Body' sources/` |
| OkHttp requests | `Request\.Builder\|\.url(\|\.post(` | `grep -rn 'Request.Builder' sources/` |
| Lifecycle methods | `onCreate\|onResume\|onStart` | `grep -rn 'onCreate\|onResume' sources/` |
| Click handlers | `setOnClickListener\|onClick` | `grep -rn 'setOnClickListener' sources/` |
| DI annotations | `@Inject\|@Provides\|@Module` | `grep -rn '@Inject\|@Provides' sources/` |
| Base URLs | `BASE_URL\|API_URL\|SERVER_URL` | `grep -rni 'BASE_URL' sources/` |
| API keys | `API_KEY\|CLIENT_SECRET\|TOKEN` | `grep -rni 'API_KEY\|SECRET' sources/` |
| Hardcoded URLs | `"https\?://[^"]*"` | `grep -rn '"https\?://[^"]*"' sources/` |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:10-23](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:48-125]()

---

## Reading Decompiled Code

Decompiled Java code differs from original source code in several ways. Understanding these differences enables more effective analysis:

### Code Characteristics

**Preserved elements:**
- String literals (URLs, error messages, log tags)
- Android framework class names (`Activity`, `Fragment`, `Intent`)
- Third-party library public APIs (Retrofit annotations, OkHttp classes)
- Manifest-declared component names
- Resource IDs (`R.id.button_login`, `R.layout.activity_main`)

**Modified elements:**
- Generic type information may be erased
- Local variable names become `var1`, `var2`, etc.
- Some control flow may be restructured (switch → if-else)
- Try-catch blocks may be reorganized
- Lambda expressions may become anonymous classes

**Variable naming patterns:**

| Pattern | Meaning |
|---------|---------|
| `var1`, `var2` | Local variables |
| `this.field` | Instance field access |
| `paramString`, `paramInt` | Method parameters |
| `label123:` | Control flow labels (goto targets) |

### jadx Decompilation Quality

The `jadx` decompiler produces different output quality depending on options:

```bash
# Standard decompilation
jadx app.apk -d output/

# With deobfuscation (better variable names)
jadx app.apk -d output/ --deobf

# Skip resources (faster for large APKs)
jadx app.apk -d output/ --no-res

# Export deobfuscation map
jadx app.apk -d output/ --deobf --deobf-map-file deobf-mapping.txt
```

The `--deobf` flag generates more readable names:
- `class a` → `class ClassA`
- `void a()` → `void methodA()`
- `int b` → `int fieldB`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/jadx-usage.md]()

---

## Handling Obfuscated Applications

ProGuard and R8 obfuscators rename classes, methods, and fields to short identifiers. However, certain elements remain readable, serving as anchors for analysis.

### Obfuscation Impact Table

| Element | Obfuscated? | Why? |
|---------|-------------|------|
| Class names | ✅ Yes | Internal classes: `a`, `b`, `c` |
| Method names | ✅ Yes | Private/internal methods: `a()`, `b()` |
| Field names | ✅ Yes | Private fields: `a`, `b` |
| String literals | ❌ No | Hardcoded in bytecode |
| Android framework classes | ❌ No | Must match system APIs |
| Manifest component names | ❌ No | Must match declarations |
| Retrofit annotations | ❌ No | Library public API |
| OkHttp builder methods | ❌ No | Library public API |
| Resource IDs | ❌ No | XML references |
| Package names | Partially | Top-level often kept |

### Analysis Strategy for Obfuscated Code

```mermaid
graph TD
    ObfuscatedApp["Obfuscated Application<br/>class a, method b()"]
    
    subgraph Anchors["Readable Anchors"]
        Strings["String Literals<br/>'https://api.example.com'"]
        FrameworkClasses["Framework Classes<br/>Activity, Fragment"]
        Annotations["Library Annotations<br/>@GET, @POST"]
        ManifestNames["Manifest Entries<br/>com.example.LoginActivity"]
    end
    
    subgraph Tracing["Reverse Tracing"]
        FindURL["grep for URL<br/>Find in class 'a'"]
        CheckClass["Examine class 'a'<br/>Has @POST annotation"]
        FindUsage["grep for 'class a'<br/>Used by class 'b'"]
        IdentifyRepo["Class 'b' has Repository pattern<br/>Used by ViewModel"]
    end
    
    subgraph Deobf["Deobfuscation Tools"]
        JADXDeobf["jadx --deobf<br/>Generate readable names"]
        CrossRef["Cross-reference<br/>Manifest + strings"]
        PatternMatch["Pattern matching<br/>Retrofit.create(X.class)"]
    end
    
    ObfuscatedApp --> Anchors
    Anchors --> Tracing
    Tracing --> Deobf
    
    Deobf --> Documented["Documented Call Flow<br/>LoginActivity → ViewModel<br/>→ Repository → API"]
```

**Example workflow:**

1. Search for recognizable string: `grep -rn '"auth/login"' sources/` → Found in `class c.a.b.d`
2. Examine `c.a.b.d`: Contains `@POST("auth/login")` → Retrofit interface
3. Search for usage: `grep -rn 'c.a.b.d' sources/` → Used by `class c.a.b.f`
4. Examine `c.a.b.f`: Calls `c.a.b.d.login()` → Repository pattern
5. Search for usage: `grep -rn 'c.a.b.f' sources/` → Injected into `LoginViewModel`
6. Result: `LoginActivity → LoginViewModel → AuthRepository → ApiService`

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/call-flow-analysis.md:129-165]()

---

## Integration with Workflow Phases

The analysis techniques integrate with the five-phase workflow defined in [SKILL.md]():

```mermaid
graph LR
    subgraph Phase1["Phase 1<br/>Dependencies"]
        CheckTools["check-deps.sh"]
    end
    
    subgraph Phase2["Phase 2<br/>Decompilation"]
        Decompile["decompile.sh<br/>jadx/fernflower"]
    end
    
    subgraph Phase3["Phase 3<br/>Structure"]
        Manifest["Read manifest"]
        Packages["Survey packages"]
        Patterns["Detect patterns"]
    end
    
    subgraph Phase4["Phase 4<br/>Call Flow"]
        EntryPts["Find entry points"]
        Trace["Trace lifecycle"]
        DI["Follow DI"]
    end
    
    subgraph Phase5["Phase 5<br/>API Extraction"]
        FindAPIs["find-api-calls.sh<br/>Grep patterns"]
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    
    Phase3 -.->|"Informs"| Phase4
    Phase4 -.->|"Informs"| Phase5
```

**Analysis outputs inform subsequent phases:**
- Structure analysis identifies components to trace in Phase 4
- Call flow analysis reveals network layers to document in Phase 5
- API extraction validates findings from call flow tracing

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/SKILL.md]()

---

## Documentation Templates

### Architecture Summary Template

```markdown
## Architecture Overview

**Pattern**: MVVM (Model-View-ViewModel)

**Components**:
- Activities: 15 (LauncherActivity, LoginActivity, ...)
- Fragments: 28
- Services: 3 (SyncService, NotificationService, ...)
- ViewModels: 12
- Repositories: 5

**Dependency Injection**: Hilt

**Network Layer**: Retrofit + OkHttp

**Package Structure**:
- `com.example.app.ui` - Presentation layer (Activities, Fragments, ViewModels)
- `com.example.app.data` - Data layer (Repositories, DataSources, API)
- `com.example.app.domain` - Business logic (Use cases, Models)
- `com.example.app.di` - Dependency injection modules
```

### Call Flow Documentation Template

```markdown
## User Login Flow

**Entry Point**: `LoginActivity.onCreate()`

**Call Chain**:
1. `LoginActivity.onCreate()` [LoginActivity.java:45]
2. → `button.setOnClickListener()` [LoginActivity.java:67]
3. → `loginViewModel.login(email, password)` [LoginViewModel.java:32]
4. → `authRepository.login(email, password)` [AuthRepository.java:28]
5. → `apiService.login(request)` [ApiService.java:15]
6. → HTTP POST to `https://api.example.com/v1/auth/login`

**Dependency Injection**:
- `LoginViewModel` injected via `@HiltViewModel`
- `AuthRepository` injected via `@Inject` constructor
- `ApiService` provided by `NetworkModule.provideApiService()`
```

### API Endpoint Documentation Template

```markdown
### `POST /auth/login`

- **Source**: `com.example.app.data.api.ApiService` [ApiService.java:15]
- **Base URL**: `https://api.example.com/v1`
- **Full URL**: `https://api.example.com/v1/auth/login`
- **Headers**:
  - `Content-Type: application/json`
  - `X-API-Version: 2.0`
- **Request body**: `LoginRequest { email: String, password: String }`
- **Response type**: `ApiResponse<LoginResponse>`
- **Authentication**: None (login endpoint)
- **Called from**: `LoginViewModel.login()` [LoginViewModel.java:32]
```

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/references/api-extraction-patterns.md:93-111]()

---

## Tool Support

The analysis techniques use the following tools and scripts:

| Tool | Purpose | Phase | Automation |
|------|---------|-------|------------|
| `grep` | Pattern matching | 3, 4, 5 | Manual + scripted |
| `find-api-calls.sh` | API extraction | 5 | Automated |
| jadx GUI | Visual code browsing | 3, 4 | Manual |
| Text editor | Manual inspection | 3, 4 | Manual |
| jadx `--deobf` | Name improvement | 2, 3, 4 | Automated |

**Sources:** [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/find-api-calls.sh](), [plugins/android-reverse-engineering/skills/android-reverse-engineering/scripts/decompile.sh]()

---

## Next Steps

After completing analysis:
- For API-specific extraction techniques: See [API Extraction Patterns](#7.1)
- For detailed call flow tracing methods: See [Call Flow Analysis](#7.2)
- For obfuscation handling strategies: See [Working with Obfuscated Code](#7.3)
- For the complete workflow context: See [Five-Phase Workflow](#4)

---

