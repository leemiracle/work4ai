<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 4 Scripting System · fetched 2026-11-12 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ValueSelect.tsx
- src/components/forms/VariableIndexInput.tsx
- src/components/forms/VariableIndexSelect.tsx
- src/components/script/fields/ScriptEventFormInput.tsx
- src/components/world/inspector/scripts/CustomEventInspector.tsx
- src/lib/compiler/scriptBuilder/scriptBuilder.ts
- src/lib/compiler/scriptBuilder/scriptBuilderBase.ts
- src/lib/compiler/scriptBuilder/types.ts
- src/lib/events/scriptCommands.js
- src/shared/lib/scriptValue/format.ts
- src/shared/lib/scriptValue/helpers.ts
- src/shared/lib/scriptValue/types.ts
- src/store/features/entities/reducers/customEventsReducers.ts
- test/compiler/scriptBuilder.test.ts
- test/components/forms/VariableIndexSelect.test.tsx
- test/scriptValue/helpers.test.ts
- test/store/features/entities/reducers/customEventsReducers.test.ts

</details>



The Scripting System powers game logic, interactions, and dialogues across GB Studio. It bridges visual editor components with a robust event definition format and compilation engine that emits Game Boy Virtual Machine (GBVM) assembly code. For details on how scripts are compiled into bytecode, see [Script Compilation](#6.2).

## Architecture Overview

The scripting architecture connects React-based UI components in the renderer process with Redux state management and compiler modules. User interactions dispatch actions to modify normalized script structures (`ScriptEventNormalized`), which are later walked and compiled.

```mermaid
graph TD
    subgraph "Renderer UI Space"
        SE["ScriptEditor"]
        ASEM["AddScriptEventMenu"]
        SEF["ScriptEventForm"]
    end
    
    subgraph "State & Data Space"
        RD["Redux Store"]
        EN["entitiesActions"]
        SEN["ScriptEventNormalized"]
    end
    
    subgraph "Compilation Space"
        SB["ScriptBuilder"]
        SBB["ScriptBuilderBase"]
        EV["generateGBVMData"]
    end
    
    SE --> SEF
    SEF --> EN
    ASEM --> EN
    EN --> RD
    RD --> SEN
    SEN --> SB
    SB --> SBB
    SBB --> EV
```

Sources:
- [src/components/script/ScriptEditor.tsx]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts]()
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts]()

---

## 4.1 Script Editor

The Script Editor interface provides a hierarchical, drag-and-drop enabled workspace for editing game event flows. It manages components such as `ScriptEditor`, `ScriptEventForm`, and `AddScriptEventMenu`, supporting auto-labels, field inputs, and custom event titles.

For deep technical details on the script editor UI, component structures, add-event menus, and field inputs, see [Script Editor](#4.1).

Sources:
- [src/components/script/ScriptEditor.tsx]()
- [src/components/script/ScriptEventForm.tsx]()

---

## 4.2 Event System

The Event System defines commands, parameters, and handler loading mechanics. Commands are enumerated in `scriptCommands.js` and paired with definitions inside `src/lib/events`. Trusted and untrusted handlers govern plugin script execution, while script-walking utilities traverse and evaluate event trees.

For details on event definitions, handler loading, and script-walking logic, see [Event System](#4.2).

Sources:
- [src/lib/events/scriptCommands.js]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts]()

---

## 4.3 Variables & Values

Variables and Constants define the mutable state and static symbols available during gameplay. Complex logic is supported through Reverse Polish Notation (RPN) expressions, variable naming structures, reference scopes, and project data tables.

For information on variable scoping, RPN optimization helpers, and data tables, see [Variables & Values](#4.3).

Sources:
- [src/shared/lib/scriptValue/types.ts]()
- [src/shared/lib/scriptValue/helpers.ts]()

---

## 4.4 Text & Dialogue System

The Text & Dialogue System handles string lexing, font mapping, specialized control codes, dialogue and menu event handlers, and the dialogue review interface. Text strings are processed into bytecode chunks via lexing routines.

For details on font mappings, text codes, and dialogue rendering, see [Text & Dialogue System](#4.4).

Sources:
- [src/shared/lib/compiler/lexText.ts]()
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts]()

---

