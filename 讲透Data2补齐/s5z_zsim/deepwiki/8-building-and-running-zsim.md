<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 8 Building and Running zsim · fetched 2026-11-22 -->

# Building and Running zsim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SConstruct](SConstruct)
- [misc/Vagrantfile](misc/Vagrantfile)
- [tests/het.cfg](tests/het.cfg)
- [tests/simple.cfg](tests/simple.cfg)

</details>



This document provides detailed instructions for building zsim from source code and running simulations using the compiled simulator. For information about how to write configuration files for simulations, see [Configuration Files](#8.2). For details about the underlying build system, see [Build System](#8.1).

## 1. Prerequisites and Dependencies

Before building zsim, ensure you have the following prerequisites installed on your system:

- **Compiler**: gcc 4.6 or newer (C++11 support required)
- **Pin Tool**: Intel Pin 2.14 recommended (versions 2.8+ are supported)
- **Build System**: SCons
- **Libraries**: libconfig++, libhdf5, libelfg0

### Optional Dependencies
- **PolarSSL**: For SHA-1 hash function support
- **DRAMSim2**: For detailed DRAM simulation

### Environment Variables
The following environment variables must be set before building:

| Variable | Description | Required |
|----------|-------------|----------|
| PINPATH | Path to Intel Pin installation directory | Yes |
| LIBCONFIGPATH | Path to libconfig installation (if custom) | No |
| HDF5PATH | Path to HDF5 installation (if custom) | No |
| POLARSSLPATH | Path to PolarSSL installation (if using) | No |
| DRAMSIMPATH | Path to DRAMSim2 installation (if using) | No |

### Host Configuration
The host system requires specific configurations to support zsim's operation:

```bash
# Allow large shared memory segments
sudo sysctl -w kernel.shmmax=1073741824

# Enable process attachment (required for Pin)
sudo sysctl -w kernel.yama.ptrace_scope=0
```

Sources: [README.md:137-198](), [SConstruct:37-45]()

## 2. Building zsim

zsim uses SCons as its build system. The basic build command is:

```bash
scons -j<number of parallel jobs>
```

### Build Types

zsim supports several build configurations:

| Build Type | Flag | Description |
|------------|------|-------------|
| Optimized | --o (default) | Optimized build with assertions and symbols |
| Debug | --d | Debug build with minimal optimization |
| Release | --r | Highly optimized build without assertions or debug symbols |

For example, to build a debug version:

```bash
scons -j16 --d
```

### Advanced Build Options

#### Profile-Guided Optimization (PGO)

PGO builds improve performance by optimizing the code based on profiling data from representative workloads:

```bash
scons -j16 --p
```

This performs a three-step process:
1. Compiles an instrumented version of zsim
2. Runs test cases to gather profile data
3. Rebuilds zsim using the gathered profile data

#### Custom Build Directory

You can specify a custom build directory with:

```bash
scons --buildDir=<directory> -j16
```

Sources: [SConstruct:176-231](), [README.md:89-100]()

## 3. Running zsim

To run a simulation, use the zsim harness with a configuration file:

```bash
./build/opt/zsim path/to/config.cfg
```

Where:
- `build/opt/zsim` is the path to the compiled harness (may vary based on build type)
- `path/to/config.cfg` is the path to your configuration file

### Basic Simulation Flow

```mermaid
flowchart TD
    A["User provides config file"] --> B["zsim harness process starts"]
    B --> C["Harness creates shared memory segment"]
    C --> D["Harness launches Pin processes"]
    D --> E["Pin processes instrument application(s)"]
    E --> F["libzsim.so handles simulation"]
    F --> G["Simulation results written to output files"]
```

### Simulation Output

zsim produces several output files:

| File | Description |
|------|-------------|
| zsim.out | Main log file with simulation messages |
| zsim-ev.h5 | Event trace in HDF5 format (if enabled) |
| zsim-stats.h5 | Final statistics in HDF5 format |
| out.cfg | Complete configuration with all defaults shown |

Sources: [README.md:172-176](), [SConstruct:156-158]()

## 4. Example Simulation

A minimal example of running zsim with a simple configuration:

```bash
# Build zsim (optimized version)
scons -j16

# Run a simple test simulation
./build/opt/zsim tests/simple.cfg
```

The `simple.cfg` defines a basic single-core system with two short processes:

```
// Configuration snippet
sys = {
    cores = {
        simpleCore = {
            type = "Simple";
            dcache = "l1d";
            icache = "l1i";
        };
    };
    // ... cache configuration ...
};

process0 = {
    command = "ls -alh --color tests/";
};

process1 = {
    command = "cat tests/simple.cfg";
};
```

### Architecture of zsim Execution

```mermaid
flowchart LR
    subgraph "zsim Execution Flow"
        Config["Configuration File"] --> Harness["zsim Harness"]
        Harness --> SharedMem["Shared Memory"]
        Harness --> PinProc["PIN Processes"]
        PinProc --> LibZSim["libzsim.so"]
        PinProc --> App["Application"]
        LibZSim --> CoreModels["Core Models"]
        LibZSim --> CacheHier["Cache Hierarchy"]
        LibZSim --> VirtSys["Virtualization System"]
        App -->|"Instrumented"| LibZSim
        App --> |"System Calls"| VirtSys
    end
```

Sources: [tests/simple.cfg:1-44](), [README.md:176-227]()

## 5. Using a Virtual Machine

If you prefer not to modify your host system, you can run zsim in a virtual machine:

1. Copy the provided Vagrantfile to the zsim root directory:
   ```bash
   cp misc/Vagrantfile .
   ```

2. Start and provision the VM:
   ```bash
   vagrant up
   vagrant ssh
   ```

3. Inside the VM, navigate to the shared folder and build zsim:
   ```bash
   cd /vagrant/
   scons -j4
   ```

4. Run zsim simulations as described above.

Note that running zsim in a VM will be significantly slower than on bare metal due to the overhead of virtualization and the importance of fast context switching for zsim's performance.

Sources: [misc/Vagrantfile:1-41](), [README.md:109-134]()

## 6. Troubleshooting

### Common Build Issues

1. **Missing Pin Path**:
   - Error: "ERROR: You need to define the $PINPATH environment variable with Pin's path"
   - Solution: Set the PINPATH environment variable to your Pin installation directory

2. **Incompatible gcc Version**:
   - Error: C++11-related compiler errors
   - Solution: Ensure you're using gcc 4.6 or newer

3. **ABI Compatibility Issues**:
   - Error: Undefined references or segmentation faults when running
   - Solution: When using gcc-5 or newer, the libraries may need to be built with the older ABI. Add `-fabi-version=2 -D_GLIBCXX_USE_CXX11_ABI=0` to your compilation flags.

### Runtime Issues

1. **Shared Memory Errors**:
   - Error: "Failed to attach to shared memory segment"
   - Solution: Increase kernel.shmmax (`sudo sysctl -w kernel.shmmax=1073741824`)

2. **Pin Attachment Failures**:
   - Error: "Failed to attach to process"
   - Solution: Set kernel.yama.ptrace_scope to 0 (`sudo sysctl -w kernel.yama.ptrace_scope=0`)

3. **Deadlocks**:
   - Symptom: Simulation appears to hang
   - Solution: Check application behavior. Consider using the `sim.deadlockDetection` option in your configuration file.

Sources: [README.md:90-107](), [SConstruct:49-52]()

---

