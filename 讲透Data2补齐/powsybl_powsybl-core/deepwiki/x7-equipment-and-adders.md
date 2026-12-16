<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Equipment and Adders · fetched 2026-11-22 -->

# Equipment and Adders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulationHolder.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulationHolder.java)
- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/util/NetworkReports.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/util/NetworkReports.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorAdderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorAdderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationBuilderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationBuilderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationAdderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationAdderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupImpl.java)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/GeneratorSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/GeneratorSerDe.java)
- [iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/VscConverterStationSerDe.java](iidm/iidm-serde/src/main/java/com/powsybl/iidm/serde/VscConverterStationSerDe.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBatteryTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBatteryTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBusTerminalTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBusTerminalTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractTieLineTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractTieLineTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractGeneratorStartupTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractGeneratorStartupTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationCommon.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationCommon.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java)

</details>



## Purpose and scope

This page describes the equipment-addition and validation patterns evidenced in the supplied IIDM sources. It focuses on `GeneratorAdderImpl` and `GeneratorImpl`, uses shunt, battery, and ratio tap changer tests to show public contracts, and summarizes validation behavior where the relevant checks are visible. The supplied excerpts do not include the implementations of battery, static var compensator, converter, or reactive-limit adders; those are therefore covered only where the available tests or visible code support a statement. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:19-45](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-46](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-83](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-134]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:19-45](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-46](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-83](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-134]()

## Equipment construction and lifecycle

The generator adder illustrates the general lifecycle visible in the supplied implementation: adder setters collect requested attributes; `add()` validates them, creates the concrete implementation, attaches its terminal to the voltage-level topology, indexes the equipment, and notifies listeners. The constructor then initializes the generator’s stored attributes and variant-dependent target values. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:19-45](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-188](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-72]()

**Adder-to-equipment lifecycle: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
    Caller["Caller configures equipment"]
    Adder["GeneratorAdderImpl"]
    Validate["ValidationUtil checks"]
    Build["new GeneratorImpl(...)"]
    Terminal["checkAndGetTerminal()"]
    Attach["voltageLevel.getTopologyModel().attach(...)"]
    Index["network.getIndex().checkAndAdd(...)"]
    Notify["network.getListeners().notifyCreation(...)"]
    Result["Generator returned"]

    Caller --> Adder
    Adder --> Validate
    Validate --> Build
    Adder --> Terminal
    Build --> Attach
    Terminal --> Attach
    Attach --> Index
    Index --> Notify
    Notify --> Result
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-188]()

The ordering matters: validation precedes construction and network registration. For the generator path, the returned `GeneratorImpl` is not attached to the topology or inserted into the network index until after the adder’s checks and constructor call. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:144-188]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:144-188]()

## Generator

### Adder inputs and checks

`GeneratorAdderImpl` stores generation and regulation inputs, including `energySource`, `minP`, `maxP`, `targetP`, `localTargetQ`, `targetV`, `localTargetV`, `ratedS`, and `isCondenser`. Its setters generally record values for later processing; for example, `setTargetQ` delegates to `setLocalTargetQ`, and `setTargetV` can also receive an equivalent local target voltage. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:19-43](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:85-120]()

At `add()`, the adder checks the unique ID and terminal, validates the energy source, active-power bounds, regulating terminal, active-power setpoint and range, and rated apparent power. It also validates local target Q/V together with the supplied voltage-regulation attributes. The active-power setpoint check receives the network’s minimum validation level and report node, and its returned level is passed to `setValidationLevelIfGreaterThan`. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-175]()

### Construction and state

`GeneratorImpl` implements both `Generator` and `ReactiveLimitsOwner`. It stores the energy source, active-power limits, rated apparent power, reactive-limit holder, voltage-regulation object, and a condenser flag. Its constructor creates a voltage-regulation object through `VoltageRegulationImpl.createVoltageRegulation(...)`, initializes a reactive-limit holder with `MinMaxReactiveLimitsImpl(-Double.MAX_VALUE, Double.MAX_VALUE)`, and initializes `targetP`, `localTargetQ`, and `localTargetV` arrays to the network’s current variant-array size. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-46](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:48-72]()

`setMinP` and `setMaxP` validate the proposed value and the combined active-power limits before updating the field and notifying listeners. `setTargetP` checks the setpoint and whether it is within the active-power range, writes the value at the working variant index, invalidates the network validation level, and reports the update with the variant ID. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:93-120](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:157-174]()

### Generator data flow: code entity map

```mermaid
flowchart TB
    Inputs["GeneratorAdderImpl fields"]
    Legacy["targetV / voltageRegulatorOn / regulatingTerminal"]
    Regulation["VoltageRegulationAttributes"]
    Checks["ValidationUtil checks in add()"]
    Impl["GeneratorImpl"]
    Variant["targetP / localTargetQ / localTargetV arrays"]
    Limits["ReactiveLimitsHolderImpl"]
    Topology["Topology attach and network index"]
    Updates["GeneratorImpl setters / notifyUpdate"]

    Inputs --> Checks
    Legacy --> Regulation
    Regulation --> Checks
    Checks --> Impl
    Impl --> Variant
    Impl --> Limits
    Impl --> Topology
    Updates --> Variant
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:19-43](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-188](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-72](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:93-120](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:157-174]()

### Regulation compatibility during addition

The adder supports both regulation attributes and legacy generator setters. If no `voltageRegulationAttributes` are present but the legacy `voltageRegulatorOn` value is specified, `add()` calls `createGeneratorVoltageRegulationBackwardCompatibility(...)` to create regulation from the legacy targets and terminal. Otherwise, if a legacy target voltage exists but no local target voltage was supplied, it copies the target voltage into the local target. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:156-167]()

When the generator’s legacy `setVoltageRegulatorOn` method is called after construction, `GeneratorImpl` updates the existing regulation object if available; otherwise, it creates voltage regulation with `RegulationMode.VOLTAGE` and the requested regulating state. The legacy regulating-terminal setter validates the terminal before applying it to the regulation object, or creates a non-regulating voltage-mode regulation object if none exists. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:123-155]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:156-167](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:123-155]()

## Validation model

`ValidationUtil` centralizes validation behavior. Its visible error-handling helpers support throwing a `ValidationException`, logging an error and reporting an identifier, or ignoring the issue, depending on the selected `ActionOnError`. Validation-level-based overloads resolve the action from a `ValidationLevel`; the visible `checkActivePowerSetpoint` overload delegates using that policy. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:34-38](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:96-119](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:137-139]()

Generator tests exercise key add-time failures: missing or invalid `minP`/`maxP`, inconsistent active-power limits, an out-of-range target, and undefined voltage-regulation mode. The tests also demonstrate that some setpoint range issues are associated with report-node output, rather than being described solely as a construction failure. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java:105-117](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java:137-161]()

A network can be configured with `ValidationLevel.EQUIPMENT`; the generator adder defaults an unspecified legacy voltage-regulator flag to `false` at that level. In the cited test, the resulting generator is not regulating and the network validation level is `STEADY_STATE_HYPOTHESIS`. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-143](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java:119-135]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:34-38](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:96-119](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/ValidationUtil.java:137-139](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:139-143](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractGeneratorTest.java:105-161]()

## Reactive limits

The visible generator implementation establishes a default reactive-limits holder at construction, initialized with minimum and maximum values of `-Double.MAX_VALUE` and `Double.MAX_VALUE`. The supplied excerpt does not show the implementation of reactive-limit replacement or the concrete reactive capability-curve API, so those behaviors are not specified here. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-46](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:48-61]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:19-46](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:48-61]()

## Shunt compensators

The supplied shunt test shows the public adder pattern for a shunt compensator: configure its section count and regulation target, add a linear or nonlinear model through the adder, then call `add()` to create the equipment. For a linear model with `BPerSection = 5.0`, `GPerSection = 4.0`, and six sections, the test expects total `B = 30.0` and `G = 24.0`. It also checks a regulating terminal, voltage regulation mode, target voltage, and deadband. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-85]()

The same test exercises validation of section counts: negative counts and counts above the configured maximum are rejected. It also checks that model values can be changed after creation, and that an incorrect model type passed to `getModel(...)` raises `ValidationException`. These are tested contracts; the supplied files do not include the shunt implementation that performs the checks. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:90-161]()

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-85](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:90-161]()

## Batteries and observability

The available battery-related tests show that a `Battery` is an `Injection` that can carry an `InjectionObservability` extension. The extension adder can set observability and P/Q/V quality data, including standard deviations and redundant flags; the test also covers creating the extension without quality values and setting quality afterward. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:27-86](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:88-124]()

A separate generator-extension adder demonstrates the extension lifecycle for `GeneratorStartup`: its `createExtension` method validates outage rates and planned active power against the generator’s active-power limits before constructing the extension. The corresponding tests exercise those invalid-rate and out-of-range cases. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java:20-43](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractGeneratorStartupTest.java:55-96]()

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:27-124](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java:20-43](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractGeneratorStartupTest.java:55-96]()

## Converter equipment

The supplied material identifies `VscConverterStationImpl` and `VscConverterStationAdderImpl` as implementation files, but does not provide their contents. Consequently, this page cannot detail their adder fields, validation checks, or construction sequence from the available excerpts. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationAdderImpl.java:1-1]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationAdderImpl.java:1-1]()

## Tap changers and voltage regulation

`RatioTapChanger` is a tap changer associated with a transformer and implements `VoltageRegulationHolder<RatioTapChanger>`. Its API documents voltage and reactive-power regulation modes. The older methods—including `getRegulationMode`, `setRegulationMode`, `getRegulationValue`, `setRegulationValue`, `getTargetV`, and `setTargetV`—are deprecated in favor of methods on `VoltageRegulation`. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:14-24](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:26-84]()

The interface’s default `isRegulatingWithMode` checks that a regulation object exists, that it is regulating, and that its mode matches the requested mode. `isWithMode` checks only that the regulation object exists and its mode matches. `setLocalTargetQ` is unsupported for this tap changer interface. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:91-126]()

The ratio-tap-changer tests show the adder usage contract: regulation can be added with a mode, remote terminal, target value, and deadband before adding the tap changer. They also check that a missing regulation is permitted and leaves the tap changer non-regulating, and that a voltage target without a terminal is rejected in the tested case. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-148](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:118-134]()

**Ratio tap changer: public API mapped to regulation entities**

```mermaid
flowchart LR
    User["Transformer tap changer configuration"]
    Adder["RatioTapChangerAdder"]
    RegulationAdder["VoltageRegulationAdder"]
    Mode["RegulationMode"]
    Terminal["Regulating Terminal"]
    Target["Target value and deadband"]
    Holder["RatioTapChanger implements VoltageRegulationHolder"]
    Legacy["Deprecated regulation setters"]
    NewApi["VoltageRegulation methods"]

    User --> Adder
    Adder --> RegulationAdder
    RegulationAdder --> Mode
    RegulationAdder --> Terminal
    RegulationAdder --> Target
    Adder --> Holder
    Legacy --> NewApi
```

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:14-24](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:26-84](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:91-126](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:118-148]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:14-24](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:26-84](); [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/RatioTapChanger.java:91-126](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-148]()

## Validation and test coverage by equipment area

| Area | Visible contract or behavior | Evidence |
|---|---|---|
| Generator | Add-time checks cover energy source, P limits, regulating terminal, target P, rated S, and local Q/V targets. | [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:144-175]() |
| Generator | P-limit setters validate both the changed bound and the pair of bounds. | [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:93-120]() |
| Shunt compensator | Section count is bounded; model values and regulation targets are exercised by the TCK. | [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-85](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:98-161]() |
| Ratio tap changer | Regulation can be absent; a voltage regulation example uses a remote terminal, target, and deadband. | [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-134]() |
| Generator extension | Startup rates and planned active power are validated during extension creation. | [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java:36-43]() |
| Battery extension | Injection observability can be added with or without quality data. | [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:27-55](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:88-105]() |

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorAdderImpl.java:144-175](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/GeneratorImpl.java:93-120](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:55-85](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractShuntCompensatorTest.java:98-161](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnRatioTapChangerTest.java:103-134](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/extensions/GeneratorStartupAdderImpl.java:36-43](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:27-55](); [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/extensions/AbstractInjectionObservabilityTest.java:88-105]()

## Implementation details not established by the supplied excerpts

The supplied excerpts do not show the source bodies for battery, static var compensator, converter, or reactive-limit adders, nor the full tap-changer implementation. Their detailed construction and validation behavior cannot be inferred from filenames alone. For those classes, consult the corresponding implementation and TCK sources in the repository; the available battery, converter, shunt, and tap-changer references above are limited to the behaviors directly visible in the supplied tests and API excerpts. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBatteryTest.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorAdderImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java:1-1]()

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractBatteryTest.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorAdderImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:1-1](); [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java:1-1]()

---

