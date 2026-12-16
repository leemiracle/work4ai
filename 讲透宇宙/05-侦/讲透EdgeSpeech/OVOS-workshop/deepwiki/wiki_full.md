# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [downstream_report.txt](downstream_report.txt)
- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [setup.py](setup.py)

</details>



The `ovos-workshop` framework is the foundational Python package for building skills and applications within the OpenVoiceOS ecosystem. It provides base classes, specialized skill types, intent processing systems, media frameworks, and resource management utilities that enable developers to create voice-enabled applications that integrate seamlessly with the OVOS platform.

This document covers the core architecture and components of `ovos-workshop`. For detailed information about specific skill types, see [Specialized Skill Types](#3). For intent processing implementation details, see [Intent Processing System](#5). For media and playback functionality, see [Media and Playback Framework](#4).

## Framework Architecture

The `ovos-workshop` framework is structured around a hierarchical skill system where all functionality extends from the base `OVOSSkill` class. The framework provides specialized skill types for different use cases, a comprehensive intent processing system, and integration with the OVOS message bus for inter-component communication.

```mermaid
graph TB
    subgraph "Core Framework"
        OVOSSkill["OVOSSkill"]
        OVOSAbstractApplication["OVOSAbstractApplication"]
        SkillLoader["SkillLoader"]
        SkillContainer["SkillContainer"]
    end
    
    subgraph "Specialized Skills"
        FallbackSkill["FallbackSkill"]
        CommonQuerySkill["CommonQuerySkill"]
        OVOSCommonPlaybackSkill["OVOSCommonPlaybackSkill"]
        OVOSGameSkill["OVOSGameSkill"]
        IdleDisplaySkill["IdleDisplaySkill"]
        UniversalSkill["UniversalSkill"]
    end
    
    subgraph "Intent Processing"
        IntentServiceInterface["IntentServiceInterface"]
        IntentBuilder["IntentBuilder"]
        BaseIntentEngine["BaseIntentEngine"]
    end
    
    subgraph "Resource Management"
        SkillResources["SkillResources"]
        SkillSettings["SkillSettings"]
        FileSystemAccess["FileSystemAccess"]
    end
    
    subgraph "Media Framework"
        MediaEntry["MediaEntry"]
        Playlist["Playlist"]
        OCPPipeline["OCP Pipeline"]
    end
    
    OVOSSkill --> FallbackSkill
    OVOSSkill --> CommonQuerySkill
    OVOSSkill --> OVOSCommonPlaybackSkill
    OVOSSkill --> OVOSGameSkill
    OVOSSkill --> IdleDisplaySkill
    OVOSSkill --> UniversalSkill
    OVOSSkill --> OVOSAbstractApplication
    
    SkillLoader --> SkillContainer
    SkillContainer --> OVOSSkill
    
    OVOSSkill --> IntentServiceInterface
    OVOSSkill --> SkillResources
    OVOSSkill --> SkillSettings
    
    OVOSCommonPlaybackSkill --> MediaEntry
    OVOSCommonPlaybackSkill --> Playlist
    OVOSGameSkill --> OCPPipeline
```

Sources: [ovos_workshop/skills/__init__.py:1-7](), [setup.py:61-63]()

## Package Structure and Code Organization

The `ovos-workshop` package is organized into several key modules that provide distinct functionality areas. The main package structure reflects the separation of concerns between core skill functionality, specialized skill types, and supporting utilities.

```mermaid
graph LR
    subgraph "ovos_workshop Package"
        skills["skills/"]
        decorators["decorators/"]
        version["version.py"]
        skill_launcher["skill_launcher.py"]
    end
    
    subgraph "skills Module"
        ovos_skill["ovos.py - OVOSSkill"]
        fallback["fallback.py - FallbackSkill"]
        common_query["common_query_skill.py - CommonQuerySkill"]
        common_play["common_play.py - OVOSCommonPlaybackSkill"]
        idle_display["idle_display_skill.py - IdleDisplaySkill"]
        game_skill["game.py - OVOSGameSkill"]
        universal["universal.py - UniversalSkill"]
        app["app.py - OVOSAbstractApplication"]
    end
    
    subgraph "decorators Module"
        ocp_decorators["ocp.py - OCP Decorators"]
        layers["layers.py - IntentLayers"]
        api_decorators["api.py - API Decorators"]
    end
    
    skills --> ovos_skill
    skills --> fallback
    skills --> common_query
    skills --> common_play
    skills --> idle_display
    skills --> game_skill
    skills --> universal
    skills --> app
    
    decorators --> ocp_decorators
    decorators --> layers
    decorators --> api_decorators
```

The package is distributed with a console script entry point `ovos-skill-launcher` that provides a standardized way to launch skills as standalone applications.

Sources: [setup.py:61-63](), [setup.py:77-81](), [ovos_workshop/skills/__init__.py:1-7]()

## Ecosystem Dependencies and Distribution

The `ovos-workshop` framework serves as a foundational dependency for the broader OpenVoiceOS ecosystem. It provides the base functionality that skills, plugins, and core services depend on for consistent behavior and integration.

| Component Type | Examples | Dependency Relationship |
|----------------|----------|------------------------|
| Core Services | `ovos-core`, `ovos-adapt-parser`, `ovos-padatious` | Depend on `ovos-workshop` |
| Pipeline Plugins | `ovos-common-query-pipeline-plugin`, `ovos-ocp-pipeline-plugin` | Require `ovos-workshop>=0.1.7` |
| Skills | Weather, Wikipedia, News, Media skills | Require various `ovos-workshop` versions |
| Applications | Skill launchers, diagnostics tools | Use `ovos-workshop` base classes |

```mermaid
graph TB
    subgraph "Foundation Layer"
        ovos_workshop["ovos-workshop"]
    end
    
    subgraph "Core Services Layer"
        ovos_core["ovos-core"]
        ovos_adapt["ovos-adapt-parser"]
        ovos_padatious["ovos-padatious"]
        common_query_plugin["ovos-common-query-pipeline-plugin"]
        ocp_plugin["ovos-ocp-pipeline-plugin"]
    end
    
    subgraph "Skills Layer"
        weather_skill["ovos-skill-weather"]
        wikipedia_skill["ovos-skill-wikipedia"]
        media_skills["Media Skills"]
        info_skills["Information Skills"]
        system_skills["System Skills"]
    end
    
    subgraph "Applications Layer"
        phal_plugins["PHAL Plugins"]
        custom_apps["Custom Applications"]
    end
    
    ovos_workshop --> ovos_core
    ovos_workshop --> ovos_adapt
    ovos_workshop --> ovos_padatious
    ovos_workshop --> common_query_plugin
    ovos_workshop --> ocp_plugin
    
    ovos_core --> weather_skill
    ovos_core --> wikipedia_skill
    ovos_workshop --> media_skills
    ovos_workshop --> info_skills
    ovos_workshop --> system_skills
    
    ovos_workshop --> phal_plugins
    ovos_workshop --> custom_apps
```

The framework uses semantic versioning with alpha release support and maintains backward compatibility requirements across the `3.x` version series as evidenced by the downstream dependency constraints.

Sources: [downstream_report.txt:1-50](), [setup.py:8-30]()

## Core Skill Framework Components

The heart of `ovos-workshop` is the `OVOSSkill` base class which provides the foundation for all skill types. Skills are loaded and managed through the `SkillLoader` and `SkillContainer` systems, which handle the complete lifecycle from initialization to shutdown.

```mermaid
graph TD
    subgraph "Skill Lifecycle Management"
        SkillLoader["SkillLoader"]
        SkillContainer["SkillContainer"]
        PluginSkillLoader["PluginSkillLoader"]
    end
    
    subgraph "Base Skill Implementation"
        OVOSSkill["OVOSSkill"]
        IntentServiceInterface["IntentServiceInterface"]
        SkillResources["SkillResources"]
        SkillSettings["SkillSettings"]
    end
    
    subgraph "Message Bus Integration"
        MessageBusClient["MessageBusClient"]
        EventHandlers["Event Handlers"]
        IntentHandlers["Intent Handlers"]
    end
    
    subgraph "Resource Loading"
        DialogFiles["Dialog Files"]
        VocabFiles["Vocab Files"]
        IntentFiles["Intent Files"]
        SettingsFiles["Settings Files"]
    end
    
    SkillLoader --> SkillContainer
    PluginSkillLoader --> SkillContainer
    SkillContainer --> OVOSSkill
    
    OVOSSkill --> IntentServiceInterface
    OVOSSkill --> SkillResources
    OVOSSkill --> SkillSettings
    OVOSSkill --> MessageBusClient
    
    IntentServiceInterface --> EventHandlers
    IntentServiceInterface --> IntentHandlers
    
    SkillResources --> DialogFiles
    SkillResources --> VocabFiles
    SkillResources --> IntentFiles
    SkillSettings --> SettingsFiles
```

For detailed implementation of the skill lifecycle system, see [Skill Lifecycle and Loading](#2.2). For comprehensive documentation of the `OVOSSkill` base class functionality, see [OVOSSkill Base Class](#2.1).

Sources: [ovos_workshop/skills/__init__.py:2](), [setup.py:74-75]()

## Specialized Skill Types Overview

The framework provides several specialized skill types that extend `OVOSSkill` with domain-specific functionality. Each specialized type addresses common patterns in voice application development:

| Skill Type | Primary Use Case | Key Features |
|------------|------------------|--------------|
| `FallbackSkill` | Handle unmatched utterances | Priority-based fallback chain |
| `CommonQuerySkill` | Answer questions | Query processing and ranking |
| `OVOSCommonPlaybackSkill` | Media playback | OCP integration, media search |
| `IdleDisplaySkill` | Home screens | Display management, idle state handling |
| `OVOSGameSkill` | Interactive games | Game state, OCP integration |
| `UniversalSkill` | Multi-language support | Auto-translation capabilities |

```mermaid
graph LR
    subgraph "Question Answering"
        CommonQuerySkill["CommonQuerySkill"]
        query_pipeline["Query Pipeline"]
        answer_ranking["Answer Ranking"]
    end
    
    subgraph "Media & Entertainment"
        OVOSCommonPlaybackSkill["OVOSCommonPlaybackSkill"]
        OVOSGameSkill["OVOSGameSkill"]
        ocp_integration["OCP Integration"]
        media_search["Media Search"]
    end
    
    subgraph "System Integration"
        FallbackSkill["FallbackSkill"]
        IdleDisplaySkill["IdleDisplaySkill"]
        fallback_chain["Fallback Chain"]
        homescreen_manager["Homescreen Manager"]
    end
    
    subgraph "Internationalization"
        UniversalSkill["UniversalSkill"]
        translation_layer["Translation Layer"]
        multi_language["Multi-language Support"]
    end
    
    CommonQuerySkill --> query_pipeline
    CommonQuerySkill --> answer_ranking
    
    OVOSCommonPlaybackSkill --> ocp_integration
    OVOSGameSkill --> ocp_integration
    ocp_integration --> media_search
    
    FallbackSkill --> fallback_chain
    IdleDisplaySkill --> homescreen_manager
    
    UniversalSkill --> translation_layer
    UniversalSkill --> multi_language
```

For complete documentation of each specialized skill type, see [Specialized Skill Types](#3).

Sources: [ovos_workshop/skills/__init__.py:3-6](), [ovos_workshop/skills/idle_display_skill.py:21-38]()

---

# Page: Package Structure and Distribution

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This document details the package organization, versioning system, and distribution mechanism for the `ovos-workshop` framework. It covers how the codebase is structured into Python packages, how versions are managed, and how the package is built and distributed to PyPI.

For information about how this package fits into the broader OVOS ecosystem, see [Ecosystem and Dependencies](#1.2).

## Package Organization

The `ovos-workshop` package is organized into three main Python packages as defined in the distribution configuration:

```mermaid
graph TD
    root["ovos_workshop/"] --> skills["ovos_workshop.skills/"]
    root --> decorators["ovos_workshop.decorators/"]
    root --> version["version.py"]
    root --> main_modules["Core Framework Modules"]
    
    skills --> skill_types["Skill Type Classes"]
    decorators --> intent_decorators["Intent Decorators"]
    decorators --> ocp_decorators["OCP Decorators"]
    
    main_modules --> ovos_skill["OVOSSkill"]
    main_modules --> applications["OVOSAbstractApplication"] 
    main_modules --> resource_mgmt["Resource Management"]
    main_modules --> intent_service["IntentServiceInterface"]
```

**Sources:** [setup.py:61-63]()

The package structure includes:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `ovos_workshop` | Core framework classes and utilities | Base skill classes, applications, intent processing |
| `ovos_workshop.skills` | Specialized skill type implementations | `FallbackSkill`, `CommonQuerySkill`, `OVOSCommonPlaybackSkill` |
| `ovos_workshop.decorators` | Decorator systems for skills | Intent decorators, OCP decorators, API decorators |

## Version Management System

The package uses a centralized version management system that reads version components from a dedicated version file:

```mermaid
graph LR
    version_file["ovos_workshop/version.py"] --> get_version["get_version()"]
    get_version --> major["VERSION_MAJOR"]
    get_version --> minor["VERSION_MINOR"] 
    get_version --> build["VERSION_BUILD"]
    get_version --> alpha["VERSION_ALPHA"]
    
    major --> version_string["x.y.z or x.y.za#"]
    minor --> version_string
    build --> version_string
    alpha --> version_string
    
    version_string --> setup_py["setup.py version"]
```

**Sources:** [setup.py:8-30]()

The version parsing logic in `get_version()` function:

- Reads version components from `ovos_workshop/version.py`
- Constructs version string in format `{major}.{minor}.{build}`
- Appends alpha suffix `a{alpha}` if alpha version > 0
- Stops parsing at `# END_VERSION_BLOCK` marker

## Distribution Configuration

The package distribution is configured through `setup.py` with the following key settings:

```mermaid
graph TD
    setup_py["setup.py"] --> package_config["Package Configuration"]
    setup_py --> dependencies["Dependencies"]
    setup_py --> entry_points["Entry Points"]
    setup_py --> metadata["Package Metadata"]
    
    package_config --> packages["Three Main Packages"]
    package_config --> package_data["All Package Files"]
    
    dependencies --> base_reqs["Base Requirements"]
    dependencies --> ocp_extra["OCP Extras"]
    
    entry_points --> console_script["ovos-skill-launcher"]
    
    metadata --> name["ovos_workshop"]
    metadata --> description["Framework Description"]
    metadata --> license["Apache 2.0"]
    metadata --> author["jarbasAi"]
```

**Sources:** [setup.py:58-82]()

### Package Data Inclusion

The distribution includes all files within the `ovos_workshop` directory through the `package_files()` function, which recursively walks the directory structure and includes all discovered files.

**Sources:** [setup.py:33-38](), [setup.py:68]()

## Dependencies Structure

The package implements a flexible dependency management system with base requirements and optional extras:

```mermaid
graph TD
    requirements_dir["requirements/"] --> base_req["requirements.txt"]
    requirements_dir --> ocp_req["ocp.txt"]
    
    base_req --> install_requires["install_requires"]
    ocp_req --> extras_require["extras_require['ocp']"]
    
    env_var["MYCROFT_LOOSE_REQUIREMENTS"] --> loose_reqs["Loose Version Constraints"]
    loose_reqs --> version_transform["== becomes >=, ~= becomes >="]
    
    install_requires --> core_functionality["Core Framework Features"]
    extras_require --> ocp_features["OCP Media Framework"]
```

**Sources:** [setup.py:41-49](), [setup.py:64-67]()

The dependency loading mechanism:
- Filters out comments and empty lines
- Supports loose requirements mode via environment variable
- Converts exact version pins to minimum version constraints when in loose mode

## Build and Packaging Process

The package build process includes specific file inclusion patterns defined in the manifest:

```mermaid
graph LR
    manifest["MANIFEST.in"] --> recursive_include["Recursive Includes"]
    recursive_include --> workshop_files["ovos_workshop/ *"]
    recursive_include --> req_files["requirements/ *"]
    
    manifest --> direct_include["Direct Includes"]  
    direct_include --> changelog["CHANGELOG.md"]
    direct_include --> license_file["LICENSE"]
    
    workshop_files --> package_data["Package Data"]
    req_files --> package_data
    changelog --> distribution["Distribution Archive"]
    license_file --> distribution
```

**Sources:** [MANIFEST.in:1-4]()

This ensures that all source files, requirements, documentation, and license information are included in the distributed package.

## Entry Points

The package provides a console script entry point for skill execution:

| Entry Point | Command | Function |
|-------------|---------|----------|
| `ovos-skill-launcher` | Console script | `ovos_workshop.skill_launcher:_launch_script` |

**Sources:** [setup.py:77-81]()

This entry point enables direct execution of skills from the command line and is used by the OVOS skill management system.

## Distribution Metadata

The package includes comprehensive metadata for PyPI distribution:

```mermaid
graph TD
    metadata["Package Metadata"] --> identification["Identification"]
    metadata --> documentation["Documentation"]
    metadata --> licensing["Licensing"]
    
    identification --> name["ovos_workshop"]
    identification --> author["jarbasAi"]
    identification --> email["jarbasai@mailfence.com"]
    
    documentation --> description["Short Description"]
    documentation --> long_description["README.md Content"]
    documentation --> content_type["text/markdown"]
    
    licensing --> license["apache-2.0"]
    licensing --> url["GitHub Repository"]
```

**Sources:** [setup.py:52-76]()

The long description is automatically generated from the `README.md` file to provide comprehensive package documentation on PyPI.

---

# Page: Ecosystem and Dependencies

# Ecosystem and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [downstream_report.txt](downstream_report.txt)

</details>



## Purpose and Scope

This document describes how `ovos-workshop` functions as the foundational framework within the OpenVoiceOS ecosystem and details its relationship with upstream dependencies and downstream consumers. It covers the package's role as a core dependency for skills and plugins, its integration with OVOS core services, and the distribution model that enables the broader skill ecosystem.

For information about the internal package structure and distribution mechanics, see [Package Structure and Distribution](#1.1). For details about the core skill framework architecture, see [Core Skill Framework](#2).

## Core Position in OVOS Ecosystem

The `ovos-workshop` package serves as the primary foundation for the OpenVoiceOS skill ecosystem. It provides the base classes, frameworks, and interfaces that enable skill development and integration with the broader OVOS platform.

### OVOS Ecosystem Architecture

```mermaid
graph TB
    subgraph "Platform Core"
        CORE["ovos-core"]
        MB["MessageBusClient"]
        GUI["GUI Services"]
    end
    
    subgraph "Workshop Framework"
        WORKSHOP["ovos-workshop"]
        OSKILL["OVOSSkill"]
        OAPP["OVOSAbstractApplication"]
        ISI["IntentServiceInterface"]
    end
    
    subgraph "Intent Processing Pipeline"
        ADAPT["ovos-adapt-parser"] 
        PADA["ovos-padatious"]
        CQP["ovos-common-query-pipeline-plugin"]
        OCPP["ovos-ocp-pipeline-plugin"]
    end
    
    subgraph "Skill Ecosystem"
        MEDIA["Media Skills"]
        INFO["Information Skills"] 
        UTILITY["Utility Skills"]
        SYSTEM["System Skills"]
        GAMES["Game Skills"]
    end
    
    subgraph "Plugin Framework"
        PHAL["PHAL Plugins"]
        OCP["OCP Plugins"]
        PIPELINE["Pipeline Plugins"]
    end
    
    CORE --> WORKSHOP
    WORKSHOP --> OSKILL
    WORKSHOP --> OAPP
    WORKSHOP --> ISI
    
    WORKSHOP --> ADAPT
    WORKSHOP --> PADA
    WORKSHOP --> CQP
    WORKSHOP --> OCPP
    
    OSKILL --> MEDIA
    OSKILL --> INFO
    OSKILL --> UTILITY
    OSKILL --> SYSTEM
    OSKILL --> GAMES
    
    WORKSHOP --> PHAL
    WORKSHOP --> OCP
    WORKSHOP --> PIPELINE
    
    CORE --> MB
    CORE --> GUI
    MB --> WORKSHOP
    GUI --> WORKSHOP
```

Sources: [downstream_report.txt:1-50]()

## Upstream Dependencies

The `ovos-workshop` package has minimal direct upstream dependencies, focusing on maintaining a lightweight foundation while providing comprehensive functionality through optional integrations.

### Core Dependency Relationship

```mermaid
graph TD
    subgraph "External Dependencies"
        REQUESTS["requests"]
        LINGUA["lingua-franca"]
        DATEUTIL["python-dateutil"]
        MYCROFT["mycroft-messagebus-client"]
    end
    
    subgraph "OVOS Workshop Core"
        WORKSHOP["ovos-workshop"]
        BASE["BaseSkill Classes"]
        RESOURCES["SkillResources"]
        DECORATORS["Decorator System"]
    end
    
    subgraph "Optional Integrations"
        OVOSCORE["ovos-core (runtime)"]
        OVOSBUS["ovos-bus-client (runtime)"]
        OVOSGUI["ovos-gui (runtime)"]
    end
    
    REQUESTS --> WORKSHOP
    LINGUA --> WORKSHOP
    DATEUTIL --> WORKSHOP
    MYCROFT --> WORKSHOP
    
    WORKSHOP --> BASE
    WORKSHOP --> RESOURCES
    WORKSHOP --> DECORATORS
    
    OVOSCORE -.-> WORKSHOP
    OVOSBUS -.-> WORKSHOP
    OVOSGUI -.-> WORKSHOP
```

The `ovos-workshop` package is designed to be runtime-agnostic, allowing skills to be developed independently of specific OVOS core versions while maintaining compatibility with the broader ecosystem.

Sources: [downstream_report.txt:46]()

## Downstream Consumers

The ecosystem analysis reveals a comprehensive set of downstream consumers that depend on `ovos-workshop` as their foundational framework.

### Skill Category Distribution

| Category | Example Skills | Version Constraints |
|----------|----------------|-------------------|
| **Information Skills** | `ovos-skill-wikipedia`, `ovos-skill-wordnet`, `ovos-skill-news` | `>=3.4.0a1,<4.0.0` |
| **Media Skills** | `ovos-skill-youtube-music`, `ovos-skill-somafm`, `ovos-skill-local-media` | `>=0.0.16,<4.0.0` |
| **Utility Skills** | `ovos-skill-weather`, `ovos-skill-date-time`, `ovos-skill-volume` | `>=0.0.15,<4.0.0` |
| **System Skills** | `ovos-skill-diagnostics`, `ovos-skill-application-launcher`, `ovos-skill-cmd` | `>=0.0.12,<4.0.0` |
| **Entertainment Skills** | `ovos-skill-laugh`, `ovos-skill-icanhazdadjokes`, `ovos-skill-randomness` | Various |

### Core Pipeline Components

```mermaid
graph LR
    subgraph "Workshop Foundation"
        WORKSHOP["ovos-workshop"]
        ISI["IntentServiceInterface"]
        OSKILL["OVOSSkill"]
    end
    
    subgraph "Pipeline Plugins"
        ADAPT["ovos-adapt-parser"]
        PADA["ovos-padatious"] 
        CQP["ovos-common-query-pipeline-plugin"]
        OCPP["ovos-ocp-pipeline-plugin"]
        M2V["ovos-m2v-pipeline"]
        OLLAMA["ovos-ollama-intent-pipeline-plugin"]
    end
    
    subgraph "Core Integration"
        CORE["ovos-core"]
        PLATFORM["Platform Services"]
    end
    
    WORKSHOP --> ADAPT
    WORKSHOP --> PADA
    WORKSHOP --> CQP
    WORKSHOP --> OCPP
    WORKSHOP --> M2V
    WORKSHOP --> OLLAMA
    
    ADAPT --> CORE
    CQP --> CORE
    OCPP --> CORE
    CORE --> PLATFORM
    
    ISI --> ADAPT
    ISI --> PADA
    OSKILL --> CQP
    OSKILL --> OCPP
```

Sources: [downstream_report.txt:7-8](), [downstream_report.txt:31-32](), [downstream_report.txt:39-40](), [downstream_report.txt:44-46]()

## Dependency Version Management

The downstream ecosystem demonstrates a clear version management strategy that balances stability with innovation.

### Version Constraint Patterns

```mermaid
graph TB
    subgraph "Workshop Versions"
        V340["ovos-workshop==3.4.0"]
        V33X["v3.3.x series"]
        V24X["v2.4.x series"] 
        V00X["v0.0.x series"]
    end
    
    subgraph "Modern Skills (3.4+)"
        WIKI["ovos-skill-wikipedia>=3.4.0a1"]
        WIKIHOW["ovos-skill-wikihow>=3.4.0a1"]
        WORDNET["ovos-skill-wordnet>=3.3.0"]
    end
    
    subgraph "Stable Skills (2.x+)"
        WEATHER["ovos-skill-weather>=2.2.0"]
        ALERTS["ovos-skill-alerts>=2.2.0"] 
        LOCALMEDIA["ovos-skill-local-media>=2.4.0"]
        HOMESCREEN["ovos-skill-homescreen>=2.4.0"]
    end
    
    subgraph "Legacy Compatible (0.x+)"
        FALLBACK["ovos-skill-fallback-unknown>=0.0.15"]
        PERSONAL["ovos-skill-personal>=0.0.15"]
        NAPTIME["ovos-skill-naptime>=0.0.15"]
        VOLUME["ovos-skill-volume>=0.0.15"]
    end
    
    V340 --> WIKI
    V340 --> WIKIHOW
    V33X --> WORDNET
    
    V24X --> WEATHER
    V24X --> ALERTS
    V24X --> LOCALMEDIA
    V24X --> HOMESCREEN
    
    V00X --> FALLBACK
    V00X --> PERSONAL
    V00X --> NAPTIME
    V00X --> VOLUME
```

The version constraint pattern `<4.0.0` across most downstream packages indicates that `ovos-workshop` follows semantic versioning with major version 4.0 representing a breaking change boundary.

Sources: [downstream_report.txt:5](), [downstream_report.txt:12](), [downstream_report.txt:21](), [downstream_report.txt:27](), [downstream_report.txt:36](), [downstream_report.txt:38](), [downstream_report.txt:47]()

## Plugin Ecosystem Integration

The `ovos-workshop` framework enables various plugin types through its extensible architecture.

### Plugin Type Distribution

```mermaid
graph TD
    subgraph "Workshop Plugin Framework"
        WORKSHOP["ovos-workshop"]
        PLUGINBASE["Plugin Base Classes"]
        DECORATORS["@ocp_search, @intent_handler"]
    end
    
    subgraph "OCP Media Plugins"
        COMMONPLAY["ovos-plugin-common-play"]
        OCPPLUGIN["OCP Pipeline Plugins"]
        MEDIASKILLS["Media Provider Skills"]
    end
    
    subgraph "PHAL Hardware Plugins" 
        PHALWIFI["ovos-PHAL-plugin-wifi-setup"]
        PHALBASE["PHAL Plugin Base"]
        HARDWARE["Hardware Abstraction"]
    end
    
    subgraph "Intent Pipeline Plugins"
        ADAPTPARSER["ovos-adapt-parser"]
        PADAPARSER["ovos-padatious"] 
        QUERYPLUG["Query Pipeline Plugins"]
        CUSTOMENGINES["Custom Intent Engines"]
    end
    
    WORKSHOP --> PLUGINBASE
    WORKSHOP --> DECORATORS
    
    PLUGINBASE --> COMMONPLAY
    PLUGINBASE --> OCPPLUGIN
    PLUGINBASE --> MEDIASKILLS
    
    PLUGINBASE --> PHALWIFI
    PLUGINBASE --> PHALBASE
    PLUGINBASE --> HARDWARE
    
    PLUGINBASE --> ADAPTPARSER
    PLUGINBASE --> PADAPARSER
    PLUGINBASE --> QUERYPLUG
    PLUGINBASE --> CUSTOMENGINES
```

Sources: [downstream_report.txt:29](), [downstream_report.txt:37](), [downstream_report.txt:39](), [downstream_report.txt:45]()

## Development and Distribution Model

The `ovos-workshop` ecosystem follows a decentralized development model where individual skills and plugins are maintained independently while adhering to common framework interfaces.

### Package Distribution Flow

| Component Type | Repository Pattern | Distribution | Version Coupling |
|----------------|-------------------|--------------|------------------|
| **Core Framework** | `OpenVoiceOS/ovos-workshop` | PyPI | Semantic versioning |
| **Official Skills** | `OpenVoiceOS/ovos-skill-*` | PyPI | Workshop version constraints |
| **Community Skills** | Various repositories | PyPI/Git | Framework compatibility |
| **Pipeline Plugins** | `OpenVoiceOS/ovos-*-plugin` | PyPI | Core integration |

The ecosystem maintains backward compatibility through careful version constraint management, allowing gradual migration to newer framework versions while supporting legacy skill implementations.

Sources: [downstream_report.txt:1-50]()

---

# Page: Core Skill Framework

# Core Skill Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/app.py](ovos_workshop/app.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [ovos_workshop/skills/ovos.py](ovos_workshop/skills/ovos.py)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



## Purpose and Scope

The Core Skill Framework provides the foundational architecture for building skills and applications in the OpenVoiceOS ecosystem. This framework centers around the `OVOSSkill` base class and its supporting systems for skill lifecycle management, resource loading, intent handling, and message bus communication.

This document covers the fundamental `OVOSSkill` base class, the skill initialization and lifecycle management systems, resource loading mechanisms, and the `OVOSAbstractApplication` framework for standalone applications. For information about specialized skill types that extend this framework, see [Specialized Skill Types](#3). For details about intent processing systems, see [Intent Processing System](#5).

## Core Framework Architecture

The skill framework is built around a hierarchical class structure with `OVOSSkill` as the base class that provides core functionality for all skill types.

### Framework Component Overview

```mermaid
graph TB
    subgraph "Core Framework Classes"
        OVOSSkill["OVOSSkill Base Class"]
        OVOSAbstractApplication["OVOSAbstractApplication"]
    end
    
    subgraph "Core Systems"
        IntentService["IntentServiceInterface"]
        EventScheduler["EventSchedulerInterface"]
        SkillResources["SkillResources"]
        FileSystemAccess["FileSystemAccess"]
        PrivateSettings["PrivateSettings & JsonStorage"]
    end
    
    subgraph "Message Bus Integration"
        MessageBusClient["MessageBusClient"]
        EventContainer["EventContainer"]
        GUIInterface["GUIInterface"]
        EnclosureAPI["EnclosureAPI"]
    end
    
    subgraph "Resource Management"
        DialogFiles["Dialog Files"]
        VocabFiles["Vocabulary Files"]
        RegexFiles["Regex Files"]
        IntentFiles["Intent Files"]
    end
    
    OVOSSkill --> IntentService
    OVOSSkill --> EventScheduler
    OVOSSkill --> SkillResources
    OVOSSkill --> FileSystemAccess
    OVOSSkill --> PrivateSettings
    OVOSSkill --> MessageBusClient
    OVOSSkill --> EventContainer
    OVOSSkill --> GUIInterface
    OVOSSkill --> EnclosureAPI
    
    OVOSAbstractApplication --> OVOSSkill
    
    SkillResources --> DialogFiles
    SkillResources --> VocabFiles
    SkillResources --> RegexFiles
    SkillResources --> IntentFiles
```

**Sources:** [ovos_workshop/skills/ovos.py:70-169](), [ovos_workshop/app.py:12-93]()

## OVOSSkill Base Class Structure

The `OVOSSkill` class serves as the foundation for all skills in the OVOS ecosystem, providing essential functionality for initialization, resource management, and message bus communication.

### Key OVOSSkill Components and Methods

```mermaid
graph TB
    subgraph "OVOSSkill Core Properties"
        skill_id["skill_id"]
        root_dir["root_dir"]
        res_dir["res_dir"]
        settings["settings: JsonStorage"]
        bus["bus: MessageBusClient"]
        gui["gui: GUIInterface"]
    end
    
    subgraph "Lifecycle Methods"
        __init__["__init__()"]
        initialize["initialize()"]
        shutdown["shutdown()"]
        _startup["_startup()"]
    end
    
    subgraph "Resource Loading"
        load_lang["load_lang()"]
        load_data_files["load_data_files()"]
        load_dialog_files["load_dialog_files()"]
        load_vocab_files["load_vocab_files()"]
        load_regex_files["load_regex_files()"]
    end
    
    subgraph "Intent & Event Handling"
        converse["converse()"]
        register_converse_intent["register_converse_intent()"]
        stop["stop()"]
        handle_activate["handle_activate()"]
        handle_deactivate["handle_deactivate()"]
    end
    
    subgraph "Language & Localization"
        lang["lang property"]
        core_lang["core_lang property"]
        native_langs["native_langs property"]
        resources["resources property"]
    end
    
    __init__ --> _startup
    _startup --> load_data_files
    _startup --> initialize
    load_data_files --> load_dialog_files
    load_data_files --> load_vocab_files
    load_data_files --> load_regex_files
    
    lang --> load_lang
    load_lang --> resources
```

**Sources:** [ovos_workshop/skills/ovos.py:86-169](), [ovos_workshop/skills/ovos.py:171-290](), [ovos_workshop/skills/ovos.py:574-621]()

### Essential OVOSSkill Properties

| Property | Type | Description |
|----------|------|-------------|
| `skill_id` | `str` | Unique identifier for the skill instance |
| `root_dir` | `str` | Directory containing the skill's source code |
| `res_dir` | `str` | Directory containing skill resources |
| `settings` | `JsonStorage` | Persistent skill-specific configuration |
| `bus` | `MessageBusClient` | Message bus connection for communication |
| `gui` | `GUIInterface` | Interface for GUI interactions |
| `lang` | `str` | Current language (BCP-47 format) |
| `native_langs` | `List[str]` | Languages supported by this skill |

**Sources:** [ovos_workshop/skills/ovos.py:86-169](), [ovos_workshop/skills/ovos.py:356-613]()

## Skill Lifecycle Management

The skill lifecycle consists of several phases from initialization to shutdown, with specific hooks for skill developers to implement custom behavior.

### Skill Initialization Flow

```mermaid
flowchart TD
    Start["Skill Instantiation"] --> CheckInit["Check if skill_id and bus provided"]
    CheckInit -->|Yes| CallStartup["Call _startup()"]
    CheckInit -->|No| DelayedInit["Delayed initialization"]
    
    CallStartup --> SetSkillId["Set skill_id and initialize logging"]
    SetSkillId --> InitSettings["_init_settings()"]
    InitSettings --> BindBus["bind(bus)"]
    BindBus --> InitGUI["_init_skill_gui()"]
    InitGUI --> LoadData["load_data_files()"]
    LoadData --> RegisterDecorated["_register_decorated()"]
    RegisterDecorated --> RegisterApp["_register_app_launcher()"]
    RegisterApp --> UserInit["Call initialize()"]
    UserInit --> FirstRun["_check_for_first_run()"]
    FirstRun --> SetReady["Set _init_event and status.ready"]
    
    DelayedInit --> WaitForLoader["Wait for SkillLoader to call _startup()"]
    WaitForLoader --> CallStartup
    
    subgraph "Error Handling"
        SetReady --> ErrorCheck{Exception?}
        ErrorCheck -->|Yes| SetError["status.set_error()"]
        ErrorCheck -->|No| Ready["Skill Ready"]
        SetError --> DefaultShutdown["default_shutdown()"]
    end
```

**Sources:** [ovos_workshop/skills/ovos.py:767-825](), [ovos_workshop/skills/ovos.py:863-890]()

### Skill Developer Lifecycle Hooks

| Method | Purpose | When Called |
|--------|---------|-------------|
| `initialize()` | Custom skill setup logic | After framework initialization |
| `get_intro_message()` | First-run welcome message | On first skill execution |
| `handle_activate()` | Skill becomes active | When skill enters active state |
| `handle_deactivate()` | Skill becomes inactive | When skill leaves active state |
| `converse()` | Handle utterances while active | For each utterance when active |
| `stop()` | Handle stop commands | When user says "stop" |
| `shutdown()` | Cleanup resources | During skill termination |

**Sources:** [ovos_workshop/skills/ovos.py:172-290]()

## Resource Management System

The framework provides comprehensive resource loading and management capabilities for multi-language support and skill assets.

### Resource Loading Architecture

```mermaid
graph TB
    subgraph "SkillResources System"
        SkillResources["SkillResources"]
        ResourceFile["ResourceFile"]
        CoreResources["CoreResources"]
    end
    
    subgraph "Resource Types"
        DialogType["DialogFiles (.dialog)"]
        VocabType["VocabularyFiles (.voc)"]
        RegexType["RegexFiles (.rx)"]
        IntentType["IntentFiles (.intent)"]
        JsonType["JsonFiles (.json)"]
    end
    
    subgraph "Loading Methods"
        load_lang["load_lang(root_dir, lang)"]
        load_dialog_files["load_dialog_files()"]
        load_vocab_files["load_vocab_files()"]
        load_regex_files["load_regex_files()"]
        find_resource["find_resource()"]
    end
    
    subgraph "Language Support"
        native_langs["native_langs property"]
        core_lang["core_lang property"]
        secondary_langs["secondary_langs property"]
        lang_resources["_lang_resources cache"]
    end
    
    load_lang --> SkillResources
    SkillResources --> DialogType
    SkillResources --> VocabType
    SkillResources --> RegexType
    SkillResources --> IntentType
    SkillResources --> JsonType
    
    load_dialog_files --> load_lang
    load_vocab_files --> load_lang
    load_regex_files --> load_lang
    
    native_langs --> load_lang
    core_lang --> native_langs
    secondary_langs --> native_langs
    load_lang --> lang_resources
```

**Sources:** [ovos_workshop/skills/ovos.py:623-693](), [ovos_workshop/skills/ovos.py:574-613]()

### Resource File Organization

The framework expects resources to be organized in a specific directory structure:

```
skill_directory/
├── locale/
│   ├── en-us/
│   │   ├── dialog/
│   │   ├── vocab/
│   │   ├── regex/
│   │   └── intents/
│   └── es-es/
│       ├── dialog/
│       ├── vocab/
│       ├── regex/
│       └── intents/
└── gui/
    └── (GUI resources)
```

**Sources:** [ovos_workshop/skills/ovos.py:695-726]()

## Message Bus Integration

Skills integrate with the OVOS message bus system through multiple interfaces and event handling mechanisms.

### Message Bus Communication Flow

```mermaid
sequenceDiagram
    participant Skill as "OVOSSkill"
    participant EventContainer as "EventContainer"
    participant MessageBus as "MessageBusClient"
    participant IntentService as "IntentServiceInterface"
    participant EventScheduler as "EventSchedulerInterface"
    
    Skill->>EventContainer: add_event(event_type, handler)
    EventContainer->>MessageBus: on(event_type, wrapped_handler)
    
    MessageBus->>EventContainer: emit(message)
    EventContainer->>Skill: handler(message)
    
    Skill->>IntentService: register_intent(intent_parser)
    IntentService->>MessageBus: emit(register_intent_message)
    
    Skill->>EventScheduler: schedule_repeating_event(handler, interval)
    EventScheduler->>MessageBus: emit(scheduled_event)
```

**Sources:** [ovos_workshop/skills/ovos.py:139-151](), [ovos_workshop/skills/ovos.py:26-32]()

## Applications Framework

The `OVOSAbstractApplication` class extends `OVOSSkill` to support standalone applications that can run independently of the intent service.

### OVOSAbstractApplication Architecture

```mermaid
graph TB
    subgraph "Application Lifecycle"
        AppInit["OVOSAbstractApplication.__init__()"]
        BusCheck{"Bus provided?"}
        CreateBus["get_mycroft_bus()"]
        SuperInit["super().__init__()"]
        SetDedicated["_dedicated_bus = True/False"]
    end
    
    subgraph "Application Features"
        SettingsPath["settings_path in 'apps' directory"]
        ClearIntents["clear_intents() method"]
        DefaultShutdown["default_shutdown() with bus cleanup"]
        LanguageDir["get_language_dir() method"]
    end
    
    subgraph "Difference from OVOSSkill"
        OVOSSkill["OVOSSkill settings in 'skills/'"]
        Application["Application settings in 'apps/'"]
        SkillBus["Shared bus connection"]
        AppBus["Dedicated bus connection option"]
    end
    
    AppInit --> BusCheck
    BusCheck -->|No| CreateBus
    BusCheck -->|Yes| SetDedicated
    CreateBus --> SetDedicated
    SetDedicated --> SuperInit
    
    SuperInit --> SettingsPath
    SuperInit --> ClearIntents
    SuperInit --> DefaultShutdown
    SuperInit --> LanguageDir
```

**Sources:** [ovos_workshop/app.py:12-93]()

### Key Application Framework Differences

| Aspect | OVOSSkill | OVOSAbstractApplication |
|--------|-----------|-------------------------|
| Settings Path | `~/.config/skills/{skill_id}/` | `~/.config/apps/{skill_id}/` |
| Bus Connection | Shared with skill service | Can create dedicated connection |
| Intent Service | Required dependency | Optional, can run standalone |
| Shutdown Behavior | Basic cleanup | Includes bus connection cleanup |

**Sources:** [ovos_workshop/app.py:36-50]()

---

# Page: OVOSSkill Base Class

# OVOSSkill Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/app.py](ovos_workshop/app.py)
- [ovos_workshop/skills/ovos.py](ovos_workshop/skills/ovos.py)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



This document covers the `OVOSSkill` base class, which provides the foundational framework for all skills in the OpenVoiceOS ecosystem. The `OVOSSkill` class handles skill lifecycle management, resource loading, message bus integration, settings management, and provides the core API that skill developers build upon.

For information about specialized skill types that extend `OVOSSkill`, see [Specialized Skill Types](#3). For details about skill loading and container management, see [Skill Lifecycle and Loading](#2.2). For application development using the OVOS framework, see [Applications Framework](#2.3).

## Class Overview

The `OVOSSkill` class is defined in [ovos_workshop/skills/ovos.py:70-1574]() and serves as the base class for all OpenVoiceOS skills. It provides a comprehensive framework for skill development with built-in support for:

- Message bus communication and event handling
- Resource file loading (dialogs, vocabularies, intents)
- Settings management with automatic persistence
- GUI integration and display management
- Intent registration and processing
- Multi-language support and localization
- Lifecycle management and cleanup

### Key Properties and Attributes

| Property | Type | Description |
|----------|------|-------------|
| `skill_id` | `str` | Unique identifier for the skill instance |
| `bus` | `MessageBusClient` | Message bus connection for inter-service communication |
| `settings` | `JsonStorage` | Persistent skill-specific configuration |
| `resources` | `SkillResources` | Access to localized resource files |
| `gui` | `GUIInterface` | Interface for display and GUI management |
| `log` | `Logger` | Skill-specific logger instance |

Sources: [ovos_workshop/skills/ovos.py:86-169]()

## Skill Initialization

The skill initialization process follows a structured sequence to ensure all dependencies are properly configured before the skill becomes active.

```mermaid
graph TD
    A["__init__"] --> B["Set basic properties"]
    B --> C["Initialize core objects"]
    C --> D["_startup() called"]
    D --> E["Set skill_id"]
    E --> F["Initialize settings"]
    F --> G["Bind to message bus"]
    G --> H["Load resource files"]
    H --> I["Register intents"]
    I --> J["Register decorators"]
    J --> K["Call initialize()"]
    K --> L["Check first run"]
    L --> M["Set ready status"]
    
    style A fill:#e1f5fe
    style K fill:#f3e5f5
    style M fill:#e8f5e8
```

### Constructor Parameters

The `OVOSSkill` constructor accepts the following parameters:

- `name` (str, deprecated): Legacy skill name parameter
- `bus` (MessageBusClient, optional): Message bus connection
- `resources_dir` (str, optional): Root directory for skill resources
- `settings` (JsonStorage, optional): Initial settings object
- `gui` (GUIInterface, optional): GUI interface object
- `skill_id` (str): Unique skill identifier

Sources: [ovos_workshop/skills/ovos.py:86-168]()

## Core Abstract Methods

Skill developers implement these abstract methods to define skill-specific behavior:

### Primary Developer Interface

```python
def initialize(self):
    """Called after skill initialization is complete"""
    pass

def get_intro_message(self) -> str:
    """Return message to speak on first skill run"""
    return ""

def converse(self, message: Optional[Message] = None) -> bool:
    """Handle utterances while skill is active"""
    return False

def stop(self):
    """Handle stop requests from user or system"""
    pass

def shutdown(self):
    """Clean up resources during skill termination"""
    pass
```

### Lifecycle Event Handlers

```python
def handle_activate(self, message: Message):
    """Called when skill becomes active for conversation"""
    pass

def handle_deactivate(self, message: Message):
    """Called when skill is no longer active"""
    pass
```

Sources: [ovos_workshop/skills/ovos.py:172-290]()

## Message Bus Integration

The skill integrates deeply with the OVOS message bus system for inter-service communication and event handling.

```mermaid
graph LR
    subgraph "OVOSSkill Instance"
        A["MessageBusClient"] --> B["EventContainer"]
        B --> C["Intent Handlers"]
        C --> D["Event Handlers"]
        D --> E["System Events"]
    end
    
    subgraph "Message Bus Events"
        F["mycroft.stop"] --> A
        G["skill.converse.request"] --> A
        H["question:query"] --> A
        I["settings.changed"] --> A
        J["intent.service.skills.activated"] --> A
    end
    
    subgraph "Outbound Messages"
        A --> K["speak"]
        A --> L["homescreen.register"]
        A --> M["intent.service.register"]
        A --> N["gui.show_page"]
    end
```

### Core System Event Handlers

The skill automatically registers handlers for essential system events:

| Event Pattern | Handler Method | Purpose |
|---------------|----------------|---------|
| `mycroft.stop` | `_handle_session_stop` | Handle stop requests |
| `{skill_id}.converse.request` | `_handle_converse_request` | Process conversation turns |
| `question:query` | `__handle_question_query` | Answer common queries |
| `mycroft.skills.settings.changed` | `handle_settings_change` | Update settings |
| `{skill_id}.activate` | `handle_activate` | Skill activation |
| `{skill_id}.deactivate` | `handle_deactivate` | Skill deactivation |

Sources: [ovos_workshop/skills/ovos.py:1163-1192]()

## Resource Management

The skill provides comprehensive resource management for localized content including dialogs, vocabularies, intents, and other assets.

```mermaid
graph TB
    subgraph "Resource Loading System"
        A["SkillResources"] --> B["CoreResources"]
        A --> C["ResourceFile"]
        A --> D["Dialog Renderer"]
    end
    
    subgraph "Resource Types"
        E["Dialog Files"] --> A
        F["Vocabulary Files"] --> A
        G["Intent Files"] --> A
        H["Regex Files"] --> A
        I["JSON Metadata"] --> A
    end
    
    subgraph "Language Support"
        J["core_lang"] --> A
        K["secondary_langs"] --> A
        L["native_langs"] --> A
    end
    
    subgraph "File System"
        M["res_dir/locale/lang/"] --> E
        M --> F
        M --> G
        M --> H
        M --> I
    end
```

### Resource Loading Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `load_lang()` | Get SkillResources for specific language | `SkillResources` |
| `load_dialog_files()` | Load dialog templates for all languages | `None` |
| `load_vocab_files()` | Load vocabulary for intent matching | `None` |
| `load_regex_files()` | Load regex patterns for entity extraction | `None` |
| `find_resource()` | Locate specific resource file | `str` |

### Language Properties

The skill supports multi-language scenarios through several language-related properties:

- `core_lang`: Primary configured language
- `secondary_langs`: Additional supported languages
- `native_langs`: All languages with available resources
- `lang`: Current context language (may vary by session)

Sources: [ovos_workshop/skills/ovos.py:575-683]()

## Settings Management

The skill provides automatic settings persistence with change monitoring and callback support.

```mermaid
graph LR
    subgraph "Settings System"
        A["JsonStorage"] --> B["settings.json"]
        A --> C["_settings_lock"]
        A --> D["FileWatcher"]
    end
    
    subgraph "Change Detection"
        D --> E["_handle_settings_file_change"]
        F["ovos.skills.settings_changed"] --> G["_handle_settings_changed"]
        E --> H["settings_change_callback"]
        G --> H
    end
    
    subgraph "Persistence"
        I["XDG Config Dir"] --> J["skills/{skill_id}/"]
        J --> B
    end
```

### Settings Properties and Methods

| Property/Method | Type | Description |
|----------------|------|-------------|
| `settings` | `JsonStorage` | Main settings object with automatic persistence |
| `settings_path` | `str` | Absolute path to settings.json file |
| `settings_change_callback` | `callable` | Optional callback for settings changes |
| `private_settings` | `PrivateSettings` | Encrypted settings for sensitive data |

The settings system automatically handles:
- File system monitoring for external changes
- Thread-safe access with locking
- Automatic persistence on modification
- Remote settings synchronization
- Default value management

Sources: [ovos_workshop/skills/ovos.py:390-430](), [ovos_workshop/skills/ovos.py:863-901]()

## Intent Registration and Processing

The skill provides a unified interface for registering both Adapt and Padatious intents, with support for vocabulary, regex patterns, and conversational intents.

```mermaid
graph TD
    subgraph "Intent Registration"
        A["register_intent()"] --> B["Adapt Intent"]
        A --> C["Padatious Intent File"]
        D["register_intent_file()"] --> E["Load .intent files"]
        F["register_converse_intent()"] --> G["Conversational Intents"]
    end
    
    subgraph "Resource Registration"
        H["load_vocab_files()"] --> I["Adapt Keywords"]
        J["load_regex_files()"] --> K["Adapt Regex"]
        L["_register_decorated()"] --> M["Decorator Intents"]
    end
    
    subgraph "Intent Service Interface"
        B --> N["IntentServiceInterface"]
        C --> N
        I --> N
        K --> N
        N --> O["Message Bus"]
    end
```

### Intent Registration Methods

| Method | Purpose | Supported Types |
|--------|---------|-----------------|
| `register_intent()` | Register any intent type | `IntentBuilder`, `Intent`, `.intent` files |
| `register_intent_file()` | Register Padatious intent file | `.intent` files only |
| `register_converse_intent()` | Register conversational intent | `.intent` files for active skills |
| `register_intent_layer()` | Register grouped intents | Multiple intent types |

### Vocabulary and Pattern Registration

The skill automatically registers vocabulary and regex patterns found in resource files:

- **Vocabulary files** (`*.voc`): Registered as Adapt keywords
- **Regex files** (`*.rx`): Registered as Adapt regex patterns  
- **Intent files** (`*.intent`): Registered as Padatious intents

Sources: [ovos_workshop/skills/ovos.py:666-694](), [ovos_workshop/skills/ovos.py:1419-1457]()

## GUI Integration

Skills can integrate with the OVOS GUI system for visual interfaces and touch interactions.

```mermaid
graph LR
    subgraph "GUI System"
        A["SkillGUI"] --> B["GUIInterface"]
        B --> C["gui namespace"]
        B --> D["QML Pages"]
        B --> E["GUI Events"]
    end
    
    subgraph "Registration"
        F["register_homescreen_app()"] --> G["App Icon"]
        F --> H["App Event"]
        I["register_resting_screen()"] --> J["Idle Display"]
    end
    
    subgraph "Resource Sharing"
        K["res_dir/gui/"] --> L["XDG Cache"]
        L --> M["GUI Process"]
    end
```

### GUI Properties and Methods

| Property/Method | Purpose | Description |
|-----------------|---------|-------------|
| `gui` | Access GUI interface | `GUIInterface` or `SkillGUI` instance |
| `register_homescreen_app()` | Add app to homescreen | Requires icon in `gui/` subdirectory |
| `register_resting_screen()` | Register idle screen | Uses `@resting_screen_handler` decorator |

Sources: [ovos_workshop/skills/ovos.py:903-967]()

## Skill Status and Lifecycle Management

The skill implements comprehensive status tracking and lifecycle management through the `ProcessStatus` system.

```mermaid
graph TD
    A["ProcessStatus.ALIVE"] --> B["ProcessStatus.STARTED"]
    B --> C["load_data_files()"]
    C --> D["register_intents()"]
    D --> E["initialize()"]
    E --> F["ProcessStatus.READY"]
    
    G["Stop Request"] --> H["ProcessStatus.STOPPING"]
    H --> I["stop()"]
    I --> J["shutdown()"]
    J --> K["detach_skill"]
    
    L["Error"] --> M["ProcessStatus.ERROR"]
    M --> N["cleanup"]
```

### Status Callbacks

The skill provides callback methods for status transitions:

| Callback Method | When Called | Purpose |
|-----------------|-------------|---------|
| `on_ready_status()` | Skill fully initialized | Log ready state |
| `on_error_status()` | Initialization failed | Log error details |
| `on_stopping_status()` | Shutdown initiated | Log shutdown start |
| `on_alive_status()` | Basic connectivity established | Log basic status |
| `on_started_status()` | Core systems online | Log startup progress |

Sources: [ovos_workshop/skills/ovos.py:752-825]()

## Runtime Requirements

Skills can specify their runtime requirements to help the system manage loading and execution:

```python
@classproperty  
def runtime_requirements(self) -> RuntimeRequirements:
    return RuntimeRequirements(
        internet_before_load=False,
        network_before_load=True,
        requires_internet=True,
        requires_network=True,
        no_internet_fallback=False,
        no_network_fallback=False
    )
```

This allows skills to declare dependencies on network connectivity, internet access, and fallback capabilities.

Sources: [ovos_workshop/skills/ovos.py:292-328]()

---

# Page: Skill Lifecycle and Loading

# Skill Lifecycle and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/skill_launcher.py](ovos_workshop/skill_launcher.py)
- [test/unittests/skills/test_active.py](test/unittests/skills/test_active.py)
- [test/unittests/skills/test_common_query_skill.py](test/unittests/skills/test_common_query_skill.py)
- [test/unittests/skills/test_idle_display_skill.py](test/unittests/skills/test_idle_display_skill.py)
- [test/unittests/test_skill_launcher.py](test/unittests/test_skill_launcher.py)
- [test/unittests/test_skill_loader.py](test/unittests/test_skill_loader.py)

</details>



This document covers the mechanisms by which OVOS skills are discovered, loaded, initialized, and managed during their operational lifecycle. The skill loading system handles both directory-based skills and plugin-based skills, providing file watching, reload capabilities, and lifecycle event management.

For information about the skill base classes and their core functionality, see [OVOSSkill Base Class](#2.1). For details about specialized skill types that extend the base functionality, see [Specialized Skill Types](#3).

## Skill Loading Architecture Overview

The skill loading system consists of several key components that work together to manage the complete skill lifecycle:

**Skill Loading Architecture**
```mermaid
graph TD
    SC["SkillContainer"] --> SL["SkillLoader"]
    SC --> PSL["PluginSkillLoader"]
    SL --> LSM["load_skill_module()"]
    SL --> GSC["get_skill_class()"]
    SL --> CSI["_create_skill_instance()"]
    PSL --> CSI
    LSM --> RSR["remove_submodule_refs()"]
    GSC --> SBC["SKILL_BASE_CLASSES"]
    CSI --> SI["OVOSSkill Instance"]
    SC --> MB["MessageBusClient"]
    SL --> FW["FileWatcher"]
    SL --> CFG["Configuration"]
    
    subgraph "Module Discovery"
        GSD["get_skill_directories()"]
        FSP["find_skill_plugins()"]
    end
    
    SC --> GSD
    SC --> FSP
    
    subgraph "Lifecycle Events"
        LSE["mycroft.skills.loaded"]
        LFE["mycroft.skills.loading_failure"] 
        SSE["mycroft.skills.shutdown"]
    end
    
    SL --> LSE
    SL --> LFE
    SL --> SSE
```

Sources: [ovos_workshop/skill_launcher.py:1-685]()

## Module Loading and Class Discovery

The skill loading process begins with module discovery and class identification. This involves locating skill source code and extracting the appropriate skill class.

**Module Loading Process**
```mermaid
graph LR
    SD["Skill Directory"] --> SMMP["SKILL_MAIN_MODULE (__init__.py)"]
    SMMP --> LSM["load_skill_module()"]
    LSM --> RSR["remove_submodule_refs()"]
    LSM --> IUS["importlib.util.spec_from_file_location()"]
    IUS --> SM["sys.modules"]
    SM --> GSC["get_skill_class()"]
    GSC --> SBC["SKILL_BASE_CLASSES"]
    SBC --> SC["Skill Class"]
    
    subgraph "Base Classes"
        OSK["OVOSSkill"]
        OCPS["OVOSCommonPlaybackSkill"]
        CQS["CommonQuerySkill"]
        AS["ActiveSkill"]
        FS["FallbackSkill"]
        US["UniversalSkill"]
        UF["UniversalFallback"]
    end
    
    SBC --> OSK
    SBC --> OCPS
    SBC --> CQS
    SBC --> AS
    SBC --> FS
    SBC --> US
    SBC --> UF
```

The `load_skill_module()` function handles Python module loading with proper cleanup of submodule references to ensure clean reloading. The `get_skill_class()` function searches the loaded module for classes that inherit from the recognized skill base classes defined in `SKILL_BASE_CLASSES`.

Sources: [ovos_workshop/skill_launcher.py:26-29](), [ovos_workshop/skill_launcher.py:57-79](), [ovos_workshop/skill_launcher.py:82-118]()

## SkillLoader Class

The `SkillLoader` class manages the complete lifecycle of directory-based skills, including loading, unloading, reloading, and file watching.

### Core Properties and State Management

| Property | Type | Description |
|----------|------|-------------|
| `loaded` | `bool` | Whether skill is successfully loaded |
| `skill_directory` | `str` | Path to skill source directory |
| `skill_id` | `str` | Unique identifier for the skill |
| `skill_class` | `callable` | The skill's class object |
| `instance` | `OVOSSkill` | The instantiated skill object |
| `runtime_requirements` | `RuntimeRequirements` | Skill's runtime dependencies |
| `is_blacklisted` | `bool` | Whether skill is disabled in config |
| `reload_allowed` | `bool` | Whether skill permits reloading |

**SkillLoader Lifecycle States**
```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Loading : load()
    Loading --> Loaded : _create_skill_instance() success
    Loading --> Failed : _create_skill_instance() failure
    Loaded --> Reloading : reload()
    Reloading --> Loaded : _create_skill_instance() success
    Reloading --> Failed : _create_skill_instance() failure
    Loaded --> Unloading : _unload()
    Unloading --> Unloaded : _execute_instance_shutdown()
    Failed --> Loading : load()
    
    state Loading {
        [*] --> _prepare_for_load
        _prepare_for_load --> _skip_load : is_blacklisted
        _prepare_for_load --> _load_skill_source : not blacklisted
        _load_skill_source --> _create_skill_instance
        _create_skill_instance --> _communicate_load_status
        _communicate_load_status --> _start_filewatcher
        _skip_load --> _communicate_load_status
    }
```

### File Watching and Auto-Reload

The `SkillLoader` implements automatic reloading through the `FileWatcher` system. When file changes are detected, the skill is automatically reloaded if `reload_allowed` is `True`.

```mermaid
graph TD
    FW["FileWatcher"] --> HFC["_handle_filechange()"]
    HFC --> RA["reload_allowed check"]
    RA --> RL["reload()"] 
    RL --> UL["_unload()"]
    UL --> EIS["_execute_instance_shutdown()"]
    UL --> ESE["_emit_skill_shutdown_event()"]
    UL --> LD["_load()"]
    LD --> LSS["_load_skill_source()"]
    LD --> CSI["_create_skill_instance()"]
    CSI --> CLS["_communicate_load_status()"]
```

Sources: [ovos_workshop/skill_launcher.py:137-509](), [ovos_workshop/skill_launcher.py:368-394]()

## PluginSkillLoader Class

The `PluginSkillLoader` extends `SkillLoader` to handle plugin-based skills that are installed as Python packages rather than directory-based skills.

**Plugin vs Directory Loading**
```mermaid
graph TB
    subgraph "Directory-Based Skills"
        SD["Skill Directory"] --> SL["SkillLoader"]
        SL --> LSS["_load_skill_source()"]
        LSS --> LSM["load_skill_module()"]
    end
    
    subgraph "Plugin-Based Skills" 
        SP["Skill Plugin"] --> PSL["PluginSkillLoader"]
        PSL --> SC["skill_class parameter"]
        SC --> CSI["_create_skill_instance()"]
    end
    
    LSM --> CSI
    CSI --> SI["Skill Instance"]
```

Key differences in `PluginSkillLoader`:
- No file watching (plugins are installed packages)
- Skill class is provided directly via `load(skill_class)` method
- Simplified `_load()` method without source loading step

Sources: [ovos_workshop/skill_launcher.py:511-542]()

## SkillContainer Class

The `SkillContainer` provides a high-level interface for skill management, handling message bus connections and coordinating between directory-based and plugin-based skill loading.

**SkillContainer Workflow**
```mermaid
graph TD
    SC["SkillContainer.__init__()"] --> SL["setup_locale()"]
    SC --> GSD["get_skill_directories()"]
    SC --> CTC["_connect_to_core()"]
    CTC --> MBC["MessageBusClient()"]
    CTC --> SIR["mycroft.skills.is_ready"]
    SIR --> LS["load_skill()"]
    LS --> SD{"skill_directory exists?"}
    SD -->|Yes| LSS["_launch_standalone_skill()"]
    SD -->|No| LPS["_launch_plugin_skill()"]
    LSS --> SL_INST["SkillLoader"]
    LPS --> PSL_INST["PluginSkillLoader"]
    
    subgraph "Message Bus Events"
        MR["mycroft.ready"]
        SA["skillmanager.activate"] 
        SDA["skillmanager.deactivate"]
        SK["skillmanager.keep"]
    end
    
    CTC --> MR
    CTC --> SA
    CTC --> SDA  
    CTC --> SK
```

### Message Bus Integration

The `SkillContainer` registers for several message bus events to coordinate with the broader OVOS ecosystem:

| Event | Handler | Purpose |
|-------|---------|---------|
| `mycroft.ready` | `load_skill()` | Load skill when core is ready |
| `skillmanager.activate` | `do_load()` | Handle skill activation requests |
| `skillmanager.deactivate` | `do_unload()` | Handle skill deactivation requests |
| `skillmanager.keep` | `do_unload()` | Handle selective skill retention |

Sources: [ovos_workshop/skill_launcher.py:544-662](), [ovos_workshop/skill_launcher.py:586-610]()

## Lifecycle Events and Communication

The skill loading system emits specific message bus events to communicate lifecycle state changes to other components:

**Lifecycle Event Flow**
```mermaid
sequenceDiagram
    participant SL as SkillLoader
    participant MB as MessageBus
    participant Core as OVOS Core
    
    SL->>SL: _load()
    SL->>SL: _create_skill_instance()
    alt Skill Loaded Successfully
        SL->>MB: mycroft.skills.loaded
        MB->>Core: {path, id, name}
    else Skill Load Failed
        SL->>MB: mycroft.skills.loading_failure  
        MB->>Core: {path, id}
    end
    
    Note over SL: Skill Running
    
    SL->>SL: _unload()
    SL->>MB: mycroft.skills.shutdown
    MB->>Core: {path, id}
```

### Skill Instance Creation Process

The skill instantiation process handles both modern and legacy skill initialization patterns:

```mermaid
graph TD
    CSI["_create_skill_instance()"] --> GSC["get_skill_class()"]
    GSC --> TRY1["Try: skill_class(bus=bus, skill_id=skill_id)"]
    TRY1 -->|Success| IFI["is_fully_initialized check"]
    TRY1 -->|Failure| TRY2["Try: get_create_skill_function()"]
    TRY2 -->|Found| LEGACY["skill_creator()"]
    TRY2 -->|Not Found| USE_CLASS["Use skill_class()"]
    LEGACY --> IFI
    USE_CLASS --> IFI
    IFI -->|False| STARTUP["_startup(bus, skill_id)"]
    IFI -->|True| COMPLETE["Instance Complete"]
    STARTUP --> COMPLETE
```

The system attempts modern initialization first (passing `bus` and `skill_id` to constructor), falling back to legacy patterns for older skills that don't support the new signature.

Sources: [ovos_workshop/skill_launcher.py:425-486](), [ovos_workshop/skill_launcher.py:488-509](), [ovos_workshop/skill_launcher.py:342-348]()

---

# Page: Applications Framework

# Applications Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/app.py](ovos_workshop/app.py)
- [ovos_workshop/skills/ovos.py](ovos_workshop/skills/ovos.py)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



The Applications Framework provides the `OVOSAbstractApplication` class for creating standalone applications that leverage the OVOS skill infrastructure but operate independently of the intent service. This framework is designed for applications that need skill-like capabilities (resource loading, GUI interfaces, message bus communication) but don't require intent-based interaction patterns.

For information about the base skill framework that applications extend, see [OVOSSkill Base Class](#2.1). For skill lifecycle management, see [Skill Lifecycle and Loading](#2.2).

## Overview

The `OVOSAbstractApplication` class extends `OVOSSkill` to provide a specialized framework for building standalone applications. Unlike regular skills that rely on intent service activation, applications are designed to run independently while still leveraging the core OVOS infrastructure.

```mermaid
graph TB
    subgraph "Core Framework"
        OVOSSkill["OVOSSkill"]
        MB["MessageBusClient"]
        GUI["GUIInterface"]
        FS["FileSystemAccess"]
    end
    
    subgraph "Application Framework"
        OVOSApp["OVOSAbstractApplication"]
        AppSettings["App Settings Path"]
        DedicatedBus["Dedicated Bus Management"]
        LangDir["Language Directory Handling"]
    end
    
    subgraph "Application Capabilities"
        ResLoading["Resource Loading"]
        IntentClear["Intent Clearing"]
        AppShutdown["Application Shutdown"]
    end
    
    OVOSSkill --> OVOSApp
    MB --> OVOSApp
    GUI --> OVOSApp
    FS --> OVOSApp
    
    OVOSApp --> AppSettings
    OVOSApp --> DedicatedBus
    OVOSApp --> LangDir
    
    OVOSApp --> ResLoading
    OVOSApp --> IntentClear
    OVOSApp --> AppShutdown
    
    style OVOSApp fill:#e1f5fe
    style AppSettings fill:#f3e5f5
```

**OVOSAbstractApplication Architecture**

Sources: [ovos_workshop/app.py:12-34]()

## Key Differences from Regular Skills

Applications differ from regular skills in several important ways:

| Aspect | Regular Skills | Applications |
|--------|----------------|--------------|
| Settings Path | `~/.config/skills/{skill_id}/` | `~/.config/apps/{skill_id}/` |
| Bus Management | Shared bus connection | Can manage dedicated bus |
| Intent Service | Requires intent service | Independent operation |
| Activation Model | Intent-driven activation | Direct instantiation |
| Lifecycle | Managed by skill loader | Self-managed |

### Settings Path Override

Applications store their settings in a dedicated `apps` subdirectory rather than the `skills` directory used by regular skills:

```mermaid
graph LR
    subgraph "Configuration Directory"
        XDGConfig["~/.config/"]
        SkillsDir["skills/"]
        AppsDir["apps/"]
    end
    
    subgraph "Regular Skills"
        SkillID1["skill1/settings.json"]
        SkillID2["skill2/settings.json"]
    end
    
    subgraph "Applications"
        AppID1["app1/settings.json"]
        AppID2["app2/settings.json"]
    end
    
    XDGConfig --> SkillsDir
    XDGConfig --> AppsDir
    SkillsDir --> SkillID1
    SkillsDir --> SkillID2
    AppsDir --> AppID1
    AppsDir --> AppID2
```

**Application Settings Organization**

Sources: [ovos_workshop/app.py:36-41]()

## Application Initialization

The initialization process for applications includes specialized bus management and resource setup:

```mermaid
sequenceDiagram
    participant App as "OVOSAbstractApplication"
    participant Bus as "MessageBusClient"
    participant Super as "OVOSSkill.__init__"
    participant Resources as "Resource Loading"
    
    App->>App: "Check bus parameter"
    alt bus is None
        App->>Bus: "get_mycroft_bus()"
        App->>App: "_dedicated_bus = True"
    else bus provided
        App->>App: "_dedicated_bus = False"
    end
    
    App->>Super: "super().__init__(skill_id, bus, gui, resources_dir)"
    Super->>Resources: "Load resources and initialize"
    
    Note over App: "Application ready for use"
```

**Application Initialization Flow**

The constructor handles bus management automatically:

- If no bus is provided, creates a dedicated bus connection using `get_mycroft_bus()`
- Sets `_dedicated_bus` flag to track ownership
- Calls parent `OVOSSkill` constructor with proper parameters

Sources: [ovos_workshop/app.py:13-34]()

## Language Resource Handling

Applications include enhanced language directory resolution that considers dialect fallbacks:

```mermaid
flowchart TD
    Start["get_language_dir(base_path, lang)"] --> CheckExact["Check: base_path/lang"]
    CheckExact -->|"exists"| ReturnExact["Return exact match"]
    CheckExact -->|"not exists"| CheckLower["Check: base_path/lang.lower()"]
    CheckLower -->|"exists"| ReturnLower["Return lowercase match"]
    CheckLower -->|"not exists"| FindSimilar["locate_lang_directories(lang, base_path)"]
    FindSimilar --> CheckSimilar["Check similar dialects"]
    CheckSimilar -->|"found"| ReturnSimilar["Return best dialect match"]
    CheckSimilar -->|"none found"| ReturnNone["Return None"]
    
    style Start fill:#e1f5fe
    style ReturnExact fill:#e8f5e8
    style ReturnSimilar fill:#fff3e0
```

**Language Directory Resolution**

The `get_language_dir` method implements a fallback strategy:

1. **Exact Match**: Check for exact language code directory
2. **Case Insensitive**: Check lowercase version of language code  
3. **Dialect Fallback**: Find similar language dialects using `locate_lang_directories`
4. **Best Match**: Return the first (best) match from sorted dialect list

Sources: [ovos_workshop/app.py:52-82]()

## Intent Management

Applications provide specialized intent clearing functionality for clean shutdown and re-registration:

```mermaid
graph TB
    subgraph "Intent Clearing Process"
        ClearIntents["clear_intents()"]
        GetIntents["Get registered intents"]
        RemoveEvents["Remove bus event handlers"]
        DetachAll["intent_service.detach_all()"]
    end
    
    subgraph "Intent Service Operations"
        IntentName["intent_name"]
        EventName["skill_id:intent_name"]
        RemoveEvent["remove_event(event_name)"]
    end
    
    ClearIntents --> GetIntents
    GetIntents --> RemoveEvents
    RemoveEvents --> DetachAll
    
    GetIntents --> IntentName
    IntentName --> EventName
    EventName --> RemoveEvent
    
    style ClearIntents fill:#e1f5fe
    style DetachAll fill:#f3e5f5
```

**Intent Clearing Mechanism**

The `clear_intents` method ensures clean removal of all intent registrations:

1. Iterates through all registered intents in `intent_service`
2. Constructs event names using `{skill_id}:{intent_name}` pattern
3. Removes bus event handlers for each intent
4. Calls `intent_service.detach_all()` to clean up intent service registrations

Sources: [ovos_workshop/app.py:83-93]()

## Application Shutdown

Applications implement a specialized shutdown sequence that handles dedicated bus connections:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Intents as "Intent System"
    participant Super as "OVOSSkill"
    participant Bus as "MessageBusClient"
    
    App->>Intents: "clear_intents()"
    Intents->>Intents: "Remove event handlers"
    Intents->>Intents: "Detach from intent service"
    
    App->>Super: "super().default_shutdown()"
    Super->>Super: "Execute standard shutdown"
    
    alt _dedicated_bus is True
        App->>Bus: "bus.close()"
        Note over Bus: "Close dedicated connection"
    end
    
    Note over App: "Application shutdown complete"
```

**Application Shutdown Sequence**

The `default_shutdown` method extends the base shutdown process:

1. **Clear Intents**: Remove all intent registrations and event handlers
2. **Parent Shutdown**: Execute standard skill shutdown procedures
3. **Bus Management**: Close dedicated bus connection if owned by application

This ensures applications can be cleanly shut down and restarted without leaving stale registrations.

Sources: [ovos_workshop/app.py:43-50]()

## Usage Patterns

Applications are typically used for:

- **Standalone GUI Applications**: Applications with rich user interfaces that don't require voice interaction
- **Background Services**: Long-running processes that provide services to other components
- **Utility Applications**: Tools and utilities that can be invoked directly without intent processing
- **Development Tools**: Testing and debugging applications that need access to OVOS infrastructure

The framework provides the flexibility to create skill-like applications while maintaining independence from the intent service and skill management systems.

Sources: [ovos_workshop/app.py:1-93]()

---

# Page: Specialized Skill Types

# Specialized Skill Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/decorators/killable.py](ovos_workshop/decorators/killable.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/auto_translatable.py](ovos_workshop/skills/auto_translatable.py)
- [ovos_workshop/skills/common_query_skill.py](ovos_workshop/skills/common_query_skill.py)
- [ovos_workshop/skills/fallback.py](ovos_workshop/skills/fallback.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)
- [test/unittests/test_intent.py](test/unittests/test_intent.py)

</details>



This document covers the various specialized skill types that extend the base `OVOSSkill` class to provide specific functionality patterns. These specialized types handle common use cases like fallback processing, question answering, media playback, multi-language support, and idle display management.

For information about the core skill framework and base `OVOSSkill` class, see [Core Skill Framework](#2). For media and playback-specific skills, see [Media and Playback Framework](#4).

## Overview

The OVOS workshop provides several specialized skill base classes that extend `OVOSSkill` with specific capabilities:

| Skill Type | Purpose | Key Features |
|------------|---------|-------------|
| `FallbackSkill` | Handle unmatched utterances | Priority-based processing, consume/observe patterns |
| `CommonQuerySkill` | Answer questions | Confidence scoring, query matching, deprecated |
| `UniversalSkill` | Multi-language support | Auto-translation of input/output |
| `IdleDisplaySkill` | Manage idle screens | Homescreen integration, display management |

### Skill Type Hierarchy

```mermaid
graph TD
    OVOSSkill["OVOSSkill"]
    FallbackSkill["FallbackSkill"]
    CommonQuerySkill["CommonQuerySkill"]
    UniversalSkill["UniversalSkill"]
    IdleDisplaySkill["IdleDisplaySkill"]
    
    UniversalFallback["UniversalFallback"]
    UniversalCommonQuerySkill["UniversalCommonQuerySkill"]
    
    OVOSSkill --> FallbackSkill
    OVOSSkill --> CommonQuerySkill
    OVOSSkill --> UniversalSkill
    OVOSSkill --> IdleDisplaySkill
    
    UniversalSkill --> UniversalFallback
    FallbackSkill --> UniversalFallback
    
    UniversalSkill --> UniversalCommonQuerySkill
    CommonQuerySkill --> UniversalCommonQuerySkill
    
    subgraph "Core Extensions"
        FallbackSkill
        CommonQuerySkill
        IdleDisplaySkill
    end
    
    subgraph "Translation Layer"
        UniversalSkill
        UniversalFallback
        UniversalCommonQuerySkill
    end
```

Sources: [ovos_workshop/skills/__init__.py:1-7](), [ovos_workshop/skills/auto_translatable.py:14-464]()

## Fallback Skills

`FallbackSkill` handles utterances that don't match any regular intents. Multiple fallback skills work together in a priority-based system to provide responses when no other skill can handle the user's input.

### Priority System

Fallback skills use a numeric priority system where lower numbers are processed first:

| Priority Range | Purpose |
|---------------|---------|
| 0-4 | High-priority fallbacks before medium-confidence Padatious |
| 5-89 | Medium-priority fallbacks between medium and low Padatious |
| 90-100 | Low-priority fallbacks after all other intent matches |

### Fallback Processing Flow

```mermaid
graph TD
    UR["User Request"]
    IP["Intent Processing"]
    NM["No Match Found"]
    FS["Fallback Service"]
    
    FB1["Priority 0-4<br/>Fallbacks"]
    FB2["Priority 5-89<br/>Fallbacks"]
    FB3["Priority 90-100<br/>Fallbacks"]
    
    FH1["fallback_handler_1"]
    FH2["fallback_handler_2"]
    FH3["fallback_handler_n"]
    
    RES["Response Generated"]
    FAIL["No Response"]
    
    UR --> IP
    IP --> NM
    NM --> FS
    
    FS --> FB1
    FB1 --> FB2
    FB2 --> FB3
    
    FB1 --> FH1
    FB2 --> FH2
    FB3 --> FH3
    
    FH1 --> RES
    FH2 --> RES
    FH3 --> RES
    
    FH1 --> FAIL
    FH2 --> FAIL
    FH3 --> FAIL
```

### Key Methods and Registration

The `FallbackSkill` class provides these essential methods:

- `register_fallback(handler, priority)` - Register a fallback handler with specific priority
- `can_answer(utterances, lang)` - Check if skill can handle the query
- `remove_fallback(handler)` - Remove a registered fallback handler

```python
# Example fallback registration pattern
def initialize(self):
    self.register_fallback(self.handle_fallback, 50)

def handle_fallback(self, message):
    # Process fallback request
    # Return True if handled, False otherwise
    return False
```

### Message Bus Integration

Fallback skills communicate through specific message bus events:

- `ovos.skills.fallback.ping` - Check if skill can handle fallbacks
- `ovos.skills.fallback.{skill_id}.request` - Handle fallback request
- `ovos.skills.fallback.{skill_id}.response` - Return fallback result

Sources: [ovos_workshop/skills/fallback.py:30-262]()

## Common Query Skills

`CommonQuerySkill` provides a framework for question-answering skills. **Note: This class is deprecated in favor of the `@common_query` decorator pattern with regular `OVOSSkill`.**

### Match Levels and Confidence

Common Query Skills use confidence levels to indicate match quality:

```python
class CQSMatchLevel(IntEnum):
    EXACT = 1      # Specific answer for the question
    CATEGORY = 2   # Answer from a category in the query  
    GENERAL = 3    # Processed as a general query
```

### Query Processing Flow

```mermaid
graph TD
    QP["question:query"]
    CQS["CommonQuerySkill"]
    MATCH["CQS_match_query_phrase"]
    CONF["__calc_confidence"]
    RESP["question:response"]
    ACT["question:action"]
    CQSA["CQS_action"]
    
    QP --> CQS
    CQS --> MATCH
    MATCH --> CONF
    CONF --> RESP
    RESP --> ACT
    ACT --> CQSA
    
    subgraph "Confidence Calculation"
        CONF --> TOK["Token Matching"]
        CONF --> REL["Relevance Scoring"]
        CONF --> LEN["Answer Length"]
    end
```

### Abstract Methods

Skills extending `CommonQuerySkill` must implement:

- `CQS_match_query_phrase(phrase)` - Return match data or None
- `CQS_action(phrase, data)` - Optional additional actions when selected

### Confidence Calculation Factors

The confidence calculation considers multiple factors:

| Factor | Weight/Purpose |
|--------|---------------|
| `TOPIC_MATCH_RELEVANCE` | Points for topic words found in answer (5 points) |
| `RELEVANCE_MULTIPLIER` | Boost relevance above other factors (2x) |
| `MAX_ANSWER_LEN_FOR_CONFIDENCE` | Cap answer length consideration (50 words) |
| `WORD_COUNT_DIVISOR` | Reduce bias for word length (100) |

Sources: [ovos_workshop/skills/common_query_skill.py:25-287]()

## Universal and Translatable Skills

The Universal skill types provide automatic translation capabilities, allowing skills to operate in one internal language while handling input/output in any language.

### UniversalSkill Core Concepts

`UniversalSkill` automatically translates between the user's language and the skill's `internal_language`:

- **Input Translation**: User utterances → `internal_language`
- **Output Translation**: Skill responses → user's language
- **Resource Loading**: All resources loaded in `internal_language`

### Translation Architecture

```mermaid
graph LR
    UI["User Input<br/>(any language)"]
    DET["detect_language"]
    TRANS_IN["translate_utterance"]
    SKILL["Skill Logic<br/>(internal_language)"]
    TRANS_OUT["translate_utterance"]
    UO["User Output<br/>(original language)"]
    
    UI --> DET
    DET --> TRANS_IN
    TRANS_IN --> SKILL
    SKILL --> TRANS_OUT
    TRANS_OUT --> UO
    
    subgraph "Translation Layer"
        DET
        TRANS_IN
        TRANS_OUT
    end
```

### Universal Skill Variants

Three universal skill types combine translation with specialized functionality:

| Class | Combines | Purpose |
|-------|----------|---------|
| `UniversalSkill` | Base translation | Standard skills with auto-translation |
| `UniversalFallback` | `UniversalSkill` + `FallbackSkill` | Fallback handling with translation |
| `UniversalCommonQuerySkill` | `UniversalSkill` + `CommonQuerySkill` | Q&A with translation |

### Configuration Parameters

```python
def __init__(self, 
             internal_language=None,     # Skill's internal language
             translate_tags=True,        # Translate adapt entities
             autodetect=False,          # Auto-detect input language
             translate_keys=None):      # Keys to translate in message.data
```

### Translation Message Handling

Universal skills wrap intent handlers to automatically translate messages:

```python
def create_universal_handler(self, handler):
    def universal_intent_handler(message):
        message = self.translate_message(message)
        handler(message)
    return universal_intent_handler
```

Sources: [ovos_workshop/skills/auto_translatable.py:14-464]()

## Idle Display Skills

`IdleDisplaySkill` manages what appears on a device's display when no other skill is actively using it. This includes home screens, clock displays, or any idle state visualization.

### Homescreen Manager Integration

```mermaid
graph TD
    IDS["IdleDisplaySkill"]
    HSM["Homescreen Manager"]
    REG["register_homescreen"]
    ACT["handle_homescreen_request"]
    IDLE["handle_idle"]
    
    IDS --> REG
    REG --> HSM
    HSM --> ACT
    ACT --> IDLE
    
    subgraph "Message Bus Events"
        PING["homescreen.manager.reload.list"]
        ADD["homescreen.manager.add"]
        ACTIVATE["homescreen.manager.activate.display"]
        REMOVE["homescreen.manager.remove"]
    end
    
    REG --> ADD
    PING --> REG
    ACTIVATE --> ACT
    REMOVE --> HSM
```

### Abstract Methods

Skills extending `IdleDisplaySkill` must implement:

```python
@abc.abstractmethod
def handle_idle(self):
    """Override this method to display the idle screen."""
    raise NotImplementedError("Subclass must override the handle_idle method")
```

### Lifecycle Management

The skill automatically:
- Registers with the homescreen manager on initialization
- Responds to homescreen activation requests  
- Removes itself from the homescreen manager on shutdown

### Message Bus Events

| Event | Purpose |
|-------|---------|
| `homescreen.manager.add` | Register this skill as idle display |
| `homescreen.manager.activate.display` | Request to show idle screen |
| `homescreen.manager.reload.list` | Re-register with manager |
| `homescreen.manager.remove` | Unregister from manager |

Sources: [ovos_workshop/skills/idle_display_skill.py:21-94]()

## Specialized Skill Integration

### Message Bus Event Patterns

Each specialized skill type uses specific message bus patterns for integration:

```mermaid
graph TD
    subgraph "FallbackSkill Events"
        FP["ovos.skills.fallback.ping"]
        FR["ovos.skills.fallback.{skill_id}.request"]
        FRESP["ovos.skills.fallback.{skill_id}.response"]
    end
    
    subgraph "CommonQuerySkill Events"
        QQ["question:query"]
        QA["question:action"]
        CQP["ovos.common_query.ping"]
    end
    
    subgraph "IdleDisplaySkill Events"
        HMA["homescreen.manager.add"]
        HMAD["homescreen.manager.activate.display"]
        HMR["homescreen.manager.reload.list"]
        HMRM["homescreen.manager.remove"]
    end
    
    subgraph "Universal Translation"
        TM["translate_message"]
        TU["translate_utterance"]
        UH["create_universal_handler"]
    end
```

### Decorator Integration

Specialized skills work with the OVOS decorator system:

- `@killable_event` - Used in fallback request handling
- `@resting_handler` - Equivalent to `IdleDisplaySkill`
- `@common_query` - Modern replacement for `CommonQuerySkill`

Sources: [ovos_workshop/decorators/killable.py:24-125](), [ovos_workshop/skills/fallback.py:166-168]()

---

# Page: Fallback Skills

# Fallback Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/killable.py](ovos_workshop/decorators/killable.py)
- [ovos_workshop/skills/auto_translatable.py](ovos_workshop/skills/auto_translatable.py)
- [ovos_workshop/skills/common_query_skill.py](ovos_workshop/skills/common_query_skill.py)
- [ovos_workshop/skills/fallback.py](ovos_workshop/skills/fallback.py)
- [test/unittests/test_intent.py](test/unittests/test_intent.py)

</details>



## Purpose and Scope

Fallback skills provide a safety net for handling user utterances that don't match any regular intents in the OpenVoiceOS system. When Adapt and Padatious intent parsers fail to find a suitable match, the fallback system activates to process these unmatched utterances in priority order. 

For information about question-answering skills that work alongside fallbacks, see [Common Query Skills](#3.2). For multi-language fallback implementations, see [Universal and Translatable Skills](#3.3).

Sources: [ovos_workshop/skills/fallback.py:30-50]()

## Class Architecture

The `FallbackSkill` class extends `OVOSSkill` and implements a priority-based handler system for processing unmatched utterances. The architecture supports both legacy and modern fallback processing approaches.

```mermaid
classDiagram
    class OVOSSkill {
        +bus: MessageBusClient
        +skill_id: str
        +add_event()
        +_register_system_event_handlers()
    }
    
    class FallbackSkill {
        +_fallback_handlers: List
        +fallback_config: dict
        +priority: int
        +can_answer(utterances, lang): bool
        +register_fallback(handler, priority)
        +remove_fallback(handler)
        +_handle_fallback_request(message)
        +_handle_fallback_ack(message)
        +make_intent_failure_handler(bus)
    }
    
    class UniversalFallback {
        +internal_language: str
        +create_universal_fallback_handler()
        +translate_message()
    }
    
    OVOSSkill <|-- FallbackSkill
    FallbackSkill <|-- UniversalFallback
    
    FallbackSkill --> "registers" MessageBusClient : ovos.skills.fallback events
    FallbackSkill --> "uses" killable_event : timeout protection
```

The `FallbackSkill` class maintains a list of `_fallback_handlers` as priority-handler tuples and communicates with ovos-core through skill-specific message bus events.

Sources: [ovos_workshop/skills/fallback.py:30-31](), [ovos_workshop/skills/fallback.py:109-111](), [ovos_workshop/skills/auto_translatable.py:314-327]()

## Priority System

Fallback skills use a numeric priority system to determine handler execution order. Lower numbers indicate higher priority and are called first.

```mermaid
graph TD
    A["User Utterance"] --> B["Primary Intent Processing<br/>(Adapt/Padatious)"]
    B -->|"No Match"| C["Fallback Processing<br/>Priority 0-100+"]
    
    C --> D["High Priority<br/>0-4<br/>Before medium-confidence Padatious"]
    C --> E["Medium Priority<br/>5-89<br/>Between medium and low Padatious"]  
    C --> F["Low Priority<br/>90-100<br/>After all other intent matches"]
    
    D --> G["Handler Execution<br/>Lowest number first"]
    E --> G
    F --> G
    
    G -->|"Handler returns True"| H["Utterance Consumed<br/>Processing stops"]
    G -->|"Handler returns False"| I["Try next handler"]
    I --> G
    G -->|"No handlers succeed"| J["Utterance unhandled"]
```

The priority ranges serve specific purposes in the intent processing pipeline, with handlers numbered 0-4 getting preference over medium-confidence Padatious matches.

Sources: [ovos_workshop/skills/fallback.py:37-49](), [ovos_workshop/skills/fallback.py:114-126]()

## Handler Registration and Management

Fallback handlers are registered with specific priorities and can be removed individually or collectively. The skill automatically handles message bus registration and cleanup.

### Registration Process

```mermaid
sequenceDiagram
    participant S as FallbackSkill
    participant B as MessageBus
    participant C as ovos-core
    
    S->>S: register_fallback(handler, priority)
    S->>S: _fallback_handlers.append((priority, handler))
    S->>B: emit("ovos.skills.fallback.register")
    B->>C: skill registration with priority
    S->>B: on(f"ovos.skills.fallback.{skill_id}", handler)
    
    Note over S,C: Handler now ready for fallback requests
```

The `register_fallback` method adds handlers to the internal list and emits registration messages to notify ovos-core of the skill's fallback capability.

```python
# Example handler registration
def my_fallback_handler(self, message):
    utterance = message.data.get("utterance", "")
    if self.can_handle_utterance(utterance):
        self.speak("I can help with that!")
        return True  # Consume the utterance
    return False  # Let other handlers try

# Register with priority 50
self.register_fallback(my_fallback_handler, 50)
```

Sources: [ovos_workshop/skills/fallback.py:203-217](), [ovos_workshop/skills/fallback.py:219-237]()

## Message Flow and Processing

The modern fallback system uses skill-specific message events rather than a global handler registry. This provides better isolation and timeout handling.

```mermaid
sequenceDiagram
    participant U as User
    participant C as ovos-core
    participant F1 as FallbackSkill1<br/>(priority 10)
    participant F2 as FallbackSkill2<br/>(priority 50)
    participant B as MessageBus
    
    U->>C: "unmatched utterance"
    C->>B: emit("ovos.skills.fallback.ping")
    B->>F1: _handle_fallback_ack()
    B->>F2: _handle_fallback_ack()
    F1->>B: emit("ovos.skills.fallback.pong", can_handle=True)
    F2->>B: emit("ovos.skills.fallback.pong", can_handle=True)
    
    C->>F1: emit(f"ovos.skills.fallback.{skill_id}.request")
    F1->>F1: _handle_fallback_request()
    F1->>F1: try each handler by priority
    F1->>B: emit(f"ovos.skills.fallback.{skill_id}.response", result=False)
    
    C->>F2: emit(f"ovos.skills.fallback.{skill_id}.request") 
    F2->>F2: _handle_fallback_request()
    F2->>F2: handler succeeds
    F2->>B: emit(f"ovos.skills.fallback.{skill_id}.response", result=True)
    
    Note over C,F2: Processing stops, utterance handled
```

The `_handle_fallback_request` method is decorated with `@killable_event` to support timeout handling when fallback processing takes too long.

Sources: [ovos_workshop/skills/fallback.py:145-158](), [ovos_workshop/skills/fallback.py:166-201](), [ovos_workshop/decorators/killable.py:40-55]()

## Configuration and Customization

Fallback skills support configuration-based priority overrides and capability detection through the `can_answer` method.

### Priority Configuration

The skill priority can be overridden in configuration:

```python
# Configuration example
{
  "skills": {
    "fallbacks": {
      "fallback_priorities": {
        "skill-chatgpt.openai": 85,
        "skill-wolfram-alpha.mycroftai": 10
      }
    }
  }
}
```

The priority resolution follows this hierarchy:
1. Configured `fallback_priorities` for the skill ID
2. Minimum priority of registered handlers  
3. Default value of 101 (no handlers registered)

### Capability Detection

Skills can override the `can_answer` method to validate whether they can handle specific utterances:

```python
def can_answer(self, utterances: List[str], lang: str) -> bool:
    """Check if skill can answer the particular question"""
    for utterance in utterances:
        if any(keyword in utterance.lower() for keyword in self.supported_keywords):
            return True
    return False
```

Sources: [ovos_workshop/skills/fallback.py:51-52](), [ovos_workshop/skills/fallback.py:121-126](), [ovos_workshop/skills/fallback.py:128-137]()

## Implementation Guidelines

### Decorated Handlers

Fallback handlers can be registered automatically using the `@fallback` decorator:

```python
from ovos_workshop.decorators import fallback

class MyFallbackSkill(FallbackSkill):
    @fallback(priority=20)
    def handle_general_questions(self, message):
        utterance = message.data.get("utterance", "")
        if "what is" in utterance.lower():
            self.speak("That's an interesting question!")
            return True
        return False
```

The `_register_decorated` method automatically discovers and registers these decorated methods during skill initialization.

### Error Handling and Cleanup

Fallback skills should properly handle errors and perform cleanup:

```python
def default_shutdown(self):
    """Clean shutdown removes all handlers"""
    self.bus.emit(Message("ovos.skills.fallback.deregister", 
                         {"skill_id": self.skill_id}))
    self.bus.remove_all_listeners(f"ovos.skills.fallback.{self.skill_id}")
    super().default_shutdown()
```

### Timeout Protection

The `@killable_event` decorator protects against hanging fallback handlers by enforcing timeouts and providing cleanup callbacks.

Sources: [ovos_workshop/skills/fallback.py:248-261](), [ovos_workshop/skills/fallback.py:239-246](), [ovos_workshop/skills/fallback.py:160-164]()

---

# Page: Common Query Skills

# Common Query Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/killable.py](ovos_workshop/decorators/killable.py)
- [ovos_workshop/skills/auto_translatable.py](ovos_workshop/skills/auto_translatable.py)
- [ovos_workshop/skills/common_query_skill.py](ovos_workshop/skills/common_query_skill.py)
- [ovos_workshop/skills/fallback.py](ovos_workshop/skills/fallback.py)
- [test/unittests/test_intent.py](test/unittests/test_intent.py)

</details>



## Purpose and Scope

This document covers the Common Query Skills framework within OVOS Workshop, which provides infrastructure for skills that answer factual questions and provide information responses. Common Query Skills are designed to work cooperatively with other query-capable skills to provide the best available answer to user questions.

For information about fallback skills that handle unmatched utterances, see [Fallback Skills](#3.1). For details about the newer decorator-based approach, see [Decorators and Annotations](#6.3).

## Overview

Common Query Skills are specialized skills designed for answering factual questions and providing information. The framework enables multiple skills to compete to answer questions, with the system selecting the most confident response. Originally implemented through the `CommonQuerySkill` base class, the framework has evolved to support decorator-based implementations for better integration with modern OVOS architecture.

```mermaid
graph TB
    subgraph "Query Processing Flow"
        UserQuery["User: What is the weather?"]
        QueryService["ovos.common_query.ping"]
        SkillResponse["CQS_match_query_phrase()"]
        ConfidenceCalc["__calc_confidence()"]
        BestAnswer["question:action"]
        CQSAction["CQS_action()"]
    end
    
    subgraph "Skills Ecosystem"
        WeatherSkill["Weather Skill"]
        WikiSkill["Wikipedia Skill"]
        NewsSkill["News Skill"]
    end
    
    UserQuery --> QueryService
    QueryService --> WeatherSkill
    QueryService --> WikiSkill  
    QueryService --> NewsSkill
    WeatherSkill --> SkillResponse
    WikiSkill --> SkillResponse
    NewsSkill --> SkillResponse
    SkillResponse --> ConfidenceCalc
    ConfidenceCalc --> BestAnswer
    BestAnswer --> CQSAction
```

Sources: [ovos_workshop/skills/common_query_skill.py:50-287]()

## CommonQuerySkill Class (Deprecated)

The `CommonQuerySkill` class provides the original implementation for question-answering skills. While deprecated in favor of decorator-based approaches, it remains functional and demonstrates the core concepts of the Common Query framework.

### Class Hierarchy

```mermaid
graph TD
    OVOSSkill["OVOSSkill"] --> CommonQuerySkill["CommonQuerySkill"]
    CommonQuerySkill --> UniversalCommonQuerySkill["UniversalCommonQuerySkill"]
    UniversalSkill["UniversalSkill"] --> UniversalCommonQuerySkill
    
    subgraph "Key Components"
        CQSMatchLevel["CQSMatchLevel Enum"]
        ConfidenceCalc["__calc_confidence()"]
        NoiseRemoval["remove_noise()"]
        QueryHandler["__handle_question_query()"]
    end
    
    CommonQuerySkill --> CQSMatchLevel
    CommonQuerySkill --> ConfidenceCalc
    CommonQuerySkill --> NoiseRemoval
    CommonQuerySkill --> QueryHandler
```

Sources: [ovos_workshop/skills/common_query_skill.py:50-75](), [ovos_workshop/skills/auto_translatable.py:376-391]()

### Match Levels and Confidence

The framework uses `CQSMatchLevel` to categorize response quality:

| Match Level | Value | Description | Base Confidence |
|-------------|-------|-------------|-----------------|
| `EXACT` | 1 | Specific answer found | 0.9 |
| `CATEGORY` | 2 | Answer from related category | 0.6 |
| `GENERAL` | 3 | General query processing | 0.5 |

```mermaid
graph LR
    subgraph "Confidence Calculation"
        MatchLevel["CQSMatchLevel"] --> BaseConf["Base Confidence"]
        ConsumedPct["Consumed Percentage"] --> FinalConf["Final Confidence"]
        NumSentences["Sentence Count"] --> FinalConf
        Relevance["Topic Relevance"] --> FinalConf
        WordCount["Word Count Modifier"] --> FinalConf
        BaseConf --> FinalConf
    end
    
    subgraph "Relevance Factors"
        TOPIC_MATCH_RELEVANCE["TOPIC_MATCH_RELEVANCE = 5"]
        RELEVANCE_MULTIPLIER["RELEVANCE_MULTIPLIER = 2"]
        MAX_ANSWER_LEN_FOR_CONFIDENCE["MAX_ANSWER_LEN = 50"]
        WORD_COUNT_DIVISOR["WORD_COUNT_DIVISOR = 100"]
    end
```

Sources: [ovos_workshop/skills/common_query_skill.py:25-48](), [ovos_workshop/skills/common_query_skill.py:198-242]()

## Query Processing Pipeline

The Common Query framework follows a specific message flow for processing questions:

```mermaid
sequenceDiagram
    participant User
    participant QueryService as "Query Service"
    participant CQSkill as "CommonQuerySkill"
    participant SkillLogic as "Skill Logic"
    
    User->>QueryService: "What is Python?"
    QueryService->>CQSkill: ovos.common_query.ping
    CQSkill->>QueryService: ovos.common_query.pong
    QueryService->>CQSkill: question:query
    CQSkill->>CQSkill: __handle_question_query()
    CQSkill->>SkillLogic: CQS_match_query_phrase()
    SkillLogic->>CQSkill: (match, level, answer, callback)
    CQSkill->>CQSkill: __calc_confidence()
    CQSkill->>QueryService: Response with confidence
    QueryService->>CQSkill: question:action (if selected)
    CQSkill->>SkillLogic: CQS_action()
    CQSkill->>User: speak(answer)
```

Sources: [ovos_workshop/skills/common_query_skill.py:107-124](), [ovos_workshop/skills/common_query_skill.py:131-166](), [ovos_workshop/skills/common_query_skill.py:244-259]()

### Core Methods

#### `CQS_match_query_phrase()`
Abstract method that skills must implement to process queries:

```python
@abstractmethod
def CQS_match_query_phrase(self, phrase: str) -> Optional[Tuple[str, CQSMatchLevel, Optional[dict]]]:
    """
    Returns: (matched_portion, confidence_level, callback_data) or None
    """
```

#### `CQS_action()`
Optional method called when the skill's answer is selected:

```python
def CQS_action(self, phrase: str, data: dict):
    """
    Perform additional actions if skill is selected
    """
```

Sources: [ovos_workshop/skills/common_query_skill.py:261-286]()

## Noise Word Filtering

The framework includes noise word removal to extract the essence of questions:

```mermaid
graph LR
    subgraph "Noise Filtering Process"
        RawPhrase["Raw Phrase: 'What is the weather like today?'"]
        NoiseWords["Noise Words: ['what', 'is', 'the', 'like']"]
        CleanPhrase["Clean Phrase: 'weather today'"]
        
        RawPhrase --> NoiseFilter["remove_noise()"]
        NoiseWords --> NoiseFilter
        NoiseFilter --> CleanPhrase
    end
    
    subgraph "File Structure"
        LocaleDir["locale/{lang}/noise_words.list"]
        DefaultRes["ovos_workshop/locale/{lang}/noise_words.list"]
    end
    
    LocaleDir --> NoiseFilter
    DefaultRes --> NoiseFilter
```

Sources: [ovos_workshop/skills/common_query_skill.py:76-91](), [ovos_workshop/skills/common_query_skill.py:182-196]()

## Universal Common Query Skills

The `UniversalCommonQuerySkill` extends the Common Query framework with automatic translation capabilities:

```mermaid
graph TB
    subgraph "Translation Flow"
        QueryLang["Query (any language)"]
        InternalLang["Internal Language Processing"]
        ResponseTx["Response Translation"]
        UserLang["User Language Response"]
    end
    
    subgraph "Class Structure"
        UniversalSkill["UniversalSkill"]
        CommonQuerySkill["CommonQuerySkill"]
        UniversalCQS["UniversalCommonQuerySkill"]
        
        UniversalSkill --> UniversalCQS
        CommonQuerySkill --> UniversalCQS
    end
    
    QueryLang --> InternalLang
    InternalLang --> ResponseTx
    ResponseTx --> UserLang
    
    subgraph "Key Methods"
        HandleQueryAction["__handle_query_action()"]
        GetCQ["__get_cq()"]
        RemoveNoise["remove_noise()"]
    end
    
    UniversalCQS --> HandleQueryAction
    UniversalCQS --> GetCQ
    UniversalCQS --> RemoveNoise
```

### Translation Process

The Universal Common Query Skill automatically handles language translation:

1. **Input Translation**: Queries are translated from `self.lang` to `self.internal_language`
2. **Processing**: Skills process queries in their internal language
3. **Output Translation**: Responses are translated back to the user's language

Sources: [ovos_workshop/skills/auto_translatable.py:376-448]()

## Event Handlers and Message Flow

Common Query Skills register specific message bus handlers:

| Event | Handler | Purpose |
|-------|---------|---------|
| `ovos.common_query.ping` | `__handle_common_query_ping()` | Announce skill availability |
| `question:query` | `__handle_question_query()` | Process incoming queries |
| `question:action` | `__handle_query_action()` | Execute selected responses |

```mermaid
graph LR
    subgraph "Message Bus Events"
        Ping["ovos.common_query.ping"]
        Pong["ovos.common_query.pong"]
        Query["question:query"]
        Action["question:action"]
    end
    
    subgraph "Skill Registration"
        BindMethod["bind()"]
        AddEvent["add_event()"]
        SkillAnnounce["Skill Announcement"]
    end
    
    subgraph "Response Data"
        SkillID["skill_id"]
        IsClassicCQ["is_classic_cq: True"]
        Confidence["confidence"]
        Answer["answer"]
        CallbackData["callback_data"]
    end
    
    Ping --> Pong
    Query --> Action
    BindMethod --> AddEvent
    AddEvent --> SkillAnnounce
    Pong --> SkillID
    Pong --> IsClassicCQ
    Action --> Confidence
    Action --> Answer
    Action --> CallbackData
```

Sources: [ovos_workshop/skills/common_query_skill.py:107-124](), [ovos_workshop/skills/common_query_skill.py:126-129]()

## Deprecation and Migration

The `CommonQuerySkill` class is deprecated as of version 4.0.0 in favor of decorator-based implementations:

```python
# Deprecated approach
class MyQuerySkill(CommonQuerySkill):
    def CQS_match_query_phrase(self, phrase):
        # Implementation
        pass

# Recommended approach
from ovos_workshop.decorators import common_query

class MyQuerySkill(OVOSSkill):
    @common_query
    def handle_query(self, phrase):
        # Implementation
        pass
```

The deprecated class emits warnings and directs developers to use the `@common_query` decorator with regular `OVOSSkill` instances for better integration with modern OVOS architecture.

Sources: [ovos_workshop/skills/common_query_skill.py:62-67]()

---

# Page: Universal and Translatable Skills

# Universal and Translatable Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/killable.py](ovos_workshop/decorators/killable.py)
- [ovos_workshop/skills/auto_translatable.py](ovos_workshop/skills/auto_translatable.py)
- [ovos_workshop/skills/common_query_skill.py](ovos_workshop/skills/common_query_skill.py)
- [ovos_workshop/skills/fallback.py](ovos_workshop/skills/fallback.py)
- [test/unittests/test_intent.py](test/unittests/test_intent.py)

</details>



This document covers the auto-translation capabilities provided by OVOS Workshop for creating multilingual skills. Universal skills automatically translate user input to a skill's internal language and translate skill responses back to the user's language, enabling skills to work across languages without manual translation of all content.

For information about regular skill types without auto-translation, see [Specialized Skill Types](#3). For fallback and common query functionality without translation, see [Fallback Skills](#3.1) and [Common Query Skills](#3.2).

## Overview and Purpose

The universal skill framework enables skill developers to write skills in one language while making them automatically work in any supported language. This is achieved through automatic translation of:

- User utterances from the session language to the skill's internal language
- Skill responses from the internal language back to the session language
- Intent entities and adaptation data between languages
- Dialog and response content during speech synthesis

The framework provides three main universal skill classes that extend the base skill functionality with translation capabilities:

| Class | Purpose | Base Classes |
|-------|---------|--------------|
| `UniversalSkill` | Auto-translating base skill | `OVOSSkill` |
| `UniversalFallback` | Auto-translating fallback skill | `UniversalSkill`, `FallbackSkill` |
| `UniversalCommonQuerySkill` | Auto-translating question-answering skill | `UniversalSkill`, `CommonQuerySkill` |

Sources: [ovos_workshop/skills/auto_translatable.py:14-464]()

## Translation Architecture

The translation system operates by intercepting messages at key points in the skill lifecycle and applying translation between the session language (`self.lang`) and the skill's internal language (`self.internal_language`).

### Translation Flow Diagram

```mermaid
graph TD
    UI["User Input in Session Language"] --> TM["translate_message()"]
    TM --> IL["Intent Handler receives Internal Language"]
    IL --> SL["Skill Logic processes Internal Language"]
    SL --> SR["Skill Response in Internal Language"]
    SR --> TS["translate_utterance() in speak()"]
    TS --> UO["User Output in Session Language"]
    
    TM --> TK["Translate Keys: utterance, utterances"]
    TM --> TT["Translate Tags: __tags__ entities"]
    
    IL --> RIF["register_intent_file()"]
    IL --> RI["register_intent()"]
    IL --> UH["create_universal_handler()"]
    
    TS --> META["Translation metadata stored"]
    
    subgraph "Language Detection"
        LD["detect_language()"]
        AD["autodetect mode"]
        SLD["Session language"]
    end
    
    TM --> LD
    TS --> LD
```

### Core UniversalSkill Class

The `UniversalSkill` class provides the foundation for auto-translation by overriding key methods in the skill lifecycle:

**Initialization Parameters:**
- `internal_language`: The language the skill logic operates in
- `translate_tags`: Whether to translate Adapt entity tags
- `autodetect`: Whether to detect language regardless of session settings
- `translate_keys`: Message data keys to translate (default: `["utterance", "utterances"]`)

**Key Translation Methods:**

```mermaid
graph LR
    UM["translate_message()"] --> TU["translate_utterance()"]
    DL["detect_language()"] --> TU
    CUH["create_universal_handler()"] --> UM
    RI["register_intent()"] --> CUH
    RIF["register_intent_file()"] --> CUH
    SP["speak()"] --> TU
```

The `translate_message()` method processes incoming messages by translating specified keys and entity tags from the session language to the internal language. The `speak()` method translates output from the internal language back to the session language.

Sources: [ovos_workshop/skills/auto_translatable.py:14-313]()

## Universal Skill Types

### UniversalFallback

The `UniversalFallback` class combines auto-translation with fallback handling capabilities. It ensures fallback handlers receive utterances in the skill's internal language and can respond appropriately.

```mermaid
graph TD
    FR["Fallback Request"] --> TM["translate_message()"]
    TM --> UFH["Universal Fallback Handler"]
    UFH --> FH["Original Fallback Handler"]
    FH --> FR_CHECK{"Fallback Matched?"}
    FR_CHECK -->|Yes| AS["Activate Skill"]
    FR_CHECK -->|No| NR["No Response"]
    AS --> SR["Skill Response"]
    SR --> TS["translate_utterance()"]
    
    subgraph "Handler Creation"
        CUFH["create_universal_fallback_handler()"]
        RF["register_fallback()"]
        CUFH --> RF
    end
```

**Key Methods:**
- `create_universal_fallback_handler()`: Wraps fallback handlers with translation
- `register_fallback()`: Registers translated fallback handlers

Sources: [ovos_workshop/skills/auto_translatable.py:314-374]()

### UniversalCommonQuerySkill

The `UniversalCommonQuerySkill` enables question-answering skills to work across languages by translating both questions and answers.

```mermaid
graph TD
    QR["Query Request"] --> TQ["Translate Question"]
    TQ --> CQS["CQS_match_query_phrase()"]
    CQS --> TA["Translate Answer"]
    TA --> QA["Query Action"]
    
    subgraph "Translation Points"
        TQ --> IL["Internal Language"]
        TA --> SL["Session Language"]
        QA --> TQL["Translate Query for Action"]
    end
    
    subgraph "Internal Methods"
        HQA["__handle_query_action()"]
        GCQ["__get_cq()"]
        RN["remove_noise()"]
    end
    
    QR --> GCQ
    QA --> HQA
    CQS --> RN
```

**Translation Workflow:**
1. Input questions are translated to the internal language
2. `CQS_match_query_phrase()` processes questions in internal language
3. Answers are translated back to the session language
4. Query actions receive translated phrases

Sources: [ovos_workshop/skills/auto_translatable.py:376-464]()

## Configuration and Usage

### Basic Universal Skill Setup

```python
class MyUniversalSkill(UniversalSkill):
    def __init__(self):
        super().__init__(
            internal_language="en-us",  # Skill logic in English
            translate_tags=True,        # Translate entity tags
            autodetect=False,          # Use session language
            translate_keys=["utterance", "utterances"]
        )
```

### Language Resource Loading

Universal skills load resources from the internal language directory by default, overriding the base skill's language-loading behavior:

```mermaid
graph LR
    LR["_load_lang()"] --> ILD["internal_language directory"]
    ILD --> SR["SkillResources"]
    SR --> DF["Dialog Files"]
    SR --> VF["Vocab Files"]
    SR --> IF["Intent Files"]
    
    subgraph "Base Skill Behavior"
        BSL["Base: self.lang"]
    end
    
    subgraph "Universal Skill Behavior"
        USL["Universal: self.internal_language"]
    end
```

This ensures dialog rendering and vocabulary matching work in the skill's internal language while user interaction happens in any supported language.

### Translation Keys and Entity Handling

The framework automatically translates:

- **Message Data Keys**: Configurable through `translate_keys` parameter
- **Adapt Entities**: When `translate_tags=True`, the `__tags__` array is translated
- **Speech Output**: All `speak()` calls are automatically translated

```mermaid
graph TD
    MD["Message Data"] --> TK["translate_keys"]
    TK --> UT["utterance"]
    TK --> UTS["utterances"]
    
    MD --> TGS["__tags__"]
    TGS --> AE["Adapt Entities"]
    AE --> EK["entity.key"]
    
    SO["speak() output"] --> TU["translate_utterance()"]
    TU --> META["Translation metadata"]
```

Sources: [ovos_workshop/skills/auto_translatable.py:66-78](), [ovos_workshop/skills/auto_translatable.py:134-192](), [ovos_workshop/skills/auto_translatable.py:272-307]()

## Integration with Skill Framework

### Intent Registration Override

Universal skills override intent registration methods to wrap handlers with translation:

```mermaid
graph LR
    RI["register_intent()"] --> CUH["create_universal_handler()"]
    RIF["register_intent_file()"] --> CUH
    CUH --> UH["Universal Handler"]
    UH --> TM["translate_message()"]
    TM --> OH["Original Handler"]
    
    subgraph "Handler Wrapping"
        OH --> IL["Internal Language Processing"]
        IL --> SR["Skill Response"]
        SR --> TS["translate_utterance()"]
    end
```

### Converse Integration

The framework extends conversation handling to support translation:

```mermaid
graph TD
    CR["Converse Request"] --> HCR["_handle_converse_request()"]
    HCR --> TM["translate_message()"]
    TM --> BCR["Base Converse Handler"]
    BCR --> CR_RESP["Converse Response"]
    CR_RESP --> TS["Auto-translate if needed"]
```

### Message Bus Integration

Universal skills maintain compatibility with the OVOS message bus while adding translation layers:

| Message Type | Translation Point | Method |
|--------------|------------------|--------|
| Intent Messages | Input translation | `create_universal_handler()` |
| Fallback Requests | Input translation | `create_universal_fallback_handler()` |
| Query Requests | Bidirectional | `__get_cq()`, `__handle_query_action()` |
| Speak Messages | Output translation | `speak()` |
| Converse Messages | Input translation | `_handle_converse_request()` |

Sources: [ovos_workshop/skills/auto_translatable.py:193-271](), [ovos_workshop/skills/auto_translatable.py:309-312]()

---

# Page: Idle Display Skills

# Idle Display Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/__init__.py](ovos_workshop/__init__.py)
- [ovos_workshop/skills/__init__.py](ovos_workshop/skills/__init__.py)
- [ovos_workshop/skills/idle_display_skill.py](ovos_workshop/skills/idle_display_skill.py)

</details>



This document covers the `IdleDisplaySkill` class, a specialized skill type designed for managing device idle screens and homescreen functionality. Idle display skills control what appears on a device's display when it is not actively being used by other skills.

For information about other specialized skill types, see [Fallback Skills](#3.1), [Common Query Skills](#3.2), and [Universal Skills](#3.3). For media-related display functionality, see [OCP Common Playback Skills](#4.1).

## Purpose and Core Concepts

The `IdleDisplaySkill` class provides a framework for skills that manage the idle state display of OpenVoiceOS devices. This includes home screens, screensavers, ambient displays, and any content shown when the device is not actively responding to user input or running other skills.

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Idle Display** | Content shown when no other skill is using the display |
| **Homescreen Manager** | System service that coordinates display usage between skills |
| **Display Ownership** | Mechanism for skills to temporarily or indefinitely control the display |
| **Automatic Registration** | Skills automatically register themselves with the homescreen manager |

The idle display system is designed to be agnostic to display type - it works with touch screens (Mark II), LED arrays (Mark I), or any other display hardware.

*Sources: [ovos_workshop/skills/idle_display_skill.py:21-38]()*

## Class Hierarchy and Architecture

```mermaid
graph TD
    OVOSSkill["OVOSSkill"] --> IdleDisplaySkill["IdleDisplaySkill"]
    IdleDisplaySkill --> HomeScreenSkill["HomeScreenSkill Implementation"]
    IdleDisplaySkill --> ScreensaverSkill["Screensaver Implementation"] 
    IdleDisplaySkill --> AmbientDisplaySkill["Ambient Display Implementation"]
    
    IdleDisplaySkill --> handle_idle["handle_idle()"]
    IdleDisplaySkill --> register_homescreen["register_homescreen()"]
    IdleDisplaySkill --> handle_homescreen_request["handle_homescreen_request()"]
    
    HomescreenManager["Homescreen Manager"] --> IdleDisplaySkill
    MessageBus["Message Bus"] --> IdleDisplaySkill
    
    handle_idle -.-> |"Abstract Method"|ImplementationRequired["Must Override"]
```

The `IdleDisplaySkill` extends the base `OVOSSkill` class and requires implementing the abstract `handle_idle()` method. This design ensures that all idle display skills provide the core functionality needed for homescreen management.

*Sources: [ovos_workshop/skills/idle_display_skill.py:21]()*

## Implementation Requirements

### Abstract Method Implementation

All `IdleDisplaySkill` subclasses must implement the `handle_idle()` method:

```python
@abc.abstractmethod
def handle_idle(self):
    """
    Override this method to display the idle screen.
    """
    raise NotImplementedError("Subclass must override the handle_idle method")
```

This method is called whenever the homescreen manager activates this skill's idle display. The implementation should contain the logic to show the appropriate idle content.

*Sources: [ovos_workshop/skills/idle_display_skill.py:40-45]()*

### Automatic Event Registration

The skill automatically registers event handlers during initialization:

| Event | Handler | Purpose |
|-------|---------|---------|
| `homescreen.manager.activate.display` | `handle_homescreen_request()` | Responds to activation requests |
| `homescreen.manager.reload.list` | `register_homescreen()` | Re-registers when manager reloads |
| `mycroft.skills.shutdown` | `_remove_homescreen_on_shutdown()` | Cleanup on skill shutdown |

*Sources: [ovos_workshop/skills/idle_display_skill.py:47-55]()*

## Homescreen Manager Integration

```mermaid
sequenceDiagram
    participant Skill as "IdleDisplaySkill"
    participant Manager as "Homescreen Manager"
    participant Bus as "Message Bus"
    
    Note over Skill: Skill Initialization
    Skill->>Bus: emit("homescreen.manager.add")
    Bus->>Manager: Register skill for idle display
    
    Note over Manager: Display becomes idle
    Manager->>Bus: emit("homescreen.manager.activate.display")
    Bus->>Skill: handle_homescreen_request()
    
    alt Skill is selected for display
        Skill->>Skill: handle_idle()
        Skill->>Bus: emit("skill.idle.displayed")
    end
    
    Note over Skill: Skill shutdown
    Bus->>Skill: emit("mycroft.skills.shutdown")
    Skill->>Bus: emit("homescreen.manager.remove")
    Bus->>Manager: Unregister skill
```

### Registration Process

The skill automatically registers with the homescreen manager during initialization and when the manager requests a reload:

```python
def register_homescreen(self, message: Message = None):
    """
    Update the internal _homescreen_entry object
    for this skill and send it to the Home Screen Manager.
    """
    LOG.debug(f"Registering Homescreen {self.skill_id}")
    self.bus.emit(Message("homescreen.manager.add",
                          {"class": "IdleDisplaySkill",
                           "id": self.skill_id}))
```

*Sources: [ovos_workshop/skills/idle_display_skill.py:57-66]()*

### Activation Handling

When the homescreen manager decides to activate this skill's idle display:

```python
def handle_homescreen_request(self, message: Message):
    """
    Display this home screen if requested by the Home Screen Manager
    """
    if message.data["homescreen_id"] == self.skill_id:
        self.handle_idle()
        self.bus.emit(message.reply("skill.idle.displayed"))
```

The skill checks if the activation request is for this specific skill, calls the `handle_idle()` method, and confirms display activation.

*Sources: [ovos_workshop/skills/idle_display_skill.py:86-93]()*

## Event Flow and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Registered: register_homescreen()
    Registered --> Waiting: homescreen.manager.add sent
    
    Waiting --> Activating: homescreen.manager.activate.display
    Activating --> Displaying: handle_idle() called
    Displaying --> Waiting: Other skill takes display
    
    Waiting --> Reregistering: homescreen.manager.reload.list
    Reregistering --> Registered: register_homescreen()
    
    Waiting --> Shutting_Down: mycroft.skills.shutdown
    Displaying --> Shutting_Down: mycroft.skills.shutdown
    Shutting_Down --> Removed: homescreen.manager.remove sent
    Removed --> [*]
```

### Lifecycle Management

The skill manages its lifecycle through several key phases:

1. **Registration** - Automatic registration with homescreen manager during `_register_system_event_handlers()`
2. **Activation** - Response to manager requests to display idle content
3. **Display** - Active display of idle content via `handle_idle()`
4. **Cleanup** - Automatic removal from manager during skill shutdown

*Sources: [ovos_workshop/skills/idle_display_skill.py:47-84]()*

## Usage Patterns

### Basic Implementation Example

A typical idle display skill implementation structure:

```python
class MyHomeScreenSkill(IdleDisplaySkill):
    def handle_idle(self):
        # Display home screen content
        self.gui.show_page("homescreen.qml")
        # Or for non-GUI displays:
        # self.display_led_pattern()
        # self.show_text_display()
```

### Display Type Agnostic Design

The `IdleDisplaySkill` is designed to work with various display types:

| Display Type | Implementation Approach |
|--------------|------------------------|
| **Touch Screen** | Use GUI framework to show QML pages |
| **LED Array** | Control LED patterns and animations |
| **Text Display** | Show text-based information |
| **E-ink Display** | Update static or slowly-changing content |

### Coordination with Other Skills

The idle display system coordinates with other skills that use the display:

- **Temporary Display Usage** - Skills like Weather show content briefly then return to idle
- **Indefinite Display Usage** - Skills like Timer take control until user interaction
- **Priority Management** - Homescreen manager determines which content to show

*Sources: [ovos_workshop/skills/idle_display_skill.py:28-37]()*

## Message Bus Events

### Outbound Events

| Event | Data | Purpose |
|-------|------|---------|
| `homescreen.manager.add` | `{"class": "IdleDisplaySkill", "id": skill_id}` | Register skill with manager |
| `homescreen.manager.remove` | `{"id": skill_id}` | Unregister skill from manager |
| `skill.idle.displayed` | Reply to activation request | Confirm idle display is active |

### Inbound Events

| Event | Handler | Trigger |
|-------|---------|---------|
| `homescreen.manager.activate.display` | `handle_homescreen_request()` | Manager requests activation |
| `homescreen.manager.reload.list` | `register_homescreen()` | Manager requests re-registration |
| `mycroft.skills.shutdown` | `_remove_homescreen_on_shutdown()` | Skill shutdown cleanup |

*Sources: [ovos_workshop/skills/idle_display_skill.py:52-93]()*

---

# Page: Media and Playback Framework

# Media and Playback Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ovos_workshop/decorators/layers.py](ovos_workshop/decorators/layers.py)
- [ovos_workshop/decorators/ocp.py](ovos_workshop/decorators/ocp.py)
- [ovos_workshop/locale/en/cant_load_game.dialog](ovos_workshop/locale/en/cant_load_game.dialog)
- [ovos_workshop/locale/en/cant_save_game.dialog](ovos_workshop/locale/en/cant_save_game.dialog)
- [ovos_workshop/locale/en/game_pause.dialog](ovos_workshop/locale/en/game_pause.dialog)
- [ovos_workshop/locale/en/game_unpause.dialog](ovos_workshop/locale/en/game_unpause.dialog)
- [ovos_workshop/skills/common_play.py](ovos_workshop/skills/common_play.py)
- [ovos_workshop/skills/game_skill.py](ovos_workshop/skills/game_skill.py)
- [ovos_workshop/version.py](ovos_workshop/version.py)

</details>



The Media and Playback Framework provides the foundation for integrating media playback capabilities into OpenVoiceOS skills through the OCP (Open Common Play) system. This framework enables skills to respond to media queries, provide search results, and handle playback control through a unified interface.

This document covers the OCP framework, specialized media skill types, and the decorator system for media integration. For general skill development patterns, see [Core Skill Framework](#2). For intent processing specifics, see [Intent Processing System](#5).

## OCP Framework Overview

The OCP framework centralizes media search and playback across multiple skills, allowing users to request media without knowing which specific skill provides it. The system handles media type classification, result ranking, and playback routing.

```mermaid
graph TB
    subgraph "User Interface"
        UI["User: 'play music by Beatles'"]
    end
    
    subgraph "OCP Pipeline"
        OCPP["OCP Pipeline"]
        MT["MediaType Classification"]
        QD["Query Distribution"]
        RR["Result Ranking"]
        PR["Playback Routing"]
    end
    
    subgraph "Media Skills"
        CPS1["OVOSCommonPlaybackSkill - Spotify"]
        CPS2["OVOSCommonPlaybackSkill - YouTube"] 
        GS["OVOSGameSkill - Trivia"]
        CPS3["OVOSCommonPlaybackSkill - Podcast"]
    end
    
    subgraph "Media Framework"
        ME["MediaEntry"]
        PL["Playlist"]
        PS["PluginStream"]
        SH["Search Handlers"]
        PH["Playback Handlers"]
    end
    
    UI --> OCPP
    OCPP --> MT
    MT --> QD
    QD --> CPS1
    QD --> CPS2
    QD --> GS
    QD --> CPS3
    
    CPS1 --> SH
    CPS2 --> SH
    GS --> SH
    CPS3 --> SH
    
    SH --> ME
    SH --> PL
    SH --> PS
    
    QD --> RR
    RR --> PR
    PR --> PH
```

**Sources:** [ovos_workshop/skills/common_play.py:44-86](), [ovos_workshop/skills/common_play.py:120-145]()

## Media Types and Core Abstractions

The OCP framework uses standardized media abstractions imported from `ovos_utils.ocp` to represent different types of media content and their properties.

| Media Type | Description | Usage |
|------------|-------------|--------|
| `MediaType.GENERIC` | General media content | Default fallback type |
| `MediaType.MUSIC` | Music tracks and albums | Audio streaming services |
| `MediaType.VIDEO` | Video content | Video platforms |
| `MediaType.PODCAST` | Podcast episodes | Podcast applications |
| `MediaType.GAME` | Interactive games | Game skills |
| `MediaType.AUDIOBOOK` | Audio books | Book reading services |

```mermaid
graph TB
    subgraph "Media Abstractions"
        ME["MediaEntry"]
        PL["Playlist"]
        PS["PluginStream"]
    end
    
    subgraph "MediaEntry Properties"
        URI["uri: str"]
        TITLE["title: str"]
        ARTIST["artist: str"] 
        IMAGE["image: str"]
        MT["media_type: MediaType"]
        PT["playback: PlaybackType"]
        CONF["match_confidence: int"]
        LEN["length: int"]
    end
    
    subgraph "Playlist Properties"
        PLURI["uri: str"]
        PLTITLE["title: str"]
        PLENTRIES["entries: List[MediaEntry]"]
        PLIMAGE["image: str"]
    end
    
    ME --> URI
    ME --> TITLE
    ME --> ARTIST
    ME --> IMAGE
    ME --> MT
    ME --> PT
    ME --> CONF
    ME --> LEN
    
    PL --> PLURI
    PL --> PLTITLE
    PL --> PLENTRIES
    PL --> PLIMAGE
    
    PLENTRIES --> ME
```

**Sources:** [ovos_workshop/skills/common_play.py:15-16](), [ovos_workshop/skills/game_skill.py:6]()

## OVOSCommonPlaybackSkill Base Class

The `OVOSCommonPlaybackSkill` class provides the foundation for skills that integrate with the OCP framework. Skills inherit from this class to automatically participate in media search and playback.

### Core Architecture

```mermaid
graph TB
    subgraph "OVOSCommonPlaybackSkill"
        INIT["__init__()"]
        BIND["bind()"]
        REGISTER["_register_decorated()"]
        QUERY["__handle_ocp_query()"]
        PLAY["__handle_ocp_play()"]
        PAUSE["__handle_ocp_pause()"]
        RESUME["__handle_ocp_resume()"]
        STOP["__handle_ocp_stop()"]
    end
    
    subgraph "Skill Implementation"
        SH["@ocp_search handlers"]
        PH["@ocp_play handlers"]
        FH["@ocp_featured_media handlers"]
    end
    
    subgraph "Message Bus Events"
        QE["ovos.common_play.query"]
        PE["ovos.common_play.{skill_id}.play"]
        PSE["ovos.common_play.{skill_id}.pause"]
        RE["ovos.common_play.{skill_id}.resume"]
        SE["ovos.common_play.{skill_id}.stop"]
    end
    
    INIT --> BIND
    BIND --> QE
    BIND --> PE
    BIND --> PSE
    BIND --> RE
    BIND --> SE
    
    REGISTER --> SH
    REGISTER --> PH
    REGISTER --> FH
    
    QE --> QUERY
    PE --> PLAY
    PSE --> PAUSE
    RE --> RESUME
    SE --> STOP
    
    QUERY --> SH
    PLAY --> PH
```

**Sources:** [ovos_workshop/skills/common_play.py:110-145](), [ovos_workshop/skills/common_play.py:308-371]()

### Keyword Matching System

The framework includes an efficient keyword matching system using the Aho-Corasick algorithm for entity recognition:

```mermaid
graph LR
    subgraph "Keyword System"
        REG["register_ocp_keyword()"]
        MATCH["ocp_voc_match()"]
        EXPORT["export_ocp_keywords_csv()"]
        LOAD["load_ocp_keyword_from_csv()"]
    end
    
    subgraph "Storage"
        MEM["In-Memory KeywordFeatures"]
        CSV["CSV Cache Files"]
        BUS["Message Bus Registration"]
    end
    
    subgraph "Usage"
        ENTITY["Entity Recognition"]
        CLASS["Media Type Classification"]
        SEARCH["Search Enhancement"]
    end
    
    REG --> MEM
    REG --> CSV
    REG --> BUS
    
    LOAD --> MEM
    EXPORT --> CSV
    
    MATCH --> MEM
    MATCH --> ENTITY
    ENTITY --> CLASS
    CLASS --> SEARCH
```

**Sources:** [ovos_workshop/skills/common_play.py:174-306](), [ovos_workshop/skills/common_play.py:257-294]()

## Game Skills Framework

Game skills extend the OCP framework to support interactive games with specialized lifecycle management and conversational interfaces.

### OVOSGameSkill Architecture

```mermaid
graph TB
    subgraph "OVOSGameSkill"
        INIT["__init__(skill_voc_filename)"]
        FEATURED["_ocp_featured()"]
        SEARCH["_ocp_search()"]
        PLAY["on_play_game()"]
        PAUSE["on_pause_game()"]
        RESUME["on_resume_game()"]
        STOP["on_stop_game()"]
        SAVE["on_save_game()"]
        LOAD["on_load_game()"]
    end
    
    subgraph "State Management"
        PLAYING["_playing: Event"]
        PAUSED["_paused: Event"]
        PROPS["is_playing, is_paused properties"]
    end
    
    subgraph "Required Implementation"
        ABS_PLAY["on_play_game() - abstract"]
        ABS_PAUSE["on_pause_game() - abstract"]
        ABS_RESUME["on_resume_game() - abstract"]
        ABS_STOP["on_stop_game() - abstract"]
        ABS_SAVE["on_save_game() - abstract"]
        ABS_LOAD["on_load_game() - abstract"]
    end
    
    INIT --> FEATURED
    INIT --> SEARCH
    INIT --> PLAYING
    INIT --> PAUSED
    
    PLAY --> ABS_PLAY
    PAUSE --> ABS_PAUSE
    RESUME --> ABS_RESUME
    STOP --> ABS_STOP
    SAVE --> ABS_SAVE
    LOAD --> ABS_LOAD
    
    PLAYING --> PROPS
    PAUSED --> PROPS
```

**Sources:** [ovos_workshop/skills/game_skill.py:14-149]()

### ConversationalGameSkill Extensions

The `ConversationalGameSkill` adds conversational capabilities for turn-based interaction:

```mermaid
graph TB
    subgraph "ConversationalGameSkill"
        CONVERSE["converse()"]
        CMD["on_game_command()"]
        TRIGGER["skill_will_trigger()"]
        ABANDON["on_abandon_game()"]
        AUTOSAVE["_autosave()"]
        DEACTIVATE["handle_deactivate()"]
    end
    
    subgraph "Conversation Flow"
        INPUT["User Input"]
        CHECK["Check Intent Trigger"]
        PIPE["Pipe to Game"]
        RESPOND["Game Response"]
    end
    
    subgraph "Auto-Save System"
        SETTING["settings.auto_save"]
        IMPL["save_is_implemented"]
        SAVE_CALL["on_save_game()"]
    end
    
    INPUT --> CONVERSE
    CONVERSE --> CHECK
    CHECK --> TRIGGER
    TRIGGER --> PIPE
    PIPE --> CMD
    CMD --> RESPOND
    
    CONVERSE --> AUTOSAVE
    DEACTIVATE --> AUTOSAVE
    AUTOSAVE --> SETTING
    AUTOSAVE --> IMPL
    SETTING --> SAVE_CALL
    IMPL --> SAVE_CALL
```

**Sources:** [ovos_workshop/skills/game_skill.py:151-294](), [ovos_workshop/skills/game_skill.py:240-273]()

## OCP Decorators System

The decorator system provides a clean interface for marking methods as OCP handlers:

| Decorator | Purpose | Method Signature |
|-----------|---------|------------------|
| `@ocp_search` | Mark search handler | `func(phrase, media_type=None)` |
| `@ocp_play` | Mark playback handler | `func(message=None)` |
| `@ocp_pause` | Mark pause handler | `func(message=None)` |
| `@ocp_resume` | Mark resume handler | `func(message=None)` |
| `@ocp_next` | Mark next handler | `func(message=None)` |
| `@ocp_previous` | Mark previous handler | `func(message=None)` |
| `@ocp_featured_media` | Mark featured media handler | `func()` |

```mermaid
graph LR
    subgraph "Decorator Registration"
        DEC["@ocp_* decorators"]
        FLAG["Set handler flags"]
        SCAN["get_non_properties()"]
        REG["_register_decorated()"]
    end
    
    subgraph "Handler Storage"
        SEARCH_H["_search_handlers[]"]
        FEATURED_H["_featured_handlers[]"]
        PLAY_H["__playback_handler"]
        PAUSE_H["__pause_handler"]
        NEXT_H["__next_handler"]
        PREV_H["__prev_handler"]
        RESUME_H["__resume_handler"]
    end
    
    DEC --> FLAG
    FLAG --> SCAN
    SCAN --> REG
    REG --> SEARCH_H
    REG --> FEATURED_H
    REG --> PLAY_H
    REG --> PAUSE_H
    REG --> NEXT_H
    REG --> PREV_H
    REG --> RESUME_H
```

**Sources:** [ovos_workshop/decorators/ocp.py:5-127](), [ovos_workshop/skills/common_play.py:308-357]()

## Message Bus Integration

The OCP framework uses specific message bus events for coordination between skills and the central OCP service:

### Registration and Discovery

```mermaid
graph TB
    subgraph "Skill Registration"
        ANNOUNCE["ovos.common_play.announce"]
        SKILLS_GET["ovos.common_play.skills.get"]
        DETACH["ovos.common_play.skills.detach"]
    end
    
    subgraph "Keyword Registration"
        REG_KW["ovos.common_play.register_keyword"]
        DEREG_KW["ovos.common_play.deregister_keyword"]
    end
    
    subgraph "Query Processing"
        QUERY["ovos.common_play.query"]
        SKILL_QUERY["ovos.common_play.query.{skill_id}"]
        RESPONSE["ovos.common_play.query.response"]
        SEARCH_START["ovos.common_play.skill.search_start"]
        SEARCH_END["ovos.common_play.skill.search_end"]
    end
    
    subgraph "Playback Control"
        PLAY["ovos.common_play.{skill_id}.play"]
        PAUSE["ovos.common_play.{skill_id}.pause"]
        RESUME["ovos.common_play.{skill_id}.resume"]
        STOP["ovos.common_play.{skill_id}.stop"]
        NEXT["ovos.common_play.{skill_id}.next"]
        PREV["ovos.common_play.{skill_id}.previous"]
    end
    
    ANNOUNCE --> SKILLS_GET
    QUERY --> SKILL_QUERY
    SKILL_QUERY --> SEARCH_START
    SEARCH_START --> RESPONSE
    RESPONSE --> SEARCH_END
```

**Sources:** [ovos_workshop/skills/common_play.py:120-145](), [ovos_workshop/skills/common_play.py:154-172](), [ovos_workshop/skills/common_play.py:465-541]()

### Query Flow and Response Handling

The query processing system supports both immediate results and streaming responses:

```mermaid
sequenceDiagram
    participant U as "User/OCP"
    participant MB as "Message Bus"
    participant S as "OVOSCommonPlaybackSkill"
    participant H as "Search Handler"
    
    U->>MB: ovos.common_play.query
    MB->>S: __handle_ocp_query()
    S->>MB: ovos.common_play.skill.search_start
    S->>H: handler(phrase, media_type)
    H-->>S: List[MediaEntry] or Generator
    S->>MB: ovos.common_play.query.response (results)
    S->>MB: ovos.common_play.skill.search_end
    Note over S,H: For generators, multiple response messages sent
```

**Sources:** [ovos_workshop/skills/common_play.py:465-541](), [ovos_workshop/skills/common_play.py:487-529]()

---

# Page: OCP Common Playback Skills

# OCP Common Playback Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/layers.py](ovos_workshop/decorators/layers.py)
- [ovos_workshop/decorators/ocp.py](ovos_workshop/decorators/ocp.py)
- [ovos_workshop/skills/common_play.py](ovos_workshop/skills/common_play.py)

</details>



This document covers the `OVOSCommonPlaybackSkill` class and its integration with the OpenVoiceOS Common Playback (OCP) framework. This specialized skill type enables media skills to participate in the OCP ecosystem for unified media search, playback control, and content discovery.

For information about the broader media framework including `MediaEntry` and `Playlist` classes, see [Media Types and Entries](#4.3). For game-specific playback integration, see [Game Skills Framework](#4.2).

## OVOSCommonPlaybackSkill Class Overview

The `OVOSCommonPlaybackSkill` class extends `OVOSSkill` to provide seamless integration with the OCP framework. Skills inheriting from this class automatically participate in OCP media queries and playback control without requiring custom intent vocabulary.

```mermaid
graph TB
    subgraph "OVOSCommonPlaybackSkill Class Structure"
        OCPS["OVOSCommonPlaybackSkill"]
        OS["OVOSSkill (Base)"]
        
        subgraph "Core Properties"
            SM["supported_media: List[MediaType]"]
            SA["skill_aliases: List[str]"]
            SI["skill_icon: str"]
            SH["_search_handlers: List"]
            FH["_featured_handlers: List"]
        end
        
        subgraph "Playback State"
            PE["_playing: Event"]
            PAE["_paused: Event"] 
            SE["_stop_event: Event"]
            CQ["_current_query: str"]
        end
        
        subgraph "Handler References"
            PH["__playback_handler"]
            PaH["__pause_handler"]
            NH["__next_handler"]
            PrH["__prev_handler"]
            RH["__resume_handler"]
        end
    end
    
    OS --> OCPS
    OCPS --> SM
    OCPS --> SA
    OCPS --> SI
    OCPS --> SH
    OCPS --> FH
    OCPS --> PE
    OCPS --> PAE
    OCPS --> SE
    OCPS --> CQ
    OCPS --> PH
    OCPS --> PaH
    OCPS --> NH
    OCPS --> PrH
    OCPS --> RH
```

**Sources:** [ovos_workshop/skills/common_play.py:44-86]()

The class initialization accepts several parameters for configuring media support and handler functions:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `supported_media` | `List[MediaType]` | Media types this skill can handle |
| `skill_icon` | `str` | Icon URI for OCP homescreen display |
| `skill_voc_filename` | `str` | Vocabulary file for skill name recognition |
| `playback_handler` | `Callable` | Optional direct playback handler |
| `pause_handler` | `Callable` | Optional direct pause handler |
| `next_handler` | `Callable` | Optional direct next track handler |
| `prev_handler` | `Callable` | Optional direct previous track handler |
| `resume_handler` | `Callable` | Optional direct resume handler |

## OCP Decorators System

The OCP framework provides specialized decorators that mark methods as handlers for different aspects of media functionality. These decorators automatically register methods during skill initialization.

```mermaid
graph LR
    subgraph "OCP Decorators"
        OS["@ocp_search"]
        OP["@ocp_play"]
        OPa["@ocp_pause"]
        OR["@ocp_resume"]
        ON["@ocp_next"]
        OPr["@ocp_previous"]
        OF["@ocp_featured_media"]
    end
    
    subgraph "Handler Registration"
        SH["_search_handlers"]
        FH["_featured_handlers"]
        PH["__playback_handler"]
        PaH["__pause_handler"]
        NH["__next_handler"]
        PrH["__prev_handler"]
        RH["__resume_handler"]
    end
    
    OS --> SH
    OF --> FH
    OP --> PH
    OPa --> PaH
    ON --> NH
    OPr --> PrH
    OR --> RH
```

**Sources:** [ovos_workshop/decorators/ocp.py:5-127](), [ovos_workshop/skills/common_play.py:308-357]()

### Search Handler Decorator

The `@ocp_search` decorator marks methods that perform media searches:

```python
@ocp_search()
def search_spotify(self, phrase, media_type):
    # Return list of MediaEntry objects or yield results
    return results
```

Search handlers can accept either one parameter (search phrase) or two parameters (search phrase and media type). The framework automatically detects the method signature and calls appropriately.

### Playback Control Decorators

Playback control decorators mark methods for handling playback state changes:

- `@ocp_play()` - Handle playback start
- `@ocp_pause()` - Handle playback pause  
- `@ocp_resume()` - Handle playback resume
- `@ocp_next()` - Handle next track
- `@ocp_previous()` - Handle previous track

### Featured Media Decorator

The `@ocp_featured_media()` decorator marks methods that provide featured content for the OCP homescreen:

```python
@ocp_featured_media()
def featured_content(self):
    # Return list of featured MediaEntry objects
    return featured_tracks
```

## Media Search Integration

OCP skills participate in a distributed search system where multiple skills can respond to media queries. The search process involves query distribution, result collection, and confidence-based ranking.

```mermaid
sequenceDiagram
    participant User
    participant OCP["OCP Service"]
    participant Skill["OVOSCommonPlaybackSkill"]
    participant Handler["@ocp_search method"]
    
    User->>OCP: "play some jazz music"
    OCP->>Skill: ovos.common_play.query
    Skill->>Handler: search_phrase="jazz music"
    Handler->>Handler: perform_search()
    Handler->>Skill: List[MediaEntry]
    Skill->>OCP: ovos.common_play.query.response
    OCP->>User: Play highest confidence result
```

**Sources:** [ovos_workshop/skills/common_play.py:465-541]()

### Query Handling Process

The `__handle_ocp_query` method processes incoming search requests:

1. **Query Validation** - Checks if skill supports the requested media type
2. **Handler Invocation** - Calls all registered `@ocp_search` methods
3. **Result Processing** - Injects skill ID into results and converts `MediaEntry` objects
4. **Response Emission** - Sends results back via message bus

### Search Result Format

Search handlers must return results as dictionaries or `MediaEntry` objects containing:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `media_type` | `MediaType` | Yes | Type of media content |
| `uri` | `str` | Yes | Playable media URI |
| `title` | `str` | Yes | Display title |
| `artist` | `str` | No | Artist/author name |
| `match_confidence` | `int` | Yes | Confidence score 0-100 |
| `playback` | `PlaybackType` | No | Playback method |
| `image` | `str` | No | Cover art URI |
| `length` | `int` | No | Duration in milliseconds |

## Playback Control Handlers

Playback control handlers manage the media playback lifecycle through OCP-specific message bus events. Each handler type corresponds to a specific playback action.

```mermaid
graph TB
    subgraph "Playback Control Flow"
        Play["__handle_ocp_play"]
        Pause["__handle_ocp_pause"]
        Resume["__handle_ocp_resume"]
        Next["__handle_ocp_next"]
        Prev["__handle_ocp_prev"]
        Stop["__handle_ocp_stop"]
    end
    
    subgraph "State Management"
        Playing["_playing.set()"]
        Paused["_paused.set()"]
        Stopped["_playing.clear()"]
        Active["activate()"]
        Release["gui.release()"]
    end
    
    subgraph "Message Bus Events"
        PS["PlayerState.PLAYING"]
        PPaused["PlayerState.PAUSED"]
        PStopped["PlayerState.STOPPED"]
    end
    
    Play --> Playing
    Play --> Active
    Play --> PS
    
    Pause --> Paused
    Pause --> PPaused
    
    Resume --> Active
    Resume --> PS
    
    Stop --> Stopped
    Stop --> Release
    Stop --> PStopped
```

**Sources:** [ovos_workshop/skills/common_play.py:394-460]()

### Handler Method Signatures

Playback handlers can optionally accept a `message` parameter. The framework uses introspection to determine the correct calling signature:

```python
# Method without message parameter
@ocp_play()
def handle_play(self):
    self.start_playback()

# Method with message parameter  
@ocp_play()
def handle_play(self, message):
    track_uri = message.data.get("uri")
    self.start_playback(track_uri)
```

### State Event Management

The skill maintains internal state using `threading.Event` objects:
- `_playing` - Set when media is actively playing
- `_paused` - Set when media is paused
- `_stop_event` - Set to signal search operations should stop

## Keyword Matching and Entity Recognition

OCP skills can register keywords and entities for efficient matching using the Aho-Corasick algorithm. This enables skills to quickly identify relevant content in user queries.

```mermaid
graph TB
    subgraph "Keyword Registration System"
        REG["register_ocp_keyword()"]
        KM["KeywordFeatures (Aho-Corasick)"]
        CSV["CSV Export/Import"]
        CACHE["ocp_cache_dir"]
    end
    
    subgraph "Matching Process"
        MATCH["ocp_voc_match()"]
        QUERY["User Query"]
        RESULTS["Matched Entities"]
    end
    
    subgraph "Entity Storage"
        LANG["Per-Language Matchers"]
        ENT["Entity Samples"]
        LABELS["Entity Labels"]
    end
    
    REG --> KM
    KM --> LANG
    LANG --> ENT
    LANG --> LABELS
    
    QUERY --> MATCH
    MATCH --> KM
    KM --> RESULTS
    
    KM --> CSV
    CSV --> CACHE
```

**Sources:** [ovos_workshop/skills/common_play.py:174-307]()

### Entity Registration

Skills register keywords using `register_ocp_keyword()`:

```python
self.register_ocp_keyword(
    media_type=MediaType.MUSIC,
    label="artist_name", 
    samples=["The Beatles", "Led Zeppelin", "Pink Floyd"],
    langs=["en-us"]
)
```

### Efficient Matching

The `ocp_voc_match()` method performs efficient keyword matching:

```python
matches = self.ocp_voc_match("play some Pink Floyd")
# Returns: {"artist_name": "Pink Floyd"}
```

### CSV Import/Export

Large entity datasets can be managed through CSV files:
- `load_ocp_keyword_from_csv()` - Load entities from CSV files
- `export_ocp_keywords_csv()` - Export entities to CSV format
- Files are cached in `ocp_cache_dir` for cross-service access

## Message Bus Communication

OCP skills communicate through a well-defined set of message bus events that coordinate search, playback, and skill registration across the system.

```mermaid
graph TB
    subgraph "Incoming Messages"
        QUERY["ovos.common_play.query"]
        QUERYSKILL["ovos.common_play.query.{skill_id}"]
        FEATURED["ovos.common_play.featured_tracks.play"]
        SKILLSGET["ovos.common_play.skills.get"]
        PLAY["ovos.common_play.{skill_id}.play"]
        PAUSE["ovos.common_play.{skill_id}.pause"]
        RESUME["ovos.common_play.{skill_id}.resume"]
        NEXT["ovos.common_play.{skill_id}.next"]
        PREV["ovos.common_play.{skill_id}.previous"]
        STOP["ovos.common_play.{skill_id}.stop"]
        SEARCHSTOP["ovos.common_play.search.stop"]
    end
    
    subgraph "Outgoing Messages"
        ANNOUNCE["ovos.common_play.announce"]
        RESPONSE["ovos.common_play.query.response"]
        SEARCHSTART["ovos.common_play.skill.search_start"]
        SEARCHEND["ovos.common_play.skill.search_end"]
        SKILLPLAY["ovos.common_play.skill.play"]
        PLAYERSTATE["ovos.common_play.player.state"]
        REGKEYWORD["ovos.common_play.register_keyword"]
        DETACH["ovos.common_play.skills.detach"]
    end
    
    subgraph "Skill Handlers"
        HQUERY["__handle_ocp_query"]
        HFEATURED["__handle_ocp_featured"]
        HSKILLSGET["__handle_ocp_skills_get"]
        HPLAY["__handle_ocp_play"]
        HPAUSE["__handle_ocp_pause"]
        HRESUME["__handle_ocp_resume"]
        HNEXT["__handle_ocp_next"]
        HPREV["__handle_ocp_prev"]
        HSTOP["__handle_ocp_stop"]
    end
    
    QUERY --> HQUERY
    QUERYSKILL --> HQUERY
    FEATURED --> HFEATURED
    SKILLSGET --> HSKILLSGET
    PLAY --> HPLAY
    PAUSE --> HPAUSE
    RESUME --> HRESUME
    NEXT --> HNEXT
    PREV --> HPREV
    STOP --> HSTOP
    
    HQUERY --> RESPONSE
    HQUERY --> SEARCHSTART
    HQUERY --> SEARCHEND
    HSKILLSGET --> ANNOUNCE
    HFEATURED --> SKILLPLAY
    HPLAY --> PLAYERSTATE
    HPAUSE --> PLAYERSTATE
    HRESUME --> PLAYERSTATE
    HSTOP --> PLAYERSTATE
```

**Sources:** [ovos_workshop/skills/common_play.py:110-145](), [ovos_workshop/skills/common_play.py:154-173]()

### Event Binding

The `bind()` method registers message handlers during skill initialization:

```python
def bind(self, bus):
    super().bind(bus)
    self.add_event('ovos.common_play.query', self.__handle_ocp_query)
    self.add_event(f'ovos.common_play.{self.skill_id}.play', self.__handle_ocp_play)
    # ... additional event registrations
```

### Skill Announcement

Skills announce their capabilities through the `ovos.common_play.announce` message:

```python
{
    "skill_id": "skill.example.music",
    "skill_name": "Example Music",
    "aliases": ["example music", "music example"],
    "thumbnail": "https://example.com/icon.png",
    "media_types": [MediaType.MUSIC],
    "featured_tracks": True
}
```

## Featured Media Support

Skills can provide featured content for display on the OCP homescreen through the featured media system. This enables content discovery and recommendation functionality.

```mermaid
graph LR
    subgraph "Featured Media Flow"
        DECORATOR["@ocp_featured_media"]
        HANDLER["featured_handler()"]
        RESULTS["List[MediaEntry]"]
        MESSAGE["ovos.common_play.skill.play"]
    end
    
    subgraph "Homescreen Integration"
        REQUEST["ovos.common_play.featured_tracks.play"]
        DISPLAY["OCP Homescreen"]
        USER["User Selection"]
    end
    
    DECORATOR --> HANDLER
    HANDLER --> RESULTS
    RESULTS --> MESSAGE
    
    REQUEST --> HANDLER
    MESSAGE --> DISPLAY
    USER --> REQUEST
```

**Sources:** [ovos_workshop/skills/common_play.py:542-567]()

### Featured Handler Implementation

Featured media handlers return collections of media entries:

```python
@ocp_featured_media()
def get_featured_jazz(self):
    return [
        MediaEntry(
            title="Miles Davis - Kind of Blue",
            artist="Miles Davis",
            uri="spotify:album:1weenld61qoidwYuZ1GESA",
            media_type=MediaType.MUSIC
        ),
        # ... more featured content
    ]
```

### Handler Invocation

The `__handle_ocp_featured` method processes featured media requests and emits playback messages with the complete playlist of featured content.

**Sources:** [ovos_workshop/skills/common_play.py:542-567]()

---

# Page: Game Skills Framework

# Game Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ovos_workshop/locale/en/cant_load_game.dialog](ovos_workshop/locale/en/cant_load_game.dialog)
- [ovos_workshop/locale/en/cant_save_game.dialog](ovos_workshop/locale/en/cant_save_game.dialog)
- [ovos_workshop/locale/en/game_pause.dialog](ovos_workshop/locale/en/game_pause.dialog)
- [ovos_workshop/locale/en/game_unpause.dialog](ovos_workshop/locale/en/game_unpause.dialog)
- [ovos_workshop/skills/game_skill.py](ovos_workshop/skills/game_skill.py)
- [ovos_workshop/version.py](ovos_workshop/version.py)

</details>



The Game Skills Framework provides specialized classes for developing interactive games within the OpenVoiceOS ecosystem. This framework extends the OCP (Open Common Play) media framework to handle game-specific functionality including conversational interaction, save/load operations, and game state management.

For information about the broader OCP media framework, see [OCP Common Playback Skills](#4.1). For details on media types and abstractions, see [Media Types and Entries](#4.3).

## Core Architecture

The Game Skills Framework consists of two primary classes that extend the media playback capabilities for interactive games:

```mermaid
classDiagram
    OVOSCommonPlaybackSkill <|-- OVOSGameSkill
    OVOSGameSkill <|-- ConversationalGameSkill
    
    class OVOSCommonPlaybackSkill {
        +MediaType supported_media
        +playback_handler()
        +pause_handler()
        +resume_handler()
    }
    
    class OVOSGameSkill {
        +string skill_voc_filename
        +string game_image
        +on_play_game()*
        +on_pause_game()*
        +on_resume_game()*
        +on_stop_game()*
        +on_save_game()*
        +on_load_game()*
        +stop_game()
        +calc_intent()
    }
    
    class ConversationalGameSkill {
        +on_game_command()*
        +on_abandon_game()
        +converse()
        +skill_will_trigger()
        +save_is_implemented
    }
    
    note for OVOSGameSkill "Abstract methods must be implemented by subclasses"
    note for ConversationalGameSkill "Adds conversational interaction capabilities"
```

**Sources:** [ovos_workshop/skills/game_skill.py:14-294]()

## OVOSGameSkill Base Class

The `OVOSGameSkill` class provides the foundation for all game skills, integrating with the OCP pipeline to handle game discovery, playback control, and state management.

### Initialization and Configuration

```mermaid
graph TB
    Init["OVOSGameSkill.__init__()"] --> VocFile["skill_voc_filename"]
    Init --> GameImage["game_image"]
    Init --> SupportedMedia["MediaType.GAME"]
    Init --> Handlers["Playback Handlers"]
    
    VocFile --> OCPMatching["OCP Intent Matching"]
    GameImage --> GUIDisplay["GUI Display"]
    SupportedMedia --> OCPPipeline["OCP Pipeline Registration"]
    Handlers --> GameControl["Game Control Events"]
    
    subgraph "Required Parameters"
        VocFile
    end
    
    subgraph "Optional Parameters"
        GameImage
    end
```

The constructor requires a `skill_voc_filename` parameter that defines the vocabulary file containing keywords for game name matching. This is essential for OCP pipeline recognition.

**Sources:** [ovos_workshop/skills/game_skill.py:33-46]()

### OCP Integration

Game skills automatically integrate with the OCP framework through two key decorators:

| Decorator | Purpose | Implementation |
|-----------|---------|----------------|
| `@ocp_featured_media()` | Ensures game appears in OCP GUI menu | [ovos_workshop/skills/game_skill.py:48-69]() |
| `@ocp_search()` | Handles game name matching during searches | [ovos_workshop/skills/game_skill.py:71-84]() |

The `_ocp_featured()` method creates a `MediaEntry` with `PlaybackType.SKILL` and `MediaType.GAME`, while `_ocp_search()` uses fuzzy matching to find games based on user queries.

### Abstract Method Requirements

All game skills must implement the following abstract methods:

```mermaid
graph LR
    subgraph "Required Implementations"
        PlayGame["on_play_game()"]
        PauseGame["on_pause_game()"]
        ResumeGame["on_resume_game()"]
        StopGame["on_stop_game()"]
        SaveGame["on_save_game()"]
        LoadGame["on_load_game()"]
    end
    
    subgraph "OCP Events"
        PlayEvent["ovos.common_play.{skill_id}.play"]
        PauseEvent["ovos.common_play.{skill_id}.pause"]
        ResumeEvent["ovos.common_play.{skill_id}.resume"]
        StopEvent["ovos.common_play.{skill_id}.stop"]
        SaveEvent["ovos.common_play.{skill_id}.save"]
        LoadEvent["ovos.common_play.{skill_id}.load"]
    end
    
    PlayEvent --> PlayGame
    PauseEvent --> PauseGame
    ResumeEvent --> ResumeGame
    StopEvent --> StopGame
    SaveEvent --> SaveGame
    LoadEvent --> LoadGame
```

**Sources:** [ovos_workshop/skills/game_skill.py:94-119]()

### Game State Management

The framework provides properties for tracking game state:

| Property | Type | Purpose |
|----------|------|---------|
| `is_playing` | `bool` | Indicates if game is currently running |
| `is_paused` | `bool` | Indicates if game is paused |

The `stop_game()` method handles programmatic game termination, updating OCP player state and calling the `on_stop_game()` callback.

**Sources:** [ovos_workshop/skills/game_skill.py:86-136]()

## ConversationalGameSkill Advanced Features

The `ConversationalGameSkill` extends the base game functionality with conversational interaction capabilities, allowing users to communicate with games using natural language.

### Conversation Flow Management

```mermaid
flowchart TD
    UserInput["User Utterance"] --> ConverseCheck["converse() method"]
    ConverseCheck --> IntentCheck["skill_will_trigger()"]
    
    IntentCheck -->|"Intent matches skill"| SkillIntent["Handle via skill intent"]
    IntentCheck -->|"No intent match"| GameState["Check game state"]
    
    GameState -->|"Game paused"| OCPHandle["Let OCP handle"]
    GameState -->|"Game playing"| GameCommand["on_game_command()"]
    
    GameCommand --> AutoSave["Auto-save (if enabled)"]
    AutoSave --> ProcessCommand["Process game input"]
    
    SkillIntent --> Return["Return False"]
    OCPHandle --> Return
    ProcessCommand --> ReturnTrue["Return True"]
```

**Sources:** [ovos_workshop/skills/game_skill.py:240-272]()

### Default Implementations

The conversational subclass provides default implementations for common functionality:

```mermaid
graph TB
    subgraph "Default Dialog Implementations"
        PauseDialog["on_pause_game()"] --> PauseFile["game_pause.dialog"]
        ResumeDialog["on_resume_game()"] --> ResumeFile["game_unpause.dialog"]
        SaveError["on_save_game()"] --> SaveFile["cant_save_game.dialog"]
        LoadError["on_load_game()"] --> LoadFile["cant_load_game.dialog"]
    end
    
    subgraph "Configurable Settings"
        PauseDialog --> PauseSetting["settings.pause_dialog"]
        ResumeDialog --> ResumeSetting["settings.pause_dialog"]
    end
```

**Sources:** [ovos_workshop/skills/game_skill.py:153-179](), [ovos_workshop/locale/en/game_pause.dialog:1-1](), [ovos_workshop/locale/en/game_unpause.dialog:1-2](), [ovos_workshop/locale/en/cant_save_game.dialog:1-1](), [ovos_workshop/locale/en/cant_load_game.dialog:1-1]()

### Auto-Save Functionality

The framework includes intelligent auto-save capabilities:

| Feature | Implementation | Trigger Conditions |
|---------|----------------|-------------------|
| Auto-save detection | `save_is_implemented` property | Checks if skill overrides default save method |
| Auto-save execution | `_autosave()` method | Called during converse and deactivation |
| Settings control | `settings.auto_save` boolean | User-configurable auto-save enablement |

**Sources:** [ovos_workshop/skills/game_skill.py:223-233]()

### Game Abandonment Handling

```mermaid
sequenceDiagram
    participant User
    participant Core as "OVOS Core"
    participant Game as "ConversationalGameSkill"
    participant OCP as "OCP Pipeline"
    
    User->>Core: No interaction (timeout)
    Core->>Game: handle_deactivate()
    
    alt Game is paused
        Game->>Game: activate() (keep active)
    else Game is playing
        Game->>Game: _autosave()
        Game->>Game: on_abandon_game()
        Game->>OCP: stop_game()
    end
```

**Sources:** [ovos_workshop/skills/game_skill.py:274-289]()

## Implementation Requirements

### Mandatory Abstract Methods

Developers must implement these abstract methods in `ConversationalGameSkill`:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `on_play_game()` | Start game when triggered by OCP | None |
| `on_stop_game()` | Handle game termination | None |
| `on_game_command()` | Process user input during gameplay | `utterance: str, lang: str` |

### Intent Calculation Helper

The framework provides `calc_intent()` method for checking what intent would be selected by ovos-core for a given utterance:

```mermaid
graph LR
    Utterance["User Utterance"] --> CalcIntent["calc_intent()"]
    CalcIntent --> BusMessage["intent.service.intent.get"]
    BusMessage --> Response["intent.service.intent.reply"]
    Response --> IntentData["Intent metadata"]
    
    IntentData --> SkillCheck["skill_will_trigger()"]
    SkillCheck --> ConversDecision["Converse routing decision"]
```

**Sources:** [ovos_workshop/skills/game_skill.py:138-148](), [ovos_workshop/skills/game_skill.py:206-220]()

## Bus Events and Communication

The framework communicates through specific message bus events:

| Event Pattern | Purpose | Direction |
|---------------|---------|-----------|
| `ovos.common_play.{skill_id}.play` | Trigger game start | OCP → Skill |
| `ovos.common_play.{skill_id}.pause` | Pause active game | OCP → Skill |
| `ovos.common_play.{skill_id}.resume` | Resume paused game | OCP → Skill |
| `ovos.common_play.{skill_id}.stop` | Stop active game | OCP → Skill |
| `ovos.common_play.{skill_id}.save` | Save game state | OCP → Skill |
| `ovos.common_play.{skill_id}.load` | Load game state | OCP → Skill |
| `ovos.common_play.player.state` | Report player state changes | Skill → OCP |

**Sources:** [ovos_workshop/skills/game_skill.py:23-29](), [ovos_workshop/skills/game_skill.py:127-128]()

---

# Page: Media Types and Entries

# Media Types and Entries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/backwards_compat.py](ovos_workshop/backwards_compat.py)
- [ovos_workshop/decorators/converse.py](ovos_workshop/decorators/converse.py)
- [ovos_workshop/decorators/fallback_handler.py](ovos_workshop/decorators/fallback_handler.py)
- [ovos_workshop/decorators/layers.py](ovos_workshop/decorators/layers.py)
- [ovos_workshop/decorators/ocp.py](ovos_workshop/decorators/ocp.py)
- [ovos_workshop/skills/common_play.py](ovos_workshop/skills/common_play.py)
- [ovos_workshop/skills/intent_provider.py](ovos_workshop/skills/intent_provider.py)
- [ovos_workshop/skills/layers.py](ovos_workshop/skills/layers.py)

</details>



This document covers the core media abstraction classes and enumerations used in the OpenVoiceOS Common Play (OCP) framework. These classes define how media content is represented, categorized, and managed within OCP-enabled skills.

For information about OCP skill implementation and decorators, see [OCP Common Playback Skills](#4.1). For game-specific media handling, see [Game Skills Framework](#4.2).

## Overview

The OCP framework uses several key abstractions to represent media content:

- **MediaType**: Enumeration defining categories of media content
- **MediaEntry**: Individual media items with metadata and playback information  
- **PluginStream**: Media items that require plugin-based stream extraction
- **Playlist**: Collections of media entries with navigation capabilities
- **State Enums**: Various enumerations for tracking playback and media states

These abstractions enable OCP skills to work with diverse media sources while providing a consistent interface for the OCP pipeline.

## Media Type Classification

### MediaType Enumeration

The `MediaType` enum categorizes different types of media content to help the OCP pipeline make intelligent routing decisions.

| Category | Types | Purpose |
|----------|-------|---------|
| **Audio** | `MUSIC`, `AUDIO`, `AUDIOBOOK`, `PODCAST`, `RADIO` | Audio-only content |
| **Video** | `VIDEO`, `MOVIE`, `TV`, `TRAILER`, `DOCUMENTARY` | Video content |
| **Interactive** | `GAME` | Interactive media sharing the "play" verb |
| **Specialized** | `NEWS`, `ASMR`, `RADIO_THEATRE` | Domain-specific content |
| **Filtered** | `ADULT`, `HENTAI`, `ADULT_AUDIO` | Content requiring filtering |

```mermaid
graph TD
    MT["MediaType Enum"] --> Audio["Audio Content"]
    MT --> Video["Video Content"] 
    MT --> Interactive["Interactive Content"]
    MT --> Specialized["Specialized Content"]
    
    Audio --> MUSIC["MUSIC"]
    Audio --> AUDIO["AUDIO"]
    Audio --> AUDIOBOOK["AUDIOBOOK"]
    Audio --> PODCAST["PODCAST"]
    Audio --> RADIO["RADIO"]
    
    Video --> VIDEO["VIDEO"]
    Video --> MOVIE["MOVIE"]
    Video --> TV["TV"]
    Video --> TRAILER["TRAILER"]
    
    Interactive --> GAME["GAME"]
    
    Specialized --> NEWS["NEWS"]
    Specialized --> ASMR["ASMR"]
    Specialized --> RADIO_THEATRE["RADIO_THEATRE"]
```

**Sources:** [ovos_workshop/backwards_compat.py:112-141]()

## MediaEntry Class

The `MediaEntry` dataclass represents individual media items with comprehensive metadata and playback configuration.

### Core Properties

```mermaid
graph LR
    ME["MediaEntry"] --> URI["uri: str"]
    ME --> Meta["Metadata"]
    ME --> Playback["Playback Config"]
    ME --> State["State Info"]
    
    Meta --> title["title: str"]
    Meta --> artist["artist: str"] 
    Meta --> image["image: str"]
    Meta --> length["length: int"]
    
    Playback --> media_type["media_type: MediaType"]
    Playback --> playback["playback: PlaybackType"]
    Playback --> javascript["javascript: str"]
    
    State --> match_confidence["match_confidence: int"]
    State --> skill_id["skill_id: str"]
    State --> status["status: TrackState"]
```

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `as_dict` | Dictionary representation | `dict` |
| `infocard` | UI display data | `dict` |
| `mpris_metadata` | MPRIS metadata format | `dict` |
| `update()` | Merge with another entry | `None` |
| `from_dict()` | Create from dictionary | `MediaEntry` |

### Usage in OCP Skills

```python
# Creating a MediaEntry
entry = MediaEntry(
    uri="https://example.com/song.mp3",
    title="Example Song",
    artist="Example Artist", 
    media_type=MediaType.MUSIC,
    match_confidence=85
)

# Converting to dict for bus messages
entry_dict = entry.as_dict
```

**Sources:** [ovos_workshop/backwards_compat.py:152-249](), [ovos_workshop/skills/common_play.py:503-505]()

## PluginStream Class

The `PluginStream` dataclass represents media that requires plugin-based stream extraction before playback.

### Stream Extraction Flow

```mermaid
graph TD
    PS["PluginStream"] --> Extract["extract_uri()"]
    PS --> ExtractME["extract_media_entry()"]
    
    Extract --> SEI["Stream Extractor Interface"]
    ExtractME --> SEI
    
    SEI --> Plugin["Stream Extractor Plugin"]
    Plugin --> URI["Extracted URI"]
    Plugin --> ME["MediaEntry"]
    
    PS --> Properties["Core Properties"]
    Properties --> stream["stream: str"]
    Properties --> extractor_id["extractor_id: str"]
    Properties --> metadata["Shared Metadata"]
```

### Key Properties

- `stream`: Stream identifier for the extractor
- `extractor_id`: Which plugin should handle extraction
- Inherits metadata fields from `MediaEntry` pattern

### Extraction Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `extract_uri()` | Get playable URI | `video: bool = True` |
| `extract_media_entry()` | Get full MediaEntry | `video: bool = True` |
| `as_media_entry` | Convert to MediaEntry | None |

**Sources:** [ovos_workshop/backwards_compat.py:251-331](), [ovos_workshop/skills/common_play.py:515-516]()

## Playlist Class

The `Playlist` class extends Python's `list` to manage collections of media entries with navigation and metadata capabilities.

### Playlist Structure

```mermaid
graph TD
    PL["Playlist (extends list)"] --> Entries["Media Entries"]
    PL --> Nav["Navigation"]
    PL --> Meta["Playlist Metadata"]
    
    Entries --> ME1["MediaEntry"]
    Entries --> ME2["PluginStream"] 
    Entries --> ME3["dict (auto-converted)"]
    
    Nav --> position["position: int"]
    Nav --> current_track["current_track"]
    Nav --> navigation_methods["next_track(), prev_track()"]
    
    Meta --> title["title: str"]
    Meta --> artist["artist: str"]
    Meta --> image["image: str"]
    Meta --> match_confidence["match_confidence: int"]
```

### Navigation Methods

| Method | Purpose | Effect |
|--------|---------|---------|
| `next_track()` | Move to next entry | Increments position |
| `prev_track()` | Move to previous entry | Decrements position |
| `goto_track()` | Jump to specific entry | Sets position to match |
| `goto_start()` | Reset to beginning | Sets position to 0 |

### Management Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `add_entry()` | Add media entry | `entry, index=-1` |
| `remove_entry()` | Remove entry | `entry (int or MediaEntry)` |
| `replace()` | Replace all entries | `new_list` |
| `sort_by_conf()` | Sort by confidence | None |

**Sources:** [ovos_workshop/backwards_compat.py:333-593]()

## State Enumerations

The OCP framework defines several enumerations for tracking various states during media operations.

### State Types Overview

```mermaid
graph TD
    States["OCP State Enums"] --> PS["PlayerState"]
    States --> MS["MediaState"] 
    States --> TS["TrackState"]
    States --> PT["PlaybackType"]
    States --> LS["LoopState"]
    
    PS --> STOPPED["STOPPED"]
    PS --> PLAYING["PLAYING"] 
    PS --> PAUSED["PAUSED"]
    
    MS --> NO_MEDIA["NO_MEDIA"]
    MS --> LOADING_MEDIA["LOADING_MEDIA"]
    MS --> BUFFERED_MEDIA["BUFFERED_MEDIA"]
    
    TS --> DISAMBIGUATION["DISAMBIGUATION"]
    TS --> PLAYING_SKILL["PLAYING_SKILL"]
    TS --> QUEUED_SKILL["QUEUED_SKILL"]
    
    PT --> SKILL["SKILL"]
    PT --> VIDEO["VIDEO"]
    PT --> AUDIO["AUDIO"]
```

### Key Enumerations

| Enum | Purpose | Key Values |
|------|---------|------------|
| `PlayerState` | Overall player status | `STOPPED`, `PLAYING`, `PAUSED` |
| `MediaState` | Media loading status | `LOADING_MEDIA`, `BUFFERED_MEDIA`, `END_OF_MEDIA` |
| `TrackState` | Individual track status | `DISAMBIGUATION`, `PLAYING_SKILL`, `QUEUED_SKILL` |
| `PlaybackType` | How to play media | `SKILL`, `VIDEO`, `AUDIO`, `WEBVIEW` |
| `LoopState` | Repeat behavior | `NONE`, `REPEAT`, `REPEAT_TRACK` |

**Sources:** [ovos_workshop/backwards_compat.py:35-111]()

## Conversion Utilities

### dict2entry Function

The `dict2entry()` function automatically converts dictionaries to the appropriate media object type based on content.

```mermaid
graph TD
    Dict["Dictionary Input"] --> Check["Content Analysis"]
    
    Check --> HasPlaylist{"Has 'playlist' key?"}
    Check --> HasExtractor{"Has 'extractor_id' key?"}
    Check --> HasURI{"Has 'uri' key?"}
    
    HasPlaylist -->|Yes| PlaylistFromDict["Playlist.from_dict()"]
    HasExtractor -->|Yes| PluginStreamFromDict["PluginStream.from_dict()"]
    HasURI -->|Yes| MediaEntryFromDict["MediaEntry.from_dict()"]
    
    PlaylistFromDict --> ReturnPlaylist["Return Playlist"]
    PluginStreamFromDict --> ReturnStream["Return PluginStream"] 
    MediaEntryFromDict --> ReturnEntry["Return MediaEntry"]
    
    Check --> Error["ValueError: Invalid format"]
```

### Integration with OCP Skills

Media objects are automatically converted during OCP skill operations:

```python
# In OCP search handlers
results = [media_entry, plugin_stream, playlist]

# Automatic conversion to dict for bus messages
for idx, r in enumerate(results):
    if isinstance(r, (MediaEntry, Playlist, PluginStream)):
        results[idx] = r.as_dict
```

**Sources:** [ovos_workshop/backwards_compat.py:595-602](), [ovos_workshop/skills/common_play.py:503-505](), [ovos_workshop/skills/common_play.py:559-561]()

## Media Object Lifecycle

### From Search to Playback

```mermaid
graph TD
    Search["OCP Search Query"] --> Handler["@ocp_search Handler"]
    Handler --> Create["Create Media Objects"]
    
    Create --> ME["MediaEntry"]
    Create --> PS["PluginStream"]
    Create --> PL["Playlist"]
    
    ME --> Convert["Convert to Dict"]
    PS --> Convert
    PL --> Convert
    
    Convert --> Bus["Bus Message"]
    Bus --> Pipeline["OCP Pipeline"]
    Pipeline --> Selection["User Selection"]
    
    Selection --> Playback["Playback Request"]
    Playback --> Reconvert["Dict to Object"]
    Reconvert --> Play["@ocp_play Handler"]
```

**Sources:** [ovos_workshop/skills/common_play.py:485-541](), [ovos_workshop/skills/common_play.py:394-406]()

---

# Page: Intent Processing System

# Intent Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_stable.yml](.github/workflows/publish_stable.yml)
- [.github/workflows/release_workflow.yml](.github/workflows/release_workflow.yml)
- [ovos_workshop/backwards_compat.py](ovos_workshop/backwards_compat.py)
- [ovos_workshop/decorators/converse.py](ovos_workshop/decorators/converse.py)
- [ovos_workshop/decorators/fallback_handler.py](ovos_workshop/decorators/fallback_handler.py)
- [ovos_workshop/intents.py](ovos_workshop/intents.py)
- [ovos_workshop/skills/intent_provider.py](ovos_workshop/skills/intent_provider.py)
- [ovos_workshop/skills/layers.py](ovos_workshop/skills/layers.py)
- [test/unittests/ovos_tskill_abort/__init__.py](test/unittests/ovos_tskill_abort/__init__.py)
- [test/unittests/test_intent_service_interface.py](test/unittests/test_intent_service_interface.py)

</details>



The Intent Processing System forms the core of natural language understanding in OVOS Workshop. This system handles the conversion of user utterances into structured intent objects that skills can process, manage intent registration and lifecycle, and coordinate between different intent parsing engines (Adapt and Padatious). For information about specialized skill types that handle intents, see [Specialized Skill Types](#3). For details about the OCP media framework's query processing, see [Media and Playback Framework](#4).

## Core Intent Architecture

The intent processing system is built around several key components that work together to transform natural language into actionable skill calls:

```mermaid
graph TB
    subgraph "User Input"
        UI["User Utterance"]
    end
    
    subgraph "Intent Processing Pipeline"
        ISI["IntentServiceInterface"]
        IB["IntentBuilder"]
        IP["Intent Parser"]
        IV["Intent Validation"]
    end
    
    subgraph "Intent Parsers"
        AP["Adapt Parser"]
        PP["Padatious Parser"] 
    end
    
    subgraph "Message Bus Communication"
        MB["Message Bus"]
        RV["register_vocab"]
        RI["register_intent"]
        PI["padatious:register_intent"]
    end
    
    subgraph "Skill Integration"
        SK["OVOSSkill"]
        IH["Intent Handlers"]
        DC["Decorators"]
    end
    
    UI --> ISI
    ISI --> AP
    ISI --> PP
    ISI --> MB
    
    IB --> IP
    IP --> IV
    
    MB --> RV
    MB --> RI  
    MB --> PI
    
    SK --> ISI
    SK --> IH
    SK --> DC
    
    style ISI fill:#e1f5fe
    style AP fill:#f3e5f5
    style PP fill:#f3e5f5
```

**Sources:** [ovos_workshop/intents.py:392-677](), [ovos_workshop/intents.py:25-189](), [ovos_workshop/intents.py:204-312]()

## Intent Classes and Data Structures

The system defines two primary classes for representing and building intents:

### Intent Class

The `Intent` class represents a complete intent definition with its required components, optional elements, and validation logic:

```mermaid
graph TB
    subgraph "Intent Structure"
        I["Intent"]
        I --> N["name: str"]
        I --> REQ["requires: List[Tuple[str, str]]"]
        I --> ALO["at_least_one: List[List[str]]"]
        I --> OPT["optional: List[Tuple[str, str]]"]
        I --> EXC["excludes: List[str]"]
    end
    
    subgraph "Validation Methods"
        I --> V["validate()"]
        I --> VWT["validate_with_tags()"]
        I --> FT["_find_first_tag()"]
        I --> RO["_resolve_one_of()"]
    end
    
    subgraph "Tag Processing"
        VWT --> TC["Tag Confidence"]
        VWT --> TM["Tag Matching"]
        VWT --> CR["Confidence Ranking"]
    end
```

**Sources:** [ovos_workshop/intents.py:25-189](), [ovos_workshop/intents.py:50-127]()

### IntentBuilder Class

The `IntentBuilder` provides a fluent interface for constructing intent definitions:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `require()` | Add required entity | `entity_type`, `attribute_name` |
| `one_of()` | Add at-least-one constraint | `*args` (entity types) |
| `optionally()` | Add optional entity | `entity_type`, `attribute_name` |
| `exclude()` | Add forbidden entity | `entity_type` |
| `build()` | Create Intent instance | None |

**Sources:** [ovos_workshop/intents.py:204-312](), [ovos_workshop/intents.py:241-311]()

## Intent Registration and Management

The `IntentServiceInterface` class manages communication between skills and the intent service:

```mermaid
graph LR
    subgraph "Skill Registration"
        SK["Skill"]
        ISI["IntentServiceInterface"]
        RI["registered_intents: List"]
        DI["detached_intents: List"]
    end
    
    subgraph "Adapt Registration"
        RK["register_adapt_keyword()"]
        RR["register_adapt_regex()"]
        RAI["register_adapt_intent()"]
    end
    
    subgraph "Padatious Registration"
        RPI["register_padatious_intent()"]
        RPE["register_padatious_entity()"]
    end
    
    subgraph "Intent Lifecycle"
        RM["remove_intent()"]
        DA["detach_all()"]
        GI["get_intent()"]
    end
    
    SK --> ISI
    ISI --> RI
    ISI --> DI
    
    ISI --> RK
    ISI --> RR
    ISI --> RAI
    
    ISI --> RPI
    ISI --> RPE
    
    ISI --> RM
    ISI --> DA
    ISI --> GI
```

**Sources:** [ovos_workshop/intents.py:392-677](), [ovos_workshop/intents.py:433-464](), [ovos_workshop/intents.py:569-620]()

## Intent Processing Flow

The intent processing follows a structured pipeline from user input to skill execution:

```mermaid
sequenceDiagram
    participant U as "User"
    participant MB as "Message Bus"
    participant IS as "Intent Service"
    participant ISI as "IntentServiceInterface"
    participant S as "Skill"
    
    Note over S,ISI: Registration Phase
    S->>ISI: register_adapt_intent()
    ISI->>MB: emit("register_intent")
    MB->>IS: Forward registration
    
    Note over U,IS: Processing Phase  
    U->>MB: User utterance
    MB->>IS: Process utterance
    IS->>IS: Parse with Adapt/Padatious
    IS->>MB: emit("intent_name")
    MB->>S: Route to skill handler
    S->>S: Execute intent handler
```

**Sources:** [ovos_workshop/intents.py:479-493](), [ovos_workshop/intents.py:569-594]()

## Intent Munging and Isolation

The system includes mechanisms to ensure intent isolation between skills through name munging:

### Function Overview

| Function | Purpose | File Location |
|----------|---------|---------------|
| `to_alnum()` | Convert skill ID to alphanumeric | [ovos_workshop/intents.py:314-324]() |
| `munge_regex()` | Insert skill ID into regex groups | [ovos_workshop/intents.py:327-338]() |
| `munge_intent_parser()` | Make intent parser skill-exclusive | [ovos_workshop/intents.py:341-391]() |

### Munging Process

```mermaid
graph TB
    subgraph "Before Munging"
        OI["Original Intent: 'play_music'"]
        OK["Keywords: ['music', 'play']"]
    end
    
    subgraph "Munging Process"
        SID["skill_id: 'music.player'"]
        TA["to_alnum() → 'music_player'"]
        MP["munge_intent_parser()"]
    end
    
    subgraph "After Munging"
        MI["Munged Intent: 'music.player:play_music'"]
        MK["Munged Keywords: ['music_playermusic', 'music_playerplay']"]
    end
    
    OI --> MP
    OK --> MP
    SID --> TA
    TA --> MP
    MP --> MI
    MP --> MK
```

**Sources:** [ovos_workshop/intents.py:341-391](), [ovos_workshop/intents.py:314-324](), [ovos_workshop/intents.py:327-338]()

## Message Bus Integration

The intent system communicates with the broader OVOS ecosystem through specific message types:

### Message Types

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `register_vocab` | Skill → Intent Service | Register Adapt keywords/regex |
| `register_intent` | Skill → Intent Service | Register Adapt intent parser |
| `padatious:register_intent` | Skill → Intent Service | Register Padatious intent file |
| `padatious:register_entity` | Skill → Intent Service | Register Padatious entity file |
| `detach_intent` | Skill → Intent Service | Remove/disable intent |
| `add_context` | Skill → Intent Service | Set Adapt context |
| `remove_context` | Skill → Intent Service | Remove Adapt context |

**Sources:** [ovos_workshop/intents.py:454-464](), [ovos_workshop/intents.py:476-477](), [ovos_workshop/intents.py:593-594](), [ovos_workshop/intents.py:615-619](), [ovos_workshop/intents.py:527-529](), [ovos_workshop/intents.py:555-557](), [ovos_workshop/intents.py:567-567]()

## Intent Validation and Confidence Scoring

The intent validation process determines whether user input matches an intent pattern and calculates confidence scores:

```mermaid
graph TB
    subgraph "Validation Input"
        T["Tags from Parser"]
        C["Base Confidence"]
    end
    
    subgraph "Validation Steps"
        CE["Check Excludes"]
        CR["Check Required"]
        CAL["Check At-Least-One"]
        CO["Check Optional"]
    end
    
    subgraph "Confidence Calculation"
        TC["Tag Confidence"]
        IC["Intent Confidence"]
        FC["Final Confidence"]
    end
    
    subgraph "Output"
        IR["Intent Result"]
        UT["Used Tags"]
    end
    
    T --> CE
    C --> CE
    CE --> CR
    CR --> CAL
    CAL --> CO
    
    CO --> TC
    TC --> IC
    IC --> FC
    
    FC --> IR
    CO --> UT
```

**Sources:** [ovos_workshop/intents.py:50-127](), [ovos_workshop/intents.py:70-89](), [ovos_workshop/intents.py:91-104](), [ovos_workshop/intents.py:105-114]()

The Intent Processing System provides the foundation for natural language understanding in OVOS Workshop, enabling skills to register, process, and respond to user intents through a flexible and extensible architecture. For detailed information about specific components, see the related sub-pages covering the Intent Service Interface, Intent Builders, and Intent Engines.

---

# Page: Intent Service Interface

# Intent Service Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_stable.yml](.github/workflows/publish_stable.yml)
- [.github/workflows/release_workflow.yml](.github/workflows/release_workflow.yml)
- [ovos_workshop/intents.py](ovos_workshop/intents.py)
- [test/unittests/ovos_tskill_abort/__init__.py](test/unittests/ovos_tskill_abort/__init__.py)
- [test/unittests/test_intent_service_interface.py](test/unittests/test_intent_service_interface.py)

</details>



The Intent Service Interface provides the primary communication layer between skills and the OpenVoiceOS intent processing pipeline. This system abstracts the messagebus communication required to register intents, manage their lifecycle, and interact with both Adapt and Padatious intent parsers.

For information about the actual intent builders and parsing mechanisms, see [Intent Builders and Parsing](#5.2). For details about custom intent engines, see [Intent Engines and Providers](#5.3).

## Architecture Overview

The Intent Service Interface acts as a bridge between skills and the core intent processing services, handling the registration and management of both Adapt (keyword-based) and Padatious (neural network-based) intents.

```mermaid
graph TB
    subgraph "Skill Layer"
        skill["OVOSSkill"]
        handlers["Intent Handlers"]
    end
    
    subgraph "Intent Service Interface"
        isi["IntentServiceInterface"]
        regintents["registered_intents"]
        detintents["detached_intents"]
    end
    
    subgraph "Message Bus"
        bus["Message Bus"]
        regvocab["register_vocab"]
        regintent["register_intent"]
        padregint["padatious:register_intent"]
        detachint["detach_intent"]
    end
    
    subgraph "Intent Services"
        adaptservice["Adapt Service"]
        padatiousservice["Padatious Service"]
        intentservice["Intent Service Core"]
    end
    
    skill --> isi
    handlers --> isi
    isi --> regintents
    isi --> detintents
    isi --> bus
    
    bus --> regvocab
    bus --> regintent
    bus --> padregint
    bus --> detachint
    
    regvocab --> adaptservice
    regintent --> adaptservice
    padregint --> padatiousservice
    detachint --> intentservice
```

Sources: [ovos_workshop/intents.py:392-677]()

## Core Components

### IntentServiceInterface Class

The `IntentServiceInterface` class serves as the main API for intent management. It maintains lists of registered and detached intents and provides methods for all intent-related operations.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `registered_intents` | Active intents available for matching | `register_adapt_intent`, `register_padatious_intent` |
| `detached_intents` | Temporarily disabled intents | `remove_intent`, `detach_intent` |
| `bus` | Message bus connection | `set_bus`, `bus` property |
| `skill_id` | Unique skill identifier | `set_id` |

The class provides thread-safe access to intent collections using an `_iterator_lock` [ovos_workshop/intents.py:407]().

### Intent and IntentBuilder Classes

The framework provides local implementations of Intent and IntentBuilder classes with backwards compatibility for the original Adapt classes:

```mermaid
graph LR
    ib["IntentBuilder"]
    intent["Intent"]
    
    ib --> build["build()"]
    build --> intent
    
    intent --> validate["validate()"]
    intent --> validatetags["validate_with_tags()"]
    
    subgraph "Builder Methods"
        require["require()"]
        optional["optionally()"]
        oneof["one_of()"]
        exclude["exclude()"]
    end
    
    ib --> require
    ib --> optional
    ib --> oneof
    ib --> exclude
```

Sources: [ovos_workshop/intents.py:25-311](), [ovos_workshop/intents.py:204-311]()

## Intent Registration Process

The intent registration process varies depending on the intent type but follows a consistent pattern of validation, message preparation, and bus emission.

### Adapt Intent Registration Flow

```mermaid
graph TD
    start["Skill calls register_adapt_intent()"]
    validate["Validate intent_parser object"]
    context["Add skill_id to message context"]
    emit["Emit register_intent message"]
    store["Store in registered_intents list"]
    cleanup["Remove from detached_intents if exists"]
    
    start --> validate
    validate --> context
    context --> emit
    emit --> store
    store --> cleanup
```

The registration process sends the intent parser's `__dict__` representation over the message bus [ovos_workshop/intents.py:489]().

### Padatious Intent Registration Flow

```mermaid
graph TD
    start["Skill calls register_padatious_intent()"]
    validate["Validate filename exists"]
    read["Read and parse intent file"]
    filter["Filter comments and empty lines"]
    prepare["Prepare message data with samples"]
    context["Add skill_id to message context"]
    emit["Emit padatious:register_intent message"]
    store["Store in registered_intents list"]
    
    start --> validate
    validate --> read
    read --> filter
    filter --> prepare
    prepare --> context
    context --> emit
    emit --> store
```

Sources: [ovos_workshop/intents.py:569-594]()

## Intent Types and Registration Methods

### Adapt Intent Components

Adapt intents use keyword-based matching and support several registration methods:

| Method | Purpose | Message Type |
|--------|---------|--------------|
| `register_adapt_keyword` | Register vocabulary keywords | `register_vocab` |
| `register_adapt_regex` | Register regex patterns | `register_vocab` |
| `register_adapt_intent` | Register complete intent parser | `register_intent` |

Keyword registration supports aliases and language specification [ovos_workshop/intents.py:433-464]().

### Padatious Intent Components

Padatious intents use neural network-based matching:

| Method | Purpose | Message Type |
|--------|---------|--------------|
| `register_padatious_intent` | Register intent from file | `padatious:register_intent` |
| `register_padatious_entity` | Register entity from file | `padatious:register_entity` |

Both methods read training data from files and parse sample utterances [ovos_workshop/intents.py:569-619]().

## Intent Lifecycle Management

The interface provides comprehensive intent lifecycle management with the ability to enable, disable, and track intent states.

### State Management

```mermaid
graph LR
    subgraph "Intent States"
        registered["Registered (Active)"]
        detached["Detached (Inactive)"]
    end
    
    subgraph "State Transitions"
        register["register_*_intent()"]
        remove["remove_intent()"]
        detach["detach_intent() (deprecated)"]
        detachall["detach_all()"]
    end
    
    detached --> register
    registered --> remove
    registered --> detach
    registered --> detachall
    remove --> detached
    detach --> detached
    detachall --> detached
```

The interface maintains separate lists for active and inactive intents, allowing for re-enabling previously registered intents [ovos_workshop/intents.py:405-406]().

### Context Management

Adapt contexts provide dynamic intent modification capabilities:

```mermaid
graph TB
    setcontext["set_adapt_context()"]
    removecontext["remove_adapt_context()"]
    
    setcontext --> addcontextmsg["add_context message"]
    removecontext --> removecontextmsg["remove_context message"]
    
    addcontextmsg --> adaptservice["Adapt Service"]
    removecontextmsg --> adaptservice
```

Sources: [ovos_workshop/intents.py:545-567]()

## Message Bus Communication

All intent service communication occurs through standardized message bus events with consistent context handling.

### Message Context Handling

The interface automatically manages message context to ensure proper skill attribution:

```python
msg = dig_for_message() or Message("")
if "skill_id" not in msg.context:
    msg.context["skill_id"] = self.skill_id
```

This pattern appears in all registration methods [ovos_workshop/intents.py:443-444](), [ovos_workshop/intents.py:473-475](), [ovos_workshop/intents.py:590-592]().

### Thread Safety

The interface uses a `RLock` to ensure thread-safe access to intent collections during iteration and modification operations [ovos_workshop/intents.py:407](), [ovos_workshop/intents.py:538-543]().

Sources: [ovos_workshop/intents.py:392-677](), [test/unittests/test_intent_service_interface.py:1-146]()

---

# Page: Intent Builders and Parsing

# Intent Builders and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_stable.yml](.github/workflows/publish_stable.yml)
- [.github/workflows/release_workflow.yml](.github/workflows/release_workflow.yml)
- [ovos_workshop/intents.py](ovos_workshop/intents.py)
- [test/unittests/ovos_tskill_abort/__init__.py](test/unittests/ovos_tskill_abort/__init__.py)
- [test/unittests/test_intent_service_interface.py](test/unittests/test_intent_service_interface.py)

</details>



This page documents the core intent construction and validation system in OVOS Workshop. It covers the `Intent` and `IntentBuilder` classes that provide a structured way to define intent patterns and validate user utterances against them. For information about the communication interface with intent services, see [Intent Service Interface](#5.1). For custom intent engines and providers, see [Intent Engines and Providers](#5.3).

## Overview

The intent building and parsing system provides two main components:

- **Intent Construction**: The `IntentBuilder` class offers a fluent interface for defining intent structures with required entities, optional entities, and exclusion rules
- **Intent Validation**: The `Intent` class validates parsed utterances against defined intent patterns and extracts relevant entities

This system primarily supports Adapt-style intent parsing but maintains compatibility with the broader OVOS intent ecosystem.

## Intent Structure and Components

### Core Intent Elements

An intent consists of several types of entity requirements that define when it should trigger:

| Component | Purpose | Example |
|-----------|---------|---------|
| **Required Entities** | Must be present for intent to match | `("weather", "weather_type")` |
| **Optional Entities** | May be present, adds confidence if found | `("location", "location_name")` |
| **At Least One** | One entity from a group must be present | `["today", "tomorrow", "weekend"]` |
| **Excludes** | Intent fails if any of these are present | `["cancel", "stop"]` |

#### Intent Validation Flow

```mermaid
graph TD
    A["User Utterance"] --> B["Entity Extraction"]
    B --> C["Intent.validate_with_tags()"]
    C --> D["Check Excludes"]
    D --> E{Any excluded entities found?}
    E -->|Yes| F["Return confidence 0.0"]
    E -->|No| G["Check Required Entities"]
    G --> H{All required present?}
    H -->|No| F
    H -->|Yes| I["Resolve At-Least-One Groups"]
    I --> J{At-least-one satisfied?}
    J -->|No| F
    J -->|Yes| K["Process Optional Entities"]
    K --> L["Calculate Total Confidence"]
    L --> M["Return Intent Result"]
```

Sources: [ovos_workshop/intents.py:50-127]()

### Intent Validation Process

The `Intent.validate_with_tags()` method implements a multi-stage validation process:

1. **Exclusion Check**: Immediately fails if any excluded entity types are found
2. **Required Entity Verification**: Ensures all required entities are present
3. **At-Least-One Resolution**: Validates that at least one entity from each group is found
4. **Optional Entity Processing**: Adds optional entities if present
5. **Confidence Calculation**: Computes final confidence based on entity matches

The validation returns both an intent result dictionary and the list of tags used, enabling downstream processing to understand which entities contributed to the match.

Sources: [ovos_workshop/intents.py:50-127]()

## IntentBuilder Pattern

### Fluent Interface Design

The `IntentBuilder` class provides a chainable interface for constructing intent definitions:

```mermaid
graph LR
    A["IntentBuilder('WeatherIntent')"] --> B[".require('weather')"]
    B --> C[".optionally('location')"]
    C --> D[".one_of('today', 'tomorrow')"]
    D --> E[".exclude('cancel')"]
    E --> F[".build()"]
    F --> G["Intent Object"]
```

### Builder Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `require(entity_type, attribute_name)` | Add required entity | Entity type, optional attribute name |
| `optionally(entity_type, attribute_name)` | Add optional entity | Entity type, optional attribute name |
| `one_of(*args)` | Add at-least-one group | Variable arguments of entity types |
| `exclude(entity_type)` | Add excluded entity | Entity type to exclude |
| `build()` | Create Intent object | None |

The builder automatically handles attribute naming - if no attribute name is provided, it defaults to the entity type name.

Sources: [ovos_workshop/intents.py:204-311]()

### Builder Construction Example

```mermaid
graph TD
    A["IntentBuilder('PlayMusicIntent')"] --> B["require('play_verb')"]
    B --> C["require('music_type', 'genre')"]
    C --> D["optionally('artist_name')"]
    D --> E["one_of('spotify', 'youtube', 'local')"]
    E --> F["exclude('stop_word')"]
    F --> G["build()"]
    
    G --> H["Intent Object with:"]
    H --> I["requires: [('play_verb', 'play_verb'), ('music_type', 'genre')]"]
    H --> J["optional: [('artist_name', 'artist_name')]"]
    H --> K["at_least_one: [('spotify', 'youtube', 'local')]"]
    H --> L["excludes: ['stop_word']"]
```

Sources: [ovos_workshop/intents.py:241-311]()

## Skill Integration and Namespacing

### Intent Munging System

When intents are registered by skills, they undergo a "munging" process to ensure uniqueness across the skill ecosystem:

#### Munging Transformation Process

```mermaid
graph TD
    A["Original Intent"] --> B["munge_intent_parser()"]
    B --> C["Add Skill ID Prefix to Intent Name"]
    C --> D["Transform Entity Keywords"]
    D --> E["Update Required Entities"]
    E --> F["Update Optional Entities"]
    F --> G["Update At-Least-One Groups"]
    G --> H["Munged Intent"]
    
    I["Entity: 'weather'"] --> J["Skill ID: 'weather_skill'"]
    J --> K["Munged: 'weather_skillweather'"]
    
    L["Intent: 'check_forecast'"] --> M["Skill ID: 'weather_skill'"]
    M --> N["Munged: 'weather_skill:check_forecast'"]
```

### Munging Functions

| Function | Purpose | Transformation |
|----------|---------|----------------|
| `to_alnum(skill_id)` | Convert skill ID to alphanumeric | Non-alphanumeric → `_` |
| `munge_regex(regex, skill_id)` | Add skill ID to regex groups | Insert skill ID into named groups |
| `munge_intent_parser()` | Transform entire intent parser | Prefix all entity references |

The munging process ensures that:
- Intent names are globally unique: `skill_id:intent_name`
- Entity types are skill-specific: `skill_id_alphanumeric + entity_type`
- No conflicts occur between skills using similar entity names

Sources: [ovos_workshop/intents.py:314-390]()

## Intent Service Integration

### Registration and Communication

The `IntentServiceInterface` handles the bridge between constructed intents and the broader OVOS intent processing pipeline:

#### Intent Registration Flow

```mermaid
graph TD
    A["Skill Creates IntentBuilder"] --> B["IntentBuilder.build()"]
    B --> C["Intent Object Created"]
    C --> D["IntentServiceInterface.register_adapt_intent()"]
    D --> E["Intent Munging Applied"]
    E --> F["Serialize Intent to Dict"]
    F --> G["Emit 'register_intent' Message"]
    G --> H["Intent Service Receives Registration"]
    H --> I["Intent Added to Parser Pipeline"]
```

### Interface Methods for Intent Management

| Method | Purpose | Message Type |
|--------|---------|--------------|
| `register_adapt_intent()` | Register intent with parser | `register_intent` |
| `register_adapt_keyword()` | Register entity vocabulary | `register_vocab` |
| `register_adapt_regex()` | Register regex patterns | `register_vocab` |
| `remove_intent()` | Detach intent from service | `detach_intent` |
| `set_adapt_context()` | Set context for intent matching | `add_context` |

The interface maintains lists of `registered_intents` and `detached_intents`, allowing skills to dynamically enable and disable intent recognition.

Sources: [ovos_workshop/intents.py:392-676]()

## Backwards Compatibility

### Adapt Integration

The system maintains compatibility with the original Mycroft Adapt intent parser through metaclass-based instance checking:

- `_IntentMeta` metaclass enables `isinstance()` checks against original Adapt `Intent` classes
- `_IntentBuilderMeta` metaclass provides compatibility for `IntentBuilder` instances
- Method signatures and behavior match original Adapt implementations

This compatibility layer allows existing skills and intent definitions to work without modification while providing the enhanced OVOS Workshop functionality.

Sources: [ovos_workshop/intents.py:12-23](), [ovos_workshop/intents.py:191-202]()

---

# Page: Intent Engines and Providers

# Intent Engines and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/backwards_compat.py](ovos_workshop/backwards_compat.py)
- [ovos_workshop/decorators/converse.py](ovos_workshop/decorators/converse.py)
- [ovos_workshop/decorators/fallback_handler.py](ovos_workshop/decorators/fallback_handler.py)
- [ovos_workshop/skills/intent_provider.py](ovos_workshop/skills/intent_provider.py)
- [ovos_workshop/skills/layers.py](ovos_workshop/skills/layers.py)

</details>



This document covers the deprecated Intent Engines and Providers system in OVOS Workshop. Intent Engines provided a framework for creating custom intent processing backends that could be integrated into the OVOS intent processing pipeline as fallback handlers. This system allowed developers to implement alternative Natural Language Understanding (NLU) engines and expose them through a standardized interface.

**Note:** This entire system is deprecated as of OVOS Workshop 0.1.0. For information about the current intent processing architecture, see [Intent Service Interface](#5.1) and [Intent Builders and Parsing](#5.2). Modern implementations should use pipeline plugins instead of the classes documented here.

## Architecture Overview

The Intent Engines system provided a two-layer architecture for custom intent processing:

```mermaid
graph TB
    subgraph "Message Bus Layer"
        MB["Message Bus"]
        FB["Fallback System"]
    end
    
    subgraph "Intent Engine Skill Layer"
        IES["IntentEngineSkill"]
        REG["Message Handlers"]
        TRAIN["Training System"]
    end
    
    subgraph "Engine Implementation Layer"
        BIE["BaseIntentEngine"]
        CALC["calc_intent()"]
        SAMPLES["Intent/Entity/Regex Storage"]
    end
    
    subgraph "External Skills"
        SK1["Skill A"]
        SK2["Skill B"]
        SK3["Skill C"]
    end
    
    SK1 --> MB
    SK2 --> MB
    SK3 --> MB
    
    MB --> REG
    REG --> BIE
    
    FB --> IES
    IES --> BIE
    BIE --> CALC
    
    BIE --> SAMPLES
    TRAIN --> BIE
    
    IES --> FB
```

**Sources:** [ovos_workshop/skills/intent_provider.py:1-175]()

## BaseIntentEngine Class

The `BaseIntentEngine` class provided the foundation for implementing custom intent processing engines. It defined the interface that all intent engines must implement and provided basic storage for training data.

### Core Structure

```mermaid
graph TB
    subgraph "BaseIntentEngine"
        INIT["__init__(name, config)"]
        INTENT_SAMPLES["intent_samples: dict"]
        ENTITY_SAMPLES["entity_samples: dict"]
        REGEX_SAMPLES["regex_samples: dict"]
    end
    
    subgraph "Registration Methods"
        ADD_INTENT["add_intent(name, samples)"]
        ADD_ENTITY["add_entity(name, samples)"]
        ADD_REGEX["add_regex(name, pattern)"]
        REMOVE_INTENT["remove_intent(name)"]
        REMOVE_ENTITY["remove_entity(name)"]
        REMOVE_REGEX["remove_regex(name)"]
    end
    
    subgraph "Processing Methods"
        TRAIN["train(single_thread=False)"]
        CALC_INTENT["calc_intent(query)"]
    end
    
    INIT --> INTENT_SAMPLES
    INIT --> ENTITY_SAMPLES
    INIT --> REGEX_SAMPLES
    
    ADD_INTENT --> INTENT_SAMPLES
    ADD_ENTITY --> ENTITY_SAMPLES
    ADD_REGEX --> REGEX_SAMPLES
    
    TRAIN --> INTENT_SAMPLES
    TRAIN --> ENTITY_SAMPLES
    TRAIN --> REGEX_SAMPLES
    
    CALC_INTENT --> INTENT_SAMPLES
```

**Sources:** [ovos_workshop/skills/intent_provider.py:15-61]()

### Key Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `add_intent` | Register intent samples | `name: str, samples: list` | None |
| `add_entity` | Register entity samples | `name: str, samples: list` | None |
| `add_regex` | Register regex pattern | `name: str, pattern: str` | None |
| `train` | Train the engine | `single_thread: bool = False` | None |
| `calc_intent` | Process utterance | `query: str` | `dict` with conf, utterance, name |

The base implementation stores training data in dictionaries and provides a default `calc_intent` that returns zero confidence. Subclasses must override `train` and `calc_intent` to provide actual functionality.

**Sources:** [ovos_workshop/skills/intent_provider.py:30-61]()

## IntentEngineSkill Class

`IntentEngineSkill` extended `FallbackSkill` to integrate intent engines into the OVOS skill system. It handled message bus communication, training coordination, and fallback processing.

### Integration Architecture

```mermaid
graph TB
    subgraph "IntentEngineSkill"
        INIT["initialize()"]
        BIND["bind_engine(engine, priority)"]
        ENGINE["self.engine: BaseIntentEngine"]
        PRIORITY["self.priority: int"]
    end
    
    subgraph "Message Bus Integration"
        REG_MSG["register_messages(name)"]
        SKILLS_INIT["mycroft.skills.initialized"]
        REG_INTENT["engine:register_intent"]
        REG_ENTITY["engine:register_entity"]
        REG_REGEX["engine:register_regex"]
    end
    
    subgraph "Training System"
        TRAIN_EVENT["finished_training_event: Event"]
        TRAIN_DELAY["train_delay: int"]
        TRAIN_TIME["train_time: float"]
        WAIT_TRAIN["wait_and_train()"]
    end
    
    subgraph "Fallback Processing"
        HANDLE_FB["handle_fallback(message)"]
        CALC["engine.calc_intent()"]
        EMIT["bus.emit(reply)"]
    end
    
    INIT --> BIND
    BIND --> ENGINE
    BIND --> REG_MSG
    
    REG_MSG --> SKILLS_INIT
    REG_MSG --> REG_INTENT
    REG_MSG --> REG_ENTITY
    REG_MSG --> REG_REGEX
    
    SKILLS_INIT --> TRAIN_EVENT
    REG_INTENT --> WAIT_TRAIN
    REG_ENTITY --> WAIT_TRAIN
    REG_REGEX --> WAIT_TRAIN
    
    HANDLE_FB --> CALC
    CALC --> EMIT
```

**Sources:** [ovos_workshop/skills/intent_provider.py:63-175]()

### Training Flow

The training system coordinated between multiple skills registering intents and the need to retrain the engine:

```mermaid
sequenceDiagram
    participant Skills as "External Skills"
    participant Bus as "Message Bus"
    participant IES as "IntentEngineSkill"
    participant Engine as "BaseIntentEngine"
    
    Skills->>Bus: register_intent message
    Bus->>IES: _register_intent()
    IES->>Engine: add_intent(name, samples)
    IES->>IES: set train_time
    IES->>IES: wait_and_train()
    
    Note over IES: Wait for train_delay
    
    IES->>Engine: train()
    Engine->>Engine: Process samples
    IES->>IES: finished_training_event.set()
```

**Sources:** [ovos_workshop/skills/intent_provider.py:104-135]()

## Registration and Communication

External skills communicated with intent engines through standardized message bus events:

| Message Type | Purpose | Data Fields |
|--------------|---------|-------------|
| `{engine_name}:register_intent` | Register intent samples | `name: str, samples: list` |
| `{engine_name}:register_entity` | Register entity samples | `name: str, samples: list` |
| `{engine_name}:register_regex` | Register regex pattern | `name: str, pattern: str` |

The registration flow included automatic training delays to batch multiple registrations:

```mermaid
graph LR
    REG["Registration Message"] --> STORE["Store Samples"]
    STORE --> DELAY["Set Train Delay"]
    DELAY --> WAIT["wait_and_train()"]
    WAIT --> CHECK{"train_time <= now?"}
    CHECK -->|Yes| TRAIN["train()"]
    CHECK -->|No| WAIT
    TRAIN --> READY["Ready for Processing"]
```

**Sources:** [ovos_workshop/skills/intent_provider.py:126-135](), [ovos_workshop/skills/intent_provider.py:98-103]()

## Fallback Processing

Intent engines participated in the fallback system by processing utterances that weren't handled by primary intent parsers:

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant FB as "Fallback System"
    participant IES as "IntentEngineSkill"
    participant Engine as "BaseIntentEngine"
    participant Bus as "Message Bus"
    
    User->>FB: utterance (unmatched)
    FB->>IES: handle_fallback(message)
    IES->>IES: Check training complete
    IES->>Engine: calc_intent(utterance)
    Engine->>Engine: Process utterance
    Engine->>IES: {conf, name, utterance}
    
    alt confidence >= 0.5
        IES->>IES: make_active()
        IES->>Bus: emit(reply_message)
        IES->>FB: return True
    else confidence < 0.5
        IES->>FB: return False
    end
```

**Sources:** [ovos_workshop/skills/intent_provider.py:158-174]()

## Deprecation and Migration

This entire intent engine system is deprecated and marked for removal:

```python
warnings.warn(
    "use pipeline plugins instead",
    DeprecationWarning,
    stacklevel=2,
)
```

### Migration Path

Instead of creating custom intent engines, developers should now:

1. **Use Pipeline Plugins**: Implement intent processing as pipeline plugins through the OVOS plugin system
2. **Leverage Existing Parsers**: Extend Adapt or Padatious parsers for most use cases
3. **Implement Custom Skills**: Use standard skill patterns with intent decorators

### Replacement Architecture

Modern OVOS uses a pipeline-based approach where intent processing is handled by pluggable components that integrate directly with the intent service rather than through the fallback system.

**Sources:** [ovos_workshop/skills/intent_provider.py:8-14](), [ovos_workshop/skills/intent_provider.py:17-22]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/__init__.py](ovos_workshop/decorators/__init__.py)
- [ovos_workshop/filesystem.py](ovos_workshop/filesystem.py)
- [ovos_workshop/permissions.py](ovos_workshop/permissions.py)
- [ovos_workshop/resource_files.py](ovos_workshop/resource_files.py)
- [ovos_workshop/settings.py](ovos_workshop/settings.py)
- [test/unittests/test_filesystem.py](test/unittests/test_filesystem.py)
- [test/unittests/test_resource_files.py](test/unittests/test_resource_files.py)

</details>



Resource Management in OVOS Workshop provides a comprehensive system for skills to load, manage, and access various types of resource files including dialogs, vocabularies, intents, regex patterns, and configuration data. This system handles language localization, file location strategies, settings management, and secure filesystem access.

For information about intent processing and parsing, see [Intent Processing System](#5). For details about skill lifecycle and loading mechanisms, see [Skill Lifecycle and Loading](#2.2).

## Overview

The resource management system is built around the `SkillResources` class which provides a unified interface for loading different types of resource files. Skills access resources through well-defined APIs that handle language fallbacks, user customizations, and secure file access patterns.

### Core Resource Management Architecture

```mermaid
graph TB
    subgraph "Resource Access Layer"
        SR["SkillResources"]
        FSA["FileSystemAccess"]
        PS["PrivateSettings"]
    end
    
    subgraph "Resource Types"
        DF["DialogFile"]
        VF["VocabularyFile"]
        IF["IntentFile"]
        RF["RegexFile"]
        NVF["NamedValueFile"]
        QF["QmlFile"]
        JF["JsonFile"]
    end
    
    subgraph "Resource Location Strategy"
        UD["User Directory"]
        SD["Skill Directory"]
        WD["Workshop Directory"]
    end
    
    subgraph "Language Support"
        LL["Language Locator"]
        DR["Dialog Renderer"]
        LF["Language Fallback"]
    end
    
    SR --> DF
    SR --> VF
    SR --> IF
    SR --> RF
    SR --> NVF
    SR --> QF
    SR --> JF
    
    DF --> UD
    VF --> UD
    IF --> UD
    RF --> SD
    NVF --> WD
    
    SR --> LL
    SR --> DR
    LL --> LF
    
    FSA --> UD
    PS --> UD
    
    style SR fill:#e1f5fe
    style FSA fill:#f3e5f5
    style LL fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:552-621](), [ovos_workshop/filesystem.py:25-71](), [ovos_workshop/settings.py:45-52]()

### Resource File Types and Extensions

| Resource Type | File Extension | Purpose | Example Usage |
|---------------|----------------|---------|---------------|
| dialog | `.dialog` | Text responses for TTS | Speaking responses to users |
| vocabulary | `.voc` | Intent matching keywords | Adapt intent vocabulary |
| intent | `.intent` | Padatious intent patterns | Training data for intents |
| regex | `.rx` | Regular expression patterns | Entity extraction |
| entity | `.entity` | Named entity definitions | Adapt entity keywords |
| named_value | `.value` | Key-value mappings | Configuration data |
| list | `.list` | Lists of items | Enumerated options |
| template | `.template` | Template strings | Dynamic content generation |
| word | `.word` | Single word definitions | Localized keywords |
| qml | `.qml` | GUI definitions | User interface layouts |
| json | `.json` | Structured data | Complex configuration |

Sources: [ovos_workshop/resource_files.py:32-47](), [ovos_workshop/resource_files.py:602-614]()

## Resource Loading System

### SkillResources Class

The `SkillResources` class is the primary interface for all resource management operations. It automatically handles language detection, resource location, and provides type-safe loading methods for different resource types.

```mermaid
graph TD
    subgraph "SkillResources Initialization"
        SRI["SkillResources.__init__"]
        DRT["_define_resource_types"]
        LBD["locate_base_directory"]
        LUD["locate_user_directory"]
        LWD["locate_workshop_directory"]
    end
    
    subgraph "Resource Loading Methods"
        LDF["load_dialog_file"]
        LVF["load_vocabulary_file"]
        LIF["load_intent_file"]
        LRF["load_regex_file"]
        LNVF["load_named_value_file"]
        RD["render_dialog"]
    end
    
    subgraph "Resource Location Hierarchy"
        UDir["User Override Directory"]
        SDir["Skill Base Directory"]
        WDir["Workshop Fallback Directory"]
    end
    
    SRI --> DRT
    DRT --> LBD
    DRT --> LUD
    DRT --> LWD
    
    LDF --> UDir
    LVF --> UDir
    LIF --> UDir
    LRF --> SDir
    LNVF --> SDir
    RD --> WDir
    
    UDir --> SDir
    SDir --> WDir
    
    style SRI fill:#e1f5fe
    style UDir fill:#f3e5f5
    style WDir fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:552-621](), [ovos_workshop/resource_files.py:594-620]()

### Resource Type System

Each resource type is defined by a `ResourceType` instance that specifies file extensions, directory locations, and language handling:

```mermaid
graph LR
    subgraph "ResourceType Configuration"
        RT["ResourceType"]
        FE["file_extension"]
        BD["base_directory"]
        UD["user_directory"]
        WD["workshop_directory"]
        LANG["language"]
    end
    
    subgraph "Directory Location Methods"
        LBD["locate_base_directory"]
        LLD["locate_lang_directories"]
        LUD["locate_user_directory"]
        LWD["locate_workshop_directory"]
    end
    
    subgraph "Resource Subdirectories"
        DIALOG["dialog/"]
        VOCAB["vocab/"]
        REGEX["regex/"]
        GUI["gui/"]
        LOCALE["locale/"]
    end
    
    RT --> FE
    RT --> BD
    RT --> UD
    RT --> WD
    RT --> LANG
    
    LBD --> DIALOG
    LBD --> VOCAB
    LBD --> REGEX
    LBD --> GUI
    
    LLD --> LOCALE
    LUD --> UD
    LWD --> WD
    
    style RT fill:#e1f5fe
    style LOCALE fill:#f3e5f5
```

Sources: [ovos_workshop/resource_files.py:143-265](), [ovos_workshop/resource_files.py:245-264]()

### Language Support and Localization

The resource system provides sophisticated language support with automatic fallback mechanisms:

```mermaid
graph TB
    subgraph "Language Resolution Process"
        LR["Language Request"]
        LLD["locate_lang_directories"]
        TD["tag_distance calculation"]
        SF["Score and Filter"]
        FB["Fallback to en-us"]
    end
    
    subgraph "Directory Structure"
        SD["skill_directory/"]
        LD["locale/"]
        LANG1["en-us/"]
        LANG2["en-gb/"]
        LANG3["de-de/"]
        LANG4["fr-fr/"]
    end
    
    subgraph "Resource Files"
        DIALOG["dialog/"]
        VOCAB["vocab/"]
        REGEX["regex/"]
        RF1["file1.dialog"]
        RF2["file2.voc"]
        RF3["file3.rx"]
    end
    
    LR --> LLD
    LLD --> TD
    TD --> SF
    SF --> FB
    
    SD --> LD
    LD --> LANG1
    LD --> LANG2
    LD --> LANG3
    LD --> LANG4
    
    LANG1 --> DIALOG
    LANG1 --> VOCAB
    LANG1 --> REGEX
    
    DIALOG --> RF1
    VOCAB --> RF2
    REGEX --> RF3
    
    style LR fill:#e1f5fe
    style LANG1 fill:#f3e5f5
    style FB fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:69-99](), [ovos_workshop/resource_files.py:175-182]()

## Resource File Types

### Dialog Files

Dialog files contain text templates that skills use for TTS responses. They support variable substitution and template rendering:

```mermaid
graph LR
    subgraph "DialogFile Processing"
        DF["DialogFile"]
        LOAD["load()"]
        RENDER["render()"]
        DR["dialog_renderer"]
    end
    
    subgraph "Template Processing"
        RAW["Raw Template"]
        VAR["Variable Substitution"]
        FMT["Format Processing"]
        OUT["Final Output"]
    end
    
    subgraph "MustacheDialogRenderer"
        MDR["MustacheDialogRenderer"]
        RAND["Random Selection"]
        CACHE["Template Cache"]
    end
    
    DF --> LOAD
    DF --> RENDER
    RENDER --> DR
    
    LOAD --> RAW
    RAW --> VAR
    VAR --> FMT
    FMT --> OUT
    
    DR --> MDR
    MDR --> RAND
    MDR --> CACHE
    
    style DF fill:#e1f5fe
    style MDR fill:#f3e5f5
```

Sources: [ovos_workshop/resource_files.py:379-413](), [ovos_workshop/resource_files.py:774-786]()

### Vocabulary and Intent Files

Vocabulary files define keywords for intent matching, while intent files contain training patterns for Padatious:

```mermaid
graph TD
    subgraph "VocabularyFile"
        VF["VocabularyFile"]
        VL["load()"]
        ET["expand_template"]
        PERM["Permutation Generation"]
    end
    
    subgraph "IntentFile"
        IF["IntentFile"]
        IL["load(entities=True)"]
        ENT["Entity Processing"]
        FLAT["flatten_list"]
    end
    
    subgraph "Template Expansion"
        BT["Bracket Templates"]
        OPTS["(option1|option2)"]
        EXP["Expanded Variations"]
    end
    
    VF --> VL
    VL --> ET
    ET --> PERM
    
    IF --> IL
    IL --> ENT
    ENT --> FLAT
    
    ET --> BT
    BT --> OPTS
    OPTS --> EXP
    
    style VF fill:#e1f5fe
    style IF fill:#f3e5f5
    style BT fill:#fff3e0
```

Sources: [ovos_workshop/resource_files.py:415-434](), [ovos_workshop/resource_files.py:437-473]()

## Settings and Configuration

### PrivateSettings Management

Skills can manage persistent settings through the `PrivateSettings` class, which provides JSON-based storage with automatic metadata generation:

```mermaid
graph LR
    subgraph "Settings Architecture"
        PS["PrivateSettings"]
        JSX["JsonStorageXDG"]
        SM["settings2meta"]
        META["settingsmeta"]
    end
    
    subgraph "Setting Types"
        BOOL["Boolean Settings"]
        STR["String Settings"]
        NUM["Number Settings"]
        FIELD["Field Generation"]
    end
    
    subgraph "Storage Location"
        XDG["XDG_DATA_HOME"]
        SKILL["skill_id/"]
        JSON["settings.json"]
    end
    
    PS --> JSX
    PS --> META
    META --> SM
    
    SM --> BOOL
    SM --> STR
    SM --> NUM
    BOOL --> FIELD
    STR --> FIELD
    NUM --> FIELD
    
    PS --> XDG
    XDG --> SKILL
    SKILL --> JSON
    
    style PS fill:#e1f5fe
    style XDG fill:#f3e5f5
    style META fill:#fff3e0
```

Sources: [ovos_workshop/settings.py:4-52](), [ovos_workshop/settings.py:45-52]()

### FileSystemAccess

The `FileSystemAccess` class provides secure, sandboxed filesystem access for skills with automatic directory management:

```mermaid
graph TB
    subgraph "FileSystemAccess"
        FSA["FileSystemAccess"]
        INIT["__init_path"]
        OPEN["open(filename, mode)"]
        EXISTS["exists(filename)"]
    end
    
    subgraph "Path Resolution"
        OLD["~/.mycroft/skill_name"]
        XDG["XDG_DATA_HOME/filesystem/skill_name"]
        MIG["Migration Logic"]
        CREATE["Directory Creation"]
    end
    
    subgraph "File Operations"
        READ["Read Operations"]
        WRITE["Write Operations"]
        CHECK["Existence Checks"]
        SAND["Sandboxed Access"]
    end
    
    FSA --> INIT
    FSA --> OPEN
    FSA --> EXISTS
    
    INIT --> OLD
    INIT --> XDG
    OLD --> MIG
    MIG --> XDG
    XDG --> CREATE
    
    OPEN --> READ
    OPEN --> WRITE
    EXISTS --> CHECK
    READ --> SAND
    WRITE --> SAND
    
    style FSA fill:#e1f5fe
    style XDG fill:#f3e5f5
    style SAND fill:#fff3e0
```

Sources: [ovos_workshop/filesystem.py:25-71](), [ovos_workshop/filesystem.py:34-52]()

## Decorators and Annotations

### Skill Decorators System

The decorator system provides annotations for intent handlers, API methods, and various skill capabilities:

```mermaid
graph TD
    subgraph "Intent Decorators"
        IH["@intent_handler"]
        FH["@fallback_handler"]
        CH["@converse_handler"]
        CQH["@common_query"]
    end
    
    subgraph "Context Decorators"
        AC["@adds_context"]
        RC["@removes_context"]
        EL["@enables_layer"]
        DL["@disables_layer"]
    end
    
    subgraph "OCP Decorators"
        OP["@ocp_play"]
        OPA["@ocp_pause"]
        OR["@ocp_resume"]
        OS["@ocp_search"]
    end
    
    subgraph "Application Decorators"
        SA["@skill_api_method"]
        HA["@homescreen_app"]
        RS["@resting_screen_handler"]
        KI["@killable_intent"]
    end
    
    IH --> AC
    FH --> RC
    CH --> EL
    CQH --> DL
    
    OP --> SA
    OPA --> HA
    OR --> RS
    OS --> KI
    
    style IH fill:#e1f5fe
    style OP fill:#f3e5f5
    style SA fill:#fff3e0
```

Sources: [ovos_workshop/decorators/__init__.py:57-184](), [ovos_workshop/decorators/__init__.py:16-55]()

### Permission Management

The permission system allows for skill access control through blacklisting, whitelisting, and mode-based restrictions:

```mermaid
graph LR
    subgraph "Permission Modes"
        CM["ConverseMode"]
        FM["FallbackMode"] 
        CAM["ConverseActivationMode"]
    end
    
    subgraph "Access Control"
        BL["blacklist_skill"]
        WL["whitelist_skill"]
        CFG["mycroft.conf"]
    end
    
    subgraph "Mode Values"
        AA["ACCEPT_ALL"]
        WLM["WHITELIST"]
        BLM["BLACKLIST"]
        PRI["PRIORITY"]
    end
    
    CM --> AA
    FM --> WLM
    CAM --> BLM
    CAM --> PRI
    
    BL --> CFG
    WL --> CFG
    
    AA --> BL
    WLM --> WL
    BLM --> BL
    
    style CM fill:#e1f5fe
    style CFG fill:#f3e5f5
    style AA fill:#fff3e0
```

Sources: [ovos_workshop/permissions.py:6-75](), [ovos_workshop/permissions.py:38-74]()

---

# Page: Resource Loading System

# Resource Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/filesystem.py](ovos_workshop/filesystem.py)
- [ovos_workshop/permissions.py](ovos_workshop/permissions.py)
- [ovos_workshop/resource_files.py](ovos_workshop/resource_files.py)
- [ovos_workshop/settings.py](ovos_workshop/settings.py)
- [test/unittests/test_filesystem.py](test/unittests/test_filesystem.py)
- [test/unittests/test_resource_files.py](test/unittests/test_resource_files.py)

</details>



The Resource Loading System is responsible for loading and managing all types of skill resources including dialogs, vocabularies, intents, templates, and other assets. This system provides language-aware resource discovery, fallback mechanisms, and user customization capabilities.

For information about settings management and configuration, see [Settings and Configuration](#6.2). For information about skill lifecycle and how resources are integrated during skill loading, see [Skill Lifecycle and Loading](#2.2).

## Overview and Architecture

The resource loading system centers around the `SkillResources` class which coordinates the loading of various resource types from multiple possible locations with language-specific fallback logic.

```mermaid
graph TB
    subgraph "Resource Loading Flow"
        SR[SkillResources] --> RT[ResourceType]
        RT --> RF[ResourceFile]
        RF --> SRF["Specialized ResourceFile<br/>(DialogFile, VocabularyFile, etc.)"]
    end
    
    subgraph "Resource Discovery"
        LD[locate_lang_directories] --> LBD[locate_base_directories]
        LBD --> FR[find_resource]
        FR --> FP[file_path]
    end
    
    subgraph "Resource Types"
        DIALOG[DialogFile]
        VOCAB[VocabularyFile] 
        INTENT[IntentFile]
        REGEX[RegexFile]
        NV[NamedValueFile]
        WORD[WordFile]
        QML[QmlFile]
        JSON[JsonFile]
    end
    
    subgraph "Resource Sources"
        UD[User Directory] --> Priority1[Priority 1]
        SD[Skill Directory] --> Priority2[Priority 2] 
        WD[Workshop Directory] --> Priority3[Priority 3]
    end
    
    SR --> LD
    RT --> DIALOG
    RT --> VOCAB
    RT --> INTENT
    RT --> REGEX
    RT --> NV
    RT --> WORD
    RT --> QML
    RT --> JSON
    
    RF --> UD
    RF --> SD
    RF --> WD
```

Sources: [ovos_workshop/resource_files.py:552-621](), [ovos_workshop/resource_files.py:267-325](), [ovos_workshop/resource_files.py:143-265]()

## Resource Types and File Extensions

The system defines a comprehensive set of resource types through the `SkillResourceTypes` namedtuple:

| Resource Type | File Extension | Purpose | Subdirectory |
|---------------|----------------|---------|--------------|
| dialog | `.dialog` | TTS speech templates | dialog |
| entity | `.entity` | Named entity definitions | vocab |
| intent | `.intent` | Intent pattern definitions | vocab |
| list | `.list` | Word/phrase lists | dialog |
| named_value | `.value` | Key-value mappings | dialog |
| regex | `.rx` | Regular expression patterns | regex |
| template | `.template` | Template definitions | dialog |
| vocabulary | `.voc` | Intent vocabulary | vocab |
| word | `.word` | Single word definitions | dialog |
| qml | `.qml` | GUI component files | gui |
| json | `.json` | JSON configuration data | (language-specific) |

Sources: [ovos_workshop/resource_files.py:32-47](), [ovos_workshop/resource_files.py:245-264](), [ovos_workshop/resource_files.py:594-621]()

## Directory Structure and Search Paths

The resource loading system supports multiple directory structures for backwards compatibility and flexible organization:

```mermaid
graph TB
    subgraph "Directory Search Priority"
        SD[Skill Directory] --> L1["locale/<lang>/<resource_type>/"]
        SD --> L2["<resource_subdir>/<lang>/"]
        SD --> L3["<resource_subdir>/"]
        SD --> L4["locale/<lang>/"]
    end
    
    subgraph "User Override Structure"
        XDG[XDG_DATA_HOME] --> RES["resources/<skill_id>/"]
        RES --> ULANG["<lang>/"]
    end
    
    subgraph "Workshop Fallback"
        WS[ovos-workshop] --> WSLOC["locale/<lang>/"]
    end
    
    subgraph "Resource Subdirectories"
        RSUB1[dialog]
        RSUB2[vocab] 
        RSUB3[regex]
        RSUB4[gui]
    end
    
    L2 --> RSUB1
    L2 --> RSUB2
    L2 --> RSUB3
    L2 --> RSUB4
    L3 --> RSUB1
    L3 --> RSUB2
    L3 --> RSUB3
    L3 --> RSUB4
```

Sources: [ovos_workshop/resource_files.py:69-99](), [ovos_workshop/resource_files.py:204-244](), [ovos_workshop/resource_files.py:183-187]()

## Language Selection and Fallback

The system uses BCP-47 language codes with intelligent fallback using language distance scoring:

```mermaid
graph LR
    subgraph "Language Fallback Chain"
        REQ[Requested Language] --> EXACT[Exact Match]
        EXACT --> MINOR[Minor Regional Differences<br/>Score 1-3]
        MINOR --> MAJOR[Significant Regional Differences<br/>Score 4-10]
        MAJOR --> DEFAULT[Default Language]
    end
    
    subgraph "Language Distance Scoring"
        LD[tag_distance] --> S0[Score 0: Same Language]
        LD --> S1[Score 1-3: Minor Regional]
        LD --> S4[Score 4-10: Significant Regional]
        LD --> S10[Score >10: Rejected]
    end
    
    REQ --> LD
```

Sources: [ovos_workshop/resource_files.py:69-99](), [ovos_workshop/resource_files.py:87-96]()

## Core Resource Loading Classes

### SkillResources Class

The `SkillResources` class is the primary interface for loading skill resources:

```mermaid
graph TB
    subgraph "SkillResources Methods"
        SR[SkillResources] --> LDF[load_dialog_file]
        SR --> LIF[load_intent_file]
        SR --> LVF[load_vocabulary_file]
        SR --> LRF[load_regex_file]
        SR --> LNVF[load_named_value_file]
        SR --> LLF[load_list_file]
        SR --> LTF[load_template_file]
        SR --> LWF[load_word_file]
        SR --> LQF[locate_qml_file]
        SR --> LJF[load_json_file]
    end
    
    subgraph "Dialog Rendering"
        RD[render_dialog] --> DR[dialog_renderer]
        DR --> MDR[MustacheDialogRenderer]
    end
    
    subgraph "Batch Operations"
        LSV[load_skill_vocabulary] --> SVD[skill_vocabulary_dict]
        LSR[load_skill_regex] --> SRL[skill_regex_list]
    end
    
    SR --> RD
    SR --> LSV
    SR --> LSR
```

Sources: [ovos_workshop/resource_files.py:552-896](), [ovos_workshop/resource_files.py:622-787]()

### ResourceType and ResourceFile Classes

The `ResourceType` class defines attributes and behavior for each resource type, while `ResourceFile` provides the base loading functionality:

```mermaid
graph TB
    subgraph "ResourceType Attributes"
        RT[ResourceType] --> RST[resource_type]
        RT --> FE[file_extension]  
        RT --> LANG[language]
        RT --> BD[base_directory]
        RT --> UD[user_directory]
        RT --> WD[workshop_directory]
    end
    
    subgraph "ResourceFile Loading"
        RF[ResourceFile] --> LOC[_locate]
        RF --> LOAD[load]
        RF --> READ[_read]
        LOC --> UP[User Priority]
        LOC --> SP[Skill Priority]  
        LOC --> WP[Workshop Priority]
    end
    
    subgraph "Directory Location Methods"
        RT --> LBD[locate_base_directory]
        RT --> LLD[locate_lang_directories]
        RT --> LUD[locate_user_directory]
        RT --> LWD[locate_workshop_directory]
    end
    
    RT --> RF
```

Sources: [ovos_workshop/resource_files.py:143-265](), [ovos_workshop/resource_files.py:267-325]()

## Specialized Resource File Types

### Dialog and Template Files

Dialog files contain speech templates that can include variable substitution:

```mermaid
graph LR
    subgraph "DialogFile Processing"
        DF[DialogFile] --> LOAD[load]
        DF --> RENDER[render]
        LOAD --> VAR[Variable Substitution]
        LOAD --> EXPAND[Template Expansion]
        RENDER --> DR[dialog_renderer]
        DR --> RANDOM[Random Selection]
    end
    
    subgraph "Template Processing"
        TF[TemplateFile] --> PROC[Same as DialogFile]
        LF[ListFile] --> PROC2[Same as DialogFile]
    end
```

Sources: [ovos_workshop/resource_files.py:379-413](), [ovos_workshop/resource_files.py:517-522]()

### Vocabulary and Intent Files

These files define words and phrases used for intent matching:

```mermaid
graph LR
    subgraph "VocabularyFile Processing"
        VF[VocabularyFile] --> LOAD[load]
        LOAD --> EXPAND[expand_template]
        LOAD --> LOWER[lowercase]
        EXPAND --> PERM[Permutation Generation]
    end
    
    subgraph "IntentFile Processing" 
        IF[IntentFile] --> ILOAD[load]
        ILOAD --> ENTITY[entities parameter]
        ENTITY --> INCLUDE[Include Entities]
        ENTITY --> REMOVE[Remove Entities]
        ILOAD --> FORMAT[Variable Formatting]
    end
```

Sources: [ovos_workshop/resource_files.py:415-434](), [ovos_workshop/resource_files.py:437-473]()

### Named Value and Regex Files

Named value files define key-value mappings, while regex files contain pattern definitions:

```mermaid
graph LR
    subgraph "NamedValueFile"
        NVF[NamedValueFile] --> DELIM[delimiter]
        NVF --> LOADLINE[_load_line]
        LOADLINE --> SPLIT[Split by delimiter]
        SPLIT --> DICT[Dictionary Output]
    end
    
    subgraph "RegexFile"
        RF[RegexFile] --> PATTERNS[Load Patterns]
        PATTERNS --> LIST[List Output]
    end
    
    subgraph "RegexExtractor"
        RE[RegexExtractor] --> EXTRACT[extract]
        EXTRACT --> MATCH[_match_utterance_to_patterns]
        EXTRACT --> GROUP[_extract_group_from_match]
    end
```

Sources: [ovos_workshop/resource_files.py:475-515](), [ovos_workshop/resource_files.py:525-532](), [ovos_workshop/resource_files.py:910-976]()

## User Customization and Override System

The resource system supports three levels of resource sources with priority ordering:

```mermaid
graph TB
    subgraph "Resource Priority System"
        REQ[Resource Request] --> P1[Priority 1: User Directory]
        P1 --> FOUND1{Found?}
        FOUND1 -->|Yes| RETURN1[Return User Resource]
        FOUND1 -->|No| P2[Priority 2: Skill Directory]
        P2 --> FOUND2{Found?}
        FOUND2 -->|Yes| RETURN2[Return Skill Resource]
        FOUND2 -->|No| P3[Priority 3: Workshop Directory]
        P3 --> FOUND3{Found?}
        FOUND3 -->|Yes| RETURN3[Return Workshop Resource]
        FOUND3 -->|No| NOTFOUND[Resource Not Found]
    end
    
    subgraph "User Directory Structure"
        XDG[XDG_DATA_HOME] --> RESOURCES["resources/"]
        RESOURCES --> SKILLID["<skill_id>/"]
        SKILLID --> USERLANG["<language>/"]
    end
```

Sources: [ovos_workshop/resource_files.py:294-320](), [ovos_workshop/resource_files.py:183-187]()

## FileSystem Access Integration

The resource system integrates with the filesystem access component for skill data persistence:

```mermaid
graph LR
    subgraph "FileSystemAccess"
        FSA[FileSystemAccess] --> INIT[__init_path]
        FSA --> OPEN[open]
        FSA --> EXISTS[exists]
        INIT --> XDG[XDG_DATA_HOME]
        INIT --> MIGRATE[Legacy Migration]
    end
    
    subgraph "Settings Integration"
        PS[PrivateSettings] --> JSX[JsonStorageXDG]
        PS --> META[settingsmeta]
        META --> S2M[settings2meta]
    end
```

Sources: [ovos_workshop/filesystem.py:25-71](), [ovos_workshop/settings.py:45-52]()

## Core and User Resource Specializations

The system provides specialized resource classes for different contexts:

```mermaid
graph TB
    subgraph "Resource Specializations"
        SR[SkillResources] --> CR[CoreResources]
        SR --> UR[UserResources]
        
        CR --> WDIR[Workshop Directory]
        UR --> UDIR[User XDG Directory]
    end
    
    subgraph "Directory Paths"
        WDIR --> LOCALE["ovos-workshop/locale"]
        UDIR --> XDGPATH["XDG_DATA_HOME/resources/<skill_id>"]
    end
```

Sources: [ovos_workshop/resource_files.py:898-908]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/filesystem.py](ovos_workshop/filesystem.py)
- [ovos_workshop/permissions.py](ovos_workshop/permissions.py)
- [ovos_workshop/resource_files.py](ovos_workshop/resource_files.py)
- [ovos_workshop/settings.py](ovos_workshop/settings.py)
- [test/unittests/test_filesystem.py](test/unittests/test_filesystem.py)
- [test/unittests/test_resource_files.py](test/unittests/test_resource_files.py)

</details>



This document covers how OVOS Workshop manages skill settings, configuration files, filesystem access, and user permissions. It details the storage mechanisms, directory structures, and APIs that skills use to persist data and access configuration.

For information about loading resource files like dialogs and vocabularies, see [Resource Loading System](#6.1). For details about skill decorators and annotations, see [Decorators and Annotations](#6.3).

## Settings Management System

OVOS Workshop provides a structured approach to skill settings through the `PrivateSettings` class and automated settings metadata generation.

### PrivateSettings Class

The `PrivateSettings` class extends `JsonStorageXDG` to provide persistent storage for skill-specific configuration:

```mermaid
graph TB
    subgraph "Settings Architecture"
        PS["PrivateSettings"]
        JSXDG["JsonStorageXDG"]
        S2M["settings2meta()"]
        SM["settingsmeta"]
    end
    
    subgraph "Data Types"
        BOOL["Boolean Fields"]
        TEXT["Text Fields"] 
        NUM["Number Fields"]
    end
    
    subgraph "Storage"
        XDG["XDG Data Directory"]
        JSON["JSON Files"]
    end
    
    PS --> JSXDG
    PS --> S2M
    S2M --> SM
    S2M --> BOOL
    S2M --> TEXT
    S2M --> NUM
    
    PS --> XDG
    XDG --> JSON
```

The `PrivateSettings` class automatically generates settings metadata for GUI configuration interfaces:

| Data Type | Field Type | Generated Properties |
|-----------|------------|---------------------|
| `bool` | `checkbox` | `name`, `type`, `label`, `value` |
| `str` | `text` | `name`, `type`, `label`, `value` |
| `int` | `number` | `name`, `type`, `label`, `value` |

Settings keys starting with underscore (`_`) are automatically excluded from metadata generation, allowing for private configuration values.

Sources: [ovos_workshop/settings.py:1-52]()

### Settings Metadata Generation

The `settings2meta` function automatically converts skill settings into form metadata:

```mermaid
graph LR
    subgraph "Input Settings"
        SET["{'enabled': true, 'api_key': 'secret', '_private': 'hidden'}"]
    end
    
    subgraph "Processing"
        S2M["settings2meta()"]
        FILTER["Filter _ prefixed keys"]
        TYPE["Type Detection"]
    end
    
    subgraph "Output Metadata"
        META["skillMetadata.sections.fields[]"]
        CB["checkbox field"]
        TXT["text field"]
    end
    
    SET --> S2M
    S2M --> FILTER
    FILTER --> TYPE
    TYPE --> META
    META --> CB
    META --> TXT
```

Sources: [ovos_workshop/settings.py:4-42]()

## Filesystem Access

The `FileSystemAccess` class provides controlled file operations within skill-specific directories, ensuring proper isolation and XDG compliance.

### Directory Management

```mermaid
graph TB
    subgraph "Path Resolution"
        FSA["FileSystemAccess(path)"]
        OLD["~/.mycroft/path"]
        XDG["XDG_DATA_HOME/mycroft/filesystem/path"]
        MIG["Migration Check"]
    end
    
    subgraph "Operations"
        OPEN["open(filename, mode)"]
        EXISTS["exists(filename)"]
        INIT["__init_path()"]
    end
    
    subgraph "Validation"
        CHECK["Path Validation"]
        CREATE["Directory Creation"]
        MIGRATE["Legacy Migration"]
    end
    
    FSA --> INIT
    INIT --> OLD
    INIT --> XDG
    INIT --> MIG
    
    MIG --> MIGRATE
    INIT --> CHECK
    CHECK --> CREATE
    
    FSA --> OPEN
    FSA --> EXISTS
```

The filesystem access system handles several key responsibilities:

| Operation | Method | Purpose |
|-----------|--------|---------|
| File Access | `open(filename, mode)` | Opens files within skill namespace |
| Existence Check | `exists(filename)` | Verifies file presence |
| Path Initialization | `__init_path(path)` | Creates and validates directories |
| Legacy Migration | Automatic | Moves old `~/.mycroft` files to XDG paths |

Sources: [ovos_workshop/filesystem.py:25-71]()

## Configuration Storage Locations

OVOS Workshop uses XDG Base Directory specification for organizing configuration and data files across multiple hierarchical locations.

### Directory Hierarchy

```mermaid
graph TB
    subgraph "XDG Data Structure"
        XDG_HOME["XDG_DATA_HOME"]
        MYCROFT["mycroft/"]
        FS["filesystem/"]
        RES["resources/"]
    end
    
    subgraph "Skill Directories"
        SKILL_FS["filesystem/skill_id/"]
        SKILL_RES["resources/skill_id/"]
        USER_OVRD["User Resource Overrides"]
    end
    
    subgraph "Resource Types"
        DIALOG["dialog/"]
        VOCAB["vocab/"]
        REGEX["regex/"]
        GUI["gui/"]
        LOCALE["locale/lang/"]
    end
    
    XDG_HOME --> MYCROFT
    MYCROFT --> FS
    MYCROFT --> RES
    
    FS --> SKILL_FS
    RES --> SKILL_RES
    SKILL_RES --> USER_OVRD
    
    SKILL_RES --> DIALOG
    SKILL_RES --> VOCAB  
    SKILL_RES --> REGEX
    SKILL_RES --> GUI
    SKILL_RES --> LOCALE
```

### Resource Loading Priority

The system follows a specific priority order when loading resources:

1. **User Directory**: `XDG_DATA_HOME/mycroft/resources/skill_id/`
2. **Skill Directory**: Skill's own resource directories
3. **Workshop Directory**: Built-in OVOS Workshop resources

```mermaid
graph LR
    subgraph "Resource Loading Priority"
        REQ["Resource Request"]
        USER["UserResources Check"]
        SKILL["Skill Resources Check"]
        WORKSHOP["CoreResources Check"]
        FOUND["Resource Located"]
        NOTFOUND["Resource Not Found"]
    end
    
    REQ --> USER
    USER -->|"Found"| FOUND
    USER -->|"Not Found"| SKILL
    SKILL -->|"Found"| FOUND  
    SKILL -->|"Not Found"| WORKSHOP
    WORKSHOP -->|"Found"| FOUND
    WORKSHOP -->|"Not Found"| NOTFOUND
```

Sources: [ovos_workshop/resource_files.py:183-244](), [ovos_workshop/resource_files.py:904-908]()

## Permission and Security Configuration

OVOS Workshop implements a permission system for controlling skill behavior through configuration-based whitelisting and blacklisting.

### Permission Modes

```mermaid
graph TB
    subgraph "Permission Enums"
        CM["ConverseMode"]
        FM["FallbackMode"] 
        CAM["ConverseActivationMode"]
    end
    
    subgraph "Mode Options"
        ACCEPT["ACCEPT_ALL"]
        WHITE["WHITELIST"]
        BLACK["BLACKLIST"]
        PRIORITY["PRIORITY"]
    end
    
    subgraph "Configuration Functions"
        BLACKLIST_F["blacklist_skill()"]
        WHITELIST_F["whitelist_skill()"]
        CONFIG["update_mycroft_config()"]
    end
    
    CM --> ACCEPT
    CM --> WHITE  
    CM --> BLACK
    
    FM --> ACCEPT
    FM --> WHITE
    FM --> BLACK
    
    CAM --> ACCEPT
    CAM --> PRIORITY
    CAM --> WHITE
    CAM --> BLACK
    
    BLACKLIST_F --> CONFIG
    WHITELIST_F --> CONFIG
```

### Permission Management Functions

| Function | Purpose | Configuration Key |
|----------|---------|------------------|
| `blacklist_skill(skill)` | Adds skill to blacklist | `skills.blacklisted_skills` |
| `whitelist_skill(skill)` | Removes skill from blacklist | `skills.blacklisted_skills` |

The permission system supports three types of access control:

1. **ConverseMode**: Controls which skills can implement conversational handling
2. **FallbackMode**: Controls which fallback skills can respond to unmatched utterances  
3. **ConverseActivationMode**: Controls which skills can manually activate conversation mode

Sources: [ovos_workshop/permissions.py:1-75]()

## User Resource Overrides

The resource system supports user-defined overrides that take precedence over skill-bundled resources, enabling customization without modifying skill code.

### Override Resolution Process

```mermaid
graph TB
    subgraph "Resource Resolution Flow"
        RT["ResourceType.locate_user_directory()"]
        UD["User Directory Check"]
        RF["ResourceFile._locate()"]
        WALK["Walk Directory Structure"]
    end
    
    subgraph "Search Order"
        USER_DIR["User Directory Files"]
        SKILL_DIR["Skill Directory Files"]
        WORKSHOP_DIR["Workshop Directory Files"]
    end
    
    subgraph "File Types"
        DIALOG_F[".dialog files"]
        VOCAB_F[".voc files"]
        REGEX_F[".rx files"]
        QML_F[".qml files"]
        JSON_F[".json files"]
    end
    
    RT --> UD
    UD --> RF
    RF --> WALK
    
    WALK --> USER_DIR
    USER_DIR -->|"Not Found"| SKILL_DIR
    SKILL_DIR -->|"Not Found"| WORKSHOP_DIR
    
    USER_DIR --> DIALOG_F
    USER_DIR --> VOCAB_F
    USER_DIR --> REGEX_F
    USER_DIR --> QML_F
    USER_DIR --> JSON_F
```

### Resource Type Mapping

The system maps resource types to their corresponding subdirectories:

| Resource Type | File Extension | Subdirectory | Override Support |
|---------------|----------------|--------------|------------------|
| `dialog` | `.dialog` | `dialog/` | ✓ |
| `vocabulary` | `.voc` | `vocab/` | ✓ |
| `regex` | `.rx` | `regex/` | ✓ |
| `intent` | `.intent` | `vocab/` | ✓ |
| `entity` | `.entity` | `vocab/` | ✓ |
| `qml` | `.qml` | `gui/` | ✓ |
| `json` | `.json` | Language-specific | ✓ |

User overrides are particularly useful for:
- Customizing dialog responses for different accents or preferences
- Adding vocabulary for domain-specific terminology  
- Modifying GUI elements like colors or layout
- Providing additional language translations

Sources: [ovos_workshop/resource_files.py:183-187](), [ovos_workshop/resource_files.py:294-320](), [ovos_workshop/resource_files.py:245-264]()

---

# Page: Decorators and Annotations

# Decorators and Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/__init__.py](ovos_workshop/decorators/__init__.py)
- [ovos_workshop/decorators/layers.py](ovos_workshop/decorators/layers.py)
- [ovos_workshop/decorators/ocp.py](ovos_workshop/decorators/ocp.py)
- [ovos_workshop/skills/common_play.py](ovos_workshop/skills/common_play.py)

</details>



## Purpose and Scope

The OVOS Workshop framework provides a comprehensive decorator system that allows skill developers to declaratively mark methods for automatic registration and handling by the skill framework. Decorators serve as annotations that eliminate boilerplate code by automatically configuring intent handlers, API endpoints, media playback callbacks, and other framework integrations during skill initialization.

This page covers the decorator patterns used throughout the framework. For information about the underlying intent processing system, see [Intent Processing System](#5). For details about the OCP media framework that uses many of these decorators, see [Media and Playback Framework](#4).

## Decorator Architecture and Registration Flow

The decorator system operates through a two-phase process: decoration during method definition and registration during skill initialization.

```mermaid
graph TD
    subgraph "Skill Definition Phase"
        SM["Skill Method Definition"]
        DEC["Decorator Application"]
        ATTR["Function Attribute Storage"]
    end
    
    subgraph "Skill Initialization Phase"
        SI["Skill.__init__()"]
        RD["_register_decorated()"]
        SCAN["get_non_properties()"]
        REG["Framework Registration"]
    end
    
    subgraph "Runtime Phase"
        MB["Message Bus Events"]
        DISPATCH["Method Dispatch"]
        EXEC["Decorated Method Execution"]
    end
    
    SM --> DEC
    DEC --> ATTR
    
    SI --> RD
    RD --> SCAN
    SCAN --> ATTR
    SCAN --> REG
    
    MB --> DISPATCH
    REG --> DISPATCH
    DISPATCH --> EXEC
    
    style RD fill:#e1f5fe
    style SCAN fill:#f3e5f5
    style REG fill:#fff3e0
```

**Sources:** [ovos_workshop/skills/common_play.py:308-358](), [ovos_workshop/skills/common_play.py:19-41]()

## Intent Handling Decorators

Intent handling decorators mark methods as handlers for specific user utterances and automatically register them with the intent processing system.

| Decorator | Purpose | Registration Target |
|-----------|---------|-------------------|
| `@intent_handler` | Standard intent processing | IntentServiceInterface |
| `@fallback_handler` | Fallback intent with priority | FallbackSkill framework |
| `@common_query` | Question answering handler | CommonQuerySkill framework |
| `@conversational_intent` | Padatious converse intents | Converse system |
| `@converse_handler` | Main converse method alias | Converse system |

```mermaid
graph LR
    subgraph "Intent Decorator Types"
        IH["@intent_handler"]
        FH["@fallback_handler"] 
        CQ["@common_query"]
        CI["@conversational_intent"]
        CH["@converse_handler"]
    end
    
    subgraph "Function Attributes Added"
        INTENTS["func.intents[]"]
        PRIORITY["func.fallback_priority"]
        QUERY["func.common_query"]
        CONV_INT["func.converse_intents[]"]
        CONV["func.converse"]
    end
    
    subgraph "Registration Systems"
        ISI["IntentServiceInterface"]
        FS["FallbackSkill"]
        CQS["CommonQuerySkill"]
        CS["Converse System"]
    end
    
    IH --> INTENTS
    FH --> PRIORITY
    CQ --> QUERY  
    CI --> CONV_INT
    CH --> CONV
    
    INTENTS --> ISI
    PRIORITY --> FS
    QUERY --> CQS
    CONV_INT --> CS
    CONV --> CS
```

**Sources:** [ovos_workshop/decorators/__init__.py:57-74](), [ovos_workshop/decorators/__init__.py:150-163](), [ovos_workshop/decorators/__init__.py:111-122](), [ovos_workshop/decorators/__init__.py:134-147](), [ovos_workshop/decorators/__init__.py:125-131]()

## OCP Media Framework Decorators

The OCP (Open Common Play) decorators provide declarative media handling capabilities for skills that integrate with the OpenVoiceOS media playback system.

| Decorator | Function Attribute | Handler Type |
|-----------|-------------------|--------------|
| `@ocp_search` | `is_ocp_search_handler` | Media search provider |
| `@ocp_play` | `is_ocp_playback_handler` | Playback initiation |
| `@ocp_pause` | `is_ocp_pause_handler` | Playback pause |
| `@ocp_resume` | `is_ocp_resume_handler` | Playback resume |
| `@ocp_next` | `is_ocp_next_handler` | Next track |
| `@ocp_previous` | `is_ocp_prev_handler` | Previous track |
| `@ocp_featured_media` | `is_ocp_featured_handler` | Featured content provider |

```mermaid
graph TD
    subgraph "OCP Decorator Registration Flow"
        ORD["OVOSCommonPlaybackSkill._register_decorated()"]
        GNP["get_non_properties()"]
        SCAN["Method Attribute Scanning"]
        LISTS["Handler List Population"]
    end
    
    subgraph "Handler Collections"
        SH["_search_handlers[]"]
        FH["_featured_handlers[]"] 
        PH["__playback_handler"]
        PAUSE["__pause_handler"]
        NEXT["__next_handler"]
        PREV["__prev_handler"]
        RESUME["__resume_handler"]
    end
    
    subgraph "OCP Message Bus Events"
        QUERY["ovos.common_play.query"]
        PLAY["ovos.common_play.{skill_id}.play"]
        FEATURED["ovos.common_play.featured_tracks.play"]
        CONTROL["Playback Control Events"]
    end
    
    ORD --> GNP
    GNP --> SCAN
    SCAN --> LISTS
    
    LISTS --> SH
    LISTS --> FH
    LISTS --> PH
    LISTS --> PAUSE
    LISTS --> NEXT
    LISTS --> PREV
    LISTS --> RESUME
    
    SH --> QUERY
    FH --> FEATURED
    PH --> PLAY
    PAUSE --> CONTROL
    NEXT --> CONTROL
    PREV --> CONTROL
    RESUME --> CONTROL
```

**Sources:** [ovos_workshop/decorators/ocp.py:5-31](), [ovos_workshop/decorators/ocp.py:34-47](), [ovos_workshop/skills/common_play.py:308-356]()

## Intent Layer Management Decorators

Intent layer decorators provide dynamic intent management capabilities, allowing skills to enable, disable, and organize intents into contextual layers.

```mermaid
graph LR
    subgraph "Layer Decorators"
        EL["@enables_layer"]
        DL["@disables_layer"] 
        RL["@removes_layer"]
        RPL["@replaces_layer"]
        RST["@resets_layers"]
        LI["@layer_intent"]
    end
    
    subgraph "IntentLayers Class"
        IL["IntentLayers"]
        LAYERS["_layers{}"]
        ACTIVE["_active_layers[]"]
        SKILL["_skill"]
    end
    
    subgraph "Layer Operations"
        ACTIVATE["activate_layer()"]
        DEACTIVATE["deactivate_layer()"]
        UPDATE["update_layer()"]
        REPLACE["replace_layer()"]
        REMOVE["remove_layer()"]
    end
    
    EL --> IL
    DL --> IL
    RL --> IL
    RPL --> IL
    RST --> IL
    LI --> IL
    
    IL --> LAYERS
    IL --> ACTIVE
    IL --> SKILL
    
    IL --> ACTIVATE
    IL --> DEACTIVATE
    IL --> UPDATE
    IL --> REPLACE
    IL --> REMOVE
```

**Sources:** [ovos_workshop/decorators/layers.py:33-49](), [ovos_workshop/decorators/layers.py:52-68](), [ovos_workshop/decorators/layers.py:128-160](), [ovos_workshop/decorators/layers.py:163-256]()

## Context and API Decorators

Additional decorators provide context management and API exposure capabilities for skills.

| Decorator | Purpose | Attribute Set |
|-----------|---------|---------------|
| `@adds_context` | Add Adapt context after method execution | N/A (inline execution) |
| `@removes_context` | Remove Adapt context after execution | N/A (inline execution) |
| `@skill_api_method` | Expose method as bus API endpoint | `func.api_method = True` |
| `@resting_screen_handler` | Register homescreen handler | `func.resting_handler = name` |
| `@homescreen_app` | Register as homescreen app | `func.homescreen_app_icon`, `func.homescreen_app_name` |

```mermaid
graph TD
    subgraph "Context Decorators"
        AC["@adds_context"]
        RC["@removes_context"]
    end
    
    subgraph "API & UI Decorators"
        SAM["@skill_api_method"]
        RSH["@resting_screen_handler"]
        HSA["@homescreen_app"]
    end
    
    subgraph "Framework Integration"
        CTX["Adapt Context Manager"]
        BUS["Message Bus API"]
        GUI["GUI Framework"]
        HS["Homescreen System"]
    end
    
    AC --> CTX
    RC --> CTX
    SAM --> BUS
    RSH --> GUI
    HSA --> HS
    
    style CTX fill:#e1f5fe
    style BUS fill:#f3e5f5
    style GUI fill:#fff3e0
```

**Sources:** [ovos_workshop/decorators/__init__.py:16-34](), [ovos_workshop/decorators/__init__.py:37-54](), [ovos_workshop/decorators/__init__.py:94-104](), [ovos_workshop/decorators/__init__.py:77-91](), [ovos_workshop/decorators/__init__.py:166-183]()

## Decorator Discovery and Registration Process

The framework uses reflection to discover decorated methods during skill initialization through the `_register_decorated()` method pattern.

```mermaid
sequenceDiagram
    participant SI as "Skill.__init__()"
    participant RD as "_register_decorated()"
    participant GNP as "get_non_properties()"
    participant FA as "Function Attributes"
    participant REG as "Registration Systems"
    
    SI->>RD: Call during initialization
    RD->>GNP: Scan skill instance
    GNP->>FA: Check for decorator attributes
    FA-->>GNP: Return decorated methods
    GNP-->>RD: Method list with attributes
    RD->>REG: Register with appropriate systems
    REG-->>RD: Confirmation
    RD-->>SI: Registration complete
```

The `get_non_properties()` function recursively scans the skill class hierarchy to find all callable methods, excluding properties and stopping at the `OVOSSkill` base class boundary.

**Sources:** [ovos_workshop/skills/common_play.py:19-41](), [ovos_workshop/skills/common_play.py:308-358]()

## Usage Patterns and Implementation Details

Decorators in the OVOS Workshop framework follow consistent patterns:

1. **Attribute Storage**: Decorators add attributes to functions rather than wrapping them
2. **Discovery**: The `_register_decorated()` method discovers attributes via reflection  
3. **Registration**: Appropriate framework components register handlers based on attributes
4. **Dispatch**: Runtime message bus events route to registered handlers

This approach allows for clean separation between declaration and registration while maintaining framework flexibility and supporting inheritance patterns in skill development.

**Sources:** [ovos_workshop/decorators/__init__.py:1-184](), [ovos_workshop/decorators/ocp.py:1-129](), [ovos_workshop/decorators/layers.py:1-257]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [test/unittests/skills/test_base.py](test/unittests/skills/test_base.py)
- [test/unittests/skills/test_fallback_skill.py](test/unittests/skills/test_fallback_skill.py)
- [test/unittests/skills/test_ovos.py](test/unittests/skills/test_ovos.py)
- [test/unittests/test_abstract_app.py](test/unittests/test_abstract_app.py)
- [test/unittests/test_decorators.py](test/unittests/test_decorators.py)
- [test/unittests/test_skill.py](test/unittests/test_skill.py)

</details>



This document covers the development workflows, testing methodologies, and debugging practices for building skills and applications with the OVOS Workshop framework. It provides guidance on writing effective unit tests, using the testing infrastructure, and leveraging continuous integration pipelines to ensure code quality.

For information about the testing framework infrastructure details, see [Testing Framework](#7.1). For debugging techniques and troubleshooting common issues, see [Debugging and Troubleshooting](#7.2).

## Testing Framework Overview

The OVOS Workshop provides a comprehensive testing framework built around the `FakeBus` system and specialized testing utilities. The framework supports testing all skill types, from basic OVOSSkill implementations to specialized skills like FallbackSkill and OVOSCommonPlaybackSkill.

### Core Testing Components

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        FB["FakeBus"]
        SL["SkillLoader"]
        TU["TestCase Classes"]
        MK["Mock Objects"]
    end
    
    subgraph "Skill Under Test"
        OS["OVOSSkill Instance"]
        SH["Skill Handlers"]
        SE["Skill Events"]
        SS["Skill Settings"]
    end
    
    subgraph "Test Verification"
        EM["Emitted Messages"]
        EV["Event Registration"]
        IH["Intent Handling"]
        SC["State Changes"]
    end
    
    FB --> OS
    SL --> OS
    TU --> FB
    TU --> SL
    MK --> SH
    
    OS --> EM
    SE --> EV
    SH --> IH
    SS --> SC
    
    TU --> EM
    TU --> EV
    TU --> IH
    TU --> SC
    
    style FB fill:#e1f5fe
    style OS fill:#f3e5f5
    style TU fill:#fff3e0
```

Sources: [test/unittests/test_skill.py:1-160](), [test/unittests/skills/test_base.py:1-535]()

The testing framework centers around `FakeBus`, which simulates the message bus infrastructure without requiring a running OVOS instance. This allows isolated testing of skill functionality and message handling.

### FakeBus Integration Pattern

```mermaid
graph LR
    subgraph "Test Setup"
        TC["TestCase.setUp()"]
        FB_INIT["FakeBus()"]
        MSG_CAP["Message Capture"]
        SL_INIT["SkillLoader()"]
    end
    
    subgraph "Skill Loading"
        SL_LOAD["skill.load()"]
        SI["Skill Instance"]
        EH["Event Handlers"]
        IR["Intent Registration"]
    end
    
    subgraph "Test Execution"
        MSG_EMIT["bus.emit(Message)"]
        HANDLER_CALL["Handler Execution"]
        MSG_VERIFY["Message Verification"]
        STATE_CHECK["State Assertions"]
    end
    
    TC --> FB_INIT
    FB_INIT --> MSG_CAP
    MSG_CAP --> SL_INIT
    SL_INIT --> SL_LOAD
    SL_LOAD --> SI
    SI --> EH
    SI --> IR
    
    EH --> MSG_EMIT
    IR --> MSG_EMIT
    MSG_EMIT --> HANDLER_CALL
    HANDLER_CALL --> MSG_VERIFY
    MSG_VERIFY --> STATE_CHECK
    
    style FB_INIT fill:#e1f5fe
    style SI fill:#f3e5f5
    style MSG_VERIFY fill:#fff3e0
```

Sources: [test/unittests/test_skill.py:45-59](), [test/unittests/skills/test_base.py:16-27]()

## Unit Testing Patterns

### Basic Skill Testing Structure

The framework provides standard patterns for testing skill initialization, intent registration, and message handling:

```python
class TestSkill(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.bus.emitted_msgs = []
        
        def get_msg(msg):
            msg = json.loads(msg)
            self.bus.emitted_msgs.append(msg)
        
        self.bus.on("message", get_msg)
        self.skill = SkillLoader(self.bus, skill_directory)
        self.skill.load()
```

### Testing Intent Registration and Event Handling

The testing framework verifies that skills properly register intents and handle events according to expected patterns:

| Test Category | Verification Method | Key Assertions |
|---------------|-------------------|----------------|
| Intent Registration | Message capture from `padatious:register_intent` | Intent names, file paths, languages |
| Event Handlers | Registered event list inspection | Handler function binding |
| Message Context | Context field validation | `skill_id` propagation |
| Skill Lifecycle | Initialization state checks | `is_fully_initialized`, startup completion |

Sources: [test/unittests/test_skill.py:72-98](), [test/unittests/skills/test_base.py:314-367]()

### Testing Specialized Skill Types

Different skill types require specific testing approaches:

```mermaid
graph TB
    subgraph "FallbackSkill Testing"
        FBT["FallbackSkill"]
        FP["Priority Testing"]
        FCA["can_answer() Testing"]
        FH["Fallback Handler Testing"]
    end
    
    subgraph "CommonPlaybackSkill Testing"
        CPS["OVOSCommonPlaybackSkill"]
        OCH["OCP Handler Testing"]
        MS["Media Search Testing"]
        PB["Playback Testing"]
    end
    
    subgraph "Application Testing"
        OAA["OVOSAbstractApplication"]
        SP["Settings Path Testing"]
        SD["Shutdown Testing"]
        IC["Intent Clearing"]
    end
    
    subgraph "Decorator Testing"
        DT["Decorator Functions"]
        KI["Killable Intent Testing"]
        AE["Abort Event Testing"]
        CC["Cleanup Callback Testing"]
    end
    
    FBT --> FP
    FBT --> FCA
    FBT --> FH
    
    CPS --> OCH
    CPS --> MS
    CPS --> PB
    
    OAA --> SP
    OAA --> SD
    OAA --> IC
    
    DT --> KI
    DT --> AE
    DT --> CC
    
    style FBT fill:#e1f5fe
    style CPS fill:#f3e5f5
    style OAA fill:#fff3e0
    style DT fill:#e8f5e8
```

Sources: [test/unittests/skills/test_fallback_skill.py:1-184](), [test/unittests/test_abstract_app.py:1-76](), [test/unittests/test_decorators.py:1-413]()

### Advanced Testing Scenarios

#### Killable Intent Testing

The framework supports testing killable intents and abort mechanisms:

```python
def test_skills_abort_event(self):
    # Test infinite loop skill behavior
    self.bus.emit(Message(f"{self.skill.skill_id}:test.intent"))
    sleep(2)
    
    # Verify intent execution
    start_msg = {'type': 'mycroft.skill.handler.start'}
    self.assertIn(start_msg, self.bus.emitted_msgs)
    
    # Test abort mechanism
    self.bus.emit(Message("mycroft.skills.abort_execution"))
    sleep(2)
    
    # Verify cleanup
    self.assertTrue(self.skill.instance.stop_called)
    tts_stop = {'type': 'mycroft.audio.speech.stop'}
    self.assertIn(tts_stop, self.bus.emitted_msgs)
```

#### Settings and State Testing

Testing patterns for skill settings and state management:

| Test Pattern | Purpose | Implementation |
|-------------|---------|----------------|
| Settings initialization | Verify initial settings loading | `_init_settings()` testing |
| Settings file watching | Test file change detection | `_start_filewatcher()` verification |
| Runtime state changes | Validate state transitions | Threading and event synchronization |
| Settings persistence | Ensure settings save correctly | File system mock verification |

Sources: [test/unittests/test_decorators.py:106-192](), [test/unittests/skills/test_base.py:90-164]()

## Continuous Integration Pipeline

The project uses GitHub Actions for automated testing across multiple Python versions and dependency configurations.

### CI/CD Workflow Structure

```mermaid
graph TD
    subgraph "Trigger Events"
        PR["Pull Request to dev"]
        PUSH["Push to master"]
        WD["Workflow Dispatch"]
    end
    
    subgraph "Build Matrix"
        P39["Python 3.9"]
        P310["Python 3.10"]
        P311["Python 3.11"]
    end
    
    subgraph "Setup Phase"
        CO["actions/checkout@v4"]
        PY["actions/setup-python@v5"]
        SYS["System Dependencies"]
        TEST_DEPS["Test Dependencies"]
    end
    
    subgraph "Test Execution"
        INSTALL["pip install -e ."]
        PYTEST["pytest --cov=ovos_workshop"]
        COV_XML["Coverage XML Report"]
    end
    
    subgraph "Coverage Reporting"
        CODECOV["codecov/codecov-action@v2"]
        UP["Upload Coverage"]
    end
    
    PR --> P39
    PR --> P310
    PR --> P311
    PUSH --> P39
    PUSH --> P310
    PUSH --> P311
    WD --> P39
    WD --> P310
    WD --> P311
    
    P39 --> CO
    P310 --> CO
    P311 --> CO
    CO --> PY
    PY --> SYS
    SYS --> TEST_DEPS
    TEST_DEPS --> INSTALL
    INSTALL --> PYTEST
    PYTEST --> COV_XML
    COV_XML --> CODECOV
    CODECOV --> UP
    
    style PYTEST fill:#e1f5fe
    style COV_XML fill:#f3e5f5
    style UP fill:#fff3e0
```

Sources: [.github/workflows/unit_tests.yml:1-68]()

### CI Configuration Details

The continuous integration pipeline includes several key phases:

| Phase | Components | Purpose |
|-------|------------|---------|
| Environment Setup | System dependencies, Python versions | Ensure consistent build environment |
| Dependency Installation | `libssl-dev`, `libfann-dev`, `portaudio19-dev` | Support audio and ML functionality |
| Test Execution | `pytest` with coverage reporting | Validate functionality across Python versions |
| Coverage Analysis | `codecov` integration | Track test coverage metrics |

The pipeline excludes certain paths from triggering builds to optimize CI resource usage: version files, documentation, examples, and configuration files that don't affect core functionality.

### Development Workflow Integration

```mermaid
graph LR
    subgraph "Developer Workflow"
        CODE["Code Changes"]
        LOCAL["Local Testing"]
        COMMIT["Git Commit"]
        PR_CREATE["Create PR"]
    end
    
    subgraph "CI Validation"
        CI_TRIGGER["CI Triggered"]
        MULTI_TEST["Multi-Python Testing"]
        COV_CHECK["Coverage Analysis"]
        PASS_FAIL["Pass/Fail Status"]
    end
    
    subgraph "Integration"
        REVIEW["Code Review"]
        MERGE["Merge to dev"]
        RELEASE["Release Process"]
    end
    
    CODE --> LOCAL
    LOCAL --> COMMIT
    COMMIT --> PR_CREATE
    PR_CREATE --> CI_TRIGGER
    CI_TRIGGER --> MULTI_TEST
    MULTI_TEST --> COV_CHECK
    COV_CHECK --> PASS_FAIL
    PASS_FAIL --> REVIEW
    REVIEW --> MERGE
    MERGE --> RELEASE
    
    style CI_TRIGGER fill:#e1f5fe
    style MULTI_TEST fill:#f3e5f5
    style PASS_FAIL fill:#fff3e0
```

Sources: [.github/workflows/unit_tests.yml:2-31]()

## Mock Objects and Test Utilities

The testing framework provides extensive mocking capabilities for isolating skill functionality:

### Common Mock Patterns

| Mock Target | Implementation | Use Case |
|-------------|----------------|----------|
| Bus Communication | `FakeBus` | Message passing simulation |
| GUI Interface | `Mock()` objects | UI interaction testing |
| File System | Path mocking | Settings and resource testing |
| External Services | API response mocking | Network-dependent skill testing |

### Test Data Management

Test skills and resources are organized in dedicated directories:

- Test skill implementations in `test/unittests/ovos_tskill_abort/`
- Locale-specific test data in `test/unittests/skills/test_locale/`
- GUI test resources in `test/unittests/skills/test_gui/`

These provide realistic testing scenarios while maintaining isolation from production code.

Sources: [test/unittests/test_skill.py:13-43](), [test/unittests/skills/test_base.py:520-535](), [test/unittests/test_abstract_app.py:48-61]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [test/unittests/skills/test_base.py](test/unittests/skills/test_base.py)
- [test/unittests/skills/test_fallback_skill.py](test/unittests/skills/test_fallback_skill.py)
- [test/unittests/skills/test_ovos.py](test/unittests/skills/test_ovos.py)
- [test/unittests/test_abstract_app.py](test/unittests/test_abstract_app.py)
- [test/unittests/test_decorators.py](test/unittests/test_decorators.py)
- [test/unittests/test_skill.py](test/unittests/test_skill.py)

</details>



The OVOS Workshop testing framework provides comprehensive infrastructure for unit testing skills, applications, and framework components. This framework includes mock services, test utilities, and automated testing patterns designed to validate skill behavior in isolation from the full OVOS ecosystem.

For information about debugging skills and troubleshooting runtime issues, see [Debugging and Troubleshooting](#7.2). For details about the CI/CD pipeline and release testing, see [Continuous Integration](#8.1).

## Testing Infrastructure Components

The testing framework is built around several core components that enable comprehensive testing of OVOS Workshop functionality.

### FakeBus Mock Service

The `FakeBus` class from `ovos_utils.fakebus` serves as the primary testing infrastructure component, providing a mock message bus for testing skill communication without requiring a full OVOS system.

```mermaid
graph TD
    subgraph "Test Environment"
        TB["Test Case"]
        FB["FakeBus"]
        SL["SkillLoader"]
        SI["Skill Instance"]
    end
    
    subgraph "Mock Infrastructure"
        EM["Event Monitoring"]
        MM["Message Mocking"]
        EE["EventEmitter"]
    end
    
    subgraph "Skill Under Test"
        OS["OVOSSkill"]
        IH["Intent Handlers"]
        EH["Event Handlers"]
    end
    
    TB --> FB
    TB --> SL
    SL --> SI
    SI --> OS
    
    FB --> EM
    FB --> MM
    FB --> EE
    
    OS --> IH
    OS --> EH
    
    FB -.-> OS
    EM -.-> IH
    MM -.-> EH
```

**FakeBus Usage Pattern**

Sources: [test/unittests/test_skill.py:46-54](), [test/unittests/skills/test_base.py:19]()

### Skill Loading and Testing

The `SkillLoader` class enables loading and testing skills in isolation using mock infrastructure.

| Component | Purpose | Usage in Tests |
|-----------|---------|----------------|
| `SkillLoader` | Loads skills from directories | Instantiates skills for testing |
| `SkillContainer` | Manages skill lifecycle | Provides controlled environment |
| `FakeBus` | Mock message bus | Captures and validates messages |
| `Mock` objects | Replace external dependencies | Isolate components under test |

**Skill Loading Test Pattern**

```mermaid
graph LR
    subgraph "Test Setup"
        TD["Test Directory"]
        SL["SkillLoader"]
        FB["FakeBus"]
    end
    
    subgraph "Skill Loading Process"
        LC["Load Call"]
        SI["Skill Instantiation"]
        IR["Intent Registration"]
        ER["Event Registration"]
    end
    
    subgraph "Test Validation"
        MV["Message Validation"]
        EV["Event Validation"]
        SV["State Validation"]
    end
    
    TD --> SL
    FB --> SL
    SL --> LC
    LC --> SI
    SI --> IR
    SI --> ER
    IR --> MV
    ER --> EV
    SI --> SV
```

Sources: [test/unittests/test_skill.py:55-60](), [test/unittests/test_skill.py:102-105]()

## Core Testing Patterns

### Intent Registration Testing

Tests validate that skills properly register intents with the intent service and that intent handlers are correctly bound to events.

**Intent Registration Validation**

```mermaid
graph TD
    subgraph "Intent Registration Flow"
        SR["Skill Registration"]
        PI["Padatious Intents"]
        AI["Adapt Intents"]
        EH["Event Handlers"]
    end
    
    subgraph "Test Validation Points"
        MTC["Message Type Check"]
        IDC["Intent ID Check"]
        FPC["File Path Check"]
        LC["Language Check"]
    end
    
    subgraph "Expected Messages"
        PRM["padatious:register_intent"]
        ARM["adapt:register_intent"]
        ERM["event:register"]
    end
    
    SR --> PI
    SR --> AI
    SR --> EH
    
    PI --> PRM
    AI --> ARM
    EH --> ERM
    
    PRM --> MTC
    ARM --> MTC
    ERM --> MTC
    
    MTC --> IDC
    IDC --> FPC
    FPC --> LC
```

Sources: [test/unittests/test_skill.py:72-78](), [test/unittests/skills/test_base.py:314-337]()

### Event Handler Testing

The framework validates that skills correctly register event handlers and that events are properly routed to the appropriate handlers.

**Event Handler Validation**

```mermaid
graph LR
    subgraph "Skill Events"
        SE["Skill Events List"]
        IT["Intent Triggers"]
        DE["Default Events"]
        OE["OVOS Events"]
    end
    
    subgraph "Registration Check"
        RC["Registered Check"]
        HC["Handler Check"]
        CC["Context Check"]
    end
    
    subgraph "Event Categories"
        IE["Intent Events"]
        SE2["System Events"]
        CE["Converse Events"]
        AE["Activation Events"]
    end
    
    SE --> IT
    SE --> DE
    SE --> OE
    
    IT --> IE
    DE --> SE2
    OE --> CE
    OE --> AE
    
    IE --> RC
    SE2 --> RC
    CE --> HC
    AE --> CC
```

Sources: [test/unittests/test_skill.py:80-107](), [test/unittests/skills/test_fallback_skill.py:65-69]()

### Settings Management Testing

Tests validate settings initialization, file watching, and change callbacks to ensure skills properly manage configuration.

| Test Category | Validation Points | Test Methods |
|---------------|------------------|--------------|
| Settings Initialization | Default values, file creation | `test_init_settings` |
| File Watching | File change detection, callback execution | `test_start_filewatcher` |
| Change Handling | Callback execution, settings reload | `test_handle_settings_file_change` |
| Concurrent Access | Race condition handling | Threading tests |

Sources: [test/unittests/skills/test_base.py:90-139](), [test/unittests/skills/test_base.py:148-163]()

## Specialized Skill Testing

### Fallback Skill Testing

Fallback skills require specialized testing patterns to validate priority handling, response generation, and fallback chain behavior.

**Fallback Skill Test Components**

```mermaid
graph TD
    subgraph "Fallback Testing"
        FS["FallbackSkill"]
        PH["Priority Handling"]
        RR["Request/Response"]
        CH["Chain Handling"]
    end
    
    subgraph "Test Scenarios"
        PT["Priority Tests"]
        AT["Activation Tests"] 
        RT["Response Tests"]
        DT["Deregistration Tests"]
    end
    
    subgraph "Mock Services"
        FP["Fallback Ping"]
        FR["Fallback Request"]
        FC["Fallback Config"]
    end
    
    FS --> PH
    FS --> RR
    FS --> CH
    
    PH --> PT
    RR --> AT
    RR --> RT
    CH --> DT
    
    PT --> FC
    AT --> FP
    RT --> FR
    DT --> FR
```

Sources: [test/unittests/skills/test_fallback_skill.py:39-58](), [test/unittests/skills/test_fallback_skill.py:121-143]()

### Decorator Testing

The framework includes comprehensive testing for skill decorators, including killable intents, OCP handlers, and layer management.

**Decorator Test Coverage**

| Decorator Type | Test Class | Key Tests |
|----------------|------------|-----------|
| Intent Handlers | `TestDecorators` | Registration, execution |
| Killable Intents | `TestKillableIntents` | Abort signals, cleanup |
| OCP Handlers | `TestOCP` | Media operations, playback |
| Layer Management | `TestLayers` | Layer state, transitions |

Sources: [test/unittests/test_decorators.py:21-88](), [test/unittests/test_decorators.py:90-293]()

## Test Execution and CI/CD

### Local Testing

The framework supports local test execution using pytest with coverage reporting and multiple Python versions.

**Test Execution Flow**

```mermaid
graph LR
    subgraph "Test Execution"
        TR["Test Runner (pytest)"]
        TC["Test Cases"]
        CR["Coverage Reporter"]
    end
    
    subgraph "Test Categories"
        UT["Unit Tests"]
        IT["Integration Tests"]
        MT["Mock Tests"]
    end
    
    subgraph "Output"
        TR2["Test Results"]
        CR2["Coverage Report"]
        ER["Error Reports"]
    end
    
    TR --> TC
    TC --> UT
    TC --> IT  
    TC --> MT
    
    UT --> TR2
    IT --> TR2
    MT --> CR2
    
    TR --> CR
    CR --> CR2
    CR2 --> ER
```

Sources: [.github/workflows/unit_tests.yml:57-62]()

### Automated Testing

GitHub Actions provides automated testing across multiple Python versions with coverage reporting and dependency management.

**CI/CD Pipeline Configuration**

| Stage | Components | Purpose |
|-------|------------|---------|
| Setup | Python 3.9-3.11, System deps | Environment preparation |
| Dependencies | Test requirements, Workshop install | Dependency resolution |
| Testing | pytest execution, Coverage collection | Test execution |
| Reporting | Codecov upload | Coverage analysis |

Sources: [.github/workflows/unit_tests.yml:34-67]()

## Testing Utilities and Patterns

### Message Validation

Tests capture and validate message bus communications to ensure skills emit correct messages with proper context and data.

```mermaid
graph TD
    subgraph "Message Capture"
        EC["Event Capture"]
        MC["Message Collection"]
        FC["Filter and Parse"]
    end
    
    subgraph "Validation Steps"
        TC["Type Check"]
        DC["Data Check"]
        CC["Context Check"]
        SC["Sequence Check"]
    end
    
    subgraph "Test Assertions"
        MT["Message Type"]
        MD["Message Data"]
        MC2["Message Context"]
        MS["Message Sequence"]
    end
    
    EC --> MC
    MC --> FC
    FC --> TC
    TC --> DC
    DC --> CC
    CC --> SC
    
    TC --> MT
    DC --> MD
    CC --> MC2
    SC --> MS
```

Sources: [test/unittests/test_skill.py:49-53](), [test/unittests/test_skill.py:66-70]()

### Lifecycle Testing

The framework validates skill lifecycle operations including initialization, startup, shutdown, and cleanup.

**Lifecycle Test Pattern**

| Lifecycle Stage | Test Validation | Mock Components |
|-----------------|----------------|-----------------|
| Initialization | Property setup, Event registration | `FakeBus`, `Mock` settings |
| Startup | Intent registration, Resource loading | `Mock` intent service |
| Runtime | Event handling, Message processing | Event simulation |
| Shutdown | Cleanup, Resource disposal | State verification |

Sources: [test/unittests/skills/test_base.py:454-494](), [test/unittests/test_abstract_app.py:48-61]()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ovos_workshop/decorators/__init__.py](ovos_workshop/decorators/__init__.py)
- [test/unittests/skills/test_base.py](test/unittests/skills/test_base.py)
- [test/unittests/skills/test_fallback_skill.py](test/unittests/skills/test_fallback_skill.py)
- [test/unittests/skills/test_ovos.py](test/unittests/skills/test_ovos.py)
- [test/unittests/test_abstract_app.py](test/unittests/test_abstract_app.py)
- [test/unittests/test_decorators.py](test/unittests/test_decorators.py)

</details>



This page provides guidance for debugging OVOS skills and applications during development, covering the testing infrastructure, debugging tools, and common troubleshooting techniques available in the OVOS Workshop framework. For information about the testing framework specifically, see [Testing Framework](#7.1). For skill lifecycle management, see [Skill Lifecycle and Loading](#2.2).

## Debugging Infrastructure

OVOS Workshop provides several built-in mechanisms for debugging skills and tracking their execution state. The framework includes logging capabilities, message bus monitoring, and specialized testing tools.

### FakeBus Testing Environment

The primary debugging tool is `FakeBus` from `ovos_utils.fakebus`, which simulates the message bus for testing and debugging without requiring a full OVOS system.

```mermaid
graph TB
    subgraph "Debugging Environment"
        FB["FakeBus"]
        TSkill["Test Skill Instance"]
        EM["Emitted Messages"]
        EH["Event Handlers"]
    end
    
    subgraph "Testing Framework"
        UT["Unit Tests"]
        Mock["Mock Objects"]
        Assert["Assertions"]
    end
    
    TSkill --> FB
    FB --> EM
    FB --> EH
    UT --> TSkill
    UT --> Mock
    UT --> Assert
    Mock --> TSkill
    
    EM --> Assert
    EH --> Assert
```

Sources: [test/unittests/skills/test_base.py:13-21](), [test/unittests/test_abstract_app.py:5-6](), [test/unittests/skills/test_fallback_skill.py:6]()

### Killable Intent System

The framework provides debugging capabilities for long-running intents through the killable intent system, which allows interrupting execution for debugging purposes.

```mermaid
graph LR
    subgraph "Intent Execution"
        IE["Intent Execution"]
        KI["@killable_intent"]
        Loop["Long Running Loop"]
    end
    
    subgraph "Debugging Controls"
        AS["mycroft.skills.abort_execution"]
        SS["{skill_id}.stop"]
        CM["Custom Abort Message"]
    end
    
    subgraph "Debug Callbacks"
        SC["Stop Called Flag"]
        CC["Cleanup Callback"]
        TTS["TTS Stop"]
    end
    
    IE --> KI
    KI --> Loop
    
    AS --> IE
    SS --> IE
    CM --> IE
    
    IE --> SC
    IE --> CC
    IE --> TTS
```

Sources: [test/unittests/test_decorators.py:90-293](), [ovos_workshop/decorators/__init__.py:5]()

## Common Debugging Scenarios

### Skill Initialization Issues

Skills may fail to initialize properly due to configuration, resource loading, or dependency issues. The testing framework provides tools to verify initialization state.

| Component | Debug Method | Key Indicators |
|-----------|--------------|----------------|
| `OVOSSkill` | Check `is_fully_initialized` | Boolean initialization state |
| `SkillResources` | Verify `resources.language` | Language resource loading |
| `EventContainer` | Inspect `events.bus` | Message bus connection |
| `IntentServiceInterface` | Test `intent_service` | Intent registration capability |

Sources: [test/unittests/skills/test_base.py:28-77]()

### Settings and Configuration Problems

Settings file changes and configuration issues can be debugged using the file watcher system and settings validation.

```mermaid
graph TB
    subgraph "Settings Debugging"
        SF["Settings File"]
        SW["Settings Watchdog"]
        SC["Settings Changed Event"]
        CB["Change Callback"]
    end
    
    subgraph "Configuration Issues"
        IV["Invalid Values"]
        MF["Missing Files"]
        PF["Permission Errors"]
    end
    
    subgraph "Debug Tools"
        Mock["Mock Callbacks"]
        Event["Threading Events"]
        Assert["Assertion Checks"]
    end
    
    SF --> SW
    SW --> SC
    SC --> CB
    
    IV --> SF
    MF --> SF
    PF --> SF
    
    CB --> Mock
    SC --> Event
    Event --> Assert
```

Sources: [test/unittests/skills/test_base.py:148-183]()

### Intent Registration and Handling

Debug intent processing by verifying registration calls and handler execution paths.

```mermaid
graph LR
    subgraph "Intent Debug Flow"
        IF["Intent File"]
        IR["Intent Registration"]
        IH["Intent Handler"]
        EM["Emitted Messages"]
    end
    
    subgraph "Debugging Points"
        Mock["Mock IntentService"]
        Call["Call Verification"]
        Args["Argument Inspection"]
    end
    
    subgraph "Common Issues"
        NF["File Not Found"]
        LL["Language Mismatch"]
        BB["Blacklist Conflicts"]
    end
    
    IF --> IR
    IR --> IH
    IH --> EM
    
    IR --> Mock
    Mock --> Call
    Call --> Args
    
    NF --> IF
    LL --> IR
    BB --> IR
```

Sources: [test/unittests/skills/test_base.py:313-367]()

## Message Bus Debugging

### Message Flow Monitoring

Track message emission and handling using the FakeBus message collection system.

```python
# Example debugging pattern from tests
bus = FakeBus()
bus.emitted_msgs = []

def capture_messages(msg):
    m = json.loads(msg)
    m.pop("context")  # Remove context for cleaner inspection
    bus.emitted_msgs.append(m)

bus.on("message", capture_messages)
```

### Event Handler Verification

Verify that skills properly register and respond to system events.

| Event Type | Expected Behavior | Debug Method |
|------------|-------------------|--------------|
| `detach_skill` | Skill cleanup | Check message data and context |
| `mycroft.skills.abort_execution` | Intent termination | Verify stop_called flag |
| Settings file changes | Callback execution | Mock callback verification |

Sources: [test/unittests/skills/test_base.py:466-494](), [test/unittests/test_decorators.py:95-149]()

## Skill Lifecycle Debugging

### Initialization Sequence

Debug the skill initialization process by monitoring the startup sequence and verifying component initialization.

```mermaid
graph TD
    subgraph "Initialization Debug Points"
        Start["Skill Creation"]
        Config["Config Loading"]
        Resources["Resource Loading"]
        Events["Event Registration"]
        Complete["Fully Initialized"]
    end
    
    subgraph "Verification Methods"
        Check1["Check is_fully_initialized"]
        Check2["Verify resource language"]
        Check3["Test event handlers"]
        Check4["Validate settings path"]
    end
    
    Start --> Config
    Config --> Resources
    Resources --> Events
    Events --> Complete
    
    Complete --> Check1
    Resources --> Check2
    Events --> Check3
    Config --> Check4
```

### Shutdown Process

Debug proper skill shutdown by verifying cleanup operations and resource deallocation.

```mermaid
graph LR
    subgraph "Shutdown Debug Flow"
        Trigger["Shutdown Trigger"]
        Stop["Stop Method"]
        Settings["Settings Store"]
        Watchdog["Watchdog Shutdown"]
        GUI["GUI Shutdown"]
        Events["Event Cleanup"]
        Detach["Detach Message"]
    end
    
    Trigger --> Stop
    Stop --> Settings
    Settings --> Watchdog
    Watchdog --> GUI
    GUI --> Events
    Events --> Detach
```

Sources: [test/unittests/skills/test_base.py:454-494]()

## Application Debugging

### Abstract Application Issues

Debug OVOS applications by verifying the differences from standard skills, particularly around settings paths and shutdown behavior.

| Aspect | Skill Behavior | Application Behavior | Debug Check |
|--------|----------------|---------------------|-------------|
| Settings Path | `/skills/` directory | `/apps/` directory | Verify path contains correct subdirectory |
| Bus Management | Shared bus | May have dedicated bus | Check bus.close() calls |
| Intent Clearing | Standard cleanup | Explicit clear_intents() | Verify clear_intents() called |

Sources: [test/unittests/test_abstract_app.py:27-68]()

## Fallback Skill Troubleshooting

### Priority and Registration Issues

Debug fallback skill priority conflicts and registration problems.

```mermaid
graph TB
    subgraph "Fallback Debug Process"
        Config["Fallback Config"]
        Priority["Priority Calculation"]
        Register["Registration"]
        Handler["Handler Execution"]
    end
    
    subgraph "Debug Checks"
        PC["Priority Check"]
        RC["Registration Confirmation"]
        HC["Handler Call Verification"]
        Response["Response Message"]
    end
    
    Config --> Priority
    Priority --> Register
    Register --> Handler
    
    Priority --> PC
    Register --> RC
    Handler --> HC
    HC --> Response
```

### Ping-Pong Protocol

Debug the fallback acknowledgment system using the ping-pong message protocol.

Sources: [test/unittests/skills/test_fallback_skill.py:39-184]()

## Testing Patterns and Best Practices

### Mock Usage

Use Mock objects to isolate components during testing and debugging:

```python
# Common debugging pattern
skill.intent_service = Mock()
skill._handle_settings_file_change = Mock()
skill.settings_change_callback = Mock()
```

### Thread Safety

Debug race conditions in settings initialization using Event synchronization:

```python
# Race condition debugging pattern  
setting_event = Event()
stop_event = Event()
# Monitor threaded operations
```

### Resource Validation

Verify resource loading for multiple languages and file types:

```python
# Multi-language resource debugging
skill.config_core["secondary_langs"] = ["en-US", "uk-UA"]
# Verify both language files are registered
```

Sources: [test/unittests/skills/test_base.py:105-139](), [test/unittests/skills/test_base.py:314-367]()

---

# Page: Distribution and CI/CD

# Distribution and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conventional-label.yaml](.github/workflows/conventional-label.yaml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/license_tests.yml](.github/workflows/license_tests.yml)
- [requirements/test.txt](requirements/test.txt)

</details>



This document covers the continuous integration, testing, and distribution infrastructure for the ovos-workshop framework. It provides an overview of the automated workflows that ensure code quality, run comprehensive test suites, and manage the release process for the package.

For detailed information about the CI workflows and testing pipelines, see [Continuous Integration](#8.1). For specifics about the release process and PyPI distribution, see [Release Process](#8.2).

## Overview

The ovos-workshop project employs a comprehensive CI/CD pipeline built on GitHub Actions to maintain code quality, run automated tests, and handle package distribution. The system includes multiple specialized workflows for different aspects of quality assurance and release management.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to dev/master"]
        WD["Workflow Dispatch"]
        TAG["Tag Creation"]
    end
    
    subgraph "Quality Assurance Workflows"
        COV["coverage.yml"]
        LT["license_tests.yml"] 
        CL["conventional-label.yaml"]
        UT["Unit Tests"]
    end
    
    subgraph "Testing Infrastructure"
        PYT["pytest"]
        PYTCOV["pytest-cov"]
        E2E["End-to-End Tests"]
        COV_REP["Coverage Report"]
    end
    
    subgraph "Distribution Pipeline"
        BUILD["Build Process"]
        WHEEL["Wheel Generation"]
        PYPI["PyPI Publication"]
        REL["Release Creation"]
    end
    
    subgraph "External Services"
        CODECOV["CodeCov Integration"]
        NGC["NeonGecko Workflows"]
    end
    
    PR --> CL
    PUSH --> COV
    PUSH --> LT
    WD --> COV
    
    COV --> PYT
    COV --> PYTCOV
    COV --> E2E
    COV --> COV_REP
    
    LT --> NGC
    
    COV_REP --> CODECOV
    
    TAG --> BUILD
    BUILD --> WHEEL
    WHEEL --> PYPI
    PYPI --> REL
```

Sources: [.github/workflows/coverage.yml:1-48](), [.github/workflows/license_tests.yml:1-11](), [.github/workflows/conventional-label.yaml:1-10]()

## Testing Workflows

The project implements multiple testing strategies to ensure code quality and functionality across different scenarios.

### Coverage Testing Workflow

The `coverage.yml` workflow provides comprehensive test coverage reporting through CodeCov integration. This workflow runs on pushes to the `dev` branch and can be manually triggered.

| Component | Purpose | Trigger |
|-----------|---------|---------|
| `coverage.yml` | Code coverage analysis | Push to dev, manual dispatch |
| `pytest` | Unit test execution | Part of coverage workflow |
| `pytest-cov` | Coverage data collection | Part of coverage workflow |
| CodeCov upload | External coverage reporting | After test completion |

The workflow installs system dependencies, test requirements, and example skills for comprehensive testing:

```mermaid
graph LR
    subgraph "System Setup"
        APT["apt-get update"]
        DEV["python3-dev install"]
        PIP["pip install build wheel"]
    end
    
    subgraph "Test Dependencies"
        SSL["libssl-dev"]
        FANN["libfann-dev"] 
        PORT["portaudio19-dev"]
        PULSE["libpulse-dev"]
        TREQ["test.txt requirements"]
    end
    
    subgraph "Example Skills"
        HELLO["skill-ovos-hello-world"]
        FALLBACK["skill-ovos-fallback-unknown"]
        FALLBACKV1["skill-ovos-fallback-unknownv1"]
        CONVERSE["skill-converse_test"]
    end
    
    subgraph "Test Execution"
        UNIT["pytest unittests"]
        E2E["pytest end2end"]
        COV["Coverage Generation"]
        UPLOAD["CodeCov Upload"]
    end
    
    APT --> DEV
    DEV --> PIP
    PIP --> SSL
    SSL --> FANN
    FANN --> PORT
    PORT --> PULSE
    PULSE --> TREQ
    
    TREQ --> HELLO
    HELLO --> FALLBACK
    FALLBACK --> FALLBACKV1
    FALLBACKV1 --> CONVERSE
    
    CONVERSE --> UNIT
    UNIT --> E2E
    E2E --> COV
    COV --> UPLOAD
```

Sources: [.github/workflows/coverage.yml:19-48](), [requirements/test.txt:1-4]()

### License Testing

The license testing workflow ensures compliance with licensing requirements using shared workflows from the NeonGecko organization.

```mermaid
graph TB
    subgraph "License Test Triggers"
        PUSH_LT["Push Events"]
        WD_LT["Manual Dispatch"]
        PR_LT["Pull Requests to master"]
    end
    
    subgraph "License Workflow"
        SHARED["neongeckocom/.github"]
        LIC_TEST["license_tests.yml"]
        COMPLIANCE["License Compliance Check"]
    end
    
    PUSH_LT --> SHARED
    WD_LT --> SHARED
    PR_LT --> SHARED
    
    SHARED --> LIC_TEST
    LIC_TEST --> COMPLIANCE
```

Sources: [.github/workflows/license_tests.yml:1-11]()

## Quality Assurance Automation

### Conventional Label Management

The project uses automated PR labeling based on conventional commit standards to streamline release management and categorization.

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `conventional-label.yaml` | PR opened/edited | Auto-label PRs based on conventional commits |
| `bcoe/conventional-release-labels@v1` | PR target events | Apply standardized labels |

## Test Dependencies and Environment

The testing environment requires specific dependencies to support the full feature set of ovos-workshop:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Core Testing | `pytest`, `pytest-cov` | Test execution and coverage |
| OVOS Core | `ovos-core>=0.0.8a50` | Core framework dependency |
| Translation | `ovos-translate-server-plugin` | Multi-language testing |
| System Libraries | `libssl-dev`, `libfann-dev`, `portaudio19-dev`, `libpulse-dev` | Audio and ML support |

### Test Skill Integration

The CI pipeline installs several test skills to validate the framework's functionality:

```mermaid
graph TB
    subgraph "Test Skills Directory"
        TEST_DIR["test/end2end/session/"]
    end
    
    subgraph "Example Skills"
        HELLO_SKILL["skill-ovos-hello-world"]
        FALLBACK_SKILL["skill-ovos-fallback-unknown"] 
        FALLBACKV1_SKILL["skill-ovos-fallback-unknownv1"]
        CONVERSE_SKILL["skill-converse_test"]
    end
    
    subgraph "Test Coverage Areas"
        BASIC["Basic Skill Functionality"]
        FALLBACK_NEW["Modern Fallback Skills"]
        FALLBACK_OLD["Legacy Fallback Skills"]
        CONVERSATION["Conversational Skills"]
    end
    
    TEST_DIR --> HELLO_SKILL
    TEST_DIR --> FALLBACK_SKILL
    TEST_DIR --> FALLBACKV1_SKILL
    TEST_DIR --> CONVERSE_SKILL
    
    HELLO_SKILL --> BASIC
    FALLBACK_SKILL --> FALLBACK_NEW
    FALLBACKV1_SKILL --> FALLBACK_OLD
    CONVERSE_SKILL --> CONVERSATION
```

Sources: [.github/workflows/coverage.yml:31-34]()

## Coverage Reporting Integration

The project integrates with CodeCov for comprehensive coverage analysis and reporting. The coverage workflow generates XML reports for both unit tests and end-to-end tests, then uploads the combined results to CodeCov with specific configuration parameters.

### Coverage Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `token` | `CODECOV_TOKEN` | Authentication for uploads |
| `directory` | `./coverage/reports/` | Coverage report location |
| `files` | `./coverage.xml` | Specific coverage files |
| `flags` | `unittests` | Test categorization |
| `fail_ci_if_error` | `true` | Strict error handling |

Sources: [.github/workflows/coverage.yml:35-48]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/license_tests.yml](.github/workflows/license_tests.yml)
- [requirements/test.txt](requirements/test.txt)

</details>



This document covers the continuous integration (CI) and quality assurance systems used in the OVOS Workshop framework. It describes the automated testing pipelines, code coverage reporting, license compliance checks, and quality metrics that ensure code reliability and maintainability.

For information about the testing framework and test patterns used by skills, see [Testing Framework](#7.1). For details about the release process and distribution, see [Release Process](#8.2).

## CI Pipeline Overview

The OVOS Workshop project uses GitHub Actions for continuous integration with multiple automated workflows that validate code quality, test coverage, and license compliance.

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH_DEV["push to dev branch"]
        PUSH_ANY["push to any branch"] 
        PR_MASTER["pull_request to master"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Coverage Workflow"
        COV_JOB["coverage.yml job"]
        SETUP_PY["Setup Python 3.9"]
        INSTALL_SYS["Install System Dependencies"]
        INSTALL_REPO["Install Repository"]
        INSTALL_TEST["Install Test Dependencies"]
        RUN_TESTS["Run pytest with coverage"]
        UPLOAD_COV["Upload to Codecov"]
    end
    
    subgraph "License Workflow"
        LIC_JOB["license_tests.yml job"]
        REUSABLE["neongeckocom reusable workflow"]
    end
    
    subgraph "Test Execution"
        UNIT_TESTS["pytest unittests"]
        E2E_TESTS["pytest end2end tests"]
        COV_REPORT["coverage.xml generation"]
    end
    
    PUSH_DEV --> COV_JOB
    MANUAL --> COV_JOB
    PUSH_ANY --> LIC_JOB
    PR_MASTER --> LIC_JOB
    MANUAL --> LIC_JOB
    
    COV_JOB --> SETUP_PY
    SETUP_PY --> INSTALL_SYS
    INSTALL_SYS --> INSTALL_REPO
    INSTALL_REPO --> INSTALL_TEST
    INSTALL_TEST --> RUN_TESTS
    RUN_TESTS --> UPLOAD_COV
    
    LIC_JOB --> REUSABLE
    
    RUN_TESTS --> UNIT_TESTS
    RUN_TESTS --> E2E_TESTS
    UNIT_TESTS --> COV_REPORT
    E2E_TESTS --> COV_REPORT
    COV_REPORT --> UPLOAD_COV
```

Sources: [.github/workflows/coverage.yml:1-48](), [.github/workflows/license_tests.yml:1-11]()

## Coverage Testing Workflow

The primary CI workflow handles code coverage testing and reporting through the `coverage.yml` GitHub Actions workflow.

### Workflow Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| **Trigger Events** | `push` to `dev`, `workflow_dispatch` | Runs on development branch commits and manual triggers |
| **Runner** | `ubuntu-latest` | Linux environment for consistent testing |
| **Python Version** | `3.9` | Fixed Python version for reproducible builds |
| **Environment Variables** | `PYTHON: '3.9'` | Explicit Python version specification |

Sources: [.github/workflows/coverage.yml:2-12]()

### Dependency Installation Pipeline

```mermaid
graph LR
    subgraph "System Dependencies"
        APT_UPDATE["apt-get update"]
        PYTHON3_DEV["python3-dev"]
        BUILD_TOOLS["build wheel packages"]
    end
    
    subgraph "Repository Installation"  
        PIP_INSTALL_E["pip install -e ."]
    end
    
    subgraph "Test Dependencies"
        SSL_DEV["libssl-dev"]
        FANN_DEV["libfann-dev"] 
        PORTAUDIO["portaudio19-dev"]
        PULSE_DEV["libpulse-dev"]
        TEST_REQS["requirements/test.txt"]
        TEST_SKILLS["Test skill installations"]
    end
    
    APT_UPDATE --> PYTHON3_DEV
    PYTHON3_DEV --> BUILD_TOOLS
    BUILD_TOOLS --> PIP_INSTALL_E
    PIP_INSTALL_E --> SSL_DEV
    SSL_DEV --> FANN_DEV
    FANN_DEV --> PORTAUDIO
    PORTAUDIO --> PULSE_DEV
    PULSE_DEV --> TEST_REQS
    TEST_REQS --> TEST_SKILLS
```

The workflow installs several test skills specifically for end-to-end testing:
- `skill-ovos-hello-world` - Basic skill functionality testing
- `skill-ovos-fallback-unknown` - Fallback skill testing  
- `skill-ovos-fallback-unknownv1` - Legacy fallback testing
- `skill-converse_test` - Conversation flow testing

Sources: [.github/workflows/coverage.yml:19-34]()

### Test Execution and Coverage

The coverage workflow executes two separate test suites with cumulative coverage reporting:

```mermaid
graph TB
    subgraph "Test Execution Flow"
        UNIT_CMD["pytest --cov=./ovos_workshop --cov-report xml test/unittests"]
        E2E_CMD["pytest --cov-append --cov=ovos_workshop --cov-report xml test/end2end"]
        COV_XML["coverage.xml generation"]
    end
    
    subgraph "Coverage Reporting"
        CODECOV_ACTION["codecov/codecov-action@v3"]
        CODECOV_TOKEN["secrets.CODECOV_TOKEN"]
        UPLOAD_CONFIG["Upload configuration"]
    end
    
    subgraph "Coverage Parameters"
        DIRECTORY["./coverage/reports/"]
        FILES["./coverage.xml"]
        FLAGS["flags: unittests"]
        FAIL_CI["fail_ci_if_error: true"]
    end
    
    UNIT_CMD --> E2E_CMD
    E2E_CMD --> COV_XML
    COV_XML --> CODECOV_ACTION
    CODECOV_TOKEN --> CODECOV_ACTION
    CODECOV_ACTION --> UPLOAD_CONFIG
    
    UPLOAD_CONFIG --> DIRECTORY
    UPLOAD_CONFIG --> FILES  
    UPLOAD_CONFIG --> FLAGS
    UPLOAD_CONFIG --> FAIL_CI
```

Key coverage configuration parameters:
- `--cov-append` ensures end-to-end tests add to unit test coverage
- `fail_ci_if_error: true` causes CI failure if coverage upload fails
- Coverage excludes cache directories but includes all XML reports

Sources: [.github/workflows/coverage.yml:35-48]()

## License Testing Workflow

The `license_tests.yml` workflow provides automated license compliance checking through a reusable workflow pattern.

### License Workflow Structure

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH_EVENT["push event"]
        WORKFLOW_DISPATCH["workflow_dispatch"]  
        PR_EVENT["pull_request to master"]
    end
    
    subgraph "License Testing Job"
        LICENSE_JOB["license_tests job"]
        REUSABLE_WF["neongeckocom/.github/.github/workflows/license_tests.yml@master"]
    end
    
    PUSH_EVENT --> LICENSE_JOB
    WORKFLOW_DISPATCH --> LICENSE_JOB
    PR_EVENT --> LICENSE_JOB
    LICENSE_JOB --> REUSABLE_WF
```

This workflow uses the `uses` keyword to call a reusable workflow maintained by the neongeckocom organization, ensuring consistent license validation across OVOS projects.

Sources: [.github/workflows/license_tests.yml:1-11]()

## Test Dependencies and Setup

### Core Test Requirements

The test dependencies are managed through `requirements/test.txt` and include:

| Package | Purpose |
|---------|---------|
| `ovos-core>=0.0.8a50` | Core OVOS functionality for testing |
| `pytest` | Primary testing framework |
| `pytest-cov` | Coverage plugin for pytest |
| `ovos-translate-server-plugin` | Translation services for testing |

Sources: [requirements/test.txt:1-4]()

### Test Environment Dependencies

The CI workflow installs additional system-level dependencies required for comprehensive testing:

```mermaid
graph TB
    subgraph "Audio Dependencies"
        PORTAUDIO["portaudio19-dev"]
        PULSE["libpulse-dev"]
    end
    
    subgraph "Cryptographic Dependencies"
        SSL["libssl-dev"]
    end
    
    subgraph "Machine Learning Dependencies"  
        FANN["libfann-dev"]
    end
    
    subgraph "Build Dependencies"
        PYTHON_DEV["python3-dev"]
        BUILD["build"]
        WHEEL["wheel"]
    end
    
    subgraph "Test Coverage"
        PYTEST["pytest"]
        PYTEST_COV["pytest-cov"]
        COVERAGE_XML["XML coverage reports"]
    end
    
    PORTAUDIO --> PYTEST
    PULSE --> PYTEST
    SSL --> PYTEST
    FANN --> PYTEST
    PYTHON_DEV --> BUILD
    BUILD --> WHEEL
    WHEEL --> PYTEST
    PYTEST --> PYTEST_COV
    PYTEST_COV --> COVERAGE_XML
```

These dependencies support:
- **Audio processing**: Required for media and TTS functionality testing
- **Cryptographic operations**: SSL/TLS functionality in network operations  
- **Neural networks**: FANN library for intent processing components
- **Package building**: Essential for proper installation testing

Sources: [.github/workflows/coverage.yml:20-30]()

## Quality Assurance Metrics

### Coverage Reporting Configuration

The CI system generates comprehensive coverage metrics with the following configuration:

- **Coverage Target**: `./ovos_workshop` module coverage
- **Report Formats**: XML format for Codecov integration
- **Test Suites**: Both unit tests (`test/unittests`) and end-to-end tests (`test/end2end`)
- **Accumulation**: `--cov-append` combines coverage from multiple test runs
- **External Reporting**: Automatic upload to Codecov with failure handling

### CI Quality Gates

The continuous integration system enforces quality through:

1. **Test Execution**: All tests must pass for CI success
2. **Coverage Upload**: Coverage reporting failures cause CI failure (`fail_ci_if_error: true`)
3. **License Compliance**: Automated license validation on all changes
4. **Branch Protection**: Different workflows for development (`dev`) vs production (`master`) branches

Sources: [.github/workflows/coverage.yml:37-44]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conventional-label.yaml](.github/workflows/conventional-label.yaml)
- [.github/workflows/publish_stable.yml](.github/workflows/publish_stable.yml)
- [.github/workflows/release_workflow.yml](.github/workflows/release_workflow.yml)
- [ovos_workshop/intents.py](ovos_workshop/intents.py)
- [test/unittests/ovos_tskill_abort/__init__.py](test/unittests/ovos_tskill_abort/__init__.py)
- [test/unittests/test_intent_service_interface.py](test/unittests/test_intent_service_interface.py)

</details>



This document covers the automated release workflows, versioning strategy, and publication mechanisms for the ovos-workshop package. The release process encompasses both alpha releases from the development branch and stable releases from the master branch, including automated PyPI publishing and GitHub release management.

For information about the continuous integration pipelines and testing workflows, see [Continuous Integration](#8.1).

## Release Workflow Overview

The ovos-workshop project implements a dual-track release strategy with automated workflows that handle alpha releases from the `dev` branch and stable releases from the `master` branch. The process includes version management, PyPI publishing, GitHub release creation, and branch synchronization.

```mermaid
graph TD
    PR["Pull Request to dev"] --> MERGE["PR Merged"]
    MERGE --> ALPHA["publish_alpha Job"]
    ALPHA --> PYPI_ALPHA["PyPI Alpha Publish"]
    ALPHA --> NOTIFY["Matrix Notification"]
    ALPHA --> RELEASE_BR["Create Release Branch"]
    
    RELEASE_BR --> PR_MASTER["PR to master"]
    PR_MASTER --> HUMAN["Human Review"]
    HUMAN --> MASTER_MERGE["Merge to master"]
    
    MASTER_MERGE --> STABLE["publish_stable Job"]
    STABLE --> PYPI_STABLE["PyPI Stable Publish"]
    STABLE --> GH_RELEASE["GitHub Release"]
    STABLE --> SYNC["Sync master -> dev"]
    
    subgraph "Alpha Pipeline"
        ALPHA
        PYPI_ALPHA
        NOTIFY
        RELEASE_BR
    end
    
    subgraph "Stable Pipeline" 
        STABLE
        PYPI_STABLE
        GH_RELEASE
        SYNC
    end
```

**Sources**: [.github/workflows/release_workflow.yml:1-108](), [.github/workflows/publish_stable.yml:1-58]()

## Alpha Release Process

Alpha releases are automatically triggered when pull requests are merged into the `dev` branch. The alpha release workflow performs multiple concurrent operations to prepare and publish development versions.

### Workflow Trigger and Jobs

The alpha release process is defined in the `release_workflow.yml` file and consists of four main jobs that execute when a PR is merged to `dev`:

```mermaid
graph LR
    TRIGGER["PR merged to dev"] --> ALPHA["publish_alpha"]
    ALPHA --> NOTIFY["notify"]
    ALPHA --> PYPI["publish_pypi"] 
    ALPHA --> PROPOSE["propose_release"]
    
    NOTIFY --> MATRIX["Matrix notification"]
    PYPI --> BUILD["Build packages"]
    BUILD --> PUBLISH["Publish to PyPI"]
    PROPOSE --> BRANCH["Create release branch"]
    BRANCH --> PR["Create PR to master"]
```

**Sources**: [.github/workflows/release_workflow.yml:3-11](), [.github/workflows/release_workflow.yml:21-36]()

### Alpha Publishing Configuration

The `publish_alpha` job uses a reusable workflow from the TigreGotico/gh-automations repository with specific configuration parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `branch` | `'dev'` | Source branch for alpha releases |
| `version_file` | `'ovos_workshop/version.py'` | Version source file |
| `setup_py` | `'setup.py'` | Package configuration |
| `update_changelog` | `true` | Generate changelog updates |
| `publish_prerelease` | `true` | Mark as prerelease on GitHub |
| `changelog_max_issues` | `100` | Maximum issues in changelog |

**Sources**: [.github/workflows/release_workflow.yml:11-19]()

### PyPI Alpha Publishing

The PyPI publishing job builds and publishes the package using Python build tools:

```mermaid
graph TD
    CHECKOUT["Checkout dev branch"] --> PYTHON["Setup Python 3.11"]
    PYTHON --> INSTALL["Install build wheel"]
    INSTALL --> VERSION["Extract version"]
    VERSION --> BUILD["Build sdist bdist_wheel"]
    BUILD --> PUBLISH["Publish to PyPI"]
    
    VERSION --> VER_OUT["Output version string"]
    BUILD --> SDIST["Source distribution"]
    BUILD --> WHEEL["Wheel distribution"]
```

**Sources**: [.github/workflows/release_workflow.yml:37-62]()

## Stable Release Process

Stable releases are triggered by pushes to the `master` branch and follow a similar but distinct workflow that emphasizes stability and final release preparation.

### Stable Release Workflow

The stable release process includes package publishing, GitHub release creation, and branch synchronization:

```mermaid
graph TD
    PUSH["Push to master"] --> STABLE["publish_stable"]
    STABLE --> SUCCESS{"Success?"}
    SUCCESS -->|Yes| PYPI["publish_pypi"]
    SUCCESS -->|Yes| SYNC["sync_dev"]
    
    PYPI --> CHECKOUT_M["Checkout master"]
    CHECKOUT_M --> BUILD_STABLE["Build packages"]
    BUILD_STABLE --> PUB_STABLE["Publish to PyPI"]
    
    SYNC --> CHECKOUT_S["Checkout master"]
    CHECKOUT_S --> PUSH_DEV["Push master -> dev"]
```

**Sources**: [.github/workflows/publish_stable.yml:7-16](), [.github/workflows/publish_stable.yml:45-58]()

### Stable Release Configuration

The stable release uses the same reusable workflow but with different parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `branch` | `'master'` | Source branch for stable releases |
| `version_file` | `'ovos_workshop/version.py'` | Version source file |
| `setup_py` | `'setup.py'` | Package configuration |
| `publish_release` | `true` | Create GitHub release |

**Sources**: [.github/workflows/publish_stable.yml:8-15]()

## Version Management

Version information is centrally managed through the `ovos_workshop/version.py` file, which serves as the single source of truth for package versioning across all release workflows.

### Version Extraction Process

Both alpha and stable workflows extract version information using the same mechanism:

```bash
VERSION=$(python setup.py --version)
```

This command reads version information from the `setup.py` file, which in turn references the version module. The extracted version is used for:

- PyPI package publishing
- GitHub release tagging  
- Release branch naming
- Pull request titles

**Sources**: [.github/workflows/release_workflow.yml:53-54](), [.github/workflows/publish_stable.yml:33-34](), [.github/workflows/release_workflow.yml:80-84]()

## PyPI Publishing Pipeline

Both alpha and stable releases follow identical PyPI publishing procedures, ensuring consistency in package distribution.

### Build and Publish Steps

The PyPI publishing process creates both source distributions and wheels:

```mermaid
graph LR
    SETUP["Setup Python 3.11"] --> TOOLS["Install build wheel"]
    TOOLS --> VERSION["Extract version"]
    VERSION --> SDIST["python setup.py sdist"]
    SDIST --> WHEEL["python setup.py bdist_wheel"]
    WHEEL --> UPLOAD["Upload to PyPI"]
    
    UPLOAD --> AUTH["PYPI_TOKEN authentication"]
```

The publishing process uses the `pypa/gh-action-pypi-publish` action with token-based authentication for secure package uploads.

**Sources**: [.github/workflows/release_workflow.yml:50-62](), [.github/workflows/publish_stable.yml:26-42]()

## Branch Management and Synchronization

The release process implements a sophisticated branch management strategy that maintains consistency between development and stable branches.

### Release Branch Creation

When an alpha release is published, the workflow automatically creates a release branch and opens a pull request to master:

```mermaid
graph TD
    ALPHA["Alpha published"] --> EXTRACT["Extract version"]
    EXTRACT --> CREATE["Create release-VERSION branch"]
    CREATE --> PUSH["Push release branch"]
    PUSH --> PR_API["GitHub API call"]
    
    PR_API --> TITLE["PR title: Release VERSION"]
    PR_API --> BODY["PR body: Human review requested!"]
    PR_API --> HEAD["head: release-VERSION"]
    PR_API --> BASE["base: master"]
```

**Sources**: [.github/workflows/release_workflow.yml:65-107]()

### Development Branch Synchronization

After a stable release is published to master, the workflow automatically synchronizes changes back to the development branch to maintain consistency:

```mermaid
graph LR
    STABLE["Stable release"] --> CHECKOUT["Checkout master"]
    CHECKOUT --> SYNC["Push master -> dev"]
    SYNC --> UPDATED["Dev branch updated"]
```

This ensures that any release-specific changes (version bumps, changelog updates) are propagated back to the development branch for future work.

**Sources**: [.github/workflows/publish_stable.yml:45-58]()