<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 12 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [block/Makefile.objs](block/Makefile.objs)
- [block/blkdebug.c](block/blkdebug.c)
- [block/blkverify.c](block/blkverify.c)
- [block/quorum.c](block/quorum.c)
- [configure](configure)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [hw/net/net_rx_pkt.c](hw/net/net_rx_pkt.c)
- [hw/net/net_rx_pkt.h](hw/net/net_rx_pkt.h)
- [hw/net/net_tx_pkt.c](hw/net/net_tx_pkt.c)
- [hw/net/net_tx_pkt.h](hw/net/net_tx_pkt.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/eth.h](include/net/eth.h)
- [include/qemu/qdist.h](include/qemu/qdist.h)
- [net/checksum.c](net/checksum.c)
- [net/eth.c](net/eth.c)
- [rules.mak](rules.mak)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fuzz-e1000e-test.c](tests/fuzz-e1000e-test.c)
- [tests/prom-env-test.c](tests/prom-env-test.c)
- [tests/qht-bench.c](tests/qht-bench.c)
- [tests/test-qdist.c](tests/test-qdist.c)
- [tests/test-qht-par.c](tests/test-qht-par.c)
- [util/qdist.c](util/qdist.c)

</details>



This guide provides instructions for contributing to the PANDA (Platform for Architecture-Neutral Dynamic Analysis) project. PANDA extends QEMU with additional capabilities for dynamic analysis of running systems, allowing for powerful analyses through its plugin system and record/replay functionality.

## Repository Structure

PANDA is organized as an extension to QEMU, with most PANDA-specific code residing in the `panda/` directory.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["panda-re/panda<br/>Root directory"]
        QEMUCore["QEMU Core<br/>Files from upstream QEMU"]
        PANDACore["panda/<br/>PANDA core code"]
        Plugins["panda/plugins/<br/>Analysis plugins"]
        PyPANDA["panda/python/<br/>Python bindings"]
        
        Root --> QEMUCore
        Root --> PANDACore
        PANDACore --> Plugins
        PANDACore --> PyPANDA
    end
```

Sources: [Makefile.target:86-89](), [Makefile:313](), [.gitignore:115-174]()

## Setting Up a Development Environment

### Prerequisites

To contribute to PANDA, you'll need:

- A C/C++ development environment
- Python 3.x
- Git

### Dependencies

PANDA requires several dependencies for building:

```
build-essential
git
zlib1g-dev
libglib2.0-dev
libpixman-1-dev
libcapstone-dev
libprotobuf-dev
protobuf-compiler
python3-dev
python3-pip
```

Additional dependencies may be required for specific features like LLVM support.

### Getting the Source Code

Clone the PANDA repository:

```bash
git clone https://github.com/panda-re/panda.git
cd panda
```

Sources: [configure:1-576]()

## Building PANDA

### Configuration

PANDA uses a configure script to detect dependencies and create build files:

```bash
./configure --target-list="x86_64-softmmu" --enable-llvm
```

Common configuration options:

| Option | Description |
|--------|-------------|
| `--target-list` | Target architectures to build (e.g., `x86_64-softmmu`) |
| `--enable-llvm` | Enable LLVM JIT support |
| `--prefix` | Installation directory (default: `/usr/local`) |
| `--disable-werror` | Disable treating warnings as errors |

Sources: [configure:854-1327]()

### Building the Core

Build PANDA using make:

```bash
make -j$(nproc)
```

This builds both the QEMU binary with PANDA extensions and the libpanda shared library.

Sources: [Makefile:318-319](), [Makefile.target:220-238]()

### Building Plugins

PANDA plugins are built automatically as part of the main build process. You can specify which plugins to build:

```bash
make -j$(nproc) PANDA_PLUGINS="osi callstack_instr"
```

Plugins are built as shared libraries in `panda/plugins/` and installed to `$PREFIX/lib/panda/$TARGET_NAME/`.

Sources: [Makefile.target:275-293]()

## PANDA Architecture

PANDA extends QEMU by adding dynamic analysis capabilities through a system of callbacks and plugins.

```mermaid
graph TD
    subgraph "QEMU Infrastructure"
        CPUExec["CPU Execution<br/>Emulation core"]
        TranslationCache["Translation Cache<br/>Stores translated blocks"]
        TCG["Tiny Code Generator<br/>Dynamic binary translation"]
    end
    
    subgraph "PANDA Extensions"
        PANDACore["PANDA Core<br/>Dynamic analysis framework"]
        Callbacks["Callback System<br/>Hook system into QEMU"]
        RecordReplay["Record & Replay<br/>Execution recording"]
        PluginFramework["Plugin Framework<br/>Plugin infrastructure"]
    end
    
    subgraph "Plugin Layer"
        AnalysisPlugins["Analysis Plugins"]
        OSI["OS Introspection"]
        Taint["Taint Analysis"]
        CallStack["Callstack Tracking"]
    end
    
    CPUExec --> TranslationCache
    CPUExec --> TCG
    
    PANDACore -->|Extends| CPUExec
    PANDACore --> Callbacks
    PANDACore --> RecordReplay
    PANDACore --> PluginFramework
    
    Callbacks -->|Hooks into| CPUExec
    Callbacks -->|Hooks into| TCG
    
    PluginFramework --> AnalysisPlugins
    AnalysisPlugins --> OSI
    AnalysisPlugins --> Taint
    AnalysisPlugins --> CallStack
```

Sources: [Makefile.target:86-89](), [Makefile:313]()

## Developing PANDA Plugins

PANDA plugins are the primary way to extend PANDA with new analysis capabilities.

### Plugin Structure

Each PANDA plugin resides in its own directory under `panda/plugins/`. A basic plugin directory structure:

```
panda/plugins/my_plugin/
├── my_plugin.cpp       # Plugin implementation
├── my_plugin.h         # Plugin header
├── Makefile.plugin     # Plugin-specific build rules
└── README.md           # Plugin documentation
```

### Creating a New Plugin

1. Create a new directory for your plugin:
   ```bash
   mkdir -p panda/plugins/my_plugin
   ```

2. Create the plugin source files:
   - `my_plugin.cpp` - Main plugin implementation
   - `my_plugin.h` - Public interface (optional)
   - `Makefile.plugin` - Build configuration

3. Implement the basic plugin structure:
   ```c
   // my_plugin.cpp
   #include "panda/plugin.h"

   // For C++
   extern "C" {
   
   bool init_plugin(void *);
   void uninit_plugin(void *);
   
   }
   
   // Plugin initialization
   bool init_plugin(void *self) {
       // Register callbacks
       return true;
   }
   
   // Plugin cleanup
   void uninit_plugin(void *self) {
       // Unregister callbacks and clean up
   }
   ```

4. Create a minimal `Makefile.plugin`:
   ```makefile
   PLUGIN_NAME=my_plugin
   
   # Uncomment if your plugin has dependencies
   # PLUGIN_DEPS = another_plugin
   
   # Add C++ files (without extension)
   SRC_CXX = my_plugin
   
   # Uncomment to add protobuf support
   # PROTO_FILES = my_proto_file.proto
   
   # Include the PANDA plugin Makefile rules
   include $(PANDA_PLUGIN_DIR)/panda.plugin.mk
   ```

5. Add your plugin to the build:
   ```bash
   make -j$(nproc) PANDA_PLUGINS="my_plugin"
   ```

Sources: [Makefile.target:275-293]()

### Plugin Contribution Workflow

```mermaid
flowchart TD
    A["Identify Analysis Need"] --> B["Design Plugin Architecture"]
    B --> C["Implement Plugin"]
    C --> D["Test Plugin"]
    D --> E{Passes Tests?}
    E -->|No| C
    E -->|Yes| F["Document Plugin"]
    F --> G["Submit Pull Request"]
    G --> H["Maintainer Review"]
    H --> I{Approved?}
    I -->|No| J["Address Feedback"]
    J --> G
    I -->|Yes| K["Merge to Main Repository"]
```

Sources: [Makefile.target:275-293](), [.gitignore:115-174]()

## Testing Your Changes

### Building and Running Tests

PANDA includes tests to verify functionality:

```bash
make check
```

For testing plugins specifically, you'll typically need to run PANDA with your plugin and validate the results manually.

Sources: [tests/Makefile.include:1-177]()

### Debugging Techniques

1. **Using GDB with PANDA:**
   ```bash
   gdb --args panda-system-x86_64 -m 1G -replay my_recording
   ```

2. **Enabling debug output:**
   Set environment variables to enable debug output:
   ```bash
   PANDA_LOG=plugin.my_plugin=debug ./panda-system-x86_64 -m 1G -replay my_recording
   ```

## Contributing Process

### Making Changes

1. Create a branch for your changes:
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. Make your changes, ensuring they follow the code style.

3. Test your changes thoroughly.

4. Commit your changes with descriptive messages:
   ```bash
   git commit -m "feature: Add new analysis capability to my_plugin"
   ```

### Submitting a Pull Request

1. Push your branch to GitHub:
   ```bash
   git push origin feature/my-new-feature
   ```

2. Create a pull request on GitHub with a clear description of your changes.

3. Wait for maintainer review and address any feedback.

### Code Style Guidelines

PANDA follows QEMU's code style with some additions:

- Use 4-space indentation
- Keep lines under 80 characters when possible
- Use descriptive variable and function names
- Add comments for complex code sections
- Document public API functions with doxygen-style comments

Sources: [rules.mak:1-383]()

## Additional Resources

- GitHub repository: https://github.com/panda-re/panda
- Documentation: Check the repository's `docs/` directory and plugin READMEs
- Issue tracker: Use GitHub Issues to report bugs or request features

By following these guidelines, you can contribute effectively to the PANDA project, whether by fixing bugs, adding new features, or creating analysis plugins.