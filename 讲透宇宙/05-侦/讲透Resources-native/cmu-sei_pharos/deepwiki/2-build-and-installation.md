<!-- source: DeepWiki mcp.deepwiki.com · repo cmu-sei/pharos · page 2 Build and Installation · fetched 2026-11-16 -->

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build.bash](scripts/build.bash)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page provides comprehensive information on how to build and install the Pharos static binary analysis framework. It covers multiple installation methods ranging from using pre-built Docker images to manually building from source code. For information about system architecture and components, see [Architecture](#1.1). For details about specific tools included in Pharos, see [Tools Overview](#1.2).

## Installation Methods

Pharos offers several installation methods with varying levels of complexity:

| Method | Difficulty | Best For | Configuration Flexibility |
|--------|------------|----------|---------------------------|
| Pre-built Docker Images | Easiest | Quick start, testing | Limited |
| Building Docker Image | Easy | Custom Docker environment | Medium |
| Build Scripts | Medium | Fresh Ubuntu installation | Medium |
| Manual Build | Hard | Custom environments, specific versions | Highest |

## Using Pre-built Docker Images

The easiest way to get started with Pharos is to use the pre-built Docker images.

```bash
# Download the image
docker pull seipharos/pharos

# Start an interactive session with a host directory mapped
docker run --rm -it -v /local/directory:/container/directory seipharos/pharos
```

The Pharos tools will be installed in `/usr/local/bin` within the container.

Sources: [INSTALL.md:4-21]()

## Building the Docker Image

You can build your own Docker image with customized configurations:

```bash
docker build --build-arg NCPU=4 -t seipharos/pharos .
```

The `NCPU` argument specifies how many cores to use for building. More cores will speed up the build process but require more RAM:
- 1-4 cores: ~4GiB RAM per CPU recommended
- 16+ cores: ~1GiB RAM per CPU should be sufficient

### Docker Build Process

```mermaid
flowchart TD
    start["docker build"] --> arg["Set build args\nNCPU, CXXFLAGS, RECLAIM"]
    arg --> baseImage["From Ubuntu Latest"]
    baseImage --> installDeps["Install Dependencies\nsudo, build-essential, etc."]
    installDeps --> buildPrereqs["Run build_prereqs.bash\nROSE, Z3, Boost, SWI Prolog"]
    buildPrereqs --> addSource["Add Pharos Source Code"]
    addSource --> buildPharos["Run build.bash\nCMake, compile, install"]
    buildPharos --> strip["Strip Debug Symbols\nFrom libraries"]
    strip --> finalImage["Final Docker Image"]
```

Sources: [Dockerfile:1-25](), [INSTALL.md:23-35](), [.devcontainer/devcontainer.json:5-14]()

## Building with Build Scripts

For Ubuntu users, Pharos provides build scripts that automate the installation process:

1. Install prerequisite packages:
```bash
sudo apt update
sudo apt install build-essential wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 libncurses-dev \
  vim-common sqlite3 libsqlite3-0 libsqlite3-dev zlib1g-dev cmake \
  libyaml-cpp-dev libboost-all-dev libboost-dev libxml2-dev ninja-build
```

2. Build all dependencies:
```bash
./scripts/build_prereqs.bash
```

3. Build and install Pharos:
```bash
NCPU=4 ./scripts/build.bash
```

The build script requires sudo access without password prompting.

### Build Scripts Architecture

```mermaid
flowchart TD
    start["Start Build Process"] --> buildPrereqs["build_prereqs.bash"]
    buildPrereqs --> boostCheck{"COMPILE_BOOST\nset?"}
    boostCheck -->|"Yes"| buildBoost["Build Boost 1.64.0"]
    boostCheck -->|"No"| skipBoost["Skip Boost Build"]
    buildBoost --> buildSWIPL["Build SWI Prolog 8.5.12"]
    skipBoost --> buildSWIPL
    buildSWIPL --> buildZ3["Build Z3 4.8.7"]
    buildZ3 --> buildROSE["Build ROSE v0.11.145.18"]
    buildROSE --> finishPrereqs["Finish Prerequisites"]
    
    finishPrereqs --> buildScript["build.bash"]
    buildScript --> setupEnv["Setup Environment"]
    setupEnv --> createBuildDir["Create build directory"]
    createBuildDir --> cmakeConfig["Configure with CMake\nSet PREFIX, ROSE_ROOT, etc."]
    cmakeConfig --> ninjaParallel["Ninja build (parallel)"]
    ninjaParallel --> checkFailed{"Build\nFailed?"}
    checkFailed -->|"Yes"| ninjaSingle["Ninja build (single thread)"]
    checkFailed -->|"No"| skipSingle["Skip single-thread build"]
    ninjaSingle --> install["sudo ninja install"]
    skipSingle --> install
    install --> reclaimCheck{"Reclaim\nSpace?"}
    reclaimCheck -->|"Yes"| runTests["Run tests"]
    reclaimCheck -->|"No"| finish["Finish Build"]
    runTests --> cleanUp["Remove build directory"]
    cleanUp --> finish
```

Sources: [scripts/build_prereqs.bash:1-76](), [scripts/build.bash:1-37](), [INSTALL.md:37-66]()

## Manual Build from Source

The most flexible but complex approach is building Pharos manually from source.

### Supported Environments

Pharos has been tested on:
- RedHat Enterprise Linux 7, GCC 8.3.1/6.3.1, Boost 1.61
- Ubuntu 19.04, GCC 8.3.0/9.1.0, Boost 1.67
- OpenSUSE Leap 15.1/Tumbleweed, GCC 8.3.1, Boost 1.69

Pharos requires C++14 support in your compiler.

### Dependencies

Building Pharos requires several key dependencies:

| Dependency | Version | Purpose | Installation |
|------------|---------|---------|-------------|
| Boost | 1.64+ | C++ libraries | OS packages or from source |
| yaml-cpp | Latest git | YAML parsing | OS packages or from source |
| SQLite | Latest | Database storage | OS packages |
| Z3 | 4.8.7 | SMT solver | Build from source |
| ROSE | v0.11.145.18+ | Compiler infrastructure | Build from source |
| SWI Prolog | 8.3.19+ (8.5.12 recommended) | OOAnalyzer reasoning | Build from source |

#### Boost Installation

Boost can be installed via OS packages or built from source:

```bash
# From OS packages
sudo yum install boost boost-devel    # RHEL/CentOS
sudo apt install libboost-dev libboost-all-dev    # Debian/Ubuntu
sudo zypper install boost-devel    # OpenSUSE

# From source
mkdir boost && cd boost
wget https://archives.boost.io/release/1.64.0/source/boost_1_64_0.tar.bz2
tar -xjvf boost_1_64_0.tar.bz2
cd boost_1_64_0
./bootstrap.sh --prefix=/usr/local
./b2 clean
./b2 -j4 toolset=gcc install
```

Required Boost components: system, thread, program_options, iostreams, filesystem, regex, wave, chrono, date_time, atomic, and serialization.

#### YAML-CPP Installation

```bash
git clone https://github.com/jbeder/yaml-cpp.git yaml
mkdir yaml/build && cd yaml/build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=true ..
make -j4
make -j4 install
```

#### Z3 Installation

```bash
git clone -b z3-4.8.7 https://github.com/Z3Prover/z3.git
cd z3 && mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
sudo make -j4 install
```

#### ROSE Installation

```bash
git clone -b develop https://github.com/rose-compiler/rose rose
cd rose
# For stable version:
git checkout v0.11.145.18
mkdir release && cd release
cmake -DCMAKE_INSTALL_PREFIX=/usr/local \
  -Denable-binary-analysis=yes -Denable-c=no \
  -Denable-java=no -Denable-fortran=no \
  -Ddisable-tutorial-directory=yes -Ddisable-tests-directory=yes ..
make -j4
sudo make -j4 install
```

#### SWI Prolog Installation

```bash
git clone --recursive -b V8.5.12 --depth 1 https://github.com/swi-prolog/swipl-devel
cd swipl-devel && mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DINSTALL_DOCUMENTATION=off ..
make
sudo make install
```

### Building Pharos

Once all dependencies are installed:

```bash
cd pharos
mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
```

Run tests to verify your installation:

```bash
make tests
ctest -j4
```

Install Pharos:

```bash
sudo make install
```

Sources: [INSTALL.md:67-326]()

## Pharos Build System Architecture

The following diagram shows how the various build components interact:

```mermaid
graph TD
    source["Pharos Source Code"] --> scripts["Build Scripts"]
    scripts --> buildPrereqs["build_prereqs.bash"]
    scripts --> buildPharos["build.bash"]
    source --> cmake["CMake Configuration"]
    buildPrereqs --> extDeps["External Dependencies"]
    
    extDeps --> boost["Boost 1.64+"]
    extDeps --> z3["Z3 4.8.7"]
    extDeps --> rose["ROSE v0.11.145.18+"]
    extDeps --> swipl["SWI Prolog 8.5.12"]
    extDeps --> yamlcpp["yaml-cpp"]
    
    buildPharos --> cmake
    cmake --> ninja["Ninja Build System"]
    extDeps --> buildPharos
    ninja --> lib["libpharos Library"]
    ninja --> tools["Pharos Tools"]
    
    source --> docker["Dockerfile"]
    docker --> dockerBuild["Docker Build"]
    extDeps --> dockerBuild
    dockerBuild --> container["Docker Container"]
```

The build system is centered around CMake configuration with Ninja as the build tool of choice. The build scripts automate the process of building dependencies and the Pharos codebase itself.

Sources: [scripts/build.bash:1-37](), [scripts/build_prereqs.bash:1-76](), [Dockerfile:1-25]()

---

