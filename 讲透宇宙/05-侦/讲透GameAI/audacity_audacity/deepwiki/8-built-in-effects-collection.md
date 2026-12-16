<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 8 Built-in Effects Collection · fetched 2026-11-12 -->

# Built-in Effects Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-components/SettingsVisitor.h
- src/appshell/qml/Audacity/AppShell/AlphaWelcomePopup.qml
- src/effects/builtin/CMakeLists.txt
- src/effects/builtin/builtineffectsmodule.cpp
- src/effects/builtin/builtineffectsmodule.h
- src/effects/builtin_collection/CMakeLists.txt
- src/effects/builtin_collection/dynamics/compressor/compressorsettingmodel.cpp
- src/effects/builtin_collection/dynamics/limiter/limitersettingmodel.cpp
- src/effects/builtin_collection/internal/builtincollectionloader.cpp
- src/effects/builtin_collection/reverb/reverbviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/SlidingStretchCard.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchPitchControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchTempoControls.qml
- src/effects/builtin_collection/slidingstretch/SlidingStretchView.qml
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchsettingmodel.h
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.cpp
- src/effects/builtin_collection/slidingstretch/slidingstretchviewmodel.h
- src/effects/effects_base/CMakeLists.txt
- src/effects/effects_base/effecterrors.h
- src/effects/effects_base/effectsmodule.cpp
- src/effects/effects_base/effectsmodule.h
- src/effects/effects_base/effectstypes.h
- src/effects/effects_base/ieffectexecutionscenario.h
- src/effects/effects_base/ieffectsprovider.h
- src/effects/effects_base/internal/effectexecutionscenario.cpp
- src/effects/effects_base/internal/effectexecutionscenario.h
- src/effects/effects_base/internal/effectsprovider.cpp
- src/effects/effects_base/internal/effectsprovider.h
- src/effects/lv2/CMakeLists.txt
- src/effects/nyquist/nyquistprompt/nyquistpromptviewmodel.h
- src/playback/CMakeLists.txt

</details>



This page provides an overview of Audacity's built-in effects located in the `src/effects/builtin_collection/` directory. It highlights the architecture of these effects, including their QML-based user interfaces, C++ view models, and their integration with the `effects_base` framework. The built-in effects span a variety of audio processing tasks, from simple amplification and normalization to advanced equalization and noise reduction.

For detailed architectural patterns of effect UI rendering, see the [Effect UI Architecture](#8.1) child page. For comprehensive details on individual built-in effect implementations, including their C++ classes and QML views, see the [Built-in Effect Implementations](#8.2) child page.

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()

## Overview of the Built-in Effects Structure

The built-in effects in Audacity use a Model-View-ViewModel (MVVM) design pattern, applying Qt/QML for user interfaces and C++ for core processing and view models. Each effect generally comprises three key components:

1. **Effect Class (C++)**: Encapsulates audio processing logic and parameters. Commonly inherits from `Effect`. Example: `AmplifyEffect` [src/effects/builtin_collection/amplify/amplifyeffect.h]().

2. **ViewModel Class (C++)**: Acts as a bridge between the UI and the effect class, exposing properties and methods accessible to QML. Example: `AmplifyViewModel` [src/effects/builtin_collection/amplify/amplifyviewmodel.h]().

3. **QML View**: Defines the visual interface, binding to the ViewModel to reflect state and handle user interaction. Example: `AmplifyView.qml` [src/effects/builtin_collection/amplify/AmplifyView.qml]().

This separation enables modular UI development and robust backend operation.

The `BuiltinCollectionLoader` class orchestrates registration of effects, view models, and associated QML views, ensuring these components are available within Audacity's effect framework [src/effects/builtin_collection/internal/builtincollectionloader.cpp:112-150]().

```mermaid
graph TD
    subgraph "C++ Backend"
        AmplifyEffect["AmplifyEffect (Effect class)"]
        AmplifyVM["AmplifyViewModel (ViewModel)"]
        FilterCurveEqEffect["FilterCurveEq (Effect class)"]
        FilterCurveEqVM["FilterCurveEqViewModel (ViewModel)"]
        CompressorEffect["CompressorEffect (Effect class)"]
        CompressorVM["CompressorViewModel (ViewModel)"]
        ReverbEffect["ReverbEffect (Effect class)"]
        ReverbVM["ReverbViewModel (ViewModel)"]
        BCL["BuiltinCollectionLoader"]
    end

    subgraph "QML Frontend"
        AmplifyView["AmplifyView.qml"]
        FilterCurveEqView["FilterCurveEqView.qml"]
        CompressorView["CompressorView.qml"]
        ReverbView["ReverbView.qml"]
    end

    BCL -->|Registers Effect & ViewModel| AmplifyEffect
    BCL -->|Registers Effect & ViewModel| FilterCurveEqEffect
    BCL -->|Registers Effect & ViewModel| CompressorEffect
    BCL -->|Registers Effect & ViewModel| ReverbEffect

    BCL -->|Registers ViewModels| AmplifyVM
    BCL -->|Registers ViewModels| FilterCurveEqVM
    BCL -->|Registers ViewModels| CompressorVM
    BCL -->|Registers ViewModels| ReverbVM

    BCL -->|Registers QML Views| AmplifyView
    BCL -->|Registers QML Views| FilterCurveEqView
    BCL -->|Registers QML Views| CompressorView
    BCL -->|Registers QML Views| ReverbView

    AmplifyEffect --> AmplifyVM
    FilterCurveEqEffect --> FilterCurveEqVM
    CompressorEffect --> CompressorVM
    ReverbEffect --> ReverbVM

    AmplifyVM --> AmplifyView
    FilterCurveEqVM --> FilterCurveEqView
    CompressorVM --> CompressorView
    ReverbVM --> ReverbView
```
**Diagram: MVVM architecture of built-in effects**

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()
- [src/effects/builtin_collection/internal/builtincollectionloader.cpp:112-150]()
- [src/effects/builtin_collection/amplify/amplifyeffect.h]()
- [src/effects/builtin_collection/amplify/amplifyviewmodel.h]()
- [src/effects/builtin_collection/amplify/AmplifyView.qml]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeq.h]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h]()
- [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]()

## Available Built-in Effects

The directory `src/effects/builtin_collection/` contains numerous built-in effects, each packaged with its C++ and QML components. Some notable effects include:

| Effect Name           | Description                                  | C++ Header File                                           |
|----------------------|----------------------------------------------|-----------------------------------------------------------|
| Amplify              | Adjust volume level                           | [amplifyeffect.h]()                                       |
| Compressor           | Reduce dynamic range                          | [compressoreffect.h]()                                    |
| Limiter              | Limit maximum amplitude                       | [limitereffect.h]()                                       |
| Reverb               | Add reverberation effect                      | [reverbeffect.h]()                                        |
| Filter Curve EQ      | Graphical frequency equalizer                 | [filtercurveeq.h]()                                       |
| Graphic EQ           | Frequency band equalizer                      | [graphiceq.h]()                                           |
| Change Pitch         | Shift pitch without tempo change              | [changepitcheffect.h]()                                   |
| Noise Reduction      | Suppress noise                                | [noisereductioneffect.h]()                                |
| Normalize            | Normalize amplitude levels                    | [normalizeeffect.h]()                                     |
| Loudness Normalization| Normalize perceived loudness                  | [normalizeloudnesseffect.h]()                             |
| Truncate Silence     | Remove silence segments                       | [truncatesilenceeffect.h]()                               |
| Sliding Stretch      | Time/pitch manipulation with variable factor | [slidingstretcheffect.h]()                                |
| Bass and Treble      | Adjust bass and treble frequency bands       | [basstrebleeffect.h]()                                    |
| Paulstretch          | Extreme time stretch effect                    | [paulstretcheffect.h]()                                   |
| Tone Generator       | Generate tone signals                         | [toneeffect.h]()                                          |
| Chirp Generator      | Generate frequency-swept tones                | [chirpeffect.h]()                                         |
| DTMF Generator       | Generate DTMF (touch-tone) signals            | [dtmfgenerator.h]()                                       |
| Noise Generator      | Generate random noise                         | [noisegenerator.h]()                                      |
| Silence Generator    | Generate silence                              | [silencegenerator.h]()                                    |
| Remove DC Offset     | Remove DC offset from audio                    | [removedcoffseteffect.h]()                                |
| Invert               | Invert audio waveform                         | [inverteffect.h]()                                        |
| Reverse              | Reverse audio                                | [reverseeffect.h]()                                       |
| Fade In/Out          | Apply fade effects                            | [fadeeffect.h]()                                          |
| Repair               | Repair audio imperfections                    | [repaireffect.h]()                                        |
| Click Removal        | Remove clicks                                | [clickremovaleffect.h]()                                  |

Each effect is accompanied by QML UI and view models documented on the [Built-in Effect Implementations](#8.2) page.

Sources:
- [src/effects/builtin_collection/CMakeLists.txt]()
- [src/effects/builtin_collection/amplify/amplifyeffect.h]()
- [src/effects/builtin_collection/dynamics/compressor/compressoreffect.h]()
- [src/effects/builtin_collection/reverb/reverbeffect.h]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeq.h]()
- [src/effects/builtin_collection/graphiceq/graphiceq.h]()
- [src/effects/builtin_collection/changepitch/changepitcheffect.h]()
- [src/effects/builtin_collection/noisereduction/noisereductioneffect.h]()
- [src/effects/builtin_collection/normalize/normalizeeffect.h]()
- [src/effects/builtin_collection/dynamics/limiter/limitereffect.h]()
- [src/effects/builtin_collection/basstreble/basstrebleeffect.h]()
- [src/effects/builtin_collection/paulstretch/paulstretcheffect.h]()
- [src/effects/builtin_collection/tonegen/toneeffect.h]()
- [src/effects/builtin_collection/tonegen/chirpeffect.h]()
- [src/effects/builtin_collection/dtmfgen/dtmfgenerator.h]()
- [src/effects/builtin_collection/noisegen/noisegenerator.h]()
- [src/effects/builtin_collection/silencegen/silencegenerator.h]()
- [src/effects/builtin_collection/removedcoffset/removedcoffseteffect.h]()
- [src/effects/builtin_collection/invert/inverteffect.h]()
- [src/effects/builtin_collection/reverse/reverseeffect.h]()
- [src/effects/builtin_collection/fade/fadeeffect.h]()
- [src/effects/builtin_collection/repair/repaireffect.h]()
- [src/effects/builtin_collection/truncatesilence/truncatesilenceeffect.h]()
- [src/effects/builtin_collection/clickremoval/clickremovaleffect.h]()
- [src/effects/builtin_collection/loudness/normalizeloudnesseffect.h]()
- [src/effects/builtin_collection/slidingstretch/slidingstretcheffect.h]()

## QML Views and C++ View Models

Every built-in effect has an associated QML file that defines the user interface and a C++ view model that exposes effect parameters and behavior to QML.

- **QML files** are usually named `[EffectName]View.qml`, e.g., `AmplifyView.qml` [src/effects/builtin_collection/amplify/AmplifyView.qml](), `FilterCurveEqView.qml` [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]().

- These QML files import modules like `Audacity.BuiltinEffects` and `Audacity.BuiltinEffectsCollection` to access shared components and effect-specific view models.

- **ViewModel classes** inherit from the base `BuiltinEffectModel` [src/effects/builtin/view/builtineffectmodel.h]() and provide properties as `Q_PROPERTY` and interface methods as `Q_INVOKABLE`. For example, `AmplifyViewModel` [src/effects/builtin_collection/amplify/amplifyviewmodel.h]() reflects UI state and commands.

- ViewModels expose properties to QML, such as numeric parameters, toggles, and enums, and implement appropriate getters, setters, and signals to keep UI and backend state synchronized.

- Common UI components used by QML views include knobs (`BigParameterKnob.qml`, `ParameterKnob.qml`) and slider controls (`SliderWithTextInput.qml`), ensuring consistent look and feel.

Example: `FilterCurveEqViewModel` exposes properties like `dbMin`, `dbMax`, `loFreq`, `hiFreq`, plus zoom controls `zoomIn()` and `zoomOut()` [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:15-31, 56-57]() which are bound in the QML view for user interaction.

Sources:
- [src/effects/builtin_collection/amplify/AmplifyView.qml]()
- [src/effects/builtin_collection/amplify/amplifyviewmodel.h]()
- [src/effects/builtin_collection/dynamics/compressor/CompressorView.qml]()
- [src/effects/builtin_collection/filtercurveeq/FilterCurveEqView.qml]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:15-31]()
- [src/effects/builtin_collection/filtercurveeq/filtercurveeqviewmodel.h:56-57]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/BigParameterKnob.qml]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/ParameterKnob.qml]()
- [src/effects/builtin_collection/qml/Audacity/BuiltinEffectsCollection/SliderWithTextInput.qml]()
- [src/effects/builtin_collection/reverb/ReverbView.qml]()
- [src/effects/builtin/view/builtineffectmodel.h]()

## Integration with the Effects Base Framework

The built-in effects integrate tightly with the `effects_base` framework, which provides essential services such as:

- Effect registration and discovery
- Parameter and preset management
- Effect execution scenarios
- UI lifecycle and view launching

The `BuiltinCollectionLoader` class (in `src/effects/builtin_collection/internal/builtincollectionloader.cpp`) registers all built-in effects, their C++ view models, and QML views with the `effects_base` framework. This registration facilitates dynamic instantiation and integration into Audacity's effect pipeline.

Preset management for built-in effects is standardized using the `EffectPresetsBarModel` [src/effects/effects_base/view/effectpresetsbarmodel.h]() and its QML component `EffectPresetsBar.qml` [src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml](). This mechanism supports loading, saving, and applying effect presets across all effects, tracking state changes relative to presets [src/effects/effects_base/view/effectpresetsbarmodel.cpp:61-67]().

The following diagram shows the position of the built-in effects within the broader effects framework:

```mermaid
graph TD
    subgraph "Audacity Application"
        App["Audacity App"]
    end

    subgraph "effects_base Framework"
        BuiltinEffectModel["BuiltinEffectModel (Base ViewModel)"]
        EffectViewModelFactory["EffectViewModelFactory"]
        EffectPresetsBarModel["EffectPresetsBarModel (Preset Manager)"]
        IPresetStatesRegister["IPresetStatesRegister"]
    end

    subgraph "Built-in Effects Collection (src/effects/builtin_collection/)"
        BCL["BuiltinCollectionLoader"]
        EffectClass["Effect Class (C++)"]
        ViewModelClass["ViewModel Class (C++)"]
        ViewQML["View.qml (QML User Interface)"]
    end

    App --> BCL
    BCL -->|Registers| EffectClass
    BCL -->|Registers| ViewModelClass
    BCL -->|Registers QML| ViewQML
    ViewModelClass -->|Inherits| BuiltinEffectModel
    ViewModelClass -->|Works with| EffectClass
    ViewQML -->|Binds to| ViewModelClass
    ViewQML -->|Uses| BuiltinEffectBase["BuiltinEffectBase.qml (Shared UI)"]

    EffectPresetsBarModel -->|Manages presets for| ViewModelClass
    EffectPresetsBarModel -->|Interacts with| IPresetStatesRegister

    EffectClass -->|Processes audio for| AudioPipeline["Audio Pipeline"]
```
**Diagram: Integration of built-in effects with effects_base framework**

Sources:
- [src/effects/builtin_collection/internal/builtincollectionloader.cpp]()
- [src/effects/effects_base/view/effectpresetsbarmodel.cpp:61-67]()
- [src/effects/effects_base/view/effectpresetsbarmodel.h]()
- [src/effects/effects_base/qml/Audacity/Effects/EffectPresetsBar.qml]()

## Child Pages

For more specialized information, please consult the following child pages:

- **[Effect UI Architecture](#8.1)**: Describes the architecture of effect UI rendering, including the `IEffectViewLauncher` pattern, differences between destructive and realtime effect dialogs, `BuiltinEffectViewLoader`, plugin-specific viewers, generated effect views, parameter extraction, and presets UI.

- **[Built-in Effect Implementations](#8.2)**: Documents each built-in effect in `src/effects/builtin_collection/` with details on the C++ effect classes, QML views, view models, and shared axis/parameter infrastructure.

---

This high-level view introduces the design and integration of Audacity's built-in effects, which form a core part of the audio processing capabilities provided out-of-the-box.

---

