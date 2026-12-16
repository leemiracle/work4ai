<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · extra page Voltage Regulation Framework · fetched 2026-11-22 -->

# Voltage Regulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java](iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/HvdcLineImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/HvdcLineImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/RatioTapChangerImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationBuilderImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationBuilderImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java)
- [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java](iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java)
- [iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/HvdcLineVariantArrayTest.java](iidm/iidm-impl/src/test/java/com/powsybl/iidm/network/impl/HvdcLineVariantArrayTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractStaticVarCompensatorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/AbstractStaticVarCompensatorTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationCommon.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationCommon.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnBatteryTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnBatteryTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnGeneratorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnGeneratorTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnShuntCompensatorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnShuntCompensatorTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java)
- [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java](iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java)

</details>



## Purpose and scope

The voltage-regulation framework models a regulating function separately from the equipment that owns it. The public `VoltageRegulation` API exposes its mode, target, terminal, slope, deadband, and regulating status; IIDM implementations attach that regulation to equipment such as batteries, static var compensators (SVCs), shunts, and voltage-source converters. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-39]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:21-45]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:23-49]()

This page covers the API and implementation behavior visible in the supplied source: how regulation attributes are stored, how local and remote targets differ, how setters route updates, and how legacy generator and battery APIs are tested for compatibility. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-111]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-102]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-69]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-111]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:21-45]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:23-49]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-102]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-69]()

## API and ownership model

`VoltageRegulation` is the public regulation object. Its getters and setters cover `targetValue`, `targetDeadband`, `slope`, `terminal`, `mode`, and `regulating`; `getAttributes()` packages those values into a `VoltageRegulationAttributes` record. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-39]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-145]()

The interface documents `targetValue`, `targetDeadband`, `slope`, `mode`, and `regulating` as variant-dependent, while the regulating `terminal` is not variant-dependent. When the mode is reactive-power regulation, `targetValue` uses the load sign convention. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-39]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-99]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:103-135]()

The implementation uses `VoltageRegulationImpl`, which holds a `VoltageRegulationHolder<?>` reference, the holder class, a `Validable` context, and a network reference. The constructor creates per-variant arrays for the regulation attributes and stores the terminal separately. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-55]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:67-92]()

`createVoltageRegulation` returns `null` when no regulation attributes are supplied; otherwise it constructs a `VoltageRegulationImpl`. Equipment implementations shown here store that result in a `VoltageRegulationExt` field. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:59-65]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:35-45]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:31-49]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-145]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-111]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:21-58]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:23-50]()

## Regulation attributes and modes

The API presents a regulation mode as the interpretation of `targetValue`. For example, `VoltageRegulation` documents voltage regulation and reactive-power regulation, and identifies `VOLTAGE_PER_REACTIVE_POWER` as a mode for which slope represents λ in `U0 = U + λ*Q`. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:65-83]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:169-186]()

The supplied implementation references `RegulationMode.VOLTAGE` and `RegulationMode.REACTIVE_POWER` when deciding how equipment setpoints map to regulation targets. A mode may be undefined for a variant: `getMode()` can return `null` when no mode is defined for the current variant. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:34-36]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:103-120]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:166-178]()

The implementation initializes each variant slot to `NaN` for numeric attributes, `false` for `regulating`, and an undefined mode index. It then writes the supplied initial attributes into the current variant slot. This means creating a regulation object while other variants already exist does not implicitly activate regulation or copy its initial attributes into those other slots. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:94-111]()

When `regulating` is false, the public API says all `VoltageRegulation` attributes are ignored. The API also exposes update-key names for regulation creation/removal and individual attribute updates. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:122-156]()

| Attribute | Meaning and variant behavior |
|---|---|
| `targetValue` | Target for the selected mode; variant-dependent, and in reactive-power mode it uses the load sign convention. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-39]() |
| `targetDeadband` | Deadband used to avoid excessive updates of discrete controls; documented as relevant to `RatioTapChanger` and `ShuntCompensator`; variant-dependent. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-63]() |
| `slope` | Variant-dependent; the API documents its relationship to `VOLTAGE_PER_REACTIVE_POWER`. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:65-83]() |
| `terminal` | Terminal used for regulation; it may be local or remote, must be in the network, and is not variant-dependent. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:85-99]() |
| `mode` | Variant-dependent; may be `null` when undefined for the working variant. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:103-120]() |
| `regulating` | Variant-dependent enable state; when false, regulation attributes are ignored. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:122-135]() |

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-156]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:94-111]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:166-178]()

### Diagram: Public regulation concepts mapped to implementation entities

This diagram connects the domain terms used by callers to the concrete API and implementation symbols. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-145]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-55]()

```mermaid
flowchart LR
    caller["Network user"]
    api["VoltageRegulation"]
    holder["VoltageRegulationHolder"]
    impl["VoltageRegulationImpl"]
    target["targetValue"]
    mode["RegulationMode"]
    terminal["Terminal"]
    enabled["isRegulating"]
    variant["VariantManager current variant"]

    caller --> api
    api --> holder
    holder --> impl
    impl --> target
    impl --> mode
    impl --> terminal
    impl --> enabled
    variant --> impl
```

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:19-145]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:40-55]()

## Local and remote regulation targets

The regulation `terminal` identifies the point whose quantity is regulated. The API allows either a local or remote terminal, requires it to belong to the network, and states that it is not variant-dependent. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:85-99]()

A local regulation is represented by an unset regulation terminal in the tests for generators: `getRegulatingTerminal()` resolves to the equipment terminal, while `getVoltageRegulation().getTerminal()` is `null`. In this case, the legacy generator target voltage is the equivalent local target, and the regulation object's `targetValue` is `NaN`. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:105-151]()

For remote generator regulation, the test configures a remote terminal and a remote target voltage. It verifies that the regulating terminal and regulation terminal refer to the remote terminal, while the local voltage target remains separately readable as the equivalent local target. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:54-102]()

For a `VoltageSourceConverter`, `setPccTerminal` keeps the point-of-common-coupling terminal and regulation terminal aligned. Before changing the PCC terminal, it checks whether the new regulation terminal and target are valid; it then updates the PCC terminal and regulation state. The local converter terminal is represented as a `null` regulation terminal when voltage mode is active, while a remote PCC terminal becomes the regulation terminal. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:52-82]()

If a converter is assigned a remote PCC terminal while the regulation target value is undefined, the implementation validates before changing terminals. The supplied TCK test verifies that this failure leaves the previous local PCC/regulation-terminal arrangement intact. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:63-74]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java:100-138]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:85-99]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:52-82]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:54-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java:100-138]()

### Diagram: Local and remote target routing

The labels distinguish the equipment-local target fields from `VoltageRegulation.targetValue`, which is used when an applicable regulation mode and remote regulating terminal are present. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:54-102]()

```mermaid
flowchart TD
    setter["setVoltageSetpoint or setReactivePowerSetpoint"]
    check["hasRegulatingTerminal and matching RegulationMode?"]
    local["setLocalTargetV or setLocalTargetQ"]
    remote["VoltageRegulation.setTargetValue"]
    localterminal["Local equipment terminal"]
    remoteterminal["VoltageRegulation.terminal"]
    getter["getRegulatingTargetV or getRegulatingTargetQ"]

    setter --> check
    check -->|"No"| local
    check -->|"Yes"| remote
    local --> localterminal
    remote --> remoteterminal
    localterminal --> getter
    remoteterminal --> getter
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:54-102]()

## Target updates and validation flow

`VoltageRegulationImpl.setTargetValue` builds a proposed attribute set from the current attributes, validates it, then writes the value to the current variant. The implementation invalidates the network validation level when it changes the target. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:125-145]()

The common validation path calls `ValidationUtil.checkVoltageRegulation` with the equipment's `Validable` context, holder class, network validation level, and report node. It also rejects a change to the regulating terminal when multiple variants exist and the new terminal differs from the existing one. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:113-123]()

Equipment-local target setters also validate their local voltage/reactive-power target pair against the associated regulation and network validation context. The battery, SVC, and VSC implementations then update the current variant's local target and emit an update event; battery and SVC local-target setters also invalidate the network validation level in the shown paths. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:102-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:174-189]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:115-149]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:97-132]()

The regulation interface's update-key enum names events for creation, removal, mode, regulating state, terminal, slope, target value, and target deadband. Equipment setters shown in the supplied implementations use `notifyUpdate` for local-target attribute changes. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:148-167]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:107-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:133-149]()

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:113-145]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:148-167]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:102-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:174-189]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:115-149]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:97-132]()

## Equipment adapters and setpoint behavior

Equipment APIs retain their familiar setpoint accessors while mapping them to the regulation model. The exact mapping depends on the equipment, whether a regulation object exists, whether a regulating terminal is present, and which regulation mode is active. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]()

| Equipment implementation | Setpoint behavior visible in the supplied source |
|---|---|
| `VoltageSourceConverterImpl` | `setVoltageSetpoint` writes the regulation target only when a regulation exists, a regulating terminal exists, and the mode is `VOLTAGE`; otherwise it writes `localTargetV`. `setReactivePowerSetpoint` similarly routes to the regulation target in `REACTIVE_POWER` mode or to `localTargetQ`. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() |
| `StaticVarCompensatorImpl` | Voltage and reactive-power setpoints route to the regulation target when the regulation exists, a regulating terminal exists, and the corresponding mode is active; otherwise the local target is updated. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() |
| `VscConverterStationImpl` | Voltage setpoint routing follows the voltage-mode/terminal check. Reactive-power regulation negates the equipment setpoint before storing it because the station setpoint uses the generator sign convention while the regulation target uses the load sign convention. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]() |
| `BatteryImpl` | The shown legacy `setTargetQ` delegates to `setLocalTargetQ`; local Q and V are stored in arrays indexed by the working variant. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:174-194]() |
| `ShuntCompensatorImpl` | The supplied source shows a variant-dependent `localTargetV` and its validated setter; the regulation API documents the target deadband as pertinent to discrete regulation including shunt compensation. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java:29-57]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java:65-87]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-63]() |

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:174-194]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java:29-87]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-63]()

### Diagram: Equipment adapter call paths

This diagram maps equipment-facing setters to the fields and regulation operations they invoke. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]()

```mermaid
flowchart LR
    vsc["VoltageSourceConverterImpl"]
    svc["StaticVarCompensatorImpl"]
    station["VscConverterStationImpl"]
    battery["BatteryImpl"]
    regulation["VoltageRegulationImpl.setTargetValue"]
    localv["localTargetV"]
    localq["localTargetQ"]

    vsc --> regulation
    vsc --> localv
    vsc --> localq
    svc --> regulation
    svc --> localv
    svc --> localq
    station --> regulation
    station --> localv
    station --> localq
    battery --> localq
```

Sources: [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]()

## Variant behavior

Regulation attributes that the API marks variant-dependent are stored in arrays indexed by the current variant. `VoltageRegulationImpl` allocates arrays for target, deadband, slope, regulating state, and mode, while keeping the terminal as a single field. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-39]() [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:41-120]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:43-55]()

Equipment-local target fields are also variant-indexed in the shown implementations. For example, battery local targets and SVC local targets read and write at the network's current variant index. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:49-57]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:102-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:43-49]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:91-98]()

The TCK checks that removing a variant and then cloning another does not leak regulation values from the removed variant's array slot. It specifically sets regulation in one clone, removes it, and verifies that a later clone sourced from the initial variant is not regulating. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java:39-56]()

The implementation prevents changing the regulating terminal when multiple variants exist, unless the terminal remains the same. This follows from terminal being shared rather than variant-indexed. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:43-55]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:113-123]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-120]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:43-55]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:94-123]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:49-57]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:43-49]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/AbstractVoltageRegulationOnVoltageSourceConverterTest.java:39-56]()

## Backward compatibility with legacy setters

The compatibility tests exercise deprecated generator-adder setters such as `setVoltageRegulatorOn`, `setRegulatingTerminal`, `setTargetV`, and `setTargetQ`. The tests verify that these legacy calls yield the expected regulation state and target semantics after the generator is added. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:27-52]()

For a remote generator voltage target, the test checks that the remote value is exposed through `getTargetV`, `getRegulatingTargetV`, and `VoltageRegulation.getTargetValue`, while the separate local target remains available through `getLocalTargetV` and `getEquivalentLocalTargetV`. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:54-102]()

For local generator regulation, the test checks that the equipment terminal is returned by `getRegulatingTerminal`, the regulation object's terminal is `null`, and the regulation target value is `NaN`; the local target remains visible through the legacy target getters. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:104-151]()

The battery compatibility test verifies that the deprecated adder `setTargetQ` configures a local reactive-power target and does not, by itself, create an active regulation object. It also verifies that the battery is not regulating and that its local and regulating Q getters return the configured target. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-69]()

A second battery test combines deprecated `setTargetQ` with `setLocalTargetQ` and verifies that the newer local-target setter's value is observed. The battery implementation's legacy `setTargetQ` method delegates directly to `setLocalTargetQ`, and the compatibility test checks that the resulting network update event is for `localTargetQ`. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:71-112]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:114-133]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]()

The supplied source set includes SVC and shunt implementations that expose regulation-aware setpoint behavior, but it does not include corresponding backward-compatibility tests or the full legacy setter definitions for those classes. Claims about their precise legacy-adder conversion behavior are therefore not made here. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-178]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java:23-57]()

### Diagram: Legacy generator and battery APIs mapped to current regulation fields

The tests establish these compatibility mappings by creating equipment through legacy adder setters and asserting the resulting regulation or local-target values. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-112]()

```mermaid
flowchart LR
    legacyGenerator["GeneratorAdder.setVoltageRegulatorOn"]
    legacyTerminal["GeneratorAdder.setRegulatingTerminal"]
    legacyVoltage["GeneratorAdder.setTargetV"]
    legacyQ["GeneratorAdder.setTargetQ"]
    generator["Generator"]
    regulation["VoltageRegulation"]
    localTarget["localTargetV and localTargetQ"]
    batteryLegacy["BatteryAdder.setTargetQ"]
    battery["Battery"]
    batteryLocal["Battery.localTargetQ"]

    legacyGenerator --> generator
    legacyTerminal --> regulation
    legacyVoltage --> regulation
    legacyVoltage --> localTarget
    legacyQ --> localTarget
    generator --> regulation
    generator --> localTarget
    batteryLegacy --> battery
    battery --> batteryLocal
```

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-112]()

Sources: [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:27-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:27-133]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-178]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/ShuntCompensatorImpl.java:23-57]()

## Practical reading guide

When tracing a setpoint in this framework, start at the equipment method—such as `setVoltageSetpoint`, `setReactivePowerSetpoint`, `setLocalTargetV`, or `setLocalTargetQ`—and check its mode and terminal conditions to determine whether it updates the local target or `VoltageRegulation.targetValue`. [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]()

Then inspect the working variant: regulation targets and modes, as well as several equipment-local targets, are variant-dependent. The regulation terminal is not variant-dependent, and changing it across multiple variants is guarded by validation. [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-120]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:113-123]()

For compatibility investigations, the generator and battery TCK tests provide executable expectations for legacy setter behavior, including remote versus local generator targets and battery `setTargetQ` delegation to the local reactive-power target. [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-133]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/BatteryImpl.java:91-121]()

Sources: [iidm/iidm-api/src/main/java/com/powsybl/iidm/network/regulation/VoltageRegulation.java:22-120]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageRegulationImpl.java:113-123]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VoltageSourceConverterImpl.java:108-135]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/StaticVarCompensatorImpl.java:101-163]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:72-85]() [iidm/iidm-impl/src/main/java/com/powsybl/iidm/network/impl/VscConverterStationImpl.java:139-148]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnGeneratorTest.java:30-151]() [iidm/iidm-tck/src/test/java/com/powsybl/iidm/network/tck/voltage/regulation/backward/compatibility/AbstractVoltageRegulationBackwardCompatibilityOnBatteryTest.java:30-133]()

---

