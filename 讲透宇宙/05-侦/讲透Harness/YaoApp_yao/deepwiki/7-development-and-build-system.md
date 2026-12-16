<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 7 Development and Build System · fetched 2026-11-13 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/release-macos.yml](.github/workflows/release-macos.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docker/build/Dockerfile](docker/build/Dockerfile)
- [docker/build/build.sh](docker/build/build.sh)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/production/Dockerfile](docker/production/Dockerfile)

</details>



## Purpose and Scope

This document covers the complete development and build infrastructure for Yao, including local development workflows, asset compilation, cross-platform binary builds, automated testing pipelines, and release processes. It explains the Makefile targets, go-bindata asset embedding, CI/CD testing matrices, platform-specific builds (Linux and macOS), and Docker image creation.

For information about the application startup and component loading sequence, see [Application Engine and Lifecycle](#3). For details on the SUI frontend build process, see [Build System and Compilation Pipeline](#4.1).

## Development Workflow

### Local Development Targets

The Makefile provides several targets for local development and testing:

| Target | Purpose | Usage |
|--------|---------|-------|
| `make debug` | Build debug binary with current timestamp | Development builds without asset packing |
| `make unit-test` | Run all unit tests with coverage | Full test suite execution |
| `make unit-test-core` | Run core tests (exclude AI/KB) | Faster iteration on core features |
| `make unit-test-ai` | Run AI agent and aigc tests | AI-specific testing |
| `make unit-test-kb` | Run knowledge base tests | KB-specific testing |
| `make unit-test-robot-e2e` | Run robot E2E tests with LLM | Real LLM integration tests |
| `make benchmark` | Run performance benchmarks | Performance measurement |
| `make memory-leak` | Run memory leak detection tests | Memory safety verification |

**Test Categories and Exclusions:**

The test system divides tests into separate categories to optimize CI/CD execution:

- **Core Tests** (`TESTFOLDER_CORE`): Excludes AI-related components (`agent`, `aigc`, `kb`) and focuses on core framework functionality
- **AI Tests** (`TESTFOLDER_AI`): Includes `agent` and `aigc` packages, excludes web search handlers (require API keys) and E2E tests
- **KB Tests** (`TESTFOLDER_KB`): Knowledge base tests requiring Qdrant, Neo4j, and FastEmbed services
- **Robot E2E Tests** (`TESTFOLDER_ROBOT_E2E`): End-to-end tests with real LLM calls, requiring API keys and longer timeouts (30 minutes)

```mermaid
graph TB
    Dev["Developer<br/>Local Machine"]
    
    subgraph "Quick Iteration"
        Debug["make debug<br/>Quick Build"]
        CoreTest["make unit-test-core<br/>Fast Tests"]
        Benchmark["make benchmark<br/>Performance"]
    end
    
    subgraph "Component Testing"
        AITest["make unit-test-ai<br/>AI/Agent Tests"]
        KBTest["make unit-test-kb<br/>Knowledge Base"]
        RobotTest["make unit-test-robot-e2e<br/>Real LLM Calls"]
    end
    
    subgraph "Quality Checks"
        Fmt["make fmt-check<br/>Code Formatting"]
        Vet["make vet<br/>Static Analysis"]
        Misspell["make misspell-check<br/>Spelling"]
        MemLeak["make memory-leak<br/>Leak Detection"]
    end
    
    Dev --> Debug
    Dev --> CoreTest
    Dev --> AITest
    Dev --> KBTest
    
    CoreTest --> Fmt
    CoreTest --> Vet
    CoreTest --> Misspell
    
    AITest --> MemLeak
    KBTest --> MemLeak
    RobotTest --> MemLeak
    
    Debug -.->|"Faster"| CoreTest
    CoreTest -.->|"Add AI"| AITest
    AITest -.->|"Add KB"| KBTest
    KBTest -.->|"E2E"| RobotTest
```

Sources: [Makefile:1-273](), [Makefile:27-173]()

### Debug Build Process

The debug target creates a development binary with minimal overhead:

```mermaid
graph LR
    Start["make debug"] --> Clean["Clean dist/"]
    Clean --> Version["Set PRVERSION<br/>${COMMIT}-${NOW}-debug"]
    Version --> Build["CGO_ENABLED=1<br/>go build"]
    Build --> Binary["dist/release/yao-debug"]
    Binary --> Restore["Restore const.go"]
```

The debug build stamps the version with the current git commit and timestamp, allowing developers to identify which version is running. It uses `CGO_ENABLED=1` to support V8 JavaScript runtime integration.

Sources: [Makefile:416-438]()

## Build Process and Asset Management

### Asset Embedding with go-bindata

Yao uses **go-bindata** to embed all static assets directly into the binary, creating a single-file distributable. This includes UI frameworks, templates, and initialization files:

```mermaid
graph TB
    subgraph "Asset Sources"
        YaoInit["yao-init<br/>GitHub Clone"]
        CUI["CUI v1.0<br/>pnpm build"]
        UIDir["ui/<br/>Static Assets"]
        SUILib["sui/libsui/<br/>SUI Libraries"]
        YaoDir["yao/<br/>System Files"]
    end
    
    subgraph "Temporary Workspace"
        TmpData[".tmp/data/"]
        InitDir[".tmp/data/init"]
        CUIDir[".tmp/data/cui/v1.0"]
        UIData[".tmp/data/ui"]
        LibSUI[".tmp/data/libsui"]
        YaoData[".tmp/data/yao"]
    end
    
    subgraph "Embedded Binary"
        GoBinData["go-bindata"]
        Bindata["data/bindata.go"]
        Binary["yao binary<br/>Single File"]
    end
    
    YaoInit --> InitDir
    CUI --> CUIDir
    UIDir --> UIData
    SUILib --> LibSUI
    YaoDir --> YaoData
    
    InitDir --> TmpData
    CUIDir --> TmpData
    UIData --> TmpData
    LibSUI --> TmpData
    YaoData --> TmpData
    
    TmpData --> GoBinData
    GoBinData --> Bindata
    Bindata --> Binary
```

**Embedding Process:**

1. **Prepare Workspace** - Create `.tmp/data/` directory structure
2. **Clone yao-init** - Default application template from GitHub
3. **Build CUI v1.0** - Frontend admin interface using pnpm
4. **Copy Assets** - Collect ui, sui/libsui, yao directories
5. **Run go-bindata** - Generate `data/bindata.go` with embedded filesystem
6. **Clean Up** - Remove temporary files

The `bindata` target generates a virtual filesystem accessible via the `data` package:

```
go-bindata -fs -pkg data -o data/bindata.go -prefix ".tmp/data/" .tmp/data/...
```

This creates `AssetDir()`, `AssetFile()`, and `Asset()` functions that the application uses to access embedded resources at runtime.

Sources: [Makefile:284-313](), [Makefile:288-311]()

### Cross-Platform Compilation

#### Linux Build (artifacts-linux)

The Linux build produces statically-linked binaries for both amd64 and arm64 architectures:

```mermaid
graph TB
    Start["make artifacts-linux"] --> Clean["Clean dist/"]
    Clean --> CUIBuild["Build CUI v1.0<br/>NODE_ENV=production<br/>pnpm install + build"]
    CUIBuild --> InitClone["Clone yao-init<br/>Remove .git"]
    InitClone --> Pack["Copy Assets to .tmp/data/<br/>cui/v1.0, init, ui, yao, libsui"]
    Pack --> Bindata["go-bindata -fs<br/>Generate data/bindata.go"]
    Bindata --> Version["Stamp PRVERSION<br/>${COMMIT}-${NOW}"]
    Version --> CompileAMD64["CGO_ENABLED=1<br/>CGO_LDFLAGS=-static<br/>GOOS=linux GOARCH=amd64"]
    Version --> CompileARM64["CGO_ENABLED=1<br/>CGO_LDFLAGS=-static<br/>GOOS=linux GOARCH=arm64<br/>CC=aarch64-linux-gnu-gcc-13"]
    CompileAMD64 --> BinaryAMD64["yao-VERSION-unstable-linux-amd64"]
    CompileARM64 --> BinaryARM64["yao-VERSION-unstable-linux-arm64"]
    BinaryAMD64 --> Release["dist/release/"]
    BinaryARM64 --> Release
```

**Key Configuration:**

- **Static Linking:** `CGO_LDFLAGS="-static"` ensures no external dependencies
- **Cross-Compilation for ARM64:** Uses `aarch64-linux-gnu-gcc-13` as the C compiler
- **Library Path:** `LD_LIBRARY_PATH=/usr/lib/gcc-cross/aarch64-linux-gnu/13` for ARM64 libraries

Sources: [Makefile:316-369]()

#### macOS Build (artifacts-macos)

The macOS build produces binaries for both Intel (amd64) and Apple Silicon (arm64):

```mermaid
graph TB
    Start["make artifacts-macos"] --> Clean["Clean dist/"]
    Clean --> CUIBuild["Build CUI v1.0<br/>NODE_ENV=production"]
    CUIBuild --> InitClone["Clone yao-init"]
    InitClone --> Pack["Copy Assets<br/>Embed with go-bindata"]
    Pack --> Version["Stamp PRVERSION<br/>and PRCUI"]
    Version --> CompileAMD64["CGO_ENABLED=1<br/>GOOS=darwin GOARCH=amd64"]
    Version --> CompileARM64["CGO_ENABLED=1<br/>GOOS=darwin GOARCH=arm64"]
    CompileAMD64 --> BinaryAMD64["yao-VERSION-dev-darwin-amd64"]
    CompileARM64 --> BinaryARM64["yao-VERSION-dev-darwin-arm64"]
    BinaryAMD64 --> Release["dist/release/"]
    BinaryARM64 --> Release
```

The macOS build does not use static linking (unlike Linux) because macOS does not support fully static binaries with CGO. The binaries depend on system libraries provided by macOS.

Sources: [Makefile:372-414]()

### CUI v1.0 Frontend Build

The CUI (Component UI) frontend build is integrated into the artifact creation process:

**Build Configuration:**
- Base URL set to `__yao_admin_root` for dynamic root path resolution
- Production mode optimization enabled
- pnpm package manager for dependency management
- Assets compiled to `dist/` directory

The CUI build command embedded in the Makefile:

```bash
export NODE_ENV=production
echo "BASE=__yao_admin_root" > ../cui-v1.0/packages/cui/.env
cd ../cui-v1.0 && pnpm install --no-frozen-lockfile && pnpm run build
```

The built CUI assets are then copied to `.tmp/data/cui/v1.0/` and embedded via go-bindata.

Sources: [Makefile:320-324](), [Makefile:377-381]()

## CI/CD Testing Pipeline

### Test Matrix Strategy

The GitHub Actions CI/CD pipeline runs a comprehensive test matrix across multiple configurations:

```mermaid
graph TB
    subgraph "Test Jobs"
        KBJob["kb-test<br/>SQLite + Services"]
        AIJob["ai-test<br/>SQLite + Services"]
        RobotJob["robot-e2e-test<br/>SQLite + LLM"]
        PerfJob["perf-test<br/>MySQL/SQLite × 2"]
        CoreJob["core-test<br/>DB × Redis × Mongo"]
    end
    
    subgraph "KB Services"
        Qdrant1["Qdrant:6334"]
        FastEmbed1["FastEmbed:6001"]
        Neo4j1["Neo4j:7687"]
        Mongo1["MongoDB:27017"]
    end
    
    subgraph "AI Services"
        Qdrant2["Qdrant:6334"]
        FastEmbed2["FastEmbed:6001"]
        Neo4j2["Neo4j:7687"]
        MCP2["MCP-Everything:3021,3022"]
        Mongo2["MongoDB:27017"]
    end
    
    subgraph "Core Matrix"
        DB["MySQL8.0<br/>SQLite3"]
        Redis["Redis 4/5/6"]
        Mongo3["MongoDB 6.0"]
        AllServices["Qdrant + FastEmbed<br/>Neo4j + MCP"]
    end
    
    KBJob --> Qdrant1
    KBJob --> FastEmbed1
    KBJob --> Neo4j1
    KBJob --> Mongo1
    
    AIJob --> Qdrant2
    AIJob --> FastEmbed2
    AIJob --> Neo4j2
    AIJob --> MCP2
    AIJob --> Mongo2
    
    CoreJob --> DB
    CoreJob --> Redis
    CoreJob --> Mongo3
    CoreJob --> AllServices
```

**Test Job Breakdown:**

| Job | Database | Redis | Services | Purpose |
|-----|----------|-------|----------|---------|
| kb-test | SQLite | 6 | Qdrant, Neo4j, FastEmbed, Mongo | KB functionality |
| ai-test | SQLite | 6 | Qdrant, Neo4j, FastEmbed, MCP, Mongo | AI agents (no E2E) |
| robot-e2e-test | SQLite | 6 | MCP, Mongo | Real LLM E2E tests |
| perf-test | MySQL/SQLite | 6 | MCP, Mongo | Benchmarks + memory leaks |
| core-test | MySQL/SQLite | 4/5/6 | All services | Full matrix (6 combinations) |

Sources: [.github/workflows/unit-test.yml:1-108](), [.github/workflows/unit-test.yml:177-297]()

### Service Dependencies

The CI pipeline provisions multiple external services using Docker containers:

```mermaid
graph TB
    subgraph "Vector/Graph Services"
        Qdrant["qdrant/qdrant:latest<br/>Ports: 6333 HTTP, 6334 gRPC"]
        FastEmbed["yaoapp/fastembed:latest-amd64<br/>Port: 6001<br/>Password: Yao@2026"]
        Neo4j["neo4j:latest<br/>Port: 7687<br/>Auth: neo4j/Yao2026Neo4j"]
    end
    
    subgraph "Data Storage"
        MongoDB["mongo:6.0<br/>Port: 27017<br/>Root: root/123456"]
        MySQL["MySQL 8.0<br/>Port: 3308<br/>User: test/123456"]
        SQLite["SQLite3<br/>File: ./app/db/yao.db"]
    end
    
    subgraph "External Tools"
        MCP["yaoapp/mcp-everything:latest<br/>Ports: 3021, 3022<br/>MCP Protocol Server"]
        Redis["Redis 4/5/6<br/>Port: 6379<br/>DB: 2"]
    end
    
    subgraph "System Tools"
        FFmpeg["FFmpeg 7.x<br/>Media Processing"]
        PDFTools["pdftoppm, mutool<br/>PDF Conversion"]
        ImageMagick["ImageMagick<br/>Image Processing"]
    end
    
    Tests["Test Execution"]
    
    Qdrant --> Tests
    FastEmbed --> Tests
    Neo4j --> Tests
    MongoDB --> Tests
    MySQL --> Tests
    SQLite --> Tests
    MCP --> Tests
    Redis --> Tests
    FFmpeg --> Tests
    PDFTools --> Tests
    ImageMagick --> Tests
```

**Service Configuration Environment Variables:**

- **Qdrant:** `QDRANT_TEST_HOST=127.0.0.1`, `QDRANT_TEST_PORT=6334`
- **Neo4j:** `NEO4J_TEST_URL=neo4j://localhost:7687`, `NEO4J_TEST_USER=neo4j`, `NEO4J_TEST_PASS=Yao2026Neo4j`
- **MongoDB:** `MONGO_TEST_HOST=127.0.0.1`, `MONGO_TEST_PORT=27017`, `MONGO_TEST_USER=root`, `MONGO_TEST_PASS=123456`
- **Redis:** `REDIS_TEST_HOST=127.0.0.1`, `REDIS_TEST_PORT=6379`, `REDIS_TEST_DB=2`
- **MySQL:** `MYSQL_TEST_HOST=127.0.0.1`, `MYSQL_TEST_PORT=3308`, `MYSQL_TEST_USER=test`, `MYSQL_TEST_PASS=123456`

Sources: [.github/workflows/unit-test.yml:179-208](), [.github/workflows/unit-test.yml:29-99]()

### Dependency Checkout Strategy

The CI workflow checks out multiple dependent repositories as sibling directories:

```mermaid
graph LR
    subgraph "GitHub Actions Workspace"
        Kun["../kun<br/>yaoapp/kun"]
        Xun["../xun<br/>yaoapp/xun"]
        Gou["../gou<br/>yaoapp/gou"]
        V8Go["../v8go<br/>yaoapp/v8go<br/>+ Unzip libv8"]
        App["../app<br/>yao-dev-app"]
        Extension["../extension<br/>yao-extensions-dev"]
        YaoCode["./yao<br/>Main Repository"]
    end
    
    YaoCode --> Kun
    YaoCode --> Xun
    YaoCode --> Gou
    YaoCode --> V8Go
    YaoCode --> App
    YaoCode --> Extension
```

**V8 Library Setup:**

The V8Go repository contains zipped native libraries that must be extracted:

```bash
files=$(find ./v8go -name "libv8*.zip")
for file in $files; do
    dir=$(dirname "$file")
    unzip -o -d $dir $file
    rm -rf $dir/__MACOSX
done
```

This unpacks the V8 JavaScript engine libraries for the target platform (Linux/macOS, amd64/arm64).

Sources: [.github/workflows/unit-test.yml:213-266](), [.github/workflows/unit-test.yml:237-245]()

### Core Test Execution

The core test job runs a 6-way matrix (2 databases × 3 Redis versions):

```mermaid
graph TB
    Start["Core Test Matrix"] --> Setup["Setup Dependencies<br/>Kun, Xun, Gou, V8Go, App"]
    Setup --> Tools["Install Tools<br/>FFmpeg 7.x, pdftoppm, mutool"]
    Tools --> Services["Start Services<br/>Redis $version, MongoDB 6.0"]
    Services --> DBSetup["Setup Database<br/>MySQL/SQLite"]
    DBSetup --> EnvConfig["Configure Environment<br/>YAO_DB_DRIVER, YAO_DB_PRIMARY"]
    EnvConfig --> Prepare["Test Prepare<br/>make vet, fmt-check, misspell-check"]
    Prepare --> Inspect["Inspect Environment<br/>yao inspect"]
    Inspect --> Test["make unit-test-core<br/>Exclude AI/KB Tests"]
    Test --> Coverage["Upload to Codecov"]
    
    subgraph "Database Setup"
        MySQL["MySQL 8.0<br/>Port 3306<br/>YAO_DB_PRIMARY=$USER:$PASS@$HOST"]
        SQLite["SQLite3<br/>File Path<br/>YAO_DB_PRIMARY=./app/db/yao.db"]
    end
    
    DBSetup --> MySQL
    DBSetup --> SQLite
```

**Test Filtering:**

The core tests exclude AI-related packages to reduce execution time:

```makefile
TESTFOLDER_CORE := $(shell $(GO) list ./... | grep -vE 'examples|openai|aigc|neo|twilio|share*|agent|kb' | awk '!/\/tests\// || /openapi\/tests/')
```

This filters out `agent`, `aigc`, and `kb` packages while including `openapi/tests`.

Sources: [.github/workflows/unit-test.yml:684-894](), [Makefile:15]()

### AI and KB Test Isolation

AI and KB tests run separately with longer timeouts and required services:

**AI Tests:**
- Timeout: 20 minutes
- Skips: `TestMemoryLeak`, `TestIsolateDisposal`, `TestE2E` (E2E runs separately)
- Services: Qdrant, FastEmbed, Neo4j, MCP-Everything, MongoDB

**KB Tests:**
- Timeout: 20 minutes
- Skips: `TestMemoryLeak`, `TestIsolateDisposal`, `TestSearchCleanup`
- Services: Qdrant, FastEmbed, Neo4j, MongoDB

**Robot E2E Tests:**
- Timeout: 30 minutes
- Run filter: `-run='TestE2E'` (only E2E tests)
- Requires: Real LLM API keys (OpenAI, DeepSeek, Claude)

Sources: [.github/workflows/unit-test.yml:306-447](), [Makefile:79-173]()

## Release and Deployment

### Linux Release Workflow

The Linux build uses a custom Docker container with cross-compilation toolchains:

```mermaid
graph TB
    Trigger["Workflow Dispatch"] --> Container["yaoapp/yao-build:1.0.0<br/>Ubuntu 24.04"]
    Container --> R2Config["Configure R2<br/>AWS CLI + Credentials"]
    R2Config --> Build["Execute build.sh<br/>Clone repos + make artifacts-linux"]
    
    subgraph "build.sh Process"
        Clone["Git Clone<br/>kun, xun, gou, v8go<br/>cui-v1.0, yao-init, yao"]
        UnzipV8["Unzip libv8<br/>Native Libraries"]
        Version["Extract VERSION<br/>from share/const.go"]
        Compile["make tools<br/>make artifacts-linux"]
        Output["Move to /data/<br/>yao-VERSION-*-linux-*"]
    end
    
    Build --> Clone
    Clone --> UnzipV8
    UnzipV8 --> Version
    Version --> Compile
    Compile --> Output
    
    Output --> Artifact["Upload Artifact<br/>GitHub Actions"]
    Output --> R2Upload["Push to R2<br/>s3://$R2_BUCKET/archives/"]
    
    R2Upload --> CDN["Cloudflare R2 CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev"]
```

**Docker Build Container (yaoapp/yao-build:1.0.0):**

The build container includes all cross-compilation toolchains:

- Go 1.25.0
- Node.js 18.x + pnpm
- AWS CLI for R2 uploads
- Cross-compilers: `gcc-aarch64-linux-gnu`, `g++-aarch64-linux-gnu`
- ARM64 toolchain: `gcc-13-aarch64-linux-gnu`, `g++-13-aarch64-linux-gnu`

Sources: [.github/workflows/build-linux.yml:1-49](), [docker/build/Dockerfile:1-55](), [docker/build/build.sh:1-25]()

### macOS Release Workflow with Code Signing

The macOS build includes Apple's code signing and notarization process:

```mermaid
graph TB
    Trigger["Workflow Dispatch"] --> Checkout["Checkout Repos<br/>kun, xun, gou, v8go<br/>cui-v1.0, yao-init, yao"]
    Checkout --> Build["make artifacts-macos<br/>darwin-amd64, darwin-arm64"]
    
    subgraph "Code Signing Process"
        Certs["Install Certificates<br/>DeveloperIDG2CA.cer<br/>distribution.cer<br/>private_key.p12"]
        Keychain["Create Temporary Keychain<br/>app-signing.keychain-db"]
        ImportCerts["Import to Keychain<br/>security import"]
        SignAMD64["codesign darwin-amd64<br/>--sign Developer ID Application<br/>--options runtime"]
        SignARM64["codesign darwin-arm64<br/>--sign Developer ID Application"]
        Verify["Verify Signatures<br/>codesign --verify"]
    end
    
    Build --> Certs
    Certs --> Keychain
    Keychain --> ImportCerts
    ImportCerts --> SignAMD64
    ImportCerts --> SignARM64
    SignAMD64 --> Verify
    SignARM64 --> Verify
    
    subgraph "Apple Notarization"
        ZipBinaries["Zip Signed Binaries"]
        SubmitNotary["xcrun notarytool submit<br/>--apple-id, --team-id, --password"]
        NotaryWait["Apple Notary Service<br/>Verification Wait"]
        Complete["Notarization Complete"]
    end
    
    Verify --> ZipBinaries
    ZipBinaries --> SubmitNotary
    SubmitNotary --> NotaryWait
    NotaryWait --> Complete
    
    Complete --> Artifact["Upload Artifact<br/>yao-macos"]
```

**Code Signing Details:**

1. **Certificate Installation:**
   - Developer ID G2 CA certificate
   - Distribution certificate
   - Private key (P12 format, password-protected)

2. **Keychain Setup:**
   ```bash
   KEYCHAIN_PATH=$RUNNER_TEMP/app-signing.keychain-db
   security create-keychain -p "$KEYCHAIN_PASSWORD" $KEYCHAIN_PATH
   security set-keychain-settings -lut 21600 $KEYCHAIN_PATH
   security unlock-keychain -p "$KEYCHAIN_PASSWORD" $KEYCHAIN_PATH
   ```

3. **Signing Command:**
   ```bash
   codesign --deep --force --verbose --timestamp \
     --options runtime \
     --sign "Developer ID Application: $APPLE_SIGN" \
     dist/release/yao-VERSION-unstable-darwin-amd64
   ```

4. **Notarization Submission:**
   ```bash
   xcrun notarytool submit yao-VERSION-unstable-darwin-amd64.zip \
     --apple-id "$APPLE_ID" \
     --team-id "$APPLE_TEAME_ID" \
     --password "$APPLE_APP_SPEC_PASS" \
     --output-format json
   ```

The notarization process ensures the binary passes Apple's automated security checks and can run without Gatekeeper warnings on macOS.

Sources: [.github/workflows/build-macos.yml:1-175](), [.github/workflows/build-macos.yml:120-168]()

### Docker Image Distribution

Yao provides two Docker images for different use cases:

```mermaid
graph TB
    subgraph "Production Image"
        ProdBase["alpine:latest"]
        ProdDownload["curl R2 CDN<br/>yao-VERSION-linux-ARCH"]
        ProdBinary["/usr/local/bin/yao"]
        ProdUser["User: yao<br/>Workdir: /data/app"]
        ProdExpose["EXPOSE 5099"]
        ProdCmd["CMD yao start"]
    end
    
    subgraph "Development Image"
        DevBase["ubuntu:24.04"]
        DevDownload["curl R2 CDN<br/>yao-VERSION-linux-ARCH"]
        DevBinary["/usr/local/bin/yao"]
        DevTools["curl, sudo, procps,<br/>net-tools"]
        DevUser["User: yao<br/>Workdir: /data/app"]
        DevExpose["EXPOSE 5099"]
        DevCmd["CMD tail -f /dev/null"]
    end
    
    ProdBase --> ProdDownload
    ProdDownload --> ProdBinary
    ProdBinary --> ProdUser
    ProdUser --> ProdExpose
    ProdExpose --> ProdCmd
    
    DevBase --> DevDownload
    DevDownload --> DevTools
    DevTools --> DevBinary
    DevBinary --> DevUser
    DevUser --> DevExpose
    DevExpose --> DevCmd
    
    CDN["R2 CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev<br/>/archives/yao-VERSION-linux-ARCH"]
    
    CDN --> ProdDownload
    CDN --> DevDownload
```

**Image Characteristics:**

| Aspect | Production | Development |
|--------|-----------|-------------|
| Base Image | alpine:latest | ubuntu:24.04 |
| Size | Minimal (~50MB) | Larger (~200MB) |
| Tools | curl only | curl, sudo, procps, net-tools |
| Command | `yao start` | `tail -f /dev/null` (keep alive) |
| Use Case | Production deployment | Interactive debugging |

**Build Commands:**

```bash
# Production
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 --build-arg ARCH=amd64 \
  -t yaoapp/yao:1.0.0-amd64 .

# Development
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 --build-arg ARCH=amd64 \
  -t yaoapp/yao-dev:1.0.0-amd64 .
```

The images pull the pre-built binary from R2 CDN rather than building from source, ensuring consistent artifacts across distribution channels.

Sources: [docker/production/Dockerfile:1-32](), [docker/development/Dockerfile:1-31]()

### Artifact Distribution Flow

```mermaid
graph TB
    subgraph "Build Sources"
        LinuxBuild["Linux Build Workflow<br/>Docker Container"]
        MacOSBuild["macOS Build Workflow<br/>Native Runner + Sign"]
    end
    
    subgraph "Storage"
        R2["Cloudflare R2<br/>$R2_BUCKET/archives/<br/>yao-VERSION-*"]
        GitHubArtifacts["GitHub Actions<br/>Artifacts"]
    end
    
    subgraph "Distribution Channels"
        CDN["Public CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev"]
        DockerProd["Docker Hub<br/>yaoapp/yao:VERSION"]
        DockerDev["Docker Hub<br/>yaoapp/yao-dev:VERSION"]
        DirectDownload["Direct Download<br/>GitHub Releases"]
    end
    
    LinuxBuild --> R2
    LinuxBuild --> GitHubArtifacts
    MacOSBuild --> GitHubArtifacts
    
    R2 --> CDN
    CDN --> DockerProd
    CDN --> DockerDev
    GitHubArtifacts --> DirectDownload
```

**R2 CDN Configuration:**

The Linux build workflow uses AWS CLI configured for Cloudflare R2:

```bash
aws configure set aws_access_key_id $CF_ACCESS_KEY_ID
aws configure set aws_secret_access_key $CF_SECRET_ACCESS_KEY
aws configure set default.region us-east-1
aws configure set default.s3.signature_version s3v4
aws configure set default.s3.endpoint_url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

Upload command:

```bash
aws s3 cp /data/yao-VERSION-linux-ARCH \
  s3://$R2_BUCKET/archives/ \
  --endpoint-url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

This makes binaries publicly accessible via the R2 CDN URL used in Dockerfiles.

Sources: [.github/workflows/build-linux.yml:22-48](), [docker/production/Dockerfile:20-23]()

---

