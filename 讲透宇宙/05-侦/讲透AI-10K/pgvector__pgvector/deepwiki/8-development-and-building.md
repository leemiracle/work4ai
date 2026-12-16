<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 8 Development and Building · fetched 2026-11-19 -->

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This page provides an overview of pgvector's build system, compilation process, testing infrastructure, and continuous integration pipeline. It covers the tools and processes used to transform source code into distributable artifacts across multiple platforms and PostgreSQL versions.

For detailed instructions on compiling from source, see [Building from Source](#8.1). For platform-specific build considerations, see [Platform-Specific Builds](#8.2). For Docker-related deployment, see [Docker Deployment](#8.3). For information about the test suite, see [Testing Infrastructure](#8.4). For details about the automated build pipeline, see [CI/CD Pipeline](#8.5).

## Build System Architecture

pgvector uses PostgreSQL's PGXS (PostgreSQL Extension Build Infrastructure) as its build framework, with platform-specific Makefiles that handle compilation, installation, and testing across Unix-like systems and Windows.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        CONTROL["vector.control<br/>Extension metadata"]
        META["META.json<br/>PGXN package info"]
        MAKEFILE["Makefile<br/>Unix/Linux/macOS"]
        MAKEFILEWIN["Makefile.win<br/>Windows MSVC"]
    end
    
    subgraph "Source Files"
        C_SRC["C Source Files<br/>src/*.c<br/>19 object files"]
        SQL_SRC["sql/vector.sql<br/>Base SQL script"]
        HEADERS["Header Files<br/>src/*.h<br/>vector.h, halfvec.h, sparsevec.h"]
        MIGRATIONS["sql/vector--*--*.sql<br/>Upgrade scripts"]
    end
    
    subgraph "PostgreSQL PGXS"
        PG_CONFIG["pg_config<br/>PostgreSQL configuration"]
        PGXS["PGXS Framework<br/>$(shell $(PG_CONFIG) --pgxs)"]
    end
    
    subgraph "Compilation"
        DETECT["Platform Detection<br/>uname -s, uname -m, uname -p"]
        OPTFLAGS["Optimization Flags<br/>-march=native (x86-64)<br/>default (ARM/PPC/RISC-V)"]
        VECTORIZE["Auto-vectorization<br/>-ftree-vectorize<br/>-fassociative-math"]
        CC["Compiler<br/>GCC/Clang/MSVC"]
    end
    
    subgraph "Build Artifacts"
        OBJS["Object Files<br/>src/*.o or src/*.obj"]
        SHLIB["Shared Library<br/>vector.so or vector.dll"]
        SQL_BUILT["sql/vector--0.8.1.sql<br/>Versioned SQL"]
    end
    
    subgraph "Installation"
        PKGLIBDIR["$(PKGLIBDIR)<br/>Shared library location"]
        SHAREDIR["$(SHAREDIR)/extension<br/>SQL scripts and control"]
        INCLUDEDIR["$(INCLUDEDIR_SERVER)/extension/vector<br/>Header files"]
    end
    
    CONTROL --> PGXS
    META --> PGXS
    MAKEFILE --> PGXS
    MAKEFILEWIN --> PG_CONFIG
    
    C_SRC --> CC
    SQL_SRC --> SQL_BUILT
    
    PG_CONFIG --> PGXS
    PGXS --> DETECT
    DETECT --> OPTFLAGS
    OPTFLAGS --> VECTORIZE
    VECTORIZE --> CC
    
    CC --> OBJS
    OBJS --> SHLIB
    
    SHLIB --> PKGLIBDIR
    SQL_BUILT --> SHAREDIR
    MIGRATIONS --> SHAREDIR
    CONTROL --> SHAREDIR
    HEADERS --> INCLUDEDIR
```

**Sources:** [Makefile:1-90](), [Makefile.win:1-78](), [vector.control:1-5](), [META.json:1-49]()

### PGXS Integration

The build system integrates with PostgreSQL's extension framework through PGXS, which provides standard build targets and installation paths:

| Target | Description | Command |
|--------|-------------|---------|
| `all` | Build shared library and SQL scripts | `make` |
| `install` | Install extension files | `make install` |
| `installcheck` | Run SQL regression tests | `make installcheck` |
| `prove_installcheck` | Run Perl TAP tests | `make prove_installcheck` |
| `clean` | Remove build artifacts | `make clean` |
| `dist` | Create distribution archive | `make dist` |

The Makefile declares the extension through PGXS variables:

```
EXTENSION = vector
MODULE_big = vector
DATA = migration scripts
DATA_built = versioned SQL
OBJS = compiled object files
```

**Sources:** [Makefile:1-8](), [Makefile:51-53]()

## Compilation Process

### Source to Object Compilation

The compilation process transforms 19 C source files into object files, which are then linked into a shared library:

```mermaid
graph LR
    subgraph "Vector Type Sources"
        VECTOR_C["src/vector.c"]
        HALFVEC_C["src/halfvec.c"]
        SPARSEVEC_C["src/sparsevec.c"]
        BITVEC_C["src/bitvec.c"]
    end
    
    subgraph "HNSW Index Sources"
        HNSW_C["src/hnsw.c"]
        HNSWBUILD_C["src/hnswbuild.c"]
        HNSWINSERT_C["src/hnswinsert.c"]
        HNSWSCAN_C["src/hnswscan.c"]
        HNSWUTILS_C["src/hnswutils.c"]
        HNSWVACUUM_C["src/hnswvacuum.c"]
    end
    
    subgraph "IVFFlat Index Sources"
        IVFFLAT_C["src/ivfflat.c"]
        IVFBUILD_C["src/ivfbuild.c"]
        IVFINSERT_C["src/ivfinsert.c"]
        IVFSCAN_C["src/ivfscan.c"]
        IVFKMEANS_C["src/ivfkmeans.c"]
        IVFUTILS_C["src/ivfutils.c"]
        IVFVACUUM_C["src/ivfvacuum.c"]
    end
    
    subgraph "Utility Sources"
        HALFUTILS_C["src/halfutils.c"]
        BITUTILS_C["src/bitutils.c"]
    end
    
    subgraph "Object Files"
        OBJ["19 .o files<br/>(Unix/Linux/macOS)<br/>or .obj files (Windows)"]
    end
    
    subgraph "Shared Library"
        SHLIB["vector.so<br/>(Unix/Linux/macOS)<br/>or vector.dll (Windows)"]
    end
    
    VECTOR_C --> OBJ
    HALFVEC_C --> OBJ
    SPARSEVEC_C --> OBJ
    BITVEC_C --> OBJ
    HNSW_C --> OBJ
    HNSWBUILD_C --> OBJ
    HNSWINSERT_C --> OBJ
    HNSWSCAN_C --> OBJ
    HNSWUTILS_C --> OBJ
    HNSWVACUUM_C --> OBJ
    IVFFLAT_C --> OBJ
    IVFBUILD_C --> OBJ
    IVFINSERT_C --> OBJ
    IVFSCAN_C --> OBJ
    IVFKMEANS_C --> OBJ
    IVFUTILS_C --> OBJ
    IVFVACUUM_C --> OBJ
    HALFUTILS_C --> OBJ
    BITUTILS_C --> OBJ
    
    OBJ --> SHLIB
```

**Sources:** [Makefile:7](), [Makefile.win:5]()

### Platform-Specific Optimization Detection

The build system detects the target platform and sets appropriate optimization flags:

```mermaid
graph TB
    START["Build Invocation<br/>make or nmake"]
    
    DETECT_OS["Platform Detection<br/>uname -s"]
    
    LINUX["Linux<br/>OPTFLAGS = -march=native"]
    DARWIN["Darwin (macOS)<br/>Check processor"]
    WINDOWS["Windows<br/>OPTFLAGS = (none)"]
    
    ARM_CHECK["uname -p = arm?"]
    ARM_MAC["Mac ARM<br/>OPTFLAGS = (none)"]
    INTEL_MAC["Mac Intel<br/>OPTFLAGS = -march=native"]
    
    ARCH_CHECK["Check uname -m"]
    PPC["PowerPC<br/>ppc64*<br/>OPTFLAGS = (none)"]
    RISCV["RISC-V64<br/>riscv64<br/>OPTFLAGS = (none)"]
    X86["x86-64<br/>OPTFLAGS = -march=native"]
    
    VECTORIZE["Add Vectorization Flags<br/>Unix: -ftree-vectorize -fassociative-math<br/>-fno-signed-zeros -fno-trapping-math<br/>Windows: /O2 /fp:fast"]
    
    COMPILE["Compile with PG_CFLAGS"]
    
    START --> DETECT_OS
    DETECT_OS --> LINUX
    DETECT_OS --> DARWIN
    DETECT_OS --> WINDOWS
    
    DARWIN --> ARM_CHECK
    ARM_CHECK -->|Yes| ARM_MAC
    ARM_CHECK -->|No| INTEL_MAC
    
    LINUX --> ARCH_CHECK
    ARCH_CHECK --> PPC
    ARCH_CHECK --> RISCV
    ARCH_CHECK --> X86
    
    LINUX --> VECTORIZE
    ARM_MAC --> VECTORIZE
    INTEL_MAC --> VECTORIZE
    PPC --> VECTORIZE
    RISCV --> VECTORIZE
    X86 --> VECTORIZE
    WINDOWS --> VECTORIZE
    
    VECTORIZE --> COMPILE
```

**Sources:** [Makefile:14-38](), [Makefile.win:11-17]()

The Makefile implements this detection logic:

- **Mac ARM**: Detected via `uname -s = Darwin` and `uname -p = arm`, no `-march=native` [Makefile:18-23]()
- **PowerPC**: Detected via `ppc64*` in `uname -m`, no `-march=native` [Makefile:25-28]()
- **RISC-V64**: Detected via `uname -m = riscv64`, no `-march=native` [Makefile:30-33]()
- **x86-64 and others**: Use `-march=native` to enable CPU-specific optimizations [Makefile:15]()

### Compiler Optimization Flags

The build system applies aggressive optimization flags to enable auto-vectorization:

| Platform | Flags | Purpose |
|----------|-------|---------|
| GCC/Clang | `-ftree-vectorize` | Enable auto-vectorization |
| GCC/Clang | `-fassociative-math` | Allow floating-point reordering |
| GCC/Clang | `-fno-signed-zeros` | Treat +0 and -0 as equal |
| GCC/Clang | `-fno-trapping-math` | Assume no FP traps |
| GCC/Clang | `-march=native` | Use CPU-specific instructions |
| MSVC | `/O2` | Full optimization |
| MSVC | `/fp:fast` | Fast floating-point model |

**Sources:** [Makefile:38](), [Makefile.win:17]()

## SQL Script Generation

The build process generates versioned SQL scripts from the base SQL file:

```mermaid
graph LR
    BASE["sql/vector.sql<br/>Base SQL definitions"]
    VERSION["EXTVERSION = 0.8.1<br/>Makefile variable"]
    BUILT["sql/vector--0.8.1.sql<br/>Versioned script"]
    MIGRATIONS["sql/vector--*--*.sql<br/>Migration scripts"]
    
    BASE --> BUILT
    VERSION --> BUILT
    BUILT --> INSTALL["Installation<br/>$(SHAREDIR)/extension"]
    MIGRATIONS --> INSTALL
```

The target `sql/$(EXTENSION)--$(EXTVERSION).sql` simply copies the base SQL file to create a versioned script.

**Sources:** [Makefile:46-49](), [Makefile.win:53-54]()

## Testing Infrastructure Overview

pgvector includes two types of tests:

### SQL Regression Tests

SQL regression tests verify extension functionality through SQL queries. The test framework uses PostgreSQL's `pg_regress` utility:

```mermaid
graph TB
    TEST_SQL["test/sql/*.sql<br/>Test input scripts"]
    EXPECTED["test/expected/*.out<br/>Expected output"]
    
    PG_REGRESS["pg_regress<br/>PostgreSQL test runner"]
    
    ACTUAL["results/*.out<br/>Actual output"]
    
    DIFF["regression.diffs<br/>Differences (if any)"]
    
    TEST_SQL --> PG_REGRESS
    PG_REGRESS --> ACTUAL
    EXPECTED --> DIFF
    ACTUAL --> DIFF
```

Test files include:
- `test/sql/bit.sql` - Binary vector tests
- `test/sql/btree.sql` - B-tree index tests
- `test/sql/cast.sql` - Type casting tests
- `test/sql/copy.sql` - COPY command tests
- `test/sql/halfvec.sql` - Half-precision vector tests
- `test/sql/hnsw_*.sql` - HNSW index tests
- `test/sql/ivfflat_*.sql` - IVFFlat index tests
- `test/sql/sparsevec.sql` - Sparse vector tests
- `test/sql/vector_type.sql` - Vector type tests

**Sources:** [Makefile:10-12](), [Makefile.win:8-9]()

### Perl TAP Tests

Perl TAP (Test Anything Protocol) tests provide more advanced testing capabilities through the `prove` utility:

```mermaid
graph TB
    TAP_TESTS["test/t/*.pl<br/>Perl test scripts"]
    PERL_LIB["test/perl/<br/>Test helper modules"]
    PG_PERL["PostgreSQL Perl modules<br/>PostgreSQL::Test::*"]
    
    PROVE["prove<br/>TAP test runner"]
    
    TMP["tmp_check/<br/>Temporary test database"]
    
    TAP_TESTS --> PROVE
    PERL_LIB --> PROVE
    PG_PERL --> PROVE
    PROVE --> TMP
```

The `prove_installcheck` target runs TAP tests with appropriate Perl module paths.

**Sources:** [Makefile:56-65](), [.github/workflows/build.yml:43]()

## CI/CD Pipeline Overview

The GitHub Actions CI/CD pipeline tests pgvector across multiple platforms and PostgreSQL versions:

```mermaid
graph TB
    TRIGGER["Push/Pull Request<br/>GitHub trigger"]
    
    subgraph "Test Matrix"
        UBUNTU["ubuntu job<br/>7 configurations<br/>PG 13-19<br/>Ubuntu 22.04/24.04<br/>x86-64 and ARM64"]
        MAC["mac job<br/>2 configurations<br/>PG 14, 18<br/>macOS 15/26<br/>Intel and Apple Silicon"]
        WINDOWS["windows job<br/>2 configurations<br/>PG 14, 17<br/>Windows 2022/2025"]
        I386["i386 job<br/>1 configuration<br/>PG 15<br/>Debian 12 i386"]
        VALGRIND["valgrind job<br/>1 configuration<br/>PG 18<br/>Memory leak detection"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v6"]
        SETUP["ankane/setup-postgres@v1<br/>or ankane/setup-postgres-valgrind@v1"]
        MAKE["make<br/>with PG_CFLAGS"]
        INSTALL["make install"]
        REGRESSION["make installcheck"]
        TAP["make prove_installcheck"]
    end
    
    subgraph "Analysis"
        SCAN["scan-build<br/>Static analysis (macOS)"]
        VALGRIND_RUN["Valgrind<br/>Memory leak check"]
    end
    
    TRIGGER --> UBUNTU
    TRIGGER --> MAC
    TRIGGER --> WINDOWS
    TRIGGER --> I386
    TRIGGER --> VALGRIND
    
    UBUNTU --> CHECKOUT
    MAC --> CHECKOUT
    WINDOWS --> CHECKOUT
    I386 --> CHECKOUT
    VALGRIND --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> MAKE
    MAKE --> INSTALL
    INSTALL --> REGRESSION
    REGRESSION --> TAP
    
    MAC --> SCAN
    VALGRIND --> VALGRIND_RUN
```

**Sources:** [.github/workflows/build.yml:1-144]()

### Platform Coverage

| Platform | PostgreSQL Versions | Runner | Architecture |
|----------|---------------------|--------|--------------|
| Ubuntu 24.04 | 17, 18, 19 | ubuntu-24.04 | x86-64 |
| Ubuntu 24.04 ARM | 16 | ubuntu-24.04-arm | ARM64 |
| Ubuntu 22.04 | 13, 15 | ubuntu-22.04 | x86-64 |
| Ubuntu 22.04 ARM | 14 | ubuntu-22.04-arm | ARM64 |
| macOS 26 | 18 | macos-26 | Apple Silicon |
| macOS 15 Intel | 14 | macos-15-intel | x86-64 |
| Windows 2025 | 17 | windows-2025 | x86-64 |
| Windows 2022 | 14 | windows-2022 | x86-64 |
| Debian 12 i386 | 15 | ubuntu-latest + container | i386 |
| Valgrind | 18 | ubuntu-latest | x86-64 |

**Sources:** [.github/workflows/build.yml:4-144]()

### Build Configuration

The CI pipeline compiles with strict warning flags to catch potential issues:

**Unix/Linux/macOS:**
```
PG_CFLAGS = -DUSE_ASSERT_CHECKING -Wall -Wextra -Werror 
            -Wno-unused-parameter -Wno-sign-compare
            -Wno-missing-field-initializers (PG >= 18)
```

**Windows:**
MSVC uses default flags with `/O2 /fp:fast` optimization.

**Sources:** [.github/workflows/build.yml:33](), [.github/workflows/build.yml:62]()

## Distribution Channels

pgvector is distributed through multiple channels:

### Docker Images

Docker images are built for multiple platforms using `docker buildx`:

```mermaid
graph TB
    DOCKERFILE["Dockerfile<br/>Multi-stage build"]
    BASE["postgres:$PG_MAJOR-$DEBIAN_CODENAME<br/>Base image"]
    
    CLONE["Clone pgvector v0.8.1"]
    BUILD["Install build dependencies<br/>build-essential, postgresql-server-dev"]
    COMPILE["make clean && make OPTFLAGS=<br/>Portable build"]
    INSTALL["make install"]
    CLEANUP["Remove build dependencies<br/>Minimize image size"]
    
    DOCKER_SINGLE["docker build<br/>Single platform"]
    DOCKER_MULTI["docker buildx build<br/>--platform linux/amd64,linux/arm64"]
    
    REGISTRY["Docker Hub<br/>pgvector/pgvector:pg$PG_MAJOR<br/>pgvector/pgvector:$VERSION-pg$PG_MAJOR"]
    
    DOCKERFILE --> BASE
    BASE --> CLONE
    CLONE --> BUILD
    BUILD --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> CLEANUP
    
    CLEANUP --> DOCKER_SINGLE
    CLEANUP --> DOCKER_MULTI
    
    DOCKER_MULTI --> REGISTRY
```

The Makefile provides targets:
- `make docker PG_MAJOR=17` - Build local image
- `make docker-release PG_MAJOR=17` - Build and push multi-platform (bookworm)
- `make docker-release-trixie PG_MAJOR=17` - Build and push multi-platform (trixie)

**Sources:** [Dockerfile:1-24](), [Makefile:74-90]()

### Package Managers

pgvector is available through various package managers:
- **Homebrew** (macOS/Linux)
- **APT** (Debian/Ubuntu)
- **Yum/DNF** (RHEL/CentOS/Fedora)
- **pkg** (FreeBSD)
- **APK** (Alpine Linux)
- **conda** (Anaconda/Miniconda)

### PGXN Repository

pgvector is registered in the PostgreSQL Extension Network (PGXN) using the metadata in `META.json`:

```json
{
  "name": "vector",
  "version": "0.8.1",
  "provides": {
    "vector": {
      "file": "sql/vector.sql",
      "version": "0.8.1"
    }
  }
}
```

**Sources:** [META.json:1-49]()

## Build Variables and Customization

Developers can customize the build process through environment variables and Make variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PG_CONFIG` | Path to pg_config | `pg_config` (in PATH) |
| `OPTFLAGS` | Optimization flags | `-march=native` (platform-dependent) |
| `PG_CFLAGS` | Additional compiler flags | Auto-generated |
| `PGROOT` | PostgreSQL root (Windows) | Must be set |
| `PG_MAJOR` | PostgreSQL major version (Docker) | 17 |
| `DEBIAN_CODENAME` | Debian version (Docker) | bookworm |

To compile for portability without CPU-specific optimizations:
```bash
make OPTFLAGS=""
```

To use a specific PostgreSQL installation:
```bash
make PG_CONFIG=/path/to/pg_config
```

**Sources:** [Makefile:14](), [Makefile:51](), [Makefile:74](), [Dockerfile:3-4](), [Makefile.win:24-26]()

---

