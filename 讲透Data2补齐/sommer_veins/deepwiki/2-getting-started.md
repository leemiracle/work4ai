<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cproject](.cproject)
- [.gitignore](.gitignore)
- [.oppbuildspec](.oppbuildspec)
- [.project](.project)
- [Makefile](Makefile)
- [bin/veins_launchd](bin/veins_launchd)
- [configure](configure)
- [doc/manual/manual.md](doc/manual/manual.md)
- [doc/manual/timermanager.md](doc/manual/timermanager.md)
- [doc/version.sh](doc/version.sh)
- [doxy.cfg](doxy.cfg)
- [format-code.sh](format-code.sh)
- [run](run)
- [src/scripts/veins_run.in.py](src/scripts/veins_run.in.py)
- [subprojects/veins_catch/Makefile](subprojects/veins_catch/Makefile)
- [subprojects/veins_catch/bin/.keep](subprojects/veins_catch/bin/.keep)
- [subprojects/veins_catch/run](subprojects/veins_catch/run)
- [subprojects/veins_catch/src/makefrag](subprojects/veins_catch/src/makefrag)
- [subprojects/veins_inet/Makefile](subprojects/veins_inet/Makefile)
- [subprojects/veins_inet3/Makefile](subprojects/veins_inet3/Makefile)
- [subprojects/veins_inet3/examples/veins_inet/run](subprojects/veins_inet3/examples/veins_inet/run)
- [subprojects/veins_testsims/Makefile](subprojects/veins_testsims/Makefile)
- [subprojects/veins_testsims/sim/veins_testsims/traci/run](subprojects/veins_testsims/sim/veins_testsims/traci/run)
- [sumo-launchd.py](sumo-launchd.py)

</details>



This page provides essential information for setting up and running your first Veins simulation. It covers the initial configuration, build process, and execution of basic vehicular network simulations. For detailed build configuration options, see [Building and Configuration](#2.1). For comprehensive simulation execution procedures, see [Running Simulations](#2.2).

## Prerequisites and Overview

Veins is a vehicular network simulation framework that requires three main components working together: OMNeT++ (discrete event simulation engine), SUMO (traffic microsimulator), and the Veins framework itself which bridges them via the TraCI protocol.

**Required Dependencies:**
- OMNeT++ simulation framework (version 5.0 or later)  
- SUMO traffic simulator (version 0.25.0 or later)
- Python 3.x for configuration and launcher scripts
- C++ compiler with C++11 support

## Quick Start Workflow

```mermaid
graph TD
    A["Clone/Download Veins"] --> B["Run ./configure"]
    B --> C["Run make"]
    C --> D["Start SUMO launcher"]
    D --> E["Run example simulation"]
    E --> F["Analyze results"]
    
    B --> B1["Generates src/Makefile"]
    B --> B2["Creates out/config.py"]
    B --> B3["Creates bin/veins_run script"]
    
    C --> C1["Builds libveins.so"]
    C --> C2["Compiles debug/release versions"]
    
    D --> D1["bin/veins_launchd runs"]
    D --> D2["SUMO instances managed"]
    
    E --> E1["OMNeT++ simulation"]
    E --> E2["TraCI communication"]
    E --> E3["Vehicle mobility + wireless"]
```

Sources: [configure:1-81](), [Makefile:24-83](), [bin/veins_launchd:1-665]()

## Configuration and Build Process

### Initial Configuration

The configuration process uses the `configure` script to generate the necessary build files and scripts:

```bash
./configure
```

The `configure` script performs several key tasks:
- Generates `src/Makefile` using OMNeT++'s `opp_makemake` tool
- Creates `out/config.py` with library and path configurations  
- Sets up the build environment for both debug and release modes

**Configuration Components:**

```mermaid
graph LR
    CONFIGURE["./configure script"] --> MAKEFILE["src/Makefile"]
    CONFIGURE --> CONFIG["out/config.py"]
    CONFIGURE --> FLAGS["Build flags & paths"]
    
    CONFIG --> RUNLIBS["run_libs = src/veins"]
    CONFIG --> RUNNEDS["run_neds = src/veins"] 
    CONFIG --> RUNIMGS["run_imgs = images"]
    
    MAKEFILE --> OPPFLAGS["opp_makemake flags"]
    MAKEFILE --> TARGETS["Build targets"]
```

Sources: [configure:55-80](), [Makefile:27-31]()

### Building the Framework

Execute the build process using the generated Makefile:

```bash
make
```

By default, this builds both debug and release versions. The build process:
- Compiles the Veins library (`libveins.so`)
- Generates message definitions from `.msg` files
- Creates the executable `bin/veins_run` script (if configuration exists)

**Build System Architecture:**

```mermaid
graph TD
    MAKE["make command"] --> SRC["cd src && make"]
    SRC --> DEBUG["MODE=debug build"]
    SRC --> RELEASE["MODE=release build"] 
    
    DEBUG --> LIBDBG["libveins_dbg.so"]
    RELEASE --> LIBREL["libveins.so"]
    
    CONFIG["out/config.py"] --> SCRIPT["bin/veins_run"]
    SCRIPT --> TEMPLATE["src/scripts/veins_run.in.py"]
    
    LIBDBG --> OMNET["OMNeT++ libraries"]
    LIBREL --> OMNET
```

Sources: [Makefile:34-46](), [src/scripts/veins_run.in.py:1-104]()

## Running Your First Simulation

### Starting the SUMO Launcher

Before running any Veins simulation, start the SUMO launcher daemon which manages the co-simulation:

```bash
bin/veins_launchd -vv
```

The `veins_launchd` daemon:
- Listens for incoming TraCI connections (default port 9999)
- Spawns SUMO instances based on launch configurations
- Proxies TraCI messages between OMNeT++ and SUMO

### Executing Example Simulations

Navigate to an example directory and run the simulation:

```bash
cd examples/veins
./run -u Cmdenv
```

This executes the basic Veins example which demonstrates:
- Vehicle mobility synchronized with SUMO
- IEEE 802.11p wireless communication between vehicles
- Simple application-layer message exchange

**Simulation Execution Flow:**

```mermaid
sequenceDiagram
    participant VS as "bin/veins_run"
    participant LD as "bin/veins_launchd" 
    participant OMNET as "OMNeT++"
    participant SUMO as "SUMO"
    
    VS->>OMNET: Start simulation
    OMNET->>LD: TraCI connection request
    LD->>SUMO: Launch SUMO instance
    SUMO->>LD: TraCI server ready
    LD->>OMNET: Connection established
    
    loop Simulation Steps
        OMNET->>SUMO: Vehicle commands
        SUMO->>OMNET: Position updates
        OMNET->>OMNET: Wireless communication
    end
```

Sources: [bin/veins_launchd:541-578](), [src/scripts/veins_run.in.py:94-103]()

## Key Components and Files

After successful build and configuration, your Veins installation contains these essential components:

| Component | Location | Purpose |
|-----------|----------|---------|
| Main library | `src/veins.so` | Core Veins simulation library |
| Run script | `bin/veins_run` | Simulation execution wrapper |
| SUMO launcher | `bin/veins_launchd` | TraCI co-simulation manager |
| Examples | `examples/` | Sample simulation scenarios |
| Configuration | `out/config.py` | Runtime library/path settings |

### Project Structure Overview

```mermaid
graph TD
    ROOT["Veins Root"] --> SRC["src/"]
    ROOT --> BIN["bin/"]
    ROOT --> EXAMPLES["examples/"]
    ROOT --> SUBPROJECTS["subprojects/"]
    
    SRC --> VEINS_LIB["veins/ (core modules)"]
    SRC --> MAKEFILE["Makefile (generated)"]
    
    BIN --> VEINS_RUN["veins_run"]
    BIN --> VEINS_LAUNCHD["veins_launchd"]
    
    EXAMPLES --> BASIC["veins/ (basic example)"]
    
    SUBPROJECTS --> INET["veins_inet/"]
    SUBPROJECTS --> CATCH["veins_catch/"]
    SUBPROJECTS --> TESTSIMS["veins_testsims/"]
```

Sources: [.gitignore:1-84](), [.project:1-94](), [configure:57-59]()

## What's Next

Once you have successfully built and run your first simulation:

1. **Explore Examples**: Examine the example simulations in `examples/` to understand different scenarios
2. **Understand Configuration**: Learn about detailed build options in [Building and Configuration](#2.1)  
3. **Simulation Execution**: Master advanced simulation techniques in [Running Simulations](#2.2)
4. **Core Systems**: Study the framework architecture in [Core Systems](#3)
5. **Advanced Features**: Explore INET integration and obstacle modeling in [Advanced Features](#4)

The basic Veins installation provides a foundation for developing sophisticated vehicular network simulations with realistic mobility patterns and IEEE 802.11p communication protocols.

Sources: [Makefile:1-107](), [configure:1-81](), [bin/veins_launchd:645-665]()

---

