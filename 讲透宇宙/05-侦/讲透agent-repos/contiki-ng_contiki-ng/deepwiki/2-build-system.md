<!-- source: DeepWiki mcp.deepwiki.com · repo contiki-ng/contiki-ng · page 2 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.include](Makefile.include)
- [arch/cpu/arm/Makefile.arm](arch/cpu/arm/Makefile.arm)
- [arch/cpu/arm/cortex-m/Makefile.cortex-m](arch/cpu/arm/cortex-m/Makefile.cortex-m)
- [arch/cpu/arm/cortex-m/cm3/Makefile.cm3](arch/cpu/arm/cortex-m/cm3/Makefile.cm3)
- [arch/cpu/arm/cortex-m/cm4/Makefile.cm4](arch/cpu/arm/cortex-m/cm4/Makefile.cm4)
- [arch/cpu/msp430/Makefile.msp430](arch/cpu/msp430/Makefile.msp430)
- [arch/cpu/msp430/dev/uart-putchar.c](arch/cpu/msp430/dev/uart-putchar.c)
- [arch/cpu/native/Makefile.native](arch/cpu/native/Makefile.native)
- [arch/cpu/native/int-master.c](arch/cpu/native/int-master.c)
- [arch/cpu/native/rtimer-arch.c](arch/cpu/native/rtimer-arch.c)
- [arch/cpu/native/rtimer-arch.h](arch/cpu/native/rtimer-arch.h)
- [arch/platform/cc2538dk/Makefile.cc2538dk](arch/platform/cc2538dk/Makefile.cc2538dk)
- [arch/platform/cooja/Makefile.cooja](arch/platform/cooja/Makefile.cooja)
- [arch/platform/cooja/sys/cooja-log.c](arch/platform/cooja/sys/cooja-log.c)
- [arch/platform/native/Makefile.native](arch/platform/native/Makefile.native)
- [arch/platform/native/clock.c](arch/platform/native/clock.c)
- [arch/platform/native/platform.c](arch/platform/native/platform.c)
- [arch/platform/sky/Makefile.common](arch/platform/sky/Makefile.common)
- [arch/platform/sky/Makefile.sky](arch/platform/sky/Makefile.sky)
- [arch/platform/z1/Makefile.common](arch/platform/z1/Makefile.common)
- [arch/platform/zoul/Makefile.zoul](arch/platform/zoul/Makefile.zoul)

</details>



The Contiki-NG build system is responsible for compiling applications across a diverse range of target platforms and managing configurations for networking stacks, modules, and hardware-specific settings. It uses GNU Make as its foundation and provides a flexible, modular approach to building embedded applications for IoT devices.

## Overview

The build system manages:
- Compilation for different hardware targets and boards
- Configuration of networking stacks (MAC, IPv6, routing)
- Module inclusion and dependency management
- Build artifact organization
- Cross-compiler toolchain integration

```mermaid
graph TD
    subgraph "Build Invocation"
        A["make TARGET=xyz BOARD=abc"]
    end

    subgraph "Core Build System"
        B["Makefile.include"]
        C["Target-specific Makefile\n(e.g., Makefile.sky)"]
        D["CPU-specific Makefile\n(e.g., Makefile.msp430)"]
        E["Module Makefiles"]
    end

    subgraph "Compilation Process"
        F["Compilation Rules"]
        G["Object Files"]
        H["Binary Output"]
    end

    A --> B
    B --> C
    C --> D
    B --> E
    B --> F
    E --> F
    D --> F
    F --> G
    G --> H
```

Sources: [Makefile.include:1-748](), [arch/platform/sky/Makefile.sky:1-10](), [arch/cpu/msp430/Makefile.msp430:1-100]()

## Basic Usage

To build a Contiki-NG application:

```
make TARGET=<platform> [BOARD=<board>]
```

For example:
```
make TARGET=sky
make TARGET=zoul BOARD=remote-revb
```

### Common Make Targets

| Target | Description |
|--------|-------------|
| `all` | Default target, builds the application |
| `clean` | Removes build artifacts for the current target |
| `distclean` | Removes build artifacts for all targets |
| `%.upload` | Uploads the firmware to a device |
| `savetarget` | Saves the current target settings in Makefile.target |
| `targets` | Lists all available target platforms |
| `boards` | Lists available boards for the current target |
| `viewconf` | Shows current configuration settings |

Sources: [Makefile.include:492-716]()

## Build System Architecture

### Central Makefiles

The build system centers around several key makefiles:

1. **Makefile.include**: The core file that orchestrates the entire build process
2. **Target-specific Makefiles**: Define platform-specific settings and source files
3. **CPU-specific Makefiles**: Define architecture-specific compiler flags and build rules
4. **Module Makefiles**: Define module-specific source files and dependencies

```mermaid
graph TD
    A["Application Makefile"] -->|includes| B["Makefile.include"]
    B -->|identifies| C["Target Makefile\n(Makefile.TARGET)"]
    C -->|includes| D["CPU Makefile\n(Makefile.CPU)"]
    B -->|includes| E["Module Makefiles"]
    
    B -->|defines| F["CONTIKI_SOURCEFILES"]
    C -->|adds to| F
    D -->|adds to| F
    E -->|adds to| F
    
    B -->|defines| G["MODULES"]
    C -->|adds to| G
    D -->|adds to| G
    
    F -->|compiled to| H["OBJECTFILES"]
    G -->|resolved to| I["UNIQUEMODULES"]
    I -->|adds sources to| F
    
    H -->|linked to| J["Binary (.TARGET)"]
```

Sources: [Makefile.include:20-135](), [Makefile.include:374-398](), [Makefile.include:483-491]()

### Build Directory Structure

The build system uses a structured output directory to organize build artifacts:

```
build/
├── TARGET/                # E.g., sky, zoul
│   └── BOARD/            # E.g., remote-revb (if applicable)
│       ├── obj/          # Object files
│       │   └── .deps/    # Dependency files
│       └── gen/          # Generated files
```

The path is controlled by these variables:

```
BUILD_DIR_TARGET = $(BUILD_DIR)/$(TARGET)
BUILD_DIR_TARGET_BOARD = $(BUILD_DIR_TARGET)/$(BOARD)
BUILD_DIR_BOARD = $(BUILD_DIR_TARGET_BOARD:/=)/$(BUILD_DIR_CONFIG)
OBJECTDIR = $(BUILD_DIR_BOARD)/obj
DEPDIR = $(OBJECTDIR)/.deps
GENDIR = $(BUILD_DIR_BOARD)/gen
```

Sources: [Makefile.include:67-74](), [Makefile.include:275-277]()

## Platform and Target Configuration

The build system is designed to support multiple platforms and boards. Each platform is defined by a target makefile.

### Target and Board Selection

Targets are specified using the `TARGET` variable, and some targets support different boards via the `BOARD` variable:

```mermaid
graph LR
    subgraph "Target Selection"
        A["TARGET\n(e.g., sky, zoul, native)"]
    end
    
    subgraph "Board Selection"
        B["BOARD\n(e.g., remote-revb, firefly)"]
    end
    
    subgraph "Makefile Inclusion"
        C["platform/TARGET/Makefile.TARGET"]
        D["platform/TARGET/BOARD/Makefile.BOARD"]
        E["cpu/CPU/Makefile.CPU"]
    end
    
    A --> C
    B --> D
    C --> E
```

Sources: [Makefile.include:112-125](), [Makefile.include:148-152](), [arch/platform/zoul/Makefile.zoul:8-15]()

### Target and Board Validation

The build system validates the selected target and board:

```
# Check if the target makefile exists
target_makefile := $(wildcard $(CONTIKI_NG_RELOC_PLATFORM_DIR)/$(TARGET)/Makefile.$(TARGET) \
                   $(foreach TDIR, $(TARGETDIRS), $(TDIR)/$(TARGET)/Makefile.$(TARGET)))

# Ensure there is exactly one target makefile found
ifeq ($(strip $(target_makefile)),)
  ${error The target platform "$(TARGET)" does not exist (maybe it was misspelled?)}
endif
```

For boards, the validation is similar:
```
ifdef BOARD
  ifeq ("$(filter $(BOARD), $(BOARDS))", "")
    $(info Available boards: $(BOARDS))
    $(error Board '$(BOARD)' not available for target '$(TARGET)'.)
  endif
endif
```

Sources: [Makefile.include:112-125](), [Makefile.include:148-152]()

## Network Stack Configuration

Contiki-NG's build system allows configuration of the network stack through make variables:

### MAC Layer Configuration

```
# The different options
MAKE_MAC_NULLMAC = 0
MAKE_MAC_CSMA = 1
MAKE_MAC_TSCH = 2
MAKE_MAC_BLE = 3
MAKE_MAC_OTHER = 4

# Make CSMA the default MAC
MAKE_MAC ?= MAKE_MAC_CSMA
```

### Network Layer Configuration

```
MAKE_NET_NULLNET = 0
MAKE_NET_IPV6 = 1
MAKE_NET_OTHER = 2

# Make IPv6 the default stack
MAKE_NET ?= MAKE_NET_IPV6
```

### Routing Protocol Configuration

```
MAKE_ROUTING_NULLROUTING = 0
MAKE_ROUTING_RPL_CLASSIC = 1
MAKE_ROUTING_RPL_LITE = 2

# Default routing protocol: RPL for IPv6, None otherwise
ifeq ($(MAKE_NET),MAKE_NET_IPV6)
MAKE_ROUTING ?= MAKE_ROUTING_RPL_LITE
else
MAKE_ROUTING ?= MAKE_ROUTING_NULLROUTING
endif
```

Sources: [Makefile.include:285-373]()

## Module System

The module system allows for modular inclusion of functionality:

```mermaid
graph TD
    A["MODULES variable"] -->|lists module paths| B["MODULEDIRS"]
    B -->|uniqueify| C["UNIQUEMODULES"]
    
    C -->|finds sources| D["MODULES_SOURCES"]
    C -->|includes makefiles| E["MODULES_INCLUDES"]
    C -->|includes macros| F["MODULES_IMACROS"]
    
    D -->|adds to| G["CONTIKI_SOURCEFILES"]
    E -->|processed| H["Additional configuration"]
    F -->|adds to| I["CFLAGS"]
    
    G -->|compiles to| J["CONTIKI_OBJECTFILES"]
```

Modules are added to the `MODULES` variable either by the application or by the target/CPU makefiles:

```
MODULES += $(CONTIKI_NG_OS_DIR) $(CONTIKI_NG_ARCH_DIR)
MODULES += $(CONTIKI_NG_SYS_DIR) $(CONTIKI_NG_LIB_DIR) $(CONTIKI_NG_DEV_DIR)
MODULES += $(CONTIKI_NG_NET_DIR) $(CONTIKI_NG_ROUTING_DIR)
MODULES += $(CONTIKI_NG_MAC_DIR) $(CONTIKI_NG_MAC_DIR)/framer
MODULES += $(CONTIKI_NG_STORAGE_DIR) $(CONTIKI_NG_SERVICES_DIR)
```

Sources: [Makefile.include:88-92](), [Makefile.include:374-398]()

## Compiler Flags and Optimization

The build system manages compiler and linker flags, providing consistent behavior across targets:

### Default Flags

```
CFLAGS += -DCONTIKI=1 -DCONTIKI_TARGET_$(TARGET_UPPERCASE)=1
CFLAGS += -DCONTIKI_TARGET_STRING=\"$(TARGET)\"
```

If a board is specified:
```
CFLAGS += -DCONTIKI_BOARD_$(TARGET_BOARD_UPPERCASE)=1
CFLAGS += -DCONTIKI_BOARD_STRING=\"$(BOARD)\"
```

### Optimization Levels

```
ifndef OPTIMIZATIONS
### Are we building with code size optimisations?
SMALL ?= 1
ifeq ($(SMALL),1)
  OPTIMIZATIONS = -Os
else
  OPTIMIZATIONS = -O2
endif
endif

CFLAGS += $(OPTIMIZATIONS)
```

Sources: [Makefile.include:79-86](), [Makefile.include:280-283](), [arch/cpu/arm/Makefile.arm:58-71]()

## Dependency Management

The build system uses automatic dependency generation to track file dependencies:

```
DEPFLAGS ?= -MT $@ -MMD -MP -MF $(DEPDIR)/$(notdir $<).d

DEPFILES := $(TARGET_DEPFILES) \
            $(addprefix $(DEPDIR)/, \
               $(addsuffix .c.d, $(CONTIKI_PROJECT)) \
               $(addsuffix .cpp.d, $(CONTIKI_PROJECT)) \
               $(addsuffix .d, \
                  $(notdir $(CONTIKI_SOURCEFILES)) \
                  $(notdir $(PROJECT_SOURCEFILES)) \
                  $(notdir $(LDSCRIPT))))

$(DEPFILES):
include $(wildcard $(DEPFILES))
```

This enables proper rebuilding of files when dependencies change.

Sources: [Makefile.include:516-534]()

## Build Rules

The build system defines rules for various file types and operations:

### Compilation Rules

For C files:
```
$(OBJECTDIR)/%.o: %.c | $(DEPDIR)
	$(TRACE_CC)
	$(Q)$(CCACHE) $(CC) $(CFLAGS) $(DEPFLAGS) -c $< -o $@
```

For C++ files:
```
$(OBJECTDIR)/%.o: %.cpp | $(DEPDIR)
	$(TRACE_CXX)
	$(Q)$(CCACHE) $(CXX) $(CXXFLAGS) $(DEPFLAGS) -c $< -o $@
```

### Linking Rule

```
$(BUILD_DIR_BOARD)/%.$(TARGET): $(OBJECTDIR)/%.o $(LDSCRIPT) $(PROJECT_OBJECTFILES) $(PROJECT_LIBRARIES) $(CONTIKI_OBJECTFILES) $(INTERNAL_DEPS)
	$(TRACE_LD)
	$(Q)$(LD) $(LDFLAGS) $(TARGET_STARTFILES) $(sort ${filter-out FORCE $(LDSCRIPT) %.a,$^}) ${filter %.a,$^} $(TARGET_LIBEXTRAS) $(LDLIBS) -o $(LIBNAME)
```

Sources: [Makefile.include:561-657]()

## Platform-Specific Adaptations

Different platforms may override default rules or add custom ones:

### Custom Rules

```
ifndef CUSTOM_RULE_C_TO_OBJECTDIR_O
$(OBJECTDIR)/%.o: %.c | $(DEPDIR)
	...
endif
```

### Platform-specific Variables

Platforms can set their own values for various variables:
- `TARGET_LIBFILES`: Libraries to link
- `CONTIKI_TARGET_SOURCEFILES`: Platform-specific source files
- `CONTIKI_CPU_DIRS`: CPU-specific directories

Sources: [Makefile.include:540-600](), [arch/platform/sky/Makefile.common:1-14](), [arch/cpu/msp430/Makefile.msp430:32-42]()

## Docker and CI Integration

The build system has special provisions for running in Docker and CI environments:

```
# Display more build information when running in CI, less when quiet.
ifeq ($(CI),true)
  V = 1
else ifeq ($(QUIET),1)
  V = 1
  Q = @
endif

ifneq (, $(shell which ccache))
  CCACHE ?= ccache
endif
```

This supports the Docker-based development environment covered in [Docker and CI Environment](#2.1).

Sources: [Makefile.include:46-56]()

## Conclusion

The Contiki-NG build system provides a flexible and powerful framework for building applications across a wide range of IoT platforms. By understanding its architecture and configuration options, developers can efficiently customize builds and create applications that target specific hardware with the appropriate networking stack configurations.

---

