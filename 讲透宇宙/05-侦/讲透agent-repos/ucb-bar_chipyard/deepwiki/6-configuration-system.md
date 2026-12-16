<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Configs-Parameters-Mixins.rst](docs/Chipyard-Basics/Configs-Parameters-Mixins.rst)
- [docs/Customization/Custom-Core.rst](docs/Customization/Custom-Core.rst)
- [docs/Customization/Memory-Hierarchy.rst](docs/Customization/Memory-Hierarchy.rst)
- [docs/Customization/index.rst](docs/Customization/index.rst)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/example/TutorialTile.scala](generators/chipyard/src/main/scala/example/TutorialTile.scala)

</details>



The Configuration System in Chipyard provides a flexible, modular framework for customizing SoC designs without requiring invasive RTL modifications. Built on top of the Chisle/Chips Alliance `CDE` (Configurable Design Space) parameter system (`org.chipsalliance.cde.config.Config`), Chipyard allows developers to compose partial configurations—known as config fragments—into complete, instantiable SoC configurations.

For detailed documentation on specific sub-topics, refer to the child pages:
- **[Config Fragments](#6.1)** — Using config fragments (tile, peripheral, clocking, subsystem, RoCC, tracegen) to customize Chipyard designs; `AbstractConfig` and example configs.
- **[IO & Harness Binders](#6.2)** — The `IOBinder` and `HarnessBinder` systems, ports, test harnesses, multi-chip/chiplet binders, and `FlatTestHarness`.
- **[Clock System](#6.3)** — Clock generation and configuration: `ClockBinders`, `HasChipyardPRCI`, dividers, selectors, gaters, reset setters, and clock taps.
- **[DigitalTop, ChipTop & Subsystem](#6.4)** — The top-level hardware hierarchy: `ChipTop`, `DigitalTop`, `Subsystem` / system traits, `ConfigFinder`, custom/flat/empty chip tops, and `TestSuites`.
- **[Customization Guides](#6.5)** — Adding custom cores, MMIO/RoCC/DMA devices, Verilog blocks, HLS, DSP blocks, boot process, and memory hierarchy customization.

---

## Overview of the CDE Parameter System

Chipyard's configuration infrastructure relies heavily on Scala classes extending `org.chipsalliance.cde.config.Config` and parameter maps (`org.chipsalliance.cde.config.Parameters`). A `Config` instance merges configuration functions using the `++` operator, where right-most fragments override or extend left-most parameters.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Config["org.chipsalliance.cde.config.Config"]
        AbstractConfig["chipyard.config.AbstractConfig"]
        RocketConfig["chipyard.RocketConfig"]
        Parameters["org.chipsalliance.cde.config.Parameters"]
        DigitalTop["chipyard.DigitalTop"]
        ChipTop["chipyard.ChipTop"]
    end
    Config --> AbstractConfig
    AbstractConfig --> RocketConfig
    RocketConfig --> Parameters
    Parameters --> DigitalTop
    DigitalTop --> ChipTop
```

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-14](), [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]()

---

## Configuration Workflow and Components

The configuration workflow moves from granular modifier functions (`With<Setting>`) to composite configurations, culminating in parameter resolution during hardware elaboration of `DigitalTop` and `ChipTop`.

```mermaid
graph TD
    subgraph "Config Workflow"
        Fragments["Config Fragments With<Name>"] --> |"composed with ++"| CompleteConfig["Config"]
        CompleteConfig --> |"produces"| Parameters["Parameters p"]
        Parameters --> |"passed to"| BuildSystem["BuildSystem / DigitalTop"]
        BuildSystem --> |"elaborated by"| ChipTop["ChipTop"]
    end
```

Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-42](), [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37]()

### AbstractConfig and Base Definitions

Every standard Chipyard design inherits from `chipyard.config.AbstractConfig` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](). `AbstractConfig` sets up default test harness adapters (`HarnessBinders`), input/output pad cells (`IOBinders`), a single serial TileLink (`SerialTL`) channel, a default UART MMIO device, JTAG debug settings, and memory channel allocations. Concrete configurations like `RocketConfig` [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-13]() extend `AbstractConfig` by adding processor tiles (e.g., `WithNHugeCores`).

For detailed usage of config fragments and writing custom configuration mixins, see [Config Fragments](#6.1).

Sources: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:13-37](), [generators/chipyard/src/main/scala/config/RocketConfigs.scala:11-14]()

---

## Top-Level Hardware Integration

Once parameters are instantiated into a `Parameters` object (`p`), they govern the structural elaboration of the top-level SoC via `DigitalTop` [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]() and `ChipTop`. Traits mixed into `DigitalTop` (such as `CanHavePeripheryUART`, `HasChipyardPRCI`, and `CanHavePeripheryTLSerial`) conditionally instantiate bus attachments, peripheral devices, and clock/reset networks based entirely on the active configuration keys.

For more details on top-level hardware hierarchy, see [DigitalTop, ChipTop & Subsystem](#6.4). For binder-based IO and test harness mapping, see [IO & Harness Binders](#6.2). For clock distribution and reset management, see [Clock System](#6.3). For instructions on adding custom hardware blocks, cores, or memory subsystems, see [Customization Guides](#6.5).

Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-42]()

---

