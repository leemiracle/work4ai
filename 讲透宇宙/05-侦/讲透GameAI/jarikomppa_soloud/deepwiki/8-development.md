<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 8 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/genie.lua
- demos/common/soloud_demo_framework.cpp
- demos/common/soloud_demo_framework.h
- demos/console/generated.inc
- demos/console/main.cpp
- demos/megademo/space.cpp
- include/soloud_vizsn.h
- scripts/checksanity.py
- scripts/gen_consoledata.py
- src/audiosource/tedsid/sid.cpp
- src/audiosource/vizsn/soloud_vizsn.cpp
- src/tools/sanity/sanity.cpp

</details>



This document provides information for developers working on or extending SoLoud, including build system configuration, testing frameworks, and code generation tools. For information about using SoLoud in applications, see [Getting Started](#2). For details about the core engine architecture, see [Core Engine](#3).

## Build System Architecture

SoLoud uses a flexible build system based on Genie (a Premake variant) that supports multiple platforms and audio backends. The build configuration is centralized in `build/genie.lua` and provides extensive customization options.

### Build Configuration Overview

```mermaid
graph TD
    genie_lua["build/genie.lua<br/>Main Build Script"]
    platform_detect["Platform Detection<br/>Windows/macOS/Linux"]
    backend_config["Backend Configuration<br/>Audio Driver Selection"]
    project_gen["Project Generation<br/>SoloudStatic/SoloudDynamic"]
    demo_projects["Demo Projects<br/>simplest/welcome/megademo"]
    tools_projects["Tools Projects<br/>sanity/codegen"]
    
    genie_lua --> platform_detect
    genie_lua --> backend_config
    genie_lua --> project_gen
    genie_lua --> demo_projects
    genie_lua --> tools_projects
    
    backend_config --> winmm["WITH_WINMM"]
    backend_config --> wasapi["WITH_WASAPI"]
    backend_config --> alsa["WITH_ALSA"]
    backend_config --> sdl2["WITH_SDL2"]
    backend_config --> openal["WITH_OPENAL"]
    backend_config --> coreaudio["WITH_COREAUDIO"]
    
    project_gen --> static_lib["SoloudStatic<br/>Static Library"]
    project_gen --> dynamic_lib["SoloudDynamic<br/>Shared Library"]
```

Sources: [build/genie.lua:1-1083]()

### Platform and Backend Selection

The build system automatically detects the target platform and selects appropriate default backends, but can be overridden with command-line options:

| Platform | Default Backend | Alternative Options |
|----------|----------------|-------------------|
| Windows | `WITH_WINMM` | `WITH_WASAPI`, `WITH_XAUDIO2`, `WITH_SDL2` |
| macOS | `WITH_COREAUDIO` | `WITH_SDL2`, `WITH_OPENAL` |
| Linux | `WITH_ALSA`, `WITH_OSS` | `WITH_SDL2`, `WITH_JACK`, `WITH_MINIAUDIO` |

The backend selection logic is implemented in [build/genie.lua:20-27]() with extensive configuration options available through [build/genie.lua:52-397]().

## Testing and Validation Framework

SoLoud includes a comprehensive testing framework centered around the `sanity` tool, which validates engine functionality across all major components.

### Sanity Test Architecture

```mermaid
graph TD
    sanity_cpp["src/tools/sanity/sanity.cpp<br/>Main Test Runner"]
    test_macros["Test Macros<br/>CHECK_RES, CHECK_BUF_*"]
    test_categories["Test Categories"]
    
    sanity_cpp --> test_macros
    sanity_cpp --> test_categories
    
    test_categories --> test_misc["testMisc()<br/>Basic engine functions"]
    test_categories --> test_getters["testGetters()<br/>Parameter validation"]
    test_categories --> test_vis["testVis()<br/>Visualization API"]
    test_categories --> test_play["testPlay()<br/>Playback control"]
    test_categories --> test_3d["test3d()<br/>3D audio system"]
    test_categories --> test_filters["testFilters()<br/>Audio filters"]
    
    test_macros --> check_res["CHECK_RES(x)<br/>Error code validation"]
    test_macros --> check_buf["CHECK_BUF_NONZERO<br/>Audio output validation"]
    test_macros --> check_known["CHECKLASTKNOWN<br/>Regression testing"]
```

Sources: [src/tools/sanity/sanity.cpp:25-35](), [src/tools/sanity/sanity.cpp:70-78]()

### Test Validation Mechanisms

The sanity test framework uses several validation approaches:

1. **Error Code Validation**: [src/tools/sanity/sanity.cpp:70]() - `CHECK_RES` macro validates SoLoud function return codes
2. **Audio Buffer Analysis**: [src/tools/sanity/sanity.cpp:72-75]() - Buffer analysis macros verify audio output characteristics  
3. **Regression Testing**: [src/tools/sanity/sanity.cpp:76]() - `CHECKLASTKNOWN` compares output against known good reference data
4. **Cross-Platform Timing**: [src/tools/sanity/sanity.cpp:83-104]() - Platform-specific timing functions for consistent test execution

## Code Generation Tools

SoLoud employs several Python-based code generation tools for maintaining consistency across language bindings and API coverage.

### Code Generation Pipeline

```mermaid
graph LR
    soloud_codegen["soloud_codegen.py<br/>API Definition Parser"]
    checksanity["scripts/checksanity.py<br/>Test Coverage Validator"]
    gen_console["scripts/gen_consoledata.py<br/>Console Interface Generator"]
    generated_inc["demos/console/generated.inc<br/>Generated Console Commands"]
    
    soloud_codegen --> checksanity
    soloud_codegen --> gen_console
    gen_console --> generated_inc
    
    checksanity --> coverage_report["API Coverage Report"]
    generated_inc --> console_app["demos/console/main.cpp<br/>Interactive Console"]
```

Sources: [scripts/checksanity.py:1-50](), [scripts/gen_consoledata.py:1-138](), [demos/console/generated.inc:1-10]()

### API Coverage Validation

The `checksanity.py` script ensures comprehensive test coverage by checking that all public API functions are tested in the sanity suite:

```mermaid
graph TD
    api_funcs["soloud_codegen.soloud_func<br/>All API Functions"]
    test_files["Sanity Test Files<br/>src/tools/sanity/*.cpp"]
    coverage_check["Coverage Analysis"]
    report["Coverage Report"]
    
    api_funcs --> coverage_check
    test_files --> coverage_check
    coverage_check --> report
    
    report --> tested["Tested APIs<br/>Found in test files"]
    report --> untested["Untested APIs<br/>Missing from tests"]
```

The validation process excludes constructor/destructor variants and "Ex" function overloads, focusing on core API coverage as implemented in [scripts/checksanity.py:33-42]().

Sources: [scripts/checksanity.py:27-49]()

## Demo and Development Framework

SoLoud provides a comprehensive demo framework for development and testing purposes, built on SDL2 and ImGui.

### Demo Framework Architecture

```mermaid
graph TD
    demo_framework["demos/common/soloud_demo_framework.cpp<br/>Core Demo Framework"]
    sdl_integration["SDL2 Integration<br/>Window/Input Management"]
    imgui_integration["ImGui Integration<br/>UI Rendering"]
    opengl_rendering["OpenGL Rendering<br/>Graphics Pipeline"]
    
    demo_framework --> sdl_integration
    demo_framework --> imgui_integration
    demo_framework --> opengl_rendering
    
    sdl_integration --> window_mgmt["DemoInit()<br/>SDL Window Creation"]
    sdl_integration --> input_handling["Event Processing<br/>Keyboard/Mouse"]
    
    imgui_integration --> ui_rendering["ImImpl_RenderDrawLists<br/>UI Draw Commands"]
    imgui_integration --> font_management["ImImpl_CreateFontsTexture<br/>Font Atlas"]
    
    opengl_rendering --> shader_mgmt["Shader Programs<br/>Vertex/Fragment"]
    opengl_rendering --> texture_loading["DemoLoadTexture<br/>Image Loading"]
```

Sources: [demos/common/soloud_demo_framework.cpp:587-639](), [demos/common/soloud_demo_framework.cpp:164-247]()

### Interactive Console Tool

The console application provides an interactive command-line interface for testing SoLoud functionality:

```mermaid
graph TD
    console_main["demos/console/main.cpp<br/>Console Application"]
    command_parser["Command Parser<br/>split() function"]
    variable_system["Variable System<br/>gVar map"]
    macro_system["Macro System<br/>gMacros map"]
    generated_commands["generated.inc<br/>Auto-generated Commands"]
    
    console_main --> command_parser
    console_main --> variable_system
    console_main --> macro_system
    console_main --> generated_commands
    
    command_parser --> global_cmds["Global Commands<br/>help/quit/set/run"]
    command_parser --> soloud_cmds["SoLoud Commands<br/>Object.Function syntax"]
    
    variable_system --> var_storage["rettype union<br/>int/float/pointer storage"]
    macro_system --> macro_expansion["Command Expansion<br/>Text substitution"]
```

The console supports dynamic command generation where each SoLoud API function becomes available as a console command, with automatic parameter validation and type conversion implemented in [demos/console/generated.inc:1-4000]().

Sources: [demos/console/main.cpp:381-413](), [demos/console/main.cpp:71-94]()

## Tools Integration

### Build Tool Chain

```mermaid
graph LR
    genie_script["build/genie.lua<br/>Build Configuration"]
    platform_projects["Platform Projects<br/>VS/Xcode/Makefiles"]
    static_lib["lib/soloud_static<br/>Static Library Output"]
    dynamic_lib["lib/soloud<br/>Dynamic Library Output"]
    demo_binaries["bin/<br/>Demo Executables"]
    
    genie_script --> platform_projects
    platform_projects --> static_lib
    platform_projects --> dynamic_lib
    platform_projects --> demo_binaries
    
    static_lib --> integration["Application Integration"]
    dynamic_lib --> integration
    demo_binaries --> testing["Development Testing"]
```

The build system generates appropriate project files for each platform while maintaining consistent output structure and naming conventions across all targets.

Sources: [build/genie.lua:421-448](), [build/genie.lua:606-835]()

---

