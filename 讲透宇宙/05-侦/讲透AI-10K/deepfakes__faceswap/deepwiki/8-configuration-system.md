<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 8 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/lib/gpu_stats.rst](docs/full/lib/gpu_stats.rst)
- [docs/full/tests/tools.alignments.rst](docs/full/tests/tools.alignments.rst)
- [docs/sphinx_requirements.txt](docs/sphinx_requirements.txt)
- [lib/config.py](lib/config.py)
- [lib/gpu_stats/rocm.py](lib/gpu_stats/rocm.py)
- [lib/training/preview_cv.py](lib/training/preview_cv.py)
- [locales/plugins.extract._config.pot](locales/plugins.extract._config.pot)
- [plugins/convert/_config.py](plugins/convert/_config.py)
- [plugins/convert/color/_base.py](plugins/convert/color/_base.py)
- [plugins/convert/scaling/_base.py](plugins/convert/scaling/_base.py)
- [plugins/extract/_config.py](plugins/extract/_config.py)
- [plugins/train/trainer/original_defaults.py](plugins/train/trainer/original_defaults.py)
- [requirements/_requirements_base.txt](requirements/_requirements_base.txt)
- [requirements/requirements_apple_silicon.txt](requirements/requirements_apple_silicon.txt)
- [requirements/requirements_cpu.txt](requirements/requirements_cpu.txt)
- [requirements/requirements_directml.txt](requirements/requirements_directml.txt)
- [requirements/requirements_nvidia.txt](requirements/requirements_nvidia.txt)
- [requirements/requirements_rocm.txt](requirements/requirements_rocm.txt)

</details>



This document details the configuration system used throughout Faceswap. The configuration system provides a flexible, extensible mechanism for defining, storing, validating, and retrieving configuration options for all components of the application. The system manages both global settings and plugin-specific configuration through a unified interface.

For information about specific configuration options available in various tools, see [Command Line Interface](#5) and [Graphical User Interface](#6).

## Overview

The Faceswap configuration system is built around the `FaceswapConfig` class, which serves as a base class that handles:

- Loading and saving configuration files in INI format
- Type conversion and validation of configuration values
- Providing default values for configuration options
- Adding new configuration options as the system evolves
- Organizing configuration options into logical sections
- Presenting configuration options in the GUI with appropriate controls

## Configuration System Architecture

The configuration system is composed of several key components that work together to manage application settings:

```mermaid
classDiagram
    class FaceswapConfig {
        -configfile: str
        -config: ConfigParser
        -defaults: OrderedDict
        -section: str
        +set_defaults()
        +get(section, option)
        +add_section(title, info)
        +add_item(section, title, ...)
        +config_dict: dict
        -_handle_config()
        -_load_config()
        -_validate_config()
        -_save_config()
    }
    
    class ConfigSection {
        +helptext: str
        +items: OrderedDict
    }
    
    class ConfigItem {
        +default: Any
        +helptext: str
        +datatype: type
        +rounding: int
        +min_max: tuple
        +choices: list[str]
        +gui_radio: bool
        +fixed: bool
        +group: str
    }
    
    class ExtractConfig {
        +set_defaults()
        +set_globals()
    }
    
    class ConvertConfig {
        +set_defaults()
    }
    
    class PluginDefault {
        +_HELPTEXT: str
        +_DEFAULTS: dict
    }
    
    FaceswapConfig *-- ConfigSection : "contains"
    ConfigSection *-- ConfigItem : "contains"
    FaceswapConfig <|-- ExtractConfig : "inherits"
    FaceswapConfig <|-- ConvertConfig : "inherits"
    FaceswapConfig ..> PluginDefault : "imports"
```

Sources: [lib/config.py:79-634](), [plugins/extract/_config.py:17-141](), [plugins/convert/_config.py:12-18]()

## Configuration Files

Configuration files are stored in INI format, with each file corresponding to a major component of the system. The files are typically located in the `config` directory of the Faceswap installation.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        Extract["extract.ini"]
        Convert["convert.ini"]
        Train["train.ini"]
        Model["model.ini"]
    end
    
    subgraph "Configuration Classes"
        ExtractConf["ExtractConfig"]
        ConvertConf["ConvertConfig"]
        TrainConf["TrainConfig"]
        ModelConf["ModelConfig"]
    end
    
    Extract <--> ExtractConf
    Convert <--> ConvertConf
    Train <--> TrainConf
    Model <--> ModelConf
    
    subgraph "Plugins"
        ExtractPlugins["Extract Plugins"]
        ConvertPlugins["Convert Plugins"]
        TrainPlugins["Train Plugins"]
        ModelPlugins["Model Plugins"]
    end
    
    ExtractConf --> ExtractPlugins
    ConvertConf --> ConvertPlugins
    TrainConf --> TrainPlugins
    ModelConf --> ModelPlugins
```

Sources: [lib/config.py:265-290](), [lib/config.py:527-532](), [lib/config.py:620-633]()

### Configuration File Structure

A configuration file is structured in sections, with each section containing related configuration options. Comments provide helpful information about each option, including description, possible values, and defaults.

Example section from a configuration file:

```ini
# GLOBAL OPTIONS THAT APPLY TO ALL EXTRACTION PLUGINS
[global]
    # Enable the Tensorflow GPU `allow_growth` configuration option. This option prevents Tensorflow
    # from allocating all of the GPU VRAM at launch but can lead to higher VRAM fragmentation and
    # slower performance. Should only be enabled if you are having problems running extraction.
    #
    # Choose from: True, False
    # [Default: False]
    allow_growth = False
    
    # Filters out faces below this size. This is a multiplier of the minimum dimension of the frame
    # (i.e. 1280x720 = 720). If the original face extract box is smaller than the minimum dimension
    # times this multiplier, it is considered a false positive and discarded. Faces which are found
    # to be unusually smaller than the frame tend to be misaligned images, except in extreme
    # long-shots. These can be usually be safely discarded.
    #
    # Select a decimal number between 0.0 and 1.0
    # [Default: 0.07]
    aligner_min_scale = 0.07
```

Sources: [lib/config.py:489-520](), [lib/config.py:420-430](), [plugins/extract/_config.py:33-49]()

## Core Classes

### FaceswapConfig

The `FaceswapConfig` class is the foundation of the configuration system. It provides methods for defining, loading, validating, and accessing configuration options.

```python
class FaceswapConfig():
    def __init__(self, section, configfile=None):
        # Initialize configuration
        
    def set_defaults(self):
        # Define default configuration (implemented by subclasses)
        
    def add_section(self, title, info):
        # Add a new configuration section
        
    def add_item(self, section, title, datatype=str, default=None, info=None, ...):
        # Add a new configuration item
        
    def get(self, section, option):
        # Get a configuration value with the correct data type
        
    def save_config(self):
        # Save the configuration to file
```

Key methods:

- **set_defaults()**: Abstract method that must be implemented by subclasses to define default configuration options
- **add_section()**: Adds a section to the configuration with a title and help text
- **add_item()**: Adds a configuration item with metadata such as data type, default value, and help text
- **get()**: Retrieves a configuration value with the correct data type
- **save_config()**: Saves the current configuration to the file

Sources: [lib/config.py:79-634]()

### ConfigItem and ConfigSection

These dataclasses store metadata about configuration items and sections:

- **ConfigItem**: Stores information about a configuration option, including default value, data type, help text, and GUI-related metadata
- **ConfigSection**: Groups related configuration items and provides section-level help text

Sources: [lib/config.py:30-76]()

## Configuration Loading and Validation Process

The configuration system follows a specific process for loading and validating configuration:

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as FaceswapConfig
    participant File as Config File
    
    App->>Config: Initialize(section)
    Config->>Config: _get_config_file()
    Config->>Config: set_defaults()
    
    alt Plugin configuration
        Config->>Config: _defaults_from_plugin()
    end
    
    Config->>Config: _handle_config()
    
    alt Config file doesn't exist
        Config->>Config: _create_default()
        Config->>File: Write default config
    end
    
    Config->>File: Read config file
    File->>Config: Config data
    
    Config->>Config: _validate_config()
    
    alt Config needs updating
        Config->>Config: _add_new_config_items()
        Config->>File: Save updated config
    end
    
    Config->>Config: _check_config_choices()
    
    App->>Config: get(section, option)
    Config->>App: Return typed value
```

Sources: [lib/config.py:620-633](), [lib/config.py:406-417](), [lib/config.py:522-532](), [lib/config.py:202-235]()

## Plugin Configuration System

The configuration system supports plugin-specific configuration through a standardized mechanism:

```mermaid
flowchart TD
    A["FaceswapConfig._defaults_from_plugin()"] --> B["Scan plugin directory"]
    B --> C{"Find *_defaults.py files"}
    C -->|Yes| D["Import module"]
    D --> E["Extract _HELPTEXT and _DEFAULTS"]
    E --> F["Add section and items to config"]
    C -->|No| G["Skip directory"]
```

Plugins define their configuration using a standardized format:

```python
# In a plugin's original_defaults.py file
_HELPTEXT = "Original Trainer Options. WARNING: The defaults for augmentation will be fine for 99.9% of use cases."

_DEFAULTS = dict(
    preview_images=dict(
        default=14,
        info="Number of sample faces to display for each side in the preview when training.",
        datatype=int,
        rounding=2,
        min_max=(2, 16),
        group="evaluation"
    ),
    mask_opacity=dict(
        default=30,
        info="The opacity of the mask overlay in the training preview.",
        datatype=int,
        rounding=2,
        min_max=(0, 100),
        group="evaluation"
    ),
    # ...more options...
)
```

Sources: [lib/config.py:139-183](), [plugins/train/trainer/original_defaults.py:44-140]()

## Configuration Data Types and Validation

The configuration system supports several data types with validation:

| Data Type | Description | Validation Features |
|-----------|-------------|---------------------|
| `bool` | Boolean values (True/False) | Automatic conversion from string |
| `int` | Integer values | Min/max range, step size for GUI |
| `float` | Floating-point values | Min/max range, decimal precision for GUI |
| `str` | String values | Fixed choices option for drop-downs |
| `list` | List of values | Space or comma-separated in config file |

Each data type includes specific validation logic in the `get()` method:

```python
def get(self, section, option):
    datatype = self.defaults[section].items[option].datatype
    
    if datatype == bool:
        retval = self.config.getboolean(section, option)
    elif datatype == int:
        retval = self.config.getint(section, option)
    elif datatype == float:
        retval = self.config.getfloat(section, option)
    elif datatype == list:
        retval = self._parse_list(section, option)
    else:
        retval = self.config.get(section, option)
        
    if isinstance(retval, str) and retval.lower() == "none":
        retval = None
    return retval
```

Sources: [lib/config.py:202-235](), [lib/config.py:237-263](), [lib/config.py:534-596]()

## Working with Configurations in Code

To use the configuration system in code:

### Accessing Configuration

```python
# Get extract configuration
from plugins.extract._config import Config
config = Config(None)  # None means all sections

# Access all options as a dictionary
options = config.config_dict

# Get a specific option
value = config.get("global", "allow_growth")
```

### Creating Custom Configuration

```python
from lib.config import FaceswapConfig

class MyPluginConfig(FaceswapConfig):
    def set_defaults(self):
        # Define a new section
        self.add_section("my_plugin", "My plugin options")
        
        # Add configuration items
        self.add_item(
            section="my_plugin",
            title="option_name",
            datatype=bool,
            default=True,
            info="Description of my option"
        )
```

Sources: [plugins/extract/_config.py:17-141](), [plugins/convert/_config.py:12-18](), [plugins/convert/color/_base.py:26-36](), [plugins/convert/scaling/_base.py:26-38]()

## Backend-Specific Configuration

Faceswap supports various backends (NVIDIA/CUDA, DirectML, ROCm, Apple Silicon, CPU) with backend-specific requirements:

```mermaid
flowchart TD
    Setup["setup.py"] --> DetectBackend["Detect Backend"]
    
    DetectBackend --> NVIDIA["NVIDIA/CUDA"]
    DetectBackend --> DirectML["DirectML"]
    DetectBackend --> ROCm["AMD ROCm"]
    DetectBackend --> AppleSilicon["Apple Silicon"]
    DetectBackend --> CPU["CPU-only"]
    
    NVIDIA --> ReqNvidia["requirements_nvidia.txt"]
    DirectML --> ReqDirectML["requirements_directml.txt"]
    ROCm --> ReqROCm["requirements_rocm.txt"]
    AppleSilicon --> ReqApple["requirements_apple_silicon.txt"]
    CPU --> ReqCPU["requirements_cpu.txt"]
    
    BaseReq["_requirements_base.txt"] --> ReqNvidia
    BaseReq --> ReqDirectML
    BaseReq --> ReqROCm
    BaseReq --> ReqApple
    BaseReq --> ReqCPU
```

Sources: [requirements/_requirements_base.txt:1-14](), [requirements/requirements_nvidia.txt:1-6](), [requirements/requirements_directml.txt:1-5](), [requirements/requirements_rocm.txt:1-3](), [requirements/requirements_apple_silicon.txt:1-8](), [requirements/requirements_cpu.txt:1-3]()

## Localization Support

The configuration system provides localization support for configuration options and help text:

```python
# LOCALES
_LANG = gettext.translation("plugins.extract._config", localedir="locales", fallback=True)
_ = _LANG.gettext

# Using localization in configuration
self.add_section(section, _("Options that apply to all extraction plugins"))
```

Sources: [plugins/extract/_config.py:10-12](), [plugins/extract/_config.py:32](), [locales/plugins.extract._config.pot:1-118]()

## Conclusion

The Faceswap configuration system provides a robust and flexible framework for managing application and plugin settings. By centralizing configuration management, it ensures consistency across the application, simplifies validation, and makes it easy to extend the system with new configuration options as needed.

---

