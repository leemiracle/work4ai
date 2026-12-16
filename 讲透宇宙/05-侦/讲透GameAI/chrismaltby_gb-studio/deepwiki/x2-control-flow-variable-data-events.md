<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · extra page Control Flow, Variable & Data Events · fetched 2026-11-12 -->

# Control Flow, Variable & Data Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/FadeSpeedSelect.tsx
- src/components/forms/MathOperatorSelect.tsx
- src/components/forms/OperatorSelect.tsx
- src/components/forms/OverlayColorSelect.tsx
- src/lib/events/eventCallCustomEvent.js
- src/lib/events/eventDataClear.js
- src/lib/events/eventDataLoad.js
- src/lib/events/eventDataPeek.js
- src/lib/events/eventDataSave.js
- src/lib/events/eventEngineFieldSet.js
- src/lib/events/eventEngineFieldStore.js
- src/lib/events/eventIdle.js
- src/lib/events/eventIfActorAtPosition.js
- src/lib/events/eventIfActorDirection.js
- src/lib/events/eventIfDataSaved.js
- src/lib/events/eventIfInput.js
- src/lib/events/eventIfVariableCompare.js
- src/lib/events/eventIfVariableFalse.js
- src/lib/events/eventIfVariableFlagsCompare.js
- src/lib/events/eventIfVariableTrue.js
- src/lib/events/eventIfVariableValue.js
- src/lib/events/eventInputAwait.js
- src/lib/events/eventInputScriptRemove.js
- src/lib/events/eventInputScriptSet.js
- src/lib/events/eventLoopFor.js
- src/lib/events/eventLoopWhile.js
- src/lib/events/eventMusicPlay.js
- src/lib/events/eventMusicRoutine.js
- src/lib/events/eventMusicStop.js
- src/lib/events/eventMuteChannel.js
- src/lib/events/eventSeedRng.js
- src/lib/events/eventSwitch.js
- src/lib/events/eventVariableAddFlags.js
- src/lib/events/eventVariableClearFlags.js
- src/lib/events/eventVariableDec.js
- src/lib/events/eventVariableInc.js
- src/lib/events/eventVariableMath.js
- src/lib/events/eventVariableMathEvaluate.js
- src/lib/events/eventVariableSetFlags.js
- src/lib/events/eventVariableSetToFalse.js
- src/lib/events/eventVariableSetToTrue.js
- src/lib/events/eventVariableSetToValue.js
- test/events/eventActorEmote.test.js
- test/events/eventActorGetPosition.test.js
- test/events/eventActorInvoke.test.js
- test/events/eventActorMoveToVariables.test.js
- test/events/eventActorSetPositionToVariables.test.js
- test/events/eventMusicPlay.test.js
- test/events/eventMusicStop.test.js
- test/events/eventSpritesHide.test.js
- test/events/eventSpritesShow.test.js
- test/events/eventVariableMath.test.js
- test/events/eventVariablesReset.test.js

</details>



### Purpose and Scope
This reference page documents the technical implementation of control flow, variable manipulation, math evaluation, engine field interaction, save/load systems, and input/music scripting events in GB Studio. These event definitions reside in `src/lib/events/` and translate high-level editor arguments into lower-level Game Boy Virtual Machine (GBVM) compilation instructions via script compilation helpers.

---

## 1. Control Flow Events

Control flow events alter the sequential execution of script instructions based on state evaluations, input polling, spatial checks, or iterative loops. They manage branching execution paths (`true` and `else` branches) and structured lookups.

### Conditionals and Branching
Conditionals evaluate variables, actor properties, input states, or bitwise flags against comparison criteria. 
- **Variable Comparisons**: Evaluated via operators (`==`, `!=`, `<`, `>`, `<=`, `>=`) mapped to GBVM comparison codes like `.EQ`, `.NE`, `.LT`, `.GT`, `.LTE`, `.GTE` [src/lib/events/eventIfVariableValue.js:78-96]().
- **Flag Comparisons**: Bitwise operations check individual bits within a byte/word variable using `.B_AND` masks [src/lib/events/eventIfVariableFlagsCompare.js:67-89]().
- **Spatial Position**: Actors can be evaluated against absolute tile or pixel coordinate bounds [src/lib/events/eventIfActorAtPosition.js:10-18]().

### Switch Statements
The `EVENT_SWITCH` definition parses up to 16 discrete constant values (`value0` through `value15`) against a target variable, routing execution to corresponding case branches or falling back to an `else` branch via `caseVariableConstValue` [src/lib/events/eventSwitch.js:101-121]().

```mermaid
graph TD
    Input["User Event Input"] --> Switch["src/lib/events/eventSwitch.js"]
    Switch --> Compile["compile(input, helpers)"]
    Compile --> Helper["caseVariableConstValue()"]
    Helper --> GBVM["GBVM Bytecode Emission"]

    style Input fill:#none,stroke:#333,stroke-width:2px
    style Switch fill:#none,stroke:#333,stroke-width:2px
    style Compile fill:#none,stroke:#333,stroke-width:2px
    style Helper fill:#none,stroke:#333,stroke-width:2px
    style GBVM fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Control Flow Event to Code Entity Mapping.*

**Sources:** `src/lib/events/eventSwitch.js`, `src/lib/events/eventIfActorAtPosition.js`, `src/lib/events/eventIfVariableFlagsCompare.js`, `src/lib/events/eventIfVariableValue.js`, `src/lib/events/eventCallCustomEvent.js`

---

## 2. Variable & Math Events

Variables store game state numeric values (typically 16-bit integers from `-32768` to `32767`). Math events support arithmetic operations (`set`, `add`, `sub`, `mul`, `div`, `mod`) and text-area math expression evaluations.

### Math Operations and Parsing
Arithmetic modifications are processed by `src/lib/events/eventVariableMath.js`, mapping operation choices to GBVM execution primitives (`.ADD`, `.SUB`, `.MUL`, `.DIV`, `.MOD`) [src/lib/events/eventVariableMath.js:161-211]().
Complex string-based calculations utilize `src/lib/events/eventVariableMathEvaluate.js`, which passes infix mathematical expressions to `variableEvaluateExpression` for RPN compilation [src/lib/events/eventVariableMathEvaluate.js:42-45]().

```mermaid
graph TD
    MathUI["Math Event UI"] --> MathScript["src/lib/events/eventVariableMath.js"]
    MathScript --> OpCheck{"Operation Type"}
    OpCheck -->|"set"| SetVal["variableSetToValue()"]
    OpCheck -->|"arithmetic"| MathOp["variablesOperation()"]
    MathOp --> Emit["GBVM Instruction Stream"]

    style MathUI fill:#none,stroke:#333,stroke-width:2px
    style MathScript fill:#none,stroke:#333,stroke-width:2px
    style OpCheck fill:#none,stroke:#333,stroke-width:2px
    style SetVal fill:#none,stroke:#333,stroke-width:2px
    style MathOp fill:#none,stroke:#333,stroke-width:2px
    style Emit fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Variable Math Evaluation Flow.*

**Sources:** `src/lib/events/eventVariableMath.js`, `src/lib/events/eventVariableSetToValue.js`, `src/lib/events/eventVariableMathEvaluate.js`

---

## 3. Engine Field Events

Engine fields allow runtime modification of low-level Game Boy hardware registers and engine parameters (such as camera deadzones, scroll speeds, or sound configurations).

- **Setting Engine Fields**: `src/lib/events/eventEngineFieldSet.js` reads an `engineFieldKey` and updates it via `engineFieldSetToScriptValue` or resets it to defaults if unassigned [src/lib/events/eventEngineFieldSet.js:51-57]().
- **Storing Engine Fields**: `src/lib/events/eventEngineFieldStore.js` reads engine parameters and saves them into target game variables using `engineFieldStoreInVariable` [src/lib/events/eventEngineFieldStore.js:42-45]().

**Sources:** `src/lib/events/eventEngineFieldStore.js`, `src/lib/events/eventEngineFieldSet.js`

---

## 4. Input & Music Scripting Events

Input scripts register custom callback interrupts triggered by user gamepad actions, while music events control sound playback channels and sequence routines.

- **Input Scripts**: `src/lib/events/eventInputScriptSet.js` binds a block of event instructions to specific joypad combinations (`input`) via `inputScriptSet`, with configurable override flags [src/lib/events/eventInputScriptSet.js:50-57]().
- **Custom Scripts**: `src/lib/events/eventCallCustomEvent.js` invokes user-defined custom scripts using `callScript` [src/lib/events/eventCallCustomEvent.js:37-40]().

**Sources:** `src/lib/events/eventInputScriptSet.js`, `src/lib/events/eventCallCustomEvent.js`

---

