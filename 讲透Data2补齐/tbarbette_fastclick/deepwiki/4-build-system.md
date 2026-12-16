<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 4 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [aclocal.m4](aclocal.m4)
- [bsdmodule/BSDmakefile](bsdmodule/BSDmakefile)
- [click-buildtool.in](click-buildtool.in)
- [click-compile.in](click-compile.in)
- [click-mkelemmap](click-mkelemmap)
- [config-bsdmodule.h.in](config-bsdmodule.h.in)
- [config-linuxmodule.h.in](config-linuxmodule.h.in)
- [config-userlevel.h.in](config-userlevel.h.in)
- [config.h.in](config.h.in)
- [configure](configure)
- [configure.in](configure.in)
- [doc/Makefile.in](doc/Makefile.in)
- [doc/click-elem2man](doc/click-elem2man)
- [doc/click-mkmindriver.1](doc/click-mkmindriver.1)
- [doc/mkwebdoc.pl](doc/mkwebdoc.pl)
- [etc/libclick/Makefile.in](etc/libclick/Makefile.in)
- [etc/libclick/lc-Makefile.in](etc/libclick/lc-Makefile.in)
- [etc/samplepackage/Makefile.in](etc/samplepackage/Makefile.in)
- [m4/click.m4](m4/click.m4)
- [pathvars.h.in](pathvars.h.in)
- [tools/click-flatten/click-flatten.cc](tools/click-flatten/click-flatten.cc)
- [tools/click-mkmindriver/click-mkmindriver.cc](tools/click-mkmindriver/click-mkmindriver.cc)
- [tools/lib/elementmap.cc](tools/lib/elementmap.cc)
- [tools/lib/elementmap.hh](tools/lib/elementmap.hh)
- [tools/lib/etraits.cc](tools/lib/etraits.cc)
- [tools/lib/etraits.hh](tools/lib/etraits.hh)

</details>



The FastClick build system is responsible for configuring, compiling, and installing the router framework. It handles different target environments (userlevel, Linux kernel module, BSD kernel module), manages element discovery and registration, and provides tools for package creation.

## Overview

The FastClick build system is based on GNU Autotools with additional custom tools for element management. It features a flexible configuration system that allows you to enable or disable various components and features based on your needs.

```mermaid
graph TD
    subgraph "Configuration Phase"
        configure_in["configure.in"] --> configure["configure script"]
        configure --> config_h["config.h"]
        configure --> config_user["config-userlevel.h"]
        configure --> config_linux["config-linuxmodule.h"]
        configure --> config_bsd["config-bsdmodule.h"]
        configure --> Makefile
    end
    
    subgraph "Build Phase"
        Makefile --> buildtool["click-buildtool"]
        Makefile --> element_discovery["Element Discovery"]
        element_discovery --> elementmap["elementmap.xml"]
        buildtool --> compile["Compile Elements"]
        elementmap --> compile
        compile --> drivers["Driver Binaries"]
    end
    
    subgraph "Installation Phase"
        drivers --> install["Install"]
        elementmap --> install
        buildtool --> install
    end
```

Sources: [configure.in:1-60](), [Makefile.in:1-50](), [click-buildtool.in:1-30]()

## Configuration System

The configuration system is the first step in the build process, determining which features to enable and which environments to target.

### Configure Script

The `configure` script is generated from `configure.in` using autoconf and provides a wide range of options:

1. **Driver Selection**
   - `--enable-userlevel`: Build for user-level environment (default)
   - `--enable-linuxmodule`: Build Linux kernel module
   - `--enable-bsdmodule`: Build BSD kernel module

2. **Performance Features**
   - `--enable-batch`: Enable packet batching support
   - `--enable-user-multithread`: Enable multi-threading support
   - `--enable-dpdk`: Enable Intel DPDK support
   - `--enable-netmap`: Enable Netmap support

3. **Element Groups**
   - `--enable-analysis`: Include network analysis elements
   - `--enable-ip6`: Include IPv6 elements
   - `--enable-ethernet`: Include Ethernet elements
   - And many others for specific element categories

4. **System Configuration**
   - `--with-linux=DIR`: Specify Linux source directory
   - `--with-freebsd=DIR`: Specify FreeBSD source directory
   - `--prefix=DIR`: Installation prefix

Running `./configure` with the appropriate options generates configuration headers and Makefiles customized for your environment.

```mermaid
flowchart TD
    A["./configure [options]"] --> B["Check system capabilities"]
    B --> C["Select drivers"]
    C --> D["Select element groups"]
    D --> E["Generate config headers"]
    E --> F["Generate Makefiles"]

    subgraph "Driver Configs"
        config_h["config.h"]
        config_user["config-userlevel.h"]
        config_linux["config-linuxmodule.h"]
        config_bsd["config-bsdmodule.h"]
    end
    
    E --> config_h
    E --> config_user
    E --> config_linux
    E --> config_bsd
```

Sources: [configure.in:90-180](), [configure.in:300-400](), [config.h.in:1-50](), [config-userlevel.h.in:1-50]()

### Configuration Files

The configuration process generates several header files that define macros used throughout the codebase:

- **config.h**: Common configuration for all environments
- **config-userlevel.h**: User-level specific configuration
- **config-linuxmodule.h**: Linux kernel module configuration
- **config-bsdmodule.h**: BSD kernel module configuration

These files control conditional compilation based on the features selected during configuration.

## Build Process

After configuration, the build process is managed by the main Makefile and driver-specific Makefiles.

### Main Makefile Targets

- `make all`: Build all configured drivers
- `make userlevel`: Build only the userlevel driver
- `make linuxmodule`: Build only the Linux kernel module
- `make bsdmodule`: Build only the BSD kernel module
- `make install`: Install FastClick
- `make elemlist`: Generate element lists
- `make clean`: Clean build files

### Element Discovery

A critical part of the build process is discovering and registering Click elements:

```mermaid
graph TD
    subgraph "Element Source Files"
        A1["Element.cc"] --> |"EXPORT_ELEMENT"| B["Element Markers"]
        A2["OtherElement.cc"] --> |"ELEMENT_PROVIDES"| B
        A3["ThirdElement.cc"] --> |"ELEMENT_REQUIRES"| B
    end
    
    subgraph "Element Discovery"
        B --> C["click-buildtool findelem"]
        D["Requirements"] --> C
        E["Provisions"] --> C
        C --> F["Element List"]
    end
    
    subgraph "Element Map Generation"
        F --> G["click-mkelemmap"]
        G --> H["elementmap.xml"]
    end
    
    H --> I["Compile Process"]
    H --> J["Runtime Element Loading"]
```

Sources: [click-buildtool.in:219-723](), [click-mkelemmap:1-100]()

The process works as follows:

1. The `click-buildtool findelem` command scans source files for special markers:
   - `EXPORT_ELEMENT(name)`: Exports an element with the given name
   - `ELEMENT_PROVIDES(feature)`: Indicates that an element provides a feature
   - `ELEMENT_REQUIRES(feature)`: Indicates that an element requires a feature

2. The tool filters elements based on their requirements and provisions:
   - Elements whose requirements aren't met are excluded
   - Provisions from included elements are added to the available set

3. The `click-mkelemmap` tool generates `elementmap.xml`, which contains metadata about each element:
   - Element name and class
   - Source file location
   - Processing model (push, pull, agnostic)
   - Port configurations
   - Dependencies

The element map is used both during compilation and at runtime to resolve dependencies.

## Build Tools

FastClick includes several custom build tools to assist with the build process.

### click-buildtool

The `click-buildtool` script provides various functions:

1. **shortensyms**: Shortens long symbol names to avoid compiler limitations
   ```
   click-buildtool shortensyms object.o
   ```

2. **findelem**: Discovers elements and checks their dependencies
   ```
   click-buildtool findelem -p PREFIX -r "requirement1 requirement2"
   ```

3. **elem2make**: Converts element information to Makefile rules
   ```
   click-buildtool elem2make elements.conf > elements.mk
   ```

4. **elem2package**: Converts element information to package configuration
   ```
   click-buildtool elem2package PKGNAME elements.conf > elements.pkgconfig
   ```

Sources: [click-buildtool.in:60-163](), [click-buildtool.in:219-723]()

### click-compile

The `click-compile` script helps compile Click elements with the correct flags:

```
click-compile --driver=userlevel [compiler options] source.cc
```

It provides appropriate compiler and linker flags based on the target environment.

Sources: [click-compile.in:1-60]()

## Element Map

The `elementmap.xml` file is central to the FastClick build system and runtime. It contains metadata about all available elements:

```xml
<elementmap>
  <entry name="CheckIPHeader" cxxclass="CheckIPHeader" headerfile="elements/ip/checkipheader.hh"
         sourcefile="elements/ip/checkipheader.cc" processing="a/a" requires="ip" provides=""/>
  <entry name="Counter" cxxclass="Counter" headerfile="elements/standard/counter.hh"
         sourcefile="elements/standard/counter.cc" processing="a/a" requires="" provides=""/>
  <!-- More elements -->
</elementmap>
```

The element map serves several purposes:

1. **Build-time element dependency resolution**: Determines which elements to compile
2. **Runtime element loading**: Allows dynamically loading elements
3. **Documentation generation**: Used to create element documentation

Sources: [tools/lib/elementmap.cc:1-50](), [click-mkelemmap:19-50]()

## Creating Click Packages

FastClick supports building external packages that include custom elements without modifying the core code.

```mermaid
graph TD
    subgraph "Package Setup"
        A["samplepackage template"] --> B["Custom package"]
        B --> C["./configure --with-click=PREFIX"]
        C --> D["Makefile"]
    end
    
    subgraph "Element Processing"
        D --> E["Element discovery"]
        E --> F["click-buildtool elem2package"]
        F --> G["Package configuration"]
    end
    
    subgraph "Build"
        G --> H["make"]
        H --> I["Package library"]
    end
    
    subgraph "Installation"
        I --> J["make install"]
        J --> K["Installed package"]
    end
```

Sources: [etc/samplepackage/Makefile.in:1-60]()

To create a package:

1. Start with the sample package template (`etc/samplepackage`)
2. Add your custom elements
3. Configure with `./configure --with-click=PREFIX`
4. Build with `make`
5. Install with `make install`

The package will be built as a shared library that can be loaded by Click.

## Driver-Specific Building

Each supported environment has specific build requirements and configurations.

### User-Level Driver

The user-level driver builds Click as a standard user-space program:

- Compilation is straightforward with standard C++ tools
- Can use standard libraries and system calls
- Supports features like DPDK and Netmap for high-performance I/O
- Enables multithreading with `--enable-user-multithread`

Sources: [config-userlevel.h.in:1-50]()

### Linux Kernel Module Driver

The Linux kernel module driver builds Click as a loadable kernel module:

- Requires Linux kernel headers
- Uses kernel-specific versions of standard functions
- Limited to kernel-available APIs
- Provides high performance for packet processing

When building the Linux module, the configure script checks for:
- Linux kernel source location (specified with `--with-linux=DIR`)
- Appropriate kernel headers
- Kernel build system

Sources: [config-linuxmodule.h.in:1-50](), [configure.in:560-650]()

### BSD Kernel Module Driver

The BSD kernel module driver builds Click as a FreeBSD kernel module:

- Requires FreeBSD kernel source (specified with `--with-freebsd=DIR`)
- Similar limitations as the Linux module
- BSD-specific adaptations

Sources: [config-bsdmodule.h.in:1-30](), [configure.in:730-780]()

## Build System Architecture

The following diagram shows the relationships between the main components of the FastClick build system:

```mermaid
graph TD
    subgraph "Configuration Tools"
        configure_in["configure.in"] --> configure["configure script"]
        configure --> config_headers["Configuration Headers"]
        configure --> makefiles["Makefiles"]
    end
    
    subgraph "Build Tools"
        click_buildtool["click-buildtool"] --> shortensyms["shortensyms"]
        click_buildtool --> findelem["findelem"]
        click_buildtool --> elem2make["elem2make"]
        click_buildtool --> elem2package["elem2package"]
        click_compile["click-compile"]
    end
    
    subgraph "Element Management"
        source_files["Element Source Files"] --> findelem
        findelem --> element_list["Element List"]
        element_list --> click_mkelemmap["click-mkelemmap"]
        click_mkelemmap --> elementmap["elementmap.xml"]
    end
    
    subgraph "Build Process"
        makefiles --> build_targets["Build Targets"]
        elementmap --> build_targets
        click_compile --> build_targets
        build_targets --> drivers["Driver Binaries"]
    end
    
    configure --> click_buildtool
    configure --> click_compile
    elementmap --> click_compile
```

Sources: [Makefile.in:1-100](), [click-buildtool.in:1-100](), [configure.in:1-100]()

## Common Build Workflows

Here are some common build workflows for FastClick:

1. **Basic userlevel build**:
   ```bash
   ./configure
   make
   sudo make install
   ```

2. **With DPDK support**:
   ```bash
   ./configure --enable-dpdk --enable-multithread
   make
   sudo make install
   ```

3. **Linux kernel module**:
   ```bash
   ./configure --enable-linuxmodule --with-linux=/path/to/linux/source
   make
   sudo make install
   ```

4. **Custom element package**:
   ```bash
   cd my-click-package
   ./configure --with-click=/path/to/click/install
   make
   sudo make install
   ```

5. **Minimal build with specific elements**:
   ```bash
   ./tools/click-mkmindriver -p mydriver -u -E "FromDevice, ToDevice, Counter"
   cd mydriver
   ./configure
   make
   ```

Sources: [click-buildtool.in:1-30](), [tools/click-mkmindriver/click-mkmindriver.cc:1-50]()

## Conclusion

The FastClick build system provides a flexible and powerful way to configure, build, and install the router framework for various environments. Its element discovery and management capabilities enable a modular approach to router configuration, while its support for packages allows extending functionality without modifying core code.

For information on how to compile custom elements, see [Writing New Elements](9.1).

---

