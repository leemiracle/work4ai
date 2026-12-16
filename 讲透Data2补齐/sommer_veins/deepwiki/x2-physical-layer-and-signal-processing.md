<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · extra page Physical Layer and Signal Processing · fetched 2026-11-22 -->

# Physical Layer and Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/AnalogueModel.h](src/veins/base/phyLayer/AnalogueModel.h)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/base/toolbox/Signal.cc](src/veins/base/toolbox/Signal.cc)
- [src/veins/base/toolbox/Signal.h](src/veins/base/toolbox/Signal.h)
- [src/veins/base/toolbox/SignalUtils.cc](src/veins/base/toolbox/SignalUtils.cc)
- [src/veins/base/toolbox/SignalUtils.h](src/veins/base/toolbox/SignalUtils.h)
- [src/veins/base/toolbox/Spectrum.cc](src/veins/base/toolbox/Spectrum.cc)
- [src/veins/base/toolbox/Spectrum.h](src/veins/base/toolbox/Spectrum.h)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](src/veins/modules/analogueModel/BreakpointPathlossModel.cc)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.h](src/veins/modules/analogueModel/BreakpointPathlossModel.h)
- [src/veins/modules/analogueModel/NakagamiFading.cc](src/veins/modules/analogueModel/NakagamiFading.cc)
- [src/veins/modules/analogueModel/NakagamiFading.h](src/veins/modules/analogueModel/NakagamiFading.h)
- [src/veins/modules/analogueModel/PERModel.cc](src/veins/modules/analogueModel/PERModel.cc)
- [src/veins/modules/analogueModel/PERModel.h](src/veins/modules/analogueModel/PERModel.h)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc](src/veins/modules/analogueModel/SimpleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.h](src/veins/modules/analogueModel/SimpleObstacleShadowing.h)
- [src/veins/modules/analogueModel/SimplePathlossModel.cc](src/veins/modules/analogueModel/SimplePathlossModel.cc)
- [src/veins/modules/analogueModel/SimplePathlossModel.h](src/veins/modules/analogueModel/SimplePathlossModel.h)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](src/veins/modules/analogueModel/TwoRayInterferenceModel.cc)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.h](src/veins/modules/analogueModel/TwoRayInterferenceModel.h)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc](src/veins/modules/analogueModel/VehicleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.h](src/veins/modules/analogueModel/VehicleObstacleShadowing.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)
- [subprojects/veins_catch/src/SignalRepresentation.cc](subprojects/veins_catch/src/SignalRepresentation.cc)

</details>



This document covers the signal representation, processing pipeline, and signal modeling components of the Veins physical layer. It focuses on how radio signals are represented, modified through analogue models, and processed for reception decisions. For information about the IEEE 802.11p MAC layer implementation, see [3.2.1](#3.2.1).

## Signal Representation System

Veins uses a sophisticated signal representation system based on frequency-domain modeling. The core components are the `Signal` and `Spectrum` classes that together provide a flexible framework for representing radio signals across multiple frequencies.

### Signal and Spectrum Architecture

```mermaid
graph TB
    subgraph "Signal Representation"
        Spectrum["Spectrum<br/>Frequency Domain Definition"]
        Signal["Signal<br/>Power vs Frequency + Timing"]
        Values["values: vector&lt;double&gt;<br/>Power levels in mW"]
        
        Spectrum --> Signal
        Signal --> Values
        
        Signal --> DataRange["Data Frequency Range<br/>dataOffset, numDataValues"]
        Signal --> CenterFreq["Center Frequency<br/>centerFrequencyIndex"]
        Signal --> Timing["Timing Information<br/>sendingStart, duration, propagationDelay"]
        Signal --> POA["Position/Orientation/Antenna<br/>senderPoa, receiverPoa"]
    end
    
    subgraph "Signal Operations"
        ArithOps["Arithmetic Operations<br/>+, -, *, /"]
        Comparison["Threshold Comparisons<br/>greaterAtCenterFrequency()"]
        DataAccess["Data Access<br/>at(), atFrequency(), dataAt()"]
    end
    
    Signal --> ArithOps
    Signal --> Comparison  
    Signal --> DataAccess
```

The `Spectrum` class defines a set of frequencies and uses a singleton pattern to ensure frequency definitions are shared efficiently. The `Signal` class stores power levels (in milliwatts) for each frequency defined in its associated spectrum.

Sources: [src/veins/base/toolbox/Signal.h:44-518](), [src/veins/base/toolbox/Spectrum.h:38-62](), [src/veins/base/toolbox/Signal.cc:29-532]()

### Signal Processing Pipeline

```mermaid
graph TB
    MacPkt["MAC Packet<br/>from MAC layer"] --> CreateAirFrame["createAirFrame()<br/>PhyLayer80211p"]
    CreateAirFrame --> AttachSignal["attachSignal()<br/>Create Signal object"]
    
    AttachSignal --> InitSignal["Initialize Signal<br/>- Set spectrum frequencies<br/>- Set power levels<br/>- Set timing information"]
    
    InitSignal --> SendToChannel["Send AirFrame<br/>to channel"]
    
    SendToChannel --> ReceiveStart["AirFrame reception<br/>handleAirFrameStartReceive()"]
    
    ReceiveStart --> FilterSignal["filterSignal()<br/>BasePhyLayer"]
    
    subgraph "Signal Filtering Pipeline"
        AntennaGain["Apply Antenna Gains<br/>sender + receiver"]
        AnalogueModels["Apply AnalogueModels<br/>- Path loss<br/>- Fading<br/>- Obstacles<br/>- Interference"]
        Thresholding["Lazy Thresholding Models<br/>applied on-demand"]
        
        AntennaGain --> AnalogueModels
        AnalogueModels --> Thresholding
    end
    
    FilterSignal --> AntennaGain
    Thresholding --> ProcessSignal["processSignal()<br/>Decider80211p"]
    
    ProcessSignal --> CheckSignal["checkIfSignalOk()<br/>SINR calculation"]
    CheckSignal --> DecisionResult["DeciderResult80211<br/>success/failure + metrics"]
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:644-679](), [src/veins/modules/phy/PhyLayer80211p.cc:318-336](), [src/veins/modules/phy/Decider80211p.cc:42-94]()

## Analogue Models System

The analogue models system provides a modular framework for applying various physical phenomena to radio signals. Models implement the `AnalogueModel` interface and modify signals through the `filterSignal()` method.

### Analogue Model Architecture

```mermaid
graph TB
    subgraph "AnalogueModel Interface"
        BaseAnalogueModel["AnalogueModel<br/>base class"]
        FilterSignal["filterSignal(Signal* signal)<br/>pure virtual method"]
        NeverIncreases["neverIncreasesPower()<br/>optimization hint"]
        
        BaseAnalogueModel --> FilterSignal
        BaseAnalogueModel --> NeverIncreases
    end
    
    subgraph "Path Loss Models"
        SimplePathloss["SimplePathlossModel<br/>Free space path loss"]
        BreakpointPathloss["BreakpointPathlossModel<br/>Two-slope path loss"]
        
        SimplePathloss --> BaseAnalogueModel
        BreakpointPathloss --> BaseAnalogueModel
    end
    
    subgraph "Fading Models"
        NakagamiFading["NakagamiFading<br/>Nakagami-m fading"]
        TwoRayModel["TwoRayInterferenceModel<br/>Ground reflection"]
        
        NakagamiFading --> BaseAnalogueModel
        TwoRayModel --> BaseAnalogueModel
    end
    
    subgraph "Shadowing Models"
        ObstacleShadow["SimpleObstacleShadowing<br/>Building obstruction"]
        VehicleShadow["VehicleObstacleShadowing<br/>Vehicle obstruction"]
        
        ObstacleShadow --> BaseAnalogueModel
        VehicleShadow --> BaseAnalogueModel
    end
    
    subgraph "Error Models"
        PERModel["PERModel<br/>Packet error rate"]
        
        PERModel --> BaseAnalogueModel
    end
```

Sources: [src/veins/base/phyLayer/AnalogueModel.h:50-84](), [src/veins/modules/phy/PhyLayer80211p.cc:69-95]()

### Model Application Strategies

Veins supports two strategies for applying analogue models:

1. **Immediate Application**: Models in `analogueModels` list are applied immediately during signal filtering
2. **Lazy Thresholding**: Models in `analogueModelsThresholding` list are applied on-demand for optimization

```mermaid
graph LR
    Signal["Signal Object"] --> ImmediateModels["Immediate Models<br/>analogueModels list"]
    
    ImmediateModels --> ProcessedSignal["Processed Signal"]
    
    ProcessedSignal --> LazyModels["Lazy Models<br/>analogueModelsThresholding"]
    
    LazyModels --> ThresholdCheck{"Threshold Check<br/>greaterAtCenterFrequency()"}
    
    ThresholdCheck -->|"Below threshold"| EarlyExit["Early Exit<br/>No further processing"]
    ThresholdCheck -->|"Above threshold"| ApplyNext["Apply Next Model"]
    
    ApplyNext --> ThresholdCheck
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:671-678](), [src/veins/base/toolbox/Signal.cc:180-210]()

## Path Loss Models

Path loss models simulate the attenuation of radio signals due to distance and environmental factors.

### Simple Path Loss Model

The `SimplePathlossModel` implements free-space path loss with frequency-dependent attenuation:

**Formula**: `attenuation = (wavelength² × distanceFactor) / (16π²)`

Where `distanceFactor = distance^(-pathLossAlpha/2)`

Sources: [src/veins/modules/analogueModel/SimplePathlossModel.cc:33-58]()

### Breakpoint Path Loss Model

The `BreakpointPathlossModel` uses different path loss exponents before and after a breakpoint distance:

- **Close range**: `L = L01 + 10 × α1 × log10(d)`  
- **Far range**: `L = L02 + 10 × α2 × log10(d)`

Sources: [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](), [src/veins/modules/phy/PhyLayer80211p.cc:97-150]()

## Fading and Interference Models

### Nakagami Fading

The `NakagamiFading` model simulates multipath fading using the Nakagami-m distribution:

```cpp
// Distance-dependent m parameter
m = (distance < 80m) ? 1.5 : 0.75;

// Gamma distribution sampling
double receivedPower = gamma_d(m, transmittedPower / m);
```

Sources: [src/veins/modules/analogueModel/NakagamiFading.cc:31-67]()

### Two-Ray Interference Model

The `TwoRayInterferenceModel` accounts for ground reflection effects using the two-ray propagation model with configurable dielectric constants.

Sources: [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](), [src/veins/modules/phy/PhyLayer80211p.cc:152-159]()

## Obstacle and Vehicle Shadowing

### Building Obstruction

The `SimpleObstacleShadowing` model calculates signal attenuation when buildings block the line-of-sight path between transmitter and receiver.

Sources: [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc:29-60]()

### Vehicle Obstruction  

The `VehicleObstacleShadowing` model simulates signal blocking by other vehicles, using the vehicle positions from `VehicleObstacleControl`.

Sources: [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc:27-61]()

## Signal Processing and SINR Calculation

### Decider80211p Processing

The `Decider80211p` class handles signal reception decisions using SINR-based packet error rate calculations:

```mermaid
graph TB
    NewSignal["processNewSignal()<br/>AirFrame received"] --> PowerCheck{"Signal power ><br/>minPowerLevel?"}
    
    PowerCheck -->|"No"| MarkUndetected["Mark as undetected<br/>setUnderMinPowerLevel(true)"]
    PowerCheck -->|"Yes"| SyncCheck{"Already synced<br/>to another frame?"}
    
    SyncCheck -->|"Yes"| TreatAsInterference["Treat as interference"]
    SyncCheck -->|"No"| SyncToSignal["Sync to this signal<br/>currentSignal.first = frame"]
    
    SyncToSignal --> ProcessEnd["processSignalEnd()<br/>at reception end"]
    
    ProcessEnd --> CheckSignalOk["checkIfSignalOk()<br/>SINR calculation"]
    
    subgraph "SINR Calculation"
        GetInterference["getMinSINR()<br/>SignalUtils"]
        CalcSINR["SINR = signal / (interference + noise)"]
        PacketOk["packetOk()<br/>Error rate calculation"]
        
        GetInterference --> CalcSINR
        CalcSINR --> PacketOk
    end
    
    CheckSignalOk --> GetInterference
    PacketOk --> Result["DeciderResult80211<br/>success/failure + metrics"]
```

Sources: [src/veins/modules/phy/Decider80211p.cc:42-94](), [src/veins/modules/phy/Decider80211p.cc:272-364](), [src/veins/modules/phy/Decider80211p.cc:107-171]()

### SINR Calculation Details

The `SignalUtils::getMinSINR()` function computes the minimum Signal-to-Interference-plus-Noise Ratio across the data frequency range:

1. Apply all analogue models to signal and interfering frames
2. Calculate maximum interference power during signal reception period
3. Compute SINR for each frequency bin: `SINR = signal_power / (interference_power + noise_floor)`
4. Return minimum SINR across all data frequencies

Sources: [src/veins/base/toolbox/SignalUtils.cc:137-159](), [src/veins/base/toolbox/SignalUtils.cc:42-83]()

### Packet Error Rate Calculation

The `packetOk()` method uses NIST error rate models to determine packet reception success based on SINR values:

```cpp
// Header success probability
double headerSuccess = NistErrorRate::getChunkSuccessRate(
    PHY_HDR_BITRATE, BANDWIDTH_11P, sinrMin, PHY_HDR_PLCPSIGNAL_LENGTH);

// Payload success probability  
double payloadSuccess = NistErrorRate::getChunkSuccessRate(
    bitrate, BANDWIDTH_11P, sinrMin, payloadLength);
```

Sources: [src/veins/modules/phy/Decider80211p.cc:173-250]()

## Configuration and Initialization

### XML Configuration

Analogue models and deciders are configured through XML specifications in NED files:

```xml
<AnalogueModel type="SimplePathlossModel">
    <Parameter name="alpha" type="double" value="2.0"/>
</AnalogueModel>

<Decider type="Decider80211p">
    <Parameter name="centerFrequency" type="double" value="5.89e9"/>
</Decider>
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:143-179](), [src/veins/base/phyLayer/BasePhyLayer.cc:327-372]()

### PhyLayer80211p Initialization

The IEEE 802.11p physical layer creates frequency mappings and initializes the spectrum for 802.11p channels:

```cpp
// Create frequency mappings for 802.11p channels
Spectrum::Frequencies freqs;
for (auto& channel : IEEE80211ChannelFrequencies) {
    freqs.push_back(channel.second - 5e6);  // Lower guard band
    freqs.push_back(channel.second);        // Center frequency  
    freqs.push_back(channel.second + 5e6);  // Upper guard band
}
overallSpectrum = Spectrum(freqs);
```

Sources: [src/veins/modules/phy/PhyLayer80211p.cc:49-67]()

---

