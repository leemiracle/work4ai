<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msticpy · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/data_acquisition/TIProviders.rst](docs/source/data_acquisition/TIProviders.rst)
- [msticpy/common/pkg_config.py](msticpy/common/pkg_config.py)
- [msticpy/config/mp_config_control.py](msticpy/config/mp_config_control.py)
- [msticpy/config/mp_config_edit.py](msticpy/config/mp_config_edit.py)
- [msticpy/config/mp_config_file.py](msticpy/config/mp_config_file.py)
- [msticpy/context/tiproviders/__init__.py](msticpy/context/tiproviders/__init__.py)
- [msticpy/context/tiproviders/binaryedge.py](msticpy/context/tiproviders/binaryedge.py)
- [msticpy/resources/mpconfig_defaults.yaml](msticpy/resources/mpconfig_defaults.yaml)
- [tests/common/test_pkg_config.py](tests/common/test_pkg_config.py)
- [tests/config/test_mp_config.py](tests/config/test_mp_config.py)
- [tests/config/test_mp_config_edit.py](tests/config/test_mp_config_edit.py)
- [tests/context/test_tiproviders.py](tests/context/test_tiproviders.py)
- [tests/msticpyconfig-test.yaml](tests/msticpyconfig-test.yaml)
- [tests/testdata/msticpyconfig.yaml](tests/testdata/msticpyconfig.yaml)

</details>



The MSTICPy Configuration System manages settings for various components including data providers, threat intelligence services, authentication, and user defaults. This document explains how configuration is loaded, structured, and accessed programmatically.

For information about authentication specifically, see [Authentication](#6.1).

## Configuration Architecture

MSTICPy uses a hierarchical configuration approach where settings are loaded from multiple sources in a specific order of precedence.

```mermaid
graph TD
    subgraph "Configuration Files"
        DefaultConfig["Default Config\nmpconfig_defaults.yaml"] --> MergedConfig["Merged Configuration"]
        CustomConfig["User Custom Config\nmsticpyconfig.yaml"] --> MergedConfig
    end

    subgraph "Custom Config Sources"
        EnvVar["MSTICPYCONFIG\nEnvironment Variable"] --> CustomConfig
        CurrentDir["msticpyconfig.yaml\nin Current Directory"] --> CustomConfig
        HomeDir["~/.msticpy/msticpyconfig.yaml\nin Home Directory"] --> CustomConfig
    end

    subgraph "Configuration Access"
        MergedConfig --> ConfigFuncs["pkg_config Module"]
        ConfigFuncs --> GetConfig["get_config()"]
        ConfigFuncs --> SetConfig["set_config()"]
        ConfigFuncs --> RefreshConfig["refresh_config()"]
    end

    subgraph "Configuration Tools"
        MpConfigEdit["MpConfigEdit\nInteractive Editor"] --> CustomConfig
        MpConfigFile["MpConfigFile\nFile Operations"] --> CustomConfig
    end
```

Sources: [msticpy/common/pkg_config.py:295-346](), [msticpy/config/mp_config_file.py:1-504](), [msticpy/config/mp_config_edit.py:1-195]()

The configuration system loads settings in this order of precedence:
1. Default settings from the package's `mpconfig_defaults.yaml`
2. User-defined settings from:
   - File specified in the `MSTICPYCONFIG` environment variable
   - `msticpyconfig.yaml` in the current directory
   - `msticpyconfig.yaml` in the user's home directory (~/.msticpy/)

The custom settings override the default settings when merged.

## Configuration File Structure

The configuration file uses YAML format with several main sections:

```mermaid
classDiagram
    class MSTICPyConfig {
        AzureSentinel
        Azure
        QueryDefinitions
        TIProviders
        OtherProviders
        DataProviders
        msticpy
        KeyVault
        UserDefaults
    }

    class AzureSentinel {
        Workspaces: dict
    }

    class Workspace {
        WorkspaceName: str
        WorkspaceId: UUID
        TenantId: UUID
        SubscriptionId: UUID
        ResourceGroup: str
    }

    class TIProviders {
        Provider1: ProviderSettings
        Provider2: ProviderSettings
        ...
    }

    class ProviderSettings {
        Args: dict
        Primary: bool
        Provider: str
    }

    class DataProviders {
        Provider1: ProviderArgs
        Provider2: ProviderArgs
        ...
    }

    class ProviderArgs {
        Args: dict
    }

    MSTICPyConfig --> AzureSentinel
    AzureSentinel --> Workspace
    MSTICPyConfig --> TIProviders
    TIProviders --> ProviderSettings
    MSTICPyConfig --> DataProviders
    DataProviders --> ProviderArgs
```

Sources: [msticpy/resources/mpconfig_defaults.yaml:1-265]()

### Key Configuration Sections

#### AzureSentinel / MSSentinel
Contains workspace settings for Azure Sentinel, including workspace ID, tenant ID, subscription ID, and resource group.

Example:
```yaml
AzureSentinel:
  Workspaces:
    Default:
      WorkspaceId: "52b1ab41-869e-4138-9e40-2a4457f09bf3"
      TenantId: "72f988bf-86f1-41af-91ab-2d7cd011db49"
      SubscriptionId: "cd928da3-dcde-42a3-aad7-d2a1268c2f48"
      ResourceGroup: "myResourceGroup"
      WorkspaceName: "myWorkspace"
```

#### TIProviders
Configuration for threat intelligence providers such as VirusTotal, OTX, XForce, etc.

Example:
```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey: "your-api-key-here"
    Primary: True
    Provider: "VirusTotal"
```

#### DataProviders
Configuration for data acquisition providers like Splunk, Microsoft Defender, etc.

Example:
```yaml
DataProviders:
  Splunk:
    Args:
      host: "splunk.example.com"
      username: "myusername"
      password: 
        EnvironmentVar: "SPLUNK_PASSWORD"
```

#### QueryDefinitions
Paths to query definition files.

Example:
```yaml
QueryDefinitions:
  Default:
    - "queries"
  Custom:
    - "/path/to/custom/queries"
```

#### UserDefaults
Settings for automatically loading components like TILookup, GeoIpLookup, etc.

## Managing Configuration

### Interactive Configuration Editor

MSTICPy provides an interactive configuration editor (`MpConfigEdit`) that can be used in Jupyter notebooks:

```python
import msticpy as mp
config_editor = mp.MpConfigEdit()
config_editor
```

This displays a tabbed interface for editing different sections of the configuration.

The editor allows you to:
- Edit existing settings
- Add new settings
- Import settings from a Sentinel portal URL
- Validate configurations
- Save configurations

### File-based Configuration Management

The `MpConfigFile` class provides methods for file-based configuration management:

```python
from msticpy.config.mp_config_file import MpConfigFile

# Load configuration
mp_config = MpConfigFile()
mp_config.load_from_file("path/to/msticpyconfig.yaml")

# View settings
mp_config.view_settings()

# Validate settings
mp_config.validate_settings()

# Save settings
mp_config.save_to_file("path/to/msticpyconfig.yaml")
```

Sources: [msticpy/config/mp_config_file.py:59-195](), [msticpy/config/mp_config_edit.py:32-195]()

## Accessing Configuration Programmatically

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PkgConfig as "pkg_config Module"
    participant Settings as "Configuration Store"
    
    User->>PkgConfig: get_config("path.to.setting")
    PkgConfig->>Settings: Retrieve setting
    Settings-->>PkgConfig: Return value
    PkgConfig-->>User: Return setting value
    
    User->>PkgConfig: set_config("path.to.setting", value)
    PkgConfig->>Settings: Update setting
    Settings-->>PkgConfig: Confirm update
    PkgConfig-->>User: Return updated value
    
    User->>PkgConfig: refresh_config()
    PkgConfig->>Settings: Reload from files
    Settings-->>PkgConfig: Configuration reloaded
    PkgConfig-->>User: Complete
```

Sources: [msticpy/common/pkg_config.py:101-146](), [msticpy/common/pkg_config.py:173-226]()

### Getting Configuration Values

Use the `get_config` function to retrieve configuration values:

```python
from msticpy.common.pkg_config import get_config

# Get a specific setting
workspace_id = get_config("AzureSentinel.Workspaces.Default.WorkspaceId")

# Get a section of the configuration
ti_providers = get_config("TIProviders")

# Provide a default value if the setting doesn't exist
api_key = get_config("TIProviders.VirusTotal.Args.AuthKey", default="default-key")
```

### Setting Configuration Values

Use the `set_config` function to update configuration values:

```python
from msticpy.common.pkg_config import set_config

# Set a specific setting
set_config("AzureSentinel.Workspaces.Default.WorkspaceId", "new-workspace-id")

# Create a path that doesn't exist
set_config("NewSection.SubSection.Value", "new-value", create_path=True)
```

### Refreshing Configuration

Use the `refresh_config` function to reload the configuration from files:

```python
from msticpy.common.pkg_config import refresh_config

# Reload the configuration
refresh_config()
```

Sources: [msticpy/common/pkg_config.py:101-146](), [msticpy/common/pkg_config.py:173-226]()

## Secure Credential Storage

MSTICPy provides several options for storing sensitive credentials securely:

### 1. Plain Text (not recommended for production)

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey: "your-api-key-here" # Not recommended for sensitive keys
```

### 2. Environment Variables

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey:
        EnvironmentVar: "VIRUSTOTAL_API_KEY"
```

### 3. Azure Key Vault

```yaml
TIProviders:
  VirusTotal:
    Args:
      AuthKey:
        KeyVault: "virustotal-api-key"
```

For Key Vault usage, you must also configure the Key Vault section:

```yaml
KeyVault:
  TenantId: "your-tenant-id"
  SubscriptionId: "your-subscription-id"
  ResourceGroup: "your-resource-group"
  VaultName: "your-keyvault-name"
  UseKeyring: true  # Cache secrets locally
```

Sources: [msticpy/resources/mpconfig_defaults.yaml:31-42](), [msticpy/resources/mpconfig_defaults.yaml:233-241]()

## Configuration Validation

MSTICPy includes functionality to validate your configuration:

```python
from msticpy.common.pkg_config import validate_config

# Validate the current configuration
errors, warnings = validate_config()
```

The validation checks for:
- Required settings that are missing
- Invalid UUIDs for workspace and tenant IDs
- Missing environment variables
- Invalid provider configurations

Sources: [msticpy/common/pkg_config.py:428-646]()

## Default Configuration Definitions

The default configuration definition file (`mpconfig_defaults.yaml`) defines the structure, types, and requirements for all configuration settings. It includes:

- Type definitions (string, boolean, integer, enum, multi-select enum)
- Required/optional flags
- Default values
- Format validators (e.g., UUID format)
- Options for list selections

This file serves as both documentation and validation for the configuration system.

Sources: [msticpy/resources/mpconfig_defaults.yaml:1-265]()

---

