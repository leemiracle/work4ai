<!-- source: DeepWiki mcp.deepwiki.com · repo Nuitka/Nuitka · page 3 Plugin Architecture · fetched 2026-11-17 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/nuitka-package-config-schema.json](misc/nuitka-package-config-schema.json)
- [nuitka/plugins/PluginBase.py](nuitka/plugins/PluginBase.py)
- [nuitka/plugins/Plugins.py](nuitka/plugins/Plugins.py)
- [nuitka/plugins/standard/AntiBloatPlugin.py](nuitka/plugins/standard/AntiBloatPlugin.py)
- [nuitka/plugins/standard/DllFilesPlugin.py](nuitka/plugins/standard/DllFilesPlugin.py)
- [nuitka/plugins/standard/EventletPlugin.py](nuitka/plugins/standard/EventletPlugin.py)
- [nuitka/plugins/standard/GeventPlugin.py](nuitka/plugins/standard/GeventPlugin.py)
- [nuitka/plugins/standard/ImplicitImports.py](nuitka/plugins/standard/ImplicitImports.py)
- [nuitka/plugins/standard/MultiprocessingPlugin.py](nuitka/plugins/standard/MultiprocessingPlugin.py)
- [nuitka/plugins/standard/NumpyPlugin.py](nuitka/plugins/standard/NumpyPlugin.py)
- [nuitka/plugins/standard/OptionsNannyPlugin.py](nuitka/plugins/standard/OptionsNannyPlugin.py)
- [nuitka/plugins/standard/PySidePyQtPlugin.py](nuitka/plugins/standard/PySidePyQtPlugin.py)
- [nuitka/plugins/standard/TensorflowPlugin.py](nuitka/plugins/standard/TensorflowPlugin.py)
- [nuitka/plugins/standard/TkinterPlugin.py](nuitka/plugins/standard/TkinterPlugin.py)
- [nuitka/plugins/standard/TorchPlugin.py](nuitka/plugins/standard/TorchPlugin.py)
- [nuitka/plugins/standard/standard.nuitka-package.config.yml](nuitka/plugins/standard/standard.nuitka-package.config.yml)
- [tests/standalone/TkInterUsing.py](tests/standalone/TkInterUsing.py)

</details>



The plugin architecture is Nuitka's extensibility system that allows modification of compilation behavior at multiple stages. Plugins can add implicit imports, modify source code, include data files and DLLs, and influence compilation decisions. Most package-specific adaptations are driven by YAML configuration in `standard.nuitka-package.config.yml`, which standard plugins interpret through a flexible expression evaluation system.

For information about how plugins integrate with the import system, see [Import System and Module Resolution](#4). For details on standalone packaging that plugins configure, see [Standalone Mode](#5.1).

## Plugin System Overview

Nuitka's plugin system consists of three layers: **plugin management** (loading and activation), **plugin base classes** (defining hooks and utilities), and **YAML-driven configuration** (declarative package behavior). The system supports both standard plugins (shipped with Nuitka) and user plugins (custom Python scripts).

### Plugin Loading and Activation

**Plugin Discovery and Loading**

```mermaid
flowchart TD
    Start["loadPlugins()"] --> LoadStd["loadStandardPluginClasses()"]
    LoadStd --> ScanPkg["Scan nuitka.plugins.standard"]
    ScanPkg --> ScanComm["Scan nuitka.plugins.commercial"]
    
    ScanPkg --> IterMod["iter_modules() for .py files"]
    IterMod --> LoadMod["Load each plugin module"]
    LoadMod --> FindClasses["Find NuitkaPluginBase subclasses"]
    
    FindClasses --> CheckDetector{"Has detector_for?"}
    CheckDetector -->|Yes| PairDetector["Pair detector with plugin"]
    CheckDetector -->|No| StandalonePlugin["Standalone plugin"]
    
    PairDetector --> Register["_addPluginClass()"]
    StandalonePlugin --> Register
    
    Register --> Store["plugin_name2plugin_classes[name]"]
    
    Start --> LoadUser["Load user plugins from paths"]
    LoadUser --> ImportUser["importFileAsModule()"]
    ImportUser --> Register
    
    Store --> Activate["Activate enabled plugins"]
    Activate --> CheckAlways{"isAlwaysEnabled()?"}
    CheckAlways -->|Yes| CreateInst["_addActivePlugin()"]
    CheckAlways -->|No| CheckEnabled{"In --enable-plugin?"}
    CheckEnabled -->|Yes| CreateInst
    
    CreateInst --> InitPlugin["plugin_class(**plugin_args)"]
    InitPlugin --> StoreActive["active_plugins[plugin_name]"]
    StoreActive --> UpdateTags["control_tags.update()"]
```

**Sources:** [nuitka/plugins/Plugins.py:307-420](), [nuitka/plugins/Plugins.py:114-159]()

The plugin loading process scans the `nuitka.plugins.standard` package and any commercial plugins, importing each module and identifying `NuitkaPluginBase` subclasses. Plugins can have optional **detector classes** that warn users when a plugin may be needed but isn't enabled.

Key data structures:
- `plugin_name2plugin_classes` - Maps plugin names to (plugin_class, detector_class) tuples
- `active_plugins` - OrderedDict of activated plugin instances
- `control_tags` - Dict of boolean tags used in YAML condition evaluation

**Plugin Activation Flow**

| Activation Method | When Used | Example |
|------------------|-----------|---------|
| `isAlwaysEnabled()` returns True | Core functionality plugins | `implicit-imports`, `anti-bloat`, `dll-files` |
| `--enable-plugin=<name>` | Optional standard plugins | `tk-inter`, `pyside6` |
| `--user-plugin=<path>` | Custom user plugins | `/path/to/my_plugin.py` |

**Sources:** [nuitka/plugins/Plugins.py:114-159](), [nuitka/plugins/PluginBase.py:481-495]()

### Plugin Base Classes

**NuitkaPluginBase Class Hierarchy**

```mermaid
classDiagram
    class NuitkaPluginBase {
        +str plugin_name
        +str plugin_desc
        +str plugin_category
        +isAlwaysEnabled() bool
        +isRelevant() bool
        +getImplicitImports(module) iterator
        +onModuleSourceCode(module_name, source_code) str
        +createPreModuleLoadCode(module) tuple
        +createPostModuleLoadCode(module) tuple
        +onModuleEncounter(using_module, module_name) bool
        +considerDataFiles(module) iterator
        +considerExtraDlls(module) iterator
        +onModuleCompleteSet(module_set)
        +locateModule(module_name) str
        +queryRuntimeInformationMultiple(info_name, values) namedtuple
    }
    
    class NuitkaYamlPluginBase {
        +YamlConfig config
        +evaluateCondition(full_name, condition) bool
        +evaluateExpression(module_name, expression) object
        +getPackageVersion(package_name) tuple
    }
    
    class ImplicitImports["NuitkaPluginImplicitImports"]
    class AntiBloat["NuitkaPluginAntiBloat"]
    class DllFiles["NuitkaPluginDllFiles"]
    class DataFiles["NuitkaPluginDataFileCollector"]
    class OptionsNanny["NuitkaPluginOptionsNanny"]
    
    class PySidePyQt["NuitkaPluginQtBindingsPluginBase"]
    class TkInter["NuitkaPluginTkinter"]
    class Multiprocessing["NuitkaPluginMultiprocessingWorkarounds"]
    
    NuitkaPluginBase <|-- NuitkaYamlPluginBase
    NuitkaYamlPluginBase <|-- ImplicitImports
    NuitkaYamlPluginBase <|-- AntiBloat
    NuitkaYamlPluginBase <|-- DllFiles
    NuitkaYamlPluginBase <|-- DataFiles
    NuitkaYamlPluginBase <|-- OptionsNanny
    
    NuitkaPluginBase <|-- PySidePyQt
    NuitkaPluginBase <|-- TkInter
    NuitkaPluginBase <|-- Multiprocessing
```

**Sources:** [nuitka/plugins/PluginBase.py:445-470](), [nuitka/plugins/YamlPluginBase.py:1-50]()

`NuitkaPluginBase` provides the foundational interface with utility methods like `locateModule()` for finding module files and `queryRuntimeInformationMultiple()` for executing Python code in a subprocess to extract runtime information. `NuitkaYamlPluginBase` extends this with YAML configuration processing capabilities.

**Sources:** [nuitka/plugins/PluginBase.py:445-1500]()

## Plugin Hooks and Lifecycle

Plugins intercept compilation at specific phases through hook methods. The following diagram shows when each hook is called during compilation:

**Plugin Hook Lifecycle**

```mermaid
flowchart TD
    Start["Compilation Start"] --> CompStart["onCompilationStartChecks()"]
    CompStart --> ModInit["onModuleInitialSet()"]
    
    ModInit --> DiscoverLoop["Module Discovery Loop"]
    
    DiscoverLoop --> Encounter["onModuleEncounter(module_name)"]
    Encounter --> Decision{"Allow recursion?"}
    Decision -->|No| SkipMod["Skip module"]
    Decision -->|Yes| UsageLook["onModuleUsageLookAhead()"]
    
    UsageLook --> Recursion["onModuleRecursion()"]
    Recursion --> Discovered["onModuleDiscovered(module)"]
    
    Discovered --> PreLoad["createPreModuleLoadCode()"]
    PreLoad --> SourceMod["onModuleSourceCode()"]
    SourceMod --> Parse["Parse & Build AST"]
    
    Parse --> PostLoad["createPostModuleLoadCode()"]
    PostLoad --> FakeDep["createFakeModuleDependency()"]
    
    FakeDep --> ImplicitImp["getImplicitImports()"]
    ImplicitImp --> ExtraScan["getPackageExtraScanPaths()"]
    
    ExtraScan --> MoreMods{"More modules?"}
    MoreMods -->|Yes| DiscoverLoop
    MoreMods -->|No| Complete["onModuleCompleteSet()"]
    
    Complete --> Standalone{"Standalone mode?"}
    Standalone -->|Yes| DataFiles["considerDataFiles()"]
    DataFiles --> ExtraDlls["considerExtraDlls()"]
    ExtraDlls --> Copied["onCopiedDLLs()"]
    Copied --> DistFinish["onStandaloneDistributionFinished()"]
    
    Standalone -->|No| End["Compilation End"]
    DistFinish --> End
```

**Sources:** [nuitka/plugins/Plugins.py:640-1200](), [nuitka/plugins/PluginBase.py:558-788]()

### Key Plugin Hooks

**Module Discovery and Control Hooks**

| Hook Method | Purpose | Return Value | Example Use |
|-------------|---------|--------------|-------------|
| `onModuleEncounter()` | Decide if module should be included | `True`/`False`/`None` | Force inclusion of multiprocessing modules |
| `onModuleUsageLookAhead()` | React to potential module usage | None | Setup hard imports for lazy loaders |
| `onModuleRecursion()` | React to confirmed module recursion | None | Track GUI toolkit usage |
| `decideCompilation()` | Override compilation mode | `"bytecode"`/`"compiled"`/`None` | Keep `dns` modules as bytecode for monkey patching |

**Sources:** [nuitka/plugins/PluginBase.py:712-767](), [nuitka/plugins/standard/MultiprocessingPlugin.py:165-176]()

**Source Code Modification Hooks**

```python
# Hook signature from PluginBase.py:569-585
def onModuleSourceCode(self, module_name, source_filename, source_code):
    """Inspect or modify source code before parsing.
    
    Args:
        module_name: ModuleName object
        source_filename: Path to source file
        source_code: Original source code string
        
    Returns:
        Modified source code string
    """
```

The `onModuleSourceCode()` hook is used by `AntiBloatPlugin` to remove unwanted imports, and by `ImplicitImports` to detect and handle lazy loader patterns like `lazy_loader.attach()`.

**Sources:** [nuitka/plugins/PluginBase.py:569-585](), [nuitka/plugins/standard/AntiBloatPlugin.py:668-850](), [nuitka/plugins/standard/ImplicitImports.py:375-556]()

**Code Injection Hooks**

```mermaid
graph LR
    Module["Module Import"] --> CheckPre{"createPreModuleLoadCode()?"}
    CheckPre -->|Has code| PreTrigger["Create pre-load trigger module"]
    CheckPre -->|None| Import["Import Module"]
    PreTrigger --> Import
    
    Import --> CheckPost{"createPostModuleLoadCode()?"}
    CheckPost -->|Has code| PostTrigger["Create post-load trigger module"]
    CheckPost -->|None| Complete["Complete"]
    PostTrigger --> Complete
```

**Sources:** [nuitka/plugins/PluginBase.py:611-679](), [nuitka/plugins/Plugins.py:905-1026]()

Pre-load and post-load code is stored in special trigger modules with naming patterns:
- Pre-load: `{module_name}-preLoad`
- Post-load: `{module_name}-postLoad`

Example from `TkinterPlugin`:
```python
# Set environment variables before tkinter imports
code = r"""
import os
os.environ["TCL_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tcl")
os.environ["TK_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tk")
"""
```

**Sources:** [nuitka/plugins/standard/TkinterPlugin.py:100-124]()

## YAML Configuration System

The heart of Nuitka's package support is the YAML configuration in `standard.nuitka-package.config.yml`, which contains over 300,000 lines of package-specific configurations. This file drives behavior for hundreds of packages through conditional expressions.

**YAML Configuration Structure**

```mermaid
graph TD
    YamlRoot["standard.nuitka-package.config.yml"] --> Entries["List of module entries"]
    
    Entries --> ModName["module-name: 'package.module'"]
    
    ModName --> ImplicitImp["implicit-imports:"]
    ModName --> AntiBloat["anti-bloat:"]
    ModName --> DataFiles["data-files:"]
    ModName --> Dlls["dlls:"]
    ModName --> Options["options:"]
    ModName --> ImportHacks["import-hacks:"]
    
    ImplicitImp --> Depends["depends: [module_list]"]
    ImplicitImp --> PreCode["pre-import-code: [code]"]
    ImplicitImp --> PostCode["post-import-code: [code]"]
    ImplicitImp --> When1["when: condition"]
    
    AntiBloat --> Replacements["replacements: {old: new}"]
    AntiBloat --> ChangeFunc["change_function: {func: mode}"]
    AntiBloat --> NoFollow["no-auto-follow: {mod: reason}"]
    AntiBloat --> When2["when: condition"]
    
    DataFiles --> Dirs["dirs: [dir_list]"]
    DataFiles --> Patterns["patterns: [*.ext]"]
    DataFiles --> Metadata["include-metadata: [pkg]"]
    DataFiles --> When3["when: condition"]
    
    Dlls --> FromFiles["from_filenames: {prefixes, suffixes}"]
    Dlls --> ByCode["by_code: {setup_code, filename_code}"]
    Dlls --> When4["when: condition"]
```

**Sources:** [nuitka/plugins/standard/standard.nuitka-package.config.yml:1-50](), [misc/nuitka-package-config-schema.json:1-450]()

**Configuration Sections**

| Section | Purpose | Handled By Plugin |
|---------|---------|------------------|
| `implicit-imports` | Declare hidden dependencies | `ImplicitImports` |
| `anti-bloat` | Remove unwanted code/imports | `AntiBloat` |
| `data-files` | Include package resources | `DataFileCollector` |
| `dlls` | Include native libraries | `DllFiles` |
| `options` | Validate compilation options | `OptionsNanny` |
| `import-hacks` | Custom import behavior | `ImplicitImports` |

**Sources:** [misc/nuitka-package-config-schema.json:1-450]()

### Conditional Expressions

The `when:` field allows conditional application of configuration using Python expressions evaluated in a special context:

**Evaluation Context**

```mermaid
graph TD
    Context["Evaluation Context"] --> Platform["Platform: win32, linux, macos, android"]
    Context --> Mode["Mode: standalone, onefile, module_mode"]
    Context --> Versions["Version checks: python312_or_higher"]
    Context --> Functions["Functions: version(), has_module()"]
    Context --> ControlTags["Control Tags: use_pytest, use_ipython"]
    
    Functions --> VersionFunc["version('package') returns tuple"]
    Functions --> HasModule["has_module('module') returns bool"]
    Functions --> IsPlugin["plugin('name') returns bool"]
    Functions --> GetDist["get_dist_name('pkg') returns str"]
    
    ControlTags --> FromPlugins["Set by plugin options"]
    ControlTags --> FromAntiB["Set by AntiBloat modes"]
    
    Example1["when: 'win32 and standalone'"]
    Example2["when: 'version(\"numpy\") >= (1,20)'"]
    Example3["when: 'not use_pytest'"]
```

**Sources:** [nuitka/plugins/PluginBase.py:149-250](), [nuitka/plugins/YamlPluginBase.py:140-250]()

Example YAML entries showing conditional expressions:

```yaml
- module-name: 'cv2'
  implicit-imports:
    - depends:
        - '["cv2.%s" % m for m in get_variable("cv2_extra_sub_modules")]'
      when: 'not is_conda_package("cv2") and not version(get_dist_name("cv2")) < (4,6)'

- module-name: 'certifi.core'
  anti-bloat:
    - description: 'avoid using importlib.resources without need'
      replacements_plain:
        'from importlib.resources import path as get_path': 'raise ImportError'
      when: 'version("certifi") < (2025,)'
```

**Sources:** [nuitka/plugins/standard/standard.nuitka-package.config.yml:963-1012](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:740-748]()

### Expression Evaluation Implementation

```python
# From YamlPluginBase.py
def evaluateCondition(self, full_name, condition):
    """Evaluate a YAML condition expression."""
    context = _makeEvaluationContext(
        logger=self,
        full_name=full_name,
        config_name="when condition"
    )
    
    try:
        # Safe evaluation in restricted context
        result = eval(condition, context)
        return bool(result)
    except Exception:
        self.sysexit("Error evaluating condition: %s" % condition)
```

**Sources:** [nuitka/plugins/YamlPluginBase.py:200-250]()

The evaluation context includes:
- Platform booleans: `win32`, `linux`, `macos`, `android`
- Mode booleans: `standalone`, `onefile`, `module_mode`
- Python version checks: `python39_or_higher`, `before_python312`
- Package query functions: `version()`, `has_module()`, `is_conda_package()`
- Control tags from plugins: `use_pytest`, `use_setuptools`, etc.

**Sources:** [nuitka/plugins/PluginBase.py:149-250]()

## Standard Plugins

Nuitka includes several always-enabled core plugins and optional package-support plugins:

**Standard Plugin Architecture**

```mermaid
graph TD
    Core["Core Plugins (Always Enabled)"] --> ImplicitImp["implicit-imports<br/>NuitkaPluginImplicitImports"]
    Core --> AntiBloat["anti-bloat<br/>NuitkaPluginAntiBloat"]
    Core --> DataFiles["data-files<br/>NuitkaPluginDataFileCollector"]
    Core --> DllFiles["dll-files<br/>NuitkaPluginDllFiles"]
    Core --> OptionsNanny["options-nanny<br/>NuitkaPluginOptionsNanny"]
    Core --> Multiproc["multiprocessing<br/>NuitkaPluginMultiprocessingWorkarounds"]
    
    Optional["Optional Package Plugins"] --> Qt["Qt Bindings<br/>pyside2, pyside6, pyqt5, pyqt6"]
    Optional --> TkInter["tk-inter<br/>NuitkaPluginTkinter"]
    Optional --> Gevent["gevent<br/>NuitkaPluginGevent"]
    Optional --> Eventlet["eventlet<br/>NuitkaPluginEventlet"]
    
    Deprecated["Deprecated Plugins"] --> Numpy["numpy<br/>(YAML-driven now)"]
    Deprecated --> Tensorflow["tensorflow<br/>(YAML-driven now)"]
    Deprecated --> Torch["torch<br/>(YAML-driven now)"]
    
    ImplicitImp --> YamlBase["YamlPluginBase"]
    AntiBloat --> YamlBase
    DataFiles --> YamlBase
    DllFiles --> YamlBase
    OptionsNanny --> YamlBase
    
    Qt --> PluginBase["NuitkaPluginBase"]
    TkInter --> PluginBase
    Multiproc --> PluginBase
    Gevent --> PluginBase
    Eventlet --> PluginBase
```

**Sources:** [nuitka/plugins/standard/]()

### Core YAML-Driven Plugins

**ImplicitImports Plugin**

Handles implicit dependencies declared in YAML `implicit-imports` sections. Resolves module patterns, evaluates dynamic expressions, and creates pre/post-load trigger modules.

Key features:
- Pattern resolution: `numpy.*` → all numpy submodules
- Dynamic imports: `["cv2.%s" % m for m in submodules]`
- Lazy loader detection: `lazy_loader.attach()`, `pydantic.__getattr__`
- Relative imports: `.submodule` resolved relative to package

**Sources:** [nuitka/plugins/standard/ImplicitImports.py:1-800]()

**AntiBloat Plugin**

Removes bloat by modifying source code to eliminate unwanted imports. Processes YAML `anti-bloat` sections with powerful code manipulation capabilities.

Capabilities:
- Plain text replacements: `'import pytest': ''`
- Regex replacements: Pattern-based code removal
- Function/class disabling: Make functions/classes un-callable/un-usable
- Auto-follow control: Prevent automatic recursion into modules
- Mode overrides: Allow specific packages when globally blocked

Configuration example:
```yaml
- module-name: 'matplotlib'
  anti-bloat:
    - description: 'remove pytest reference'
      no-auto-follow:
        'pytest': 'ignore'
      when: 'not use_pytest'
```

**Sources:** [nuitka/plugins/standard/AntiBloatPlugin.py:1-1100]()

Control tag system:
```python
# When user specifies --noinclude-pytest-mode=error
self.handled_modules["pytest"] = "error", "pytest"
# Sets control tag for YAML conditions
self.control_tags["use_pytest"] = False
```

**Sources:** [nuitka/plugins/standard/AntiBloatPlugin.py:43-260]()

**DllFiles Plugin**

Includes native libraries specified in YAML `dlls` sections using three methods:

| Method | YAML Key | Use Case |
|--------|----------|----------|
| By source paths | `from_sources` | Explicit DLL paths |
| By filename patterns | `from_filenames` | Match DLLs by prefix/suffix |
| By code execution | `by_code` | Dynamic DLL discovery |

Example configurations:
```yaml
# Pattern matching
- module-name: 'torch'
  dlls:
    - from_filenames:
        prefixes: ['libtorch_', 'torch_']
        relative_path: 'lib'

# Dynamic code execution  
- module-name: 'ansicon'
  dlls:
    - by_code:
        setup_code: 'import ansicon'
        filename_code: 'ansicon._get_dll_path()'
      when: 'win32'
```

**Sources:** [nuitka/plugins/standard/DllFilesPlugin.py:1-400](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:129-135]()

### Package-Specific Plugins

**Qt Bindings Plugins**

The Qt plugin family (`pyside2`, `pyside6`, `pyqt5`, `pyqt6`) shares common base class `NuitkaPluginQtBindingsPluginBase` with platform-specific handling:

```mermaid
graph TD
    QtBase["NuitkaPluginQtBindingsPluginBase"] --> PySide2["PySide2Plugin"]
    QtBase --> PySide6["PySide6Plugin"]
    QtBase --> PyQt5["PyQt5Plugin"]
    QtBase --> PyQt6["PyQt6Plugin"]
    
    QtBase --> QueryInfo["_getQtInformation()<br/>Runtime query for paths"]
    QtBase --> PluginSel["Qt Plugin Selection<br/>imageformats, platforms, etc."]
    QtBase --> WebEngine["QtWebEngine Support<br/>Resources, translations"]
    QtBase --> QmlSupport["QML Directory Handling"]
    
    QueryInfo --> LibPaths["library_paths<br/>plugin directories"]
    QueryInfo --> TransPath["translations_path"]
    QueryInfo --> DataPath["data_path"]
    
    PluginSel --> Sensible["Sensible defaults:<br/>imageformats, iconengines,<br/>platforms, styles"]
    PluginSel --> UserChoice["User --include-qt-plugins"]
```

**Sources:** [nuitka/plugins/standard/PySidePyQtPlugin.py:36-500]()

Qt plugin selection logic:
```python
# Get sensible default plugins
self.qt_plugins = OrderedSet([
    'imageformats', 'iconengines', 'platforms',
    'platformthemes', 'styles', 'tls'
])

# Add user-requested plugins
self.qt_plugins.update(self.include_qt_plugins)

# Remove excluded plugins
for exclude in self.noinclude_qt_plugins:
    self.qt_plugins.discard(exclude)
```

**Sources:** [nuitka/plugins/standard/PySidePyQtPlugin.py:76-116]()

**TkInter Plugin**

Handles Tcl/Tk library inclusion for `tkinter` support. Detects Tcl/Tk installation paths across platforms and injects environment variables before import:

```python
def createPreModuleLoadCode(self, module):
    if _isTkInterModule(module):
        code = r"""
import os
os.environ["TCL_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tcl")
os.environ["TK_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tk")
"""
        return code, "Set TCL environment for tkinter"
```

Platform-specific path detection:
- Windows: `sys.prefix/tcl/tcl8.6`
- Linux: `/usr/share/tcl8.6`, `/usr/lib/tcl8.6`
- macOS: Framework paths or Homebrew paths

**Sources:** [nuitka/plugins/standard/TkinterPlugin.py:100-260]()

**Multiprocessing Plugin**

Always enabled to fix multiprocessing in compiled code. Key workarounds:

1. **sys.executable patching**: Points to compiled binary instead of python.exe
2. **ForkingPickler registration**: Handles compiled methods
3. **__parents_main__ module**: Fake main module for spawn context

```python
# Injected before multiprocessing import
code = """
import sys, os
sys.executable = __nuitka_binary_exe  # or argv[0] in accelerated mode
sys._base_executable = sys.executable
"""
```

Fake module for spawn support:
```python
# __parents_main__ contains program source + freeze_support wrapper
source_code = read_main_module() + """
def __nuitka_freeze_support():
    import multiprocessing.spawn
    multiprocessing.spawn._fixup_main_from_path = lambda mod_name : None
    multiprocessing.spawn.spawn_main(*args, **kwds)
__nuitka_freeze_support()
"""
```

**Sources:** [nuitka/plugins/standard/MultiprocessingPlugin.py:26-164]()

## Custom Plugin Development

User plugins extend `NuitkaPluginBase` and are activated via `--user-plugin=/path/to/plugin.py`. The plugin file must define at least one `NuitkaPluginBase` subclass.

**Minimal Plugin Template**

```python
from nuitka.plugins.PluginBase import NuitkaPluginBase

class MyCustomPlugin(NuitkaPluginBase):
    plugin_name = "my-custom-plugin"  # Must be unique
    plugin_desc = "Custom plugin description"
    
    def getImplicitImports(self, module):
        """Add implicit imports for specific modules."""
        full_name = module.getFullName()
        
        if full_name == "mypackage":
            yield "mypackage.hidden_dependency"
    
    def onModuleSourceCode(self, module_name, source_filename, source_code):
        """Modify source code before compilation."""
        if module_name.asString() == "mypackage.module":
            # Replace problematic code
            source_code = source_code.replace(
                "import debug_tool",
                "# import debug_tool"
            )
        return source_code
    
    def considerDataFiles(self, module):
        """Include data files for module."""
        if module.getFullName() == "mypackage":
            yield self.makeIncludedDataFile(
                source_path="/path/to/config.json",
                dest_path="mypackage/config.json",
                reason="Required config file"
            )
```

**Sources:** [nuitka/plugins/PluginBase.py:445-470]()

### Common Plugin Patterns

**Pattern 1: Package Detection and Warning**

Create a detector to warn when plugin should be enabled:

```python
class MyPluginDetector(NuitkaPluginBase):
    detector_for = MyPlugin  # Point to actual plugin class
    
    def onModuleDiscovered(self, module):
        if module.getFullName() == "mypackage":
            self.warnUnusedPlugin("MyPackage usage detected")
```

**Sources:** [nuitka/plugins/Plugins.py:352-395]()

**Pattern 2: Runtime Information Queries**

Execute code at compile time to extract runtime info:

```python
def _getPackageInfo(self):
    info = self.queryRuntimeInformationMultiple(
        info_name="mypackage_info",
        setup_codes="import mypackage",
        values=(
            ("version", "mypackage.__version__"),
            ("data_dir", "mypackage.get_data_dir()"),
        )
    )
    return info.version, info.data_dir
```

**Sources:** [nuitka/plugins/PluginBase.py:1200-1350]()

**Pattern 3: Conditional Compilation Override**

Control how specific modules are compiled:

```python
def decideCompilation(self, module_name):
    # Keep certain modules as bytecode for monkey patching
    if module_name.hasNamespace("mypackage.patchable"):
        return "bytecode"
    # Force compilation of others
    elif module_name == "mypackage.core":
        return "compiled"
    # None means use default decision
    return None
```

**Sources:** [nuitka/plugins/standard/EventletPlugin.py:39-42]()

**Pattern 4: Pre/Post Load Code Injection**

```python
def createPreModuleLoadCode(self, module):
    if module.getFullName() == "mypackage":
        code = """
import os
os.environ['MYPACKAGE_MODE'] = 'compiled'
"""
        return code, "Set package environment"

def createPostModuleLoadCode(self, module):
    if module.getFullName() == "mypackage":
        code = """
import mypackage
mypackage.enable_compiled_mode()
"""
        return code, "Configure package for compiled execution"
```

**Sources:** [nuitka/plugins/PluginBase.py:611-679]()

### Plugin Utilities

**Module Location and Inspection**

```python
# Locate module file
module_filename = self.locateModule(ModuleName("package.module"))

# Check if module exists
if self.hasModule("optional_dependency"):
    yield "optional_dependency"

# Get package version
version_tuple = self.getPackageVersion("numpy")  # (1, 24, 3)

# Iterate package contents
for submodule in self.iterateModuleNames("package"):
    yield submodule
```

**Sources:** [nuitka/plugins/PluginBase.py:363-405]()

**Data File Inclusion**

```python
# Include single file
yield self.makeIncludedDataFile(
    source_path="/path/to/file.dat",
    dest_path="package/file.dat",
    reason="Package data"
)

# Include directory
yield self.makeIncludedDataDirectory(
    source_path="/path/to/data/",
    dest_path="package/data/",
    reason="Package resources",
    ignore_dirs=("tests", "__pycache__"),
    ignore_filenames=("*.pyc",)
)

# Include package metadata
yield self.makeIncludedPackageDataFiles(
    package_name="mypackage",
    dest_path="mypackage-metadata",
    reason="Package metadata for importlib.metadata"
)
```

**Sources:** [nuitka/plugins/PluginBase.py:1440-1680]()

**DLL/Executable Inclusion**

```python
# Include DLL
yield self.makeDllEntryPoint(
    source_path="/path/to/library.so",
    dest_path="package/library.so",
    module_name=full_name,
    reason="Native library dependency"
)

# Include executable
yield self.makeExeEntryPoint(
    source_path="/path/to/helper.exe",
    dest_path="package/helper.exe",
    module_name=full_name,
    reason="Helper executable"
)
```

**Sources:** [nuitka/plugins/PluginBase.py:1680-1750]()

## Plugin Coordination and Data Sharing

Plugins coordinate through several mechanisms:

**Control Tags System**

```mermaid
graph LR
    PluginInit["Plugin Initialization"] --> SetTags["getEvaluationConditionControlTags()"]
    SetTags --> GlobalTags["control_tags dict"]
    
    GlobalTags --> YamlEval["YAML Condition Evaluation"]
    GlobalTags --> OtherPlugins["Other Plugin Decisions"]
    
    Example1["AntiBloat: use_pytest = False"] --> GlobalTags
    Example2["Qt Plugin: use_pyside6 = True"] --> GlobalTags
    Example3["Custom: use_myfeature = True"] --> GlobalTags
```

**Sources:** [nuitka/plugins/PluginBase.py:122-159](), [nuitka/plugins/Plugins.py:145-158]()

Example: Qt plugin disables other GUI toolkit tags:
```python
if is_gui_toolkit_plugin:
    for binding_name in getGUIBindingNames():
        is_matching = binding_name.lower() == plugin_class.binding_name.lower()
        tag_name = "use_%s" % binding_name.lower()
        
        # Set True only for matching binding
        if is_matching:
            control_tags[tag_name] = True
        elif tag_name not in control_tags:
            control_tags[tag_name] = False
```

**Sources:** [nuitka/plugins/Plugins.py:144-156]()

**Module Registry Integration**

Plugins interact with the central module registry to track dependencies:

```python
# From Plugins.py considerImplicitImports
def _reportImplicitImports(plugin, module, implicit_imports):
    for full_name, module_filename in implicit_imports:
        imported_module = recurseTo(
            module_name=full_name,
            module_filename=module_filename,
            source_ref=module.getSourceReference(),
            reason="implicit import"
        )
        
        addUsedModule(
            module=imported_module,
            using_module=module,
            usage_tag="plugin:" + plugin.plugin_name,
            reason=decision_reason,
            source_ref=module.source_ref
        )
```

**Sources:** [nuitka/plugins/Plugins.py:500-545]()

**Trigger Module Management**

Pre-load and post-load code creates special modules tracked in global dictionaries:

```python
# From Plugins.py
pre_modules = {}  # module_name -> trigger_module
pre_modules_reasons = {}  # module_name -> [reasons]
post_modules = {}
post_modules_reasons = {}
fake_modules = {}  # module_name -> [(fake_module, plugin, reason)]
```

When a module with triggers is used, the trigger modules are automatically added as dependencies:

```python
# From Plugins.py considerImplicitImports
if full_name in pre_modules:
    addUsedModule(
        pre_modules[full_name],
        using_module=module,
        usage_tag="plugins",
        reason=" ".join(pre_modules_reasons[full_name])
    )
```

**Sources:** [nuitka/plugins/Plugins.py:77-83](), [nuitka/plugins/Plugins.py:598-627]()

---

**Primary Sources:**
- [nuitka/plugins/PluginBase.py:1-1800]()
- [nuitka/plugins/Plugins.py:1-1600]()
- [nuitka/plugins/YamlPluginBase.py:1-500]()
- [nuitka/plugins/standard/standard.nuitka-package.config.yml:1-300000]()
- [nuitka/plugins/standard/ImplicitImports.py:1-800]()
- [nuitka/plugins/standard/AntiBloatPlugin.py:1-1100]()
- [nuitka/plugins/standard/DllFilesPlugin.py:1-400]()
- [nuitka/plugins/standard/PySidePyQtPlugin.py:1-800]()
- [nuitka/plugins/standard/TkinterPlugin.py:1-370]()
- [nuitka/plugins/standard/MultiprocessingPlugin.py:1-200]()
- [misc/nuitka-package-config-schema.json:1-450]()

---

