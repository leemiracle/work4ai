<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 9 Group Chats and Multi-Character Interactions · fetched 2026-11-19 -->

# Group Chats and Multi-Character Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



This document describes the group chat system in SillyTavern, which enables conversations between the user and multiple AI characters simultaneously. Group chats support various activation strategies for determining which character responds next, multiple generation modes for message handling, and automated conversation flow.

For information about individual character management, see [Character Management](). For chat storage formats, see [Chat Storage and Persistence](). For world info that applies to groups, see [World Info System]().

---

## Overview and Core Concepts

The group chat system allows multiple characters to participate in a single conversation. Each group maintains its own set of members, activation strategy, generation settings, and chat history. The system determines which character speaks next based on the configured activation strategy and manages the conversation flow accordingly.

### Group Data Structure

A group is represented by a `Group` object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier for the group (numeric string) |
| `name` | string | Display name of the group |
| `members` | string[] | Array of character avatar filenames |
| `avatar_url` | string | Path to the group's avatar image |
| `allow_self_responses` | boolean | Whether a character can respond consecutively |
| `activation_strategy` | number | Enum value determining member selection logic |
| `generation_mode` | number | Enum value determining message handling behavior |
| `disabled_members` | string[] | Members temporarily excluded from generation |
| `chat_id` | string | Currently active chat identifier |
| `chats` | string[] | Array of all chat IDs for this group |
| `favorite` | boolean | Whether the group is marked as favorite |
| `auto_mode_delay` | number | Delay in seconds between auto-mode generations |

**Sources:** [public/scripts/group-chats.js:113-121]()

---

## Activation Strategies

The activation strategy determines how the system selects which character responds next. Four strategies are available. For details, see [Group Generation and Activation Strategies](#9.1).

```javascript
export const group_activation_strategy = {
    NATURAL: 0,
    LIST: 1,
    MANUAL: 2,
    POOLED: 3,
};
```

### Strategy Comparison Table

| Strategy | Selection Method | Use Case |
|----------|------------------|----------|
| **Natural** | AI analyzes chat history to determine most appropriate speaker | Dynamic, context-aware conversations |
| **List** | Round-robin through non-disabled members | Structured turn-taking |
| **Manual** | User explicitly selects each speaker | Full control over conversation flow |
| **Pooled** | Random selection from non-disabled members | Unpredictable, varied interactions |

### Natural Strategy Flow

```mermaid
graph TD
    Start["Generate Request"] --> CheckNatural{"activation_strategy<br/>== NATURAL?"}
    CheckNatural -->|Yes| GetCandidates["Get Non-Disabled Members"]
    GetCandidates --> BuildPrompt["Build Activation Prompt<br/>with Recent Messages"]
    BuildPrompt --> SendToAI["Send to Text Generation API<br/>generateQuietPrompt()"]
    SendToAI --> ParseResponse["Parse Character Name<br/>from Response"]
    ParseResponse --> Validate{"Valid Character<br/>in Group?"}
    Validate -->|Yes| SetActive["Set as Active Member"]
    Validate -->|No| Fallback["Fall Back to<br/>Pooled Strategy"]
    Fallback --> SetActive
    CheckNatural -->|No| OtherStrategy["Use Other Strategy Logic"]
    SetActive --> Generate["Generate Message<br/>for Selected Character"]
    OtherStrategy --> Generate
```

**Sources:** [public/scripts/group-chats.js:122-127]()

---

## Generation Modes

Generation modes control how character messages are added to the chat and how character information is combined. For details, see [Group Generation and Activation Strategies](#9.1).

```javascript
export const group_generation_mode = {
    SWAP: 0,
    APPEND: 1,
    APPEND_DISABLED: 2,
};
```

### Mode Behavior Table

| Mode | Behavior | Message Handling | Character Cards |
|------|----------|------------------|-----------------|
| **SWAP** | Replaces last message with new character's response | Single message visible, swipes stored | Uses only current speaker's card |
| **APPEND** | Adds new message to chat history | All messages visible in sequence | Merges cards from all enabled members |
| **APPEND_DISABLED** | Like APPEND but includes disabled members | All messages visible | Merges cards from all members including disabled |

### Generation Mode State Diagram

```mermaid
stateDiagram-v2
    [*] --> CheckMode
    CheckMode --> Swap: "mode == SWAP"
    CheckMode --> Append: "mode == APPEND or APPEND_DISABLED"
    
    Swap --> UseSingleCard: "Use current speaker's character card"
    UseSingleCard --> ReplaceLastMessage: "deleteLastMessage()"
    ReplaceLastMessage --> AddNewMessage: "addOneMessage()"
    
    Append --> MergeCards: "getGroupCharacterCardsLazy()"
    MergeCards --> CombineDescription: "Merge description fields"
    CombineDescription --> CombinePersonality: "Merge personality fields"
    CombinePersonality --> CombineScenario: "Merge scenario fields"
    CombineScenario --> CombineExamples: "Merge example messages"
    CombineExamples --> AddNewMessage: "addOneMessage()"
    
    AddNewMessage --> SaveChat: "saveGroupChat()"
    SaveChat --> [*]
```

**Sources:** [public/scripts/group-chats.js:129-133]()

---

## Character Card Merging

In APPEND and APPEND_DISABLED modes, the system combines character cards from all group members into a single aggregated card. This allows the AI to consider all characters' descriptions, personalities, and scenarios when generating responses.

### Merging Process

The `getGroupCharacterCardsLazy()` function implements lazy evaluation of merged character fields.

```mermaid
graph TB
    Start["getGroupCharacterCardsLazy(groupId, characterId)"] --> CheckMode{"generation_mode != SWAP?"}
    CheckMode -->|No| ReturnNull["Return null<br/>(Fall back to single card)"]
    CheckMode -->|Yes| CreateLazy["Create lazy field object"]
    
    CreateLazy --> LazyDesc["description getter"]
    CreateLazy --> LazyPers["personality getter"]
    CreateLazy --> LazyScen["scenario getter"]
    CreateLazy --> LazyExam["mesExamples getter"]
    
    LazyDesc --> CollectDesc["collectField('Description')<br/>c => c.description"]
    LazyPers --> CollectPers["collectField('Personality')<br/>c => c.personality"]
    LazyScen --> CollectScen["collectField('Scenario')<br/>c => c.scenario"]
    LazyExam --> CollectExam["collectField('Example Messages')<br/>c => c.mes_example"]
    
    CollectDesc --> FilterMembers["For each member in group.members"]
    FilterMembers --> CheckDisabled{"member in<br/>disabled_members?"}
    CheckDisabled -->|Yes & mode != APPEND_DISABLED| Skip["Skip member"]
    CheckDisabled -->|No| Include["Include member"]
    
    Include --> GetChar["characters.find(x => x.avatar == member)"]
    GetChar --> ExtractField["Extract field value"]
    ExtractField --> ApplyTransform["replaceAndPrepareForJoin()"]
    
    ApplyTransform --> AddPrefix["Prepend generation_mode_join_prefix"]
    AddPrefix --> AddSuffix["Append generation_mode_join_suffix"]
    AddSuffix --> Transform["customTransform()<br/>Replace <FIELDNAME> macro<br/>Apply baseChatReplace()"]
    
    Transform --> Join["Join all values with \\n"]
    Join --> Return["Return merged string"]
    
    Skip --> FilterMembers
```

**Sources:** [public/script.js:73]()

---

## Depth Prompts in Groups

Groups aggregate depth prompts from all members when in APPEND or APPEND_DISABLED mode. The `getGroupDepthPrompts()` function handles this.

### Depth Prompt Aggregation

```mermaid
graph TD
    Start["getGroupDepthPrompts(groupId, characterId)"] --> CheckMode{"generation_mode == SWAP?"}
    CheckMode -->|Yes| ReturnEmpty["Return []<br/>(No aggregation in SWAP mode)"]
    CheckMode -->|No| Initialize["depthPrompts = []"]
    
    Initialize --> ForEach["For each member in group.members"]
    ForEach --> FindChar["characters.findIndex(x => x.avatar == member)"]
    FindChar --> ValidChar{"character exists?"}
    ValidChar -->|No| Skip["Log skip, continue"]
    
    ValidChar -->|Yes| CheckDisabled{"member in disabled_members<br/>&& characterId != index?"}
    CheckDisabled -->|Yes| Skip
    CheckDisabled -->|No| Extract["Extract depth_prompt data"]
    
    Extract --> Transform["baseChatReplace(text, null, character.name)"]
    Transform --> CheckEmpty{"text.trim()<br/>not empty?"}
    CheckEmpty -->|Yes| Push["depthPrompts.push({ text, depth, role })"]
    CheckEmpty -->|No| Skip
    
    Push --> ForEach
    Skip --> ForEach
    ForEach --> Done["Return depthPrompts[]"]
```

**Sources:** [public/script.js:74]()

---

## Group Chat Generation Flow

The following diagram maps the generation flow to actual code entities. For a detailed breakdown of `generateGroupWrapper`, activation strategies, and generation modes, see [Group Generation and Activation Strategies](#9.1).

```mermaid
graph TB
    UserAction["User Triggers Generation"] --> generateGroupWrapper["generateGroupWrapper()<br/>public/scripts/group-chats.js"]
    
    generateGroupWrapper --> CheckLock{"is_group_generating<br/>== true?"}
    CheckLock -->|Yes| Block["Block Generation"]
    CheckLock -->|No| SetLock["is_group_generating = true"]
    
    SetLock --> selectNextGroupMember["selectNextGroupMember()"]
    
    selectNextGroupMember --> CheckStrategy["Check<br/>activation_strategy"]
    
    CheckStrategy -->|NATURAL| naturalSelection["selectMemberNatural()"]
    CheckStrategy -->|LIST| listSelection["selectMemberList()"]
    CheckStrategy -->|MANUAL| manualSelection["User Selection UI"]
    CheckStrategy -->|POOLED| pooledSelection["selectMemberPooled()"]
    
    naturalSelection --> SetCharacter["setCharacterId()"]
    listSelection --> SetCharacter
    manualSelection --> SetCharacter
    pooledSelection --> SetCharacter
    
    SetCharacter --> Generate["Generate()<br/>public/script.js"]
    Generate --> ProcessMessage["addOneMessage()"]
    
    ProcessMessage --> CheckMode{"generation_mode"}
    CheckMode -->|SWAP| HandleSwap["deleteLastMessage()"]
    CheckMode -->|APPEND| HandleAppend["Append to chat"]
    
    HandleSwap --> SaveGroupChat["saveGroupChat()"]
    HandleAppend --> SaveGroupChat
    
    SaveGroupChat --> CheckAutoMode{"Auto Mode<br/>Enabled?"}
    CheckAutoMode -->|Yes| ScheduleNext["autoModeWorker<br/>setInterval"]
    CheckAutoMode -->|No| ReleaseLock["is_group_generating = false"]
```

**Sources:** [public/script.js:59-64](), [public/scripts/group-chats.js:110-117](), [public/scripts/group-chats.js:144-148]()

---

## Bookmarks and Branching

Group chats support Checkpoints (Bookmarks) and Branching, allowing users to save specific states of a conversation and return to them or create alternative timelines. For a detailed explanation of chat branching, checkpoints, and metadata, see [Bookmarks, Branching, and Checkpoints](#9.2).

### Branching Logic
When a branch is created from a specific message ID, the system creates a new chat file containing only messages up to that point.

```mermaid
graph LR
    MainChat["Main Group Chat<br/>(chat_metadata.main_chat)"] --> createBranch["createBranch(mesId)<br/>public/scripts/bookmarks.js"]
    createBranch --> Metadata["newMetadata = { main_chat: sessionName }"]
    Metadata --> Save["saveGroupBookmarkChat()"]
    Save --> NewFile["New .jsonl Chat File"]
    NewFile --> Extra["lastMes.extra.branches.push(name)"]
```

**Sources:** [public/scripts/bookmarks.js:186-212](), [public/scripts/group-chats.js:26]()

---

## UI Management and Member Coordination

The UI handles member management through filtering and selection blocks.

| Function | Role |
|----------|------|
| `groupCandidatesFilter` | `FilterHelper` for the available characters to add to a group [public/scripts/group-chats.js:137](). |
| `groupMembersFilter` | `FilterHelper` for the current members within a group [public/scripts/group-chats.js:138](). |
| `getGroupAvatar` | Retrieves the group's profile image or generates a collage [public/script.js:68](). |
| `renameGroupMember` | Synchronizes character name changes across group definitions [public/script.js:66](). |

**Sources:** [public/script.js:66-68](), [public/scripts/group-chats.js:137-138]()

---

## Code Entity Reference

### Key Constants and Enums
- `group_activation_strategy`: [public/scripts/group-chats.js:122-127]()
- `group_generation_mode`: [public/scripts/group-chats.js:129-133]()
- `DEFAULT_AUTO_MODE_DELAY`: [public/scripts/group-chats.js:135]()

### Important Functions
- `_save(group, reload)`: Persists group metadata to `/api/groups/edit` [public/scripts/group-chats.js:155-164]().
- `regenerateGroup()`: Deletes messages back to the last user/system entry and triggers new generation [public/script.js:63]().
- `validateGroup(group)`: Ensures members exist and removes duplicates [public/scripts/group-chats.js:218-245]().
- `setAutoModeWorker()`: Initializes the interval for automated chat flow [public/scripts/group-chats.js:144-148]().

**Sources:** [public/script.js:54-75](), [public/scripts/group-chats.js:1-2491](), [public/scripts/bookmarks.js:1-740]()

---

