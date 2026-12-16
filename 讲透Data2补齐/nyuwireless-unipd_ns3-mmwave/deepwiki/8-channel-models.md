<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 8 Channel Models · fetched 2026-11-22 -->

# Channel Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-propagation-loss-model.cc](src/mmwave/model/mmwave-propagation-loss-model.cc)
- [src/mmwave/model/mmwave-propagation-loss-model.h](src/mmwave/model/mmwave-propagation-loss-model.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



This document describes the channel models used in the ns3-mmwave module for simulating millimeter wave propagation. The module provides several channel model implementations to accurately simulate the unique propagation characteristics of mmWave frequencies, including high path loss, atmospheric absorption, and blockage effects. For information about physical layer implementation details, see [PHY Layer](#3).

## Overview

Channel models in ns3-mmwave simulate how the wireless signal propagates through the environment between transmitters and receivers. These models are crucial for obtaining realistic simulation results as they capture the unique characteristics of mmWave propagation, including:

- High path loss and atmospheric absorption
- Sensitivity to blockage (buildings, human body, etc.)
- Different behavior in Line-of-Sight (LOS) vs Non-Line-of-Sight (NLOS) conditions
- Frequency-dependent propagation characteristics
- Spatial and temporal channel correlation

The channel models are integrated with the physical layer and are used to calculate the signal power, interference, and signal-to-noise ratio (SINR) that determine the performance of the mmWave link.

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/model/mmwave-spectrum-phy.cc:199-240]()

## Channel Model Architecture

The ns3-mmwave module has a flexible architecture that allows different channel model components to be combined to create a complete channel model. The overall architecture can be visualized as follows:

```mermaid
graph TB
    subgraph "Channel Model Components"
        CCM["ChannelConditionModel"]
        PLM["PropagationLossModel"]
        SPLM["SpectrumPropagationLossModel"]
    end
    
    subgraph "Channel"
        MSC["MultiModelSpectrumChannel"]
    end
    
    subgraph "Physical Layer"
        MMSP["MmWaveSpectrumPhy"]
        MMEP["MmWaveEnbPhy"]
        MMUP["MmWaveUePhy"]
    end
    
    subgraph "Configuration"
        MMH["MmWaveHelper"]
    end
    
    MMH -->|"SetChannelConditionModelType()"| CCM
    MMH -->|"SetPathlossModelType()"| PLM
    MMH -->|"SetChannelModelType()"| SPLM
    
    CCM -.->|"Provides channel\ncondition info"| PLM
    PLM -->|"AddPropagationLossModel()"| MSC
    SPLM -->|"AddSpectrumPropagationLossModel() or\nAddPhasedArraySpectrumPropagationLossModel()"| MSC
    
    MSC -->|"SetChannel()"| MMSP
    MMSP -->|"Part of"| MMEP
    MMSP -->|"Part of"| MMUP
```

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/helper/mmwave-helper.h:401-415]()

## Channel Model Types

The ns3-mmwave module supports several types of channel models:

### Propagation Loss Models

These models calculate the path loss based on distance and other factors. The base class is `PropagationLossModel`, and there are specific implementations for mmWave, such as `MmWavePropagationLossModel`.

The `MmWavePropagationLossModel` implements path loss calculations based on the following formula:

PL(dB) = α + β × 10 × log10(d) + ξ

Where:
- PL is the path loss in dB
- d is the distance in meters
- α and β are frequency-dependent parameters
- ξ is a random variable representing shadowing (ξ ~ N(0, σ²))

This model supports different channel scenarios (LOS, NLOS, outage) with different parameter values for each scenario.

### Spectrum Propagation Loss Models

These models operate on the spectrum level and can incorporate frequency-dependent effects. The base class is `SpectrumPropagationLossModel`, and there are specific implementations for mmWave, such as `ThreeGppSpectrumPropagationLossModel`.

### Channel Condition Models

These models determine the condition of the channel (LOS, NLOS, or outage) based on the propagation environment. The base class is `ChannelConditionModel`.

```mermaid
classDiagram
    class PropagationLossModel {
        +DoCalcRxPower()
        +DoAssignStreams()
    }
    
    class MmWavePropagationLossModel {
        -m_lambda: double
        -m_frequency: double
        -m_minLoss: double
        -m_channelScenarioMap: map
        +DoCalcRxPower()
        +SetConfigurationParameters()
        +GetFrequency()
        +SetMinLoss()
        +GetMinLoss()
    }
    
    class SpectrumPropagationLossModel {
        +DoCalcRxPowerSpectralDensity()
    }
    
    class ThreeGppSpectrumPropagationLossModel {
        +DoCalcRxPowerSpectralDensity()
        +SetChannelModelAttribute()
    }
    
    class ChannelConditionModel {
        +GetChannelCondition()
    }
    
    PropagationLossModel <|-- MmWavePropagationLossModel
    SpectrumPropagationLossModel <|-- ThreeGppSpectrumPropagationLossModel
```

Sources: [src/mmwave/model/mmwave-propagation-loss-model.h:54-103](), [src/mmwave/model/mmwave-propagation-loss-model.cc:53-276]()

## Channel Scenario Handling

The `MmWavePropagationLossModel` handles different channel scenarios as follows:

| Scenario | Description | Parameters (28 GHz) | Parameters (73 GHz) |
|----------|-------------|---------------------|---------------------|
| LOS      | Line of Sight | α = 61.4, β = 2, σ = 5.8 | α = 69.8, β = 2, σ = 5.8 |
| NLOS     | Non-Line of Sight | α = 72.0, β = 2.92, σ = 8.7 | α = 82.7, β = 2.69, σ = 7.7 |
| Outage   | Complete blockage | High loss (500 dB) | High loss (500 dB) |

The probability of each scenario depends on the distance between transmitter and receiver:
- Outage probability: P_Out = max(0, 1 - exp((-aOut × d) + bOut))
- LOS probability: P_LOS = (1 - P_Out) × exp(-aLos × d)
- NLOS probability: P_NLOS = 1 - P_Out - P_LOS

Where aOut = 0.0334, bOut = 5.2, and aLos = 0.0149.

Sources: [src/mmwave/model/mmwave-propagation-loss-model.cc:100-251]()

## 3GPP Channel Model

The ns3-mmwave module also supports the 3GPP channel model through the `ThreeGppSpectrumPropagationLossModel` class. This is a more sophisticated model that includes:

- Detailed path loss modeling
- Fast fading
- Spatial correlation
- Beamforming effects

This model requires special handling in the channel initialization:

```mermaid
graph TD
    A["MmWaveHelper::MmWaveChannelModelInitialization()"] -->|"if model type is ThreeGppSpectrumPropagationLossModel"| B["Create ThreeGppSpectrumPropagationLossModel"]
    B --> C["Set frequency attribute"]
    C --> D["Get or create ChannelConditionModel"]
    D --> E["Set ChannelConditionModel attribute"]
    E --> F["Add to MultiModelSpectrumChannel"]
```

Sources: [src/mmwave/helper/mmwave-helper.cc:394-425]()

## Configuring Channel Models

Channel models are configured using the `MmWaveHelper` class. Here are the key methods for configuring channel models:

1. `SetChannelConditionModelType(std::string type)`: Sets the type of channel condition model to use.
2. `SetPathlossModelType(std::string type)`: Sets the type of propagation loss model to use.
3. `SetChannelModelType(std::string type)`: Sets the type of spectrum propagation loss model to use.
4. `SetChannelModelAttribute(std::string name, const AttributeValue& value)`: Sets specific attributes for the channel model.

Example configuration code:

```cpp
// Create a MmWaveHelper instance
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();

// Configure channel models
mmwaveHelper->SetChannelConditionModelType("ns3::ThreeGppChannelConditionModel");
mmwaveHelper->SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel");
mmwaveHelper->SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");

// Set specific channel model attributes
mmwaveHelper->SetChannelModelAttribute("Frequency", DoubleValue(28e9));
mmwaveHelper->SetChannelModelAttribute("Scenario", StringValue("UMa"));
```

The default channel model configuration is defined in the `MmWaveHelper` constructor and `GetTypeId()` method:

```cpp
// Default channel model is ThreeGppUmaPropagationLossModel
.AddAttribute("PathlossModel",
              "The type of path-loss model to be used. "
              "The allowed values for this attributes are the type names "
              "of any class inheriting from ns3::PropagationLossModel.",
              StringValue("ns3::ThreeGppUmaPropagationLossModel"),
              MakeStringAccessor(&MmWaveHelper::SetPathlossModelType),
              MakeStringChecker())
// Default spectrum model is ThreeGppSpectrumPropagationLossModel
.AddAttribute("ChannelModel",
              "The type of MIMO channel model to be used. "
              "The allowed values for this attributes are the type names "
              "of any class inheriting from ns3::SpectrumPropagationLossModel.",
              StringValue("ns3::ThreeGppSpectrumPropagationLossModel"),
              MakeStringAccessor(&MmWaveHelper::SetChannelModelType),
              MakeStringChecker())
```

Sources: [src/mmwave/helper/mmwave-helper.cc:121-139](), [src/mmwave/helper/mmwave-helper.cc:531-572]()

## Channel Initialization Process

The channel models are initialized during the initialization of the MmWaveHelper class. The following diagram shows the initialization process:

```mermaid
sequenceDiagram
    participant App as Application
    participant MMH as MmWaveHelper
    participant MSC as MultiModelSpectrumChannel
    participant CCM as ChannelConditionModel
    participant PLM as PropagationLossModel
    participant SPLM as SpectrumPropagationLossModel
    
    App->>MMH: SetChannelConditionModelType()
    App->>MMH: SetPathlossModelType()
    App->>MMH: SetChannelModelType()
    App->>MMH: DoInitialize()
    MMH->>MMH: MmWaveChannelModelInitialization()
    
    loop For each component carrier
        MMH->>MSC: Create()
        
        opt If channel condition model type is set
            MMH->>CCM: Create()
        end
        
        opt If pathloss model type is set
            MMH->>PLM: Create()
            MMH->>PLM: SetAttributeFailSafe("Frequency", centerFrequency)
            
            opt If channel condition model exists
                MMH->>PLM: SetAttributeFailSafe("ChannelConditionModel", ccm)
            end
            
            MMH->>MSC: AddPropagationLossModel(plm)
        end
        
        opt If spectrum propagation loss model type is set
            alt If model is ThreeGppSpectrumPropagationLossModel
                MMH->>SPLM: Create()
                MMH->>SPLM: SetChannelModelAttribute("Frequency", centerFrequency)
                
                opt If channel condition model exists
                    MMH->>SPLM: SetChannelModelAttribute("ChannelConditionModel", ccm)
                end
                
                MMH->>MSC: AddPhasedArraySpectrumPropagationLossModel(splm)
            else
                MMH->>SPLM: Create()
                MMH->>SPLM: SetAttributeFailSafe("Frequency", centerFrequency)
                MMH->>MSC: AddSpectrumPropagationLossModel(splm)
            end
        end
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444]()

## Integration with Physical Layer

The channel models interact with the physical layer components, particularly the `MmWaveSpectrumPhy` class. Key interactions include:

1. The `MmWaveSpectrumPhy` class calls channel model methods to calculate received power and interference.
2. Signal propagation and reception are handled through the spectrum channel.
3. Beamforming is integrated with channel models to account for directional transmissions.

```mermaid
graph TB
    subgraph "Signal Flow"
        A["Transmitter\n(MmWaveEnbPhy/MmWaveUePhy)"]
        B["MmWaveSpectrumPhy\n(Tx side)"]
        C["MultiModelSpectrumChannel"]
        D["Channel Models"]
        E["MmWaveSpectrumPhy\n(Rx side)"]
        F["Receiver\n(MmWaveEnbPhy/MmWaveUePhy)"]
        
        A -->|"Generate signal"| B
        B -->|"StartTx()"| C
        C -->|"Calculate propagation\neffects"| D
        D -->|"Apply path loss,\nfading, etc."| E
        E -->|"StartRx()"| F
        F -->|"Process received\nsignal"| F
    end
```

Integration with beamforming:

```mermaid
graph TB
    subgraph "Beamforming Integration"
        A["MmWaveSpectrumPhy"]
        B["MmWaveBeamformingModel"]
        C["PhasedArrayModel"]
        D["ChannelModel\n(e.g., ThreeGppChannelModel)"]
        E["ThreeGppSpectrumPropagationLossModel"]
        
        A -->|"SetBeamformingModel()"| B
        A -->|"ConfigureBeamforming()"| B
        B -->|"Uses"| C
        B -->|"Uses"| D
        D -->|"Provides channel\nstate information"| E
        E -->|"Calculates received\npower with beamforming"| A
    end
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:227-240](), [src/mmwave/model/mmwave-spectrum-phy.cc:316-336]()

## Conclusion

The ns3-mmwave module provides a comprehensive framework for modeling mmWave channels with various levels of detail and complexity. The channel models capture the unique characteristics of mmWave propagation, including high path loss, sensitivity to blockage, and different behavior in LOS vs NLOS conditions.

The modular architecture allows researchers to choose the appropriate models for their specific scenarios or develop new models that integrate with the existing framework. The integration of channel models with the physical layer and beamforming capabilities enables realistic simulation of mmWave systems.

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/model/mmwave-propagation-loss-model.cc:53-276]()

---

