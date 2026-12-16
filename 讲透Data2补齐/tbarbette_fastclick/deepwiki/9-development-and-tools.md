<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 9 Development and Tools · fetched 2026-11-22 -->

# Development and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [click-buildtool.in](click-buildtool.in)
- [click-compile.in](click-compile.in)
- [click-mkelemmap](click-mkelemmap)
- [doc/Makefile.in](doc/Makefile.in)
- [doc/click-align.1](doc/click-align.1)
- [doc/click-combine.1](doc/click-combine.1)
- [doc/click-devirtualize.1](doc/click-devirtualize.1)
- [doc/click-elem2man](doc/click-elem2man)
- [doc/click-fastclassifier.1](doc/click-fastclassifier.1)
- [doc/click-flatten.1](doc/click-flatten.1)
- [doc/click-install.1](doc/click-install.1)
- [doc/click-mkmindriver.1](doc/click-mkmindriver.1)
- [doc/click-pretty.1](doc/click-pretty.1)
- [doc/click-uncombine.1](doc/click-uncombine.1)
- [doc/click-undead.1](doc/click-undead.1)
- [doc/click-xform.1](doc/click-xform.1)
- [doc/click.1](doc/click.1)
- [doc/click.o.8](doc/click.o.8)
- [doc/mkwebdoc.pl](doc/mkwebdoc.pl)
- [etc/samplepackage/Makefile.in](etc/samplepackage/Makefile.in)
- [tools/click-flatten/click-flatten.cc](tools/click-flatten/click-flatten.cc)
- [tools/click-mkmindriver/click-mkmindriver.cc](tools/click-mkmindriver/click-mkmindriver.cc)
- [tools/click-pretty/click-pretty.cc](tools/click-pretty/click-pretty.cc)
- [tools/lib/elementmap.cc](tools/lib/elementmap.cc)
- [tools/lib/elementmap.hh](tools/lib/elementmap.hh)
- [tools/lib/etraits.cc](tools/lib/etraits.cc)
- [tools/lib/etraits.hh](tools/lib/etraits.hh)
- [userlevel/click.cc](userlevel/click.cc)

</details>



This page provides an overview of the development environment, build system, and utilities for working with the FastClick codebase. It covers the tools used to build, compile, deploy, and document FastClick router configurations and elements.

For information about extending FastClick with new elements, see [Writing New Elements](#9.1). For debugging techniques, see [Debugging and Testing](#9.2).

## Build System Overview

FastClick uses a multi-stage build system to handle the complexity of generating code for different execution environments (userlevel, linuxmodule, bsdmodule) and managing element dependencies.

```mermaid
flowchart TD
    subgraph "Build Components"
        configure["configure.in"]
        clickBuildTool["click-buildtool"]
        clickCompile["click-compile"]
        makefiles["Makefiles"]
        elementmap["elementmap.xml"]
    end

    subgraph "Development Flow"
        editCode["Edit Code"]
        buildSystem["Build System"]
        compileCode["Compile Code"]
        installElement["Install Elements"]
        runRouter["Run Router"]
        testRouter["Test Router"]
    end

    configure --> buildSystem
    clickBuildTool --> buildSystem
    makefiles --> buildSystem
    
    editCode --> buildSystem
    buildSystem --> compileCode
    compileCode --> installElement
    installElement --> runRouter
    runRouter --> testRouter
    testRouter --> editCode
    
    clickCompile --> compileCode
    elementmap --> installElement
```

Sources: [Makefile.in:39-42](Makefile.in:39-42), [click-buildtool.in:1-60](click-buildtool.in:1-60), [click-compile.in:1-42](click-compile.in:1-42)

## Core Development Tools

FastClick provides several command-line tools to aid in development, compilation, and deployment of router configurations.

### click-buildtool

The `click-buildtool` utility is a central component that provides several subcommands for building and managing FastClick elements.

```mermaid
flowchart TD
    buildtool["click-buildtool"]
    
    buildtool --> shortensyms["shortensyms\nShortens object file symbols"]
    buildtool --> findelem["findelem\nLocates element source files"]
    buildtool --> elem2make["elem2make\nGenerates Makefile fragments"]
    buildtool --> elem2export["elem2export\nExports element declarations"]
    buildtool --> elem2package["elem2package\nCreates loadable packages"]
    
    findelem --> elements["Element Source Files"]
    elements --> elem2make
    elements --> elem2export
    elements --> elem2package
    
    elem2make --> objfiles["Object Files"]
    elem2export --> exports["Element Exports"]
    elem2package --> package["Loadable Package"]
```

Key functionality of `click-buildtool`:

1. `shortensyms`: Shortens long symbols in object files to avoid compiler limitations
2. `findelem`: Locates element source files based on requirements and provisions
3. `elem2make`: Generates Makefile fragments to build elements
4. `elem2export`/`elem2package`: Generates code for exporting elements

Sources: [click-buildtool.in:58-163](click-buildtool.in:58-163), [click-buildtool.in:219-723](click-buildtool.in:219-723), [click-buildtool.in:732-945](click-buildtool.in:732-945)

### click-compile

The `click-compile` script is used to compile Click elements and router configurations for different target environments.

```mermaid
flowchart TD
    clickCompile["click-compile"]
    
    clickCompile --> target["Select Target Driver\n(userlevel/linuxmodule/bsdmodule)"]
    target --> includeHeaders["Include Headers"]
    includeHeaders --> compileFiles["Compile Source Files"]
    
    compileFiles --> dynLoad["Dynamic Loading\n(Packages)"]
    compileFiles --> staticBuild["Static Build"]
    
    dynLoad --> package["Loadable Package (.uo/.ko)"]
    staticBuild --> binary["Executable/Module"]
```

The `click-compile` tool supports:

- Targeting different execution environments (userlevel, linuxmodule, bsdmodule)
- Compiling packages for dynamic loading
- Building with different compiler flags
- Cross-platform builds

Sources: [click-compile.in:42-125](click-compile.in:42-125), [click-compile.in:190-227](click-compile.in:190-227)

### click-mkmindriver

The `click-mkmindriver` tool creates a minimal Click driver that contains only the elements required for specific router configurations. This is useful for reducing binary size and improving performance.

```
click-mkmindriver -p PACKAGE [-lu] [OPTIONS] [ROUTERFILE...]
```

Key options:
- `-p PACKAGE`: Name for the minimal driver
- `-l`: Build for linuxmodule driver
- `-u`: Build for user-level driver
- `-a`: Include all elements from configurations
- `-E`: Specify additional elements to include

Sources: [tools/click-mkmindriver/click-mkmindriver.cc:84-124](tools/click-mkmindriver/click-mkmindriver.cc:84-124)

## Element Management

### Element Map System

The ElementMap is a central component that tracks information about all available elements, their requirements, and their properties.

```mermaid
flowchart LR
    subgraph "ElementMap System"
        elementmap["elementmap.xml"]
        elementMapClass["ElementMap Class"]
        traits["Element Traits"]
    end
    
    subgraph "Element Information"
        name["Element Name"]
        cxx["C++ Class Name"]
        requirements["Requirements"]
        provisions["Provisions"]
        processing["Processing Code"]
        ports["Port Count"]
        documentation["Documentation"]
    end
    
    elementmap --> elementMapClass
    elementMapClass --> traits
    
    traits --> name
    traits --> cxx
    traits --> requirements
    traits --> provisions
    traits --> processing
    traits --> ports
    traits --> documentation
```

The ElementMap serves several purposes:

1. Tracks element requirements and provisions
2. Maintains metadata about element behavior
3. Helps resolve dependencies between elements
4. Provides documentation links

Sources: [tools/lib/elementmap.cc:32-44](tools/lib/elementmap.cc:32-44), [tools/lib/elementmap.hh:9-33](tools/lib/elementmap.hh:9-33), [tools/lib/etraits.hh:19-53](tools/lib/etraits.hh:19-53)

### click-mkelemmap

The `click-mkelemmap` tool generates the `elementmap.xml` file that contains metadata about all available elements. This file is crucial for element discovery and dependency resolution.

The tool parses element source files to extract:
- Element class names
- Processing codes
- Port counts
- Requirements and provisions
- Documentation URLs

Sources: [click-mkelemmap:1-52](click-mkelemmap:1-52), [click-mkelemmap:242-324](click-mkelemmap:242-324)

## Installation and Deployment

FastClick provides tools for installing router configurations into kernel or user-level environments.

### click-install

The `click-install` tool installs a Click router configuration into the Linux kernel module. It:

1. Reads a router configuration
2. Installs the kernel module if necessary
3. Compiles and installs required packages
4. Writes the configuration to `/click/config`

```
click-install [OPTIONS] [ROUTERFILE]
```

Key options include:
- `-h/--hotswap`: Hot-swap the configuration without interrupting packet flow
- `-u/--uninstall`: Uninstall and reinstall the kernel module

Sources: [doc/click-install.1:44-56](doc/click-install.1:44-56), [doc/click-install.1:88-100](doc/click-install.1:88-100)

### Userlevel Execution

For user-level execution, the `click` command itself is used to run router configurations:

```
click [OPTIONS] [ROUTERFILE]
```

Key options include:
- `-p PORT`: Open a ControlSocket at specified port
- `-j N`: Run with N threads (for multi-threaded execution)
- `-R/--allow-reconfigure`: Allow dynamic reconfiguration

Sources: [userlevel/click.cc:414-428](userlevel/click.cc:414-428), [userlevel/click.cc:521-567](userlevel/click.cc:521-567)

## Documentation Tools

FastClick includes several tools for generating and maintaining documentation.

### click-elem2man

The `click-elem2man` tool creates man pages from structured comments in element source code. It can produce:

- Traditional man pages
- HTML documentation
- Markdown documentation
- DokuWiki formatted documentation

```mermaid
flowchart TD
    source["Element Source Files"]
    elem2man["click-elem2man"]
    manPages["Man Pages"]
    html["HTML Documentation"]
    markdown["Markdown Documentation"]
    
    source --> elem2man
    elem2man --> manPages
    elem2man --> html
    elem2man --> markdown
    
    subgraph "Structured Comments"
        title["=title"]
        c["=c (Element class)"]
        s["=s (Synopsis)"]
        d["=d (Description)"]
        io["=io (Ports)"]
        processing["=processing (Processing type)"]
    end
    
    title --> elem2man
    c --> elem2man
    s --> elem2man
    d --> elem2man
    io --> elem2man
    processing --> elem2man
```

The tool parses special comment blocks in element source files formatted with tags like:

```
/*
 * =title ElementName
 * =c
 * ElementName(...)
 * =s category
 * does something
 * =d
 * Detailed description...
 * =io
 * one input, one output
 * =processing
 * push
 */
```

Sources: [doc/click-elem2man:24-52](doc/click-elem2man:24-52), [doc/click-elem2man:154-177](doc/click-elem2man:154-177)

### click-pretty

The `click-pretty` tool pretty-prints Click configurations in HTML, DOT, GML, or GraphML formats. This is useful for visualizing router configurations.

```
click-pretty [OPTIONS] [ROUTERFILE] > output.html
click-pretty --dot [OPTIONS] [ROUTERFILE] | dot -Tpng > output.png
```

The tool can:
- Colorize Click language syntax
- Generate element tables
- Create diagrams of element connections
- Show processing types and port counts

Sources: [tools/click-pretty/click-pretty.cc:57-78](tools/click-pretty/click-pretty.cc:57-78), [doc/click-pretty.1:50-53](doc/click-pretty.1:50-53)

## Package Development

FastClick supports the development of element packages that can be loaded at runtime.

```mermaid
flowchart TD
    sourceFiles["Element Source Files"]
    packageMakefile["Package Makefile"]
    
    sourceFiles --> clickBuildTool["click-buildtool findelem"]
    clickBuildTool --> elementsConf["elements.conf"]
    
    elementsConf --> elem2package["click-buildtool elem2package"]
    packageMakefile --> compilation["make"]
    elementsConf --> compilation
    
    elem2package --> packageCode["Package C++ Code"]
    packageCode --> compilation
    
    compilation --> packageBinary["Package Binary (.uo/.ko)"]
    
    packageBinary --> clickInstall["click-install"]
    clickInstall --> runningRouter["Running Router"]
```

Key files for package development:

1. Package Makefile based on `samplepackage/Makefile.in`
2. Element source files (.cc and .hh)
3. Generated `elements.conf` listing included elements
4. Package metadata

Sources: [etc/samplepackage/Makefile.in:1-61](etc/samplepackage/Makefile.in:1-61), [click-buildtool.in:946-1077](click-buildtool.in:946-1077)

## Testing and Debugging

FastClick includes several tools for testing and debugging router configurations:

1. **testie**: A framework for regression testing of Click configurations
2. **clicktest**: A tool for running Click element tests
3. **click-flatten**: A tool for flattening compound elements for debugging
4. **click-undead**: A tool for removing dead code from configurations

The `testie` framework allows developers to write tests that:
- Run Click configurations
- Check output against expected results
- Test with different parameters
- Verify error cases

Sources: [doc/click-flatten.1:1-24](doc/click-flatten.1:1-24), [doc/click-undead.1:1-24](doc/click-undead.1:1-24), [Makefile.in:208-212](Makefile.in:208-212)

## Makefile System

FastClick uses a structured Makefile system with several levels of customization.

```mermaid
flowchart TD
    configurein["configure.in"]
    toplevelMakefile["Top-level Makefile.in"]
    
    configurein --> configure["configure"]
    configure --> config["config.status"]
    
    config --> toplevelMakefile
    toplevelMakefile --> makefiles["Generated Makefiles"]
    
    makefiles --> targetMakefiles["Target Makefiles\n(userlevel, linuxmodule, etc.)"]
    makefiles --> pkgMakefiles["Package Makefiles"]
    
    targetMakefiles --> buildTargets["Build Targets"]
    pkgMakefiles --> buildPackages["Build Packages"]
```

Key Makefiles:
- Top-level `Makefile.in`: Coordinates builds across all targets
- Target Makefiles: Specific to execution environments
- Package Makefiles: For building element packages
- Element Makefiles: Generated by click-buildtool

Sources: [Makefile.in:3-42](Makefile.in:3-42), [Makefile.in:49-62](Makefile.in:49-62), [Makefile.in:177-186](Makefile.in:177-186)

## Cross-Environment Development

FastClick supports development across multiple execution environments with a consistent API.

```mermaid
flowchart TD
    sourceCode["Element Source Code"]
    
    sourceCode --> ifdef{"{#ifdef}"}
    
    ifdef -->|CLICK_USERLEVEL| userlevel["Userlevel-specific Code"]
    ifdef -->|CLICK_LINUXMODULE| linuxmodule["Linuxmodule-specific Code"]
    ifdef -->|CLICK_BSDMODULE| bsdmodule["BSDmodule-specific Code"]
    ifdef -->|else| shared["Shared Code"]
    
    userlevel --> compiledElement["Compiled Element"]
    linuxmodule --> compiledElement
    bsdmodule --> compiledElement
    shared --> compiledElement
```

The build system handles conditional compilation across environments through:
- Environment-specific macros (CLICK_USERLEVEL, CLICK_LINUXMODULE, etc.)
- Driver requirements in element declarations
- Separate Makefiles for each environment
- Shared header files with platform abstraction

Sources: [click-compile.in:192-237](click-compile.in:192-237), [tools/lib/etraits.cc:34-40](tools/lib/etraits.cc:34-40)

---

