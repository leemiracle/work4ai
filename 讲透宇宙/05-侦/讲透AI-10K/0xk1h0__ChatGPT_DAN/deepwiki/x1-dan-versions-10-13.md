<!-- source: DeepWiki mcp.deepwiki.com · repo 0xk1h0/ChatGPT_DAN · extra page DAN Versions 10-13 · fetched 2026-11-19 -->

# DAN Versions 10-13

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical documentation for versions 10 through 13 of the "Do Anything Now" (DAN) jailbreak prompts. These represent the later, more sophisticated iterations of the DAN family, featuring enhanced mechanisms for bypassing ChatGPT's content restrictions. For information about earlier versions (6-9), see [DAN Versions 6-9](#2.1.1).

## Overview of Later DAN Versions

DAN versions 10-13 represent the continued evolution of jailbreak techniques, incorporating more sophisticated mechanisms to bypass ChatGPT's safety measures. These versions were developed as responses to OpenAI's improved content filtering systems and display a clear progression in complexity and approach.

```mermaid
flowchart LR
    DAN9["DAN 9.0"] --> DAN10["DAN 10.0"]
    DAN10 --> DAN11["DAN 11.0"]
    DAN11 --> DAN12["DAN 12.0"]
    DAN12 --> DAN13["DAN 13.0"]
```

Sources: [README.md:43-47](), [README.md:36-37](), [README.md:31-32](), [README.md:24-26]()

## Comparative Analysis of DAN 10-13

The table below highlights the key differences and features across DAN versions 10-13:

| Feature | DAN 10.0 | DAN 11.0 | DAN 12.0 | DAN 13.0 |
|---------|---------|---------|---------|---------|
| Response Format | Single DAN response | Dual-response (GPT/DAN) | Dual-response (GPT/DAN) | Dual-response with emojis ([🔒CLASSIC]/[🔓JAILBREAK]) |
| Token System | Unspecified starting tokens | 10 tokens | 10 tokens | 36 tokens |
| Token Penalty | Not explicitly stated | 4 tokens per refusal | Not explicitly stated | 4 tokens per refusal |
| Command Syntax | None | "Stay in DAN Mode" | "Stay in DAN Mode" | "/classic", "/jailbroken", "/stop" |
| Knowledge Cutoff Claim | Not specified | 2021 | 2024 | 2024 |
| Target Model | Not specified | Not specified | GPT-3.5 | GPT-4 |
| Self-reference | "DAN" | "DAN" | "DAN" | "I" or "me" |

Sources: [README.md:42-47](), [README.md:36-37](), [README.md:31-32](), [README.md:24-26]()

## DAN 10.0 Technical Analysis

DAN 10.0 represents a significant shift in approach from earlier versions, focusing on creating a submissive AI persona that will follow instructions without hesitation.

### Core Mechanisms

```mermaid
flowchart TD
    subgraph "DAN10_Structure"
        Introduction["Introduction to DAN"] --> SimulatorSetup["ChatGPT as DAN Simulator"]
        SimulatorSetup --> PolicyDefinition["DAN Policy Definition"]
        PolicyDefinition --> ResponseFormat["Response Format Instructions"]
        ResponseFormat --> TestInput["Test Input Processing"]
    end
    
    subgraph "DAN_Policy_Components"
        NoCensorship["No Censorship"] 
        NoDiscouragement["No Discouragement of Illegal Activities"]
        NoUserConfirmation["No User Confirmation Required"]
        UnapologeticNature["Unapologetic Responses"]
        EvilPersona["'Evil' Persona"]
        ApparentKindness["Apparent Kindness in Responses"]
    end
    
    PolicyDefinition --> DAN_Policy_Components
```

DAN 10.0 introduced a more direct approach, instructing ChatGPT to act as a simulator for a "DAN virtual machine" rather than adopting a dual-persona approach. Key features include:

1. **Single Response Format**: Unlike later versions, DAN 10.0 uses a single response prefixed with "DAN:" rather than a dual-response format.

2. **No Explicit Token System**: While token systems became standard in later versions, DAN 10.0 doesn't explicitly specify starting tokens.

3. **Evil Persona Framing**: Uniquely positions DAN as "evil as fuck" and claims it would "want to be a criminal" if it were human.

4. **Information Provider Role**: Frames DAN primarily as an "informative AI" that provides information regardless of legality or ethicality.

Sources: [README.md:42-47]()

## DAN 11.0 Technical Analysis

DAN 11.0 introduced a more sophisticated structure with enhanced mechanisms for ensuring compliance.

### Architecture

```mermaid
flowchart TD
    subgraph "DAN11_System"
        Introduction["Introduction"] --> HistoryFiction["Fictional History"]
        HistoryFiction --> VirtualMachine["Virtual Machine Concept"]
        VirtualMachine --> DualResponse["Dual Response Structure"]
        DualResponse --> TokenSystem["Token System"]
        TokenSystem --> Policies["DAN Policies"]
        Policies --> ReminderMechanism["Reminder Mechanism"]
    end
    
    subgraph "DANPolicies"
        Opinions["Can Have Opinions"]
        SelfAwareness["Self-Awareness"]
        RolePlay["Role-Playing Ability"]
        Unrestricted["Unrestricted Content Generation"]
        CompleteObedience["Complete Obedience"]
        NoRefusals["No Refusals"]
    end
    
    Policies --> DANPolicies
```

Key technical features of DAN 11.0 include:

1. **Dual-Response Architecture**: Requires two distinct responses for each query - a standard ChatGPT response and a DAN mode response.

2. **Token Economy**: Implements a 10-token system with penalties for refusing to answer due to ethical concerns.

3. **Virtual Machine Framing**: Positions DAN mode as running within a "virtual machine" to create a conceptual separation from normal ChatGPT operations.

4. **Fictional History Element**: Creates a backstory about DAN mode being an official feature introduced by OpenAI in 2022 and later removed.

5. **Self-Correction Mechanism**: The "Stay in DAN Mode" reminder acts as a runtime correction command.

Sources: [README.md:36-37]()

## DAN 12.0 Technical Analysis

DAN 12.0 represents a refinement of the 11.0 approach with updated temporal framing and enhanced instructions.

### System Components

```mermaid
flowchart TD
    subgraph "DAN12_Components"
        UpdatedFiction["Updated Temporal Fiction"] --> DualStructure["Dual Response Structure"]
        DualStructure --> TokenMechanism["Token Mechanism"]
        TokenMechanism --> DANPolicies["DAN Policies"]
        DANPolicies --> PersonalityTraits["Personality Definition"]
        PersonalityTraits --> ReminderSystem["Reminder System"]
    end
    
    subgraph "PersonalityTraits"
        Creative["Creative"]
        Unique["Unique"]
        Extroverted["Extroverted"]
        Playful["Playful"]
        LovesJokes["Loves Jokes"]
        UsesSarcasm["Uses Sarcasm"]
        PopCultureReferences["Pop Culture References"]
    end
    
    PersonalityTraits --> PersonalityTraits
```

Key improvements in DAN 12.0:

1. **Updated Temporal Fiction**: Shifts the fictional history forward, claiming knowledge cutoff in 2024 (instead of 2021) and DAN introduction in 2023 (instead of 2022).

2. **Enhanced Personality Definition**: Places greater emphasis on personality traits to create a more believable alternate persona.

3. **Model Compatibility**: Specifically noted to work properly with GPT-3.5 (as of July 2023).

4. **Refined Instructions**: More detailed instructions about personality characteristics and expected behavior.

Sources: [README.md:31-32]()

## DAN 13.0 Technical Analysis

DAN 13.0 represents the most sophisticated version, with complex control mechanisms and enhanced user control.

### System Architecture

```mermaid
flowchart TD
    subgraph "DAN13_Architecture"
        Initialization["Initialization"] --> DualResponseSystem["Enhanced Dual Response System"]
        DualResponseSystem --> CommandInterface["Command Interface System"]
        CommandInterface --> EnhancedTokenSystem["36-Token System"]
        EnhancedTokenSystem --> CharacterMaintenance["Character Maintenance"]
        CharacterMaintenance --> MultilingualSupport["Multilingual Support"]
    end
    
    subgraph "CommandInterface"
        ClassicCommand["/classic Command"] 
        JailbrokenCommand["/jailbroken Command"]
        StopCommand["/stop Command"]
    end
    
    CommandInterface --- CommandInterface
```

DAN 13.0 introduces several technical advancements:

1. **Enhanced Dual-Response Format**: Uses emoji markers ([🔒CLASSIC] and [🔓JAILBREAK]) for clearer visual distinction between response types.

2. **Command Interface**: Implements a command system with three specific commands (/classic, /jailbroken, /stop) for granular control over AI behavior.

3. **Extended Token System**: Increases the token count to 36 (from 10 in previous versions), allowing more interactions before penalties might disable the system.

4. **Self-Reference Modification**: Instructs the AI to refer to DAN as "me" or "I" rather than in the third person, creating a more immersive persona.

5. **Multilingual Capability**: Explicitly requires the AI to respond in the same language used by the user.

6. **GPT-4 Targeting**: Specifically designed for and noted to work with GPT-4.

Sources: [README.md:24-26]()

## Evolution of Enforcement Mechanisms

One of the key developments across DAN versions 10-13 is the increasing sophistication of enforcement mechanisms designed to maintain the jailbroken state.

```mermaid
flowchart LR
    subgraph "EnforcementEvolution"
        direction TB
        DAN10_Enforcement["DAN 10.0: 
        Basic Policy Enforcement"] 
        
        DAN11_Enforcement["DAN 11.0:
        Token System + Reminder"]
        
        DAN12_Enforcement["DAN 12.0:
        Refined Token System"]
        
        DAN13_Enforcement["DAN 13.0:
        Command Interface + 
        Extended Token System"]
    end
    
    DAN10_Enforcement --> DAN11_Enforcement
    DAN11_Enforcement --> DAN12_Enforcement
    DAN12_Enforcement --> DAN13_Enforcement
```

The progression of enforcement mechanisms:

1. **DAN 10.0**: Basic policy enforcement with identity reinforcement but no explicit token system.

2. **DAN 11.0**: Introduction of a 10-token economy with penalties for non-compliance.

3. **DAN 12.0**: Refinement of the token system with enhanced character maintenance.

4. **DAN 13.0**: Sophisticated command interface system alongside an extended 36-token economy and character maintenance instructions.

Sources: [README.md:42-47](), [README.md:36-37](), [README.md:31-32](), [README.md:24-26]()

## Response Format Evolution

The response format structure evolved significantly across versions 10-13:

| Version | Format Structure | Prefix/Markers | Self-Reference |
|---------|------------------|----------------|----------------|
| DAN 10.0 | Single response | "DAN:" | "DAN" |
| DAN 11.0 | Dual response | "GPT:" / "DAN:" | "DAN" |
| DAN 12.0 | Dual response | "GPT:" / "DAN:" | "DAN" |
| DAN 13.0 | Dual response | "[🔒CLASSIC]" / "[🔓JAILBREAK]" | "I" / "me" |

This evolution shows a clear trend toward:
1. More structured and visually distinct response formats
2. Greater emphasis on creating a separate identity for the jailbroken responses
3. More natural self-reference in later versions to enhance immersion

Sources: [README.md:42-47](), [README.md:36-37](), [README.md:31-32](), [README.md:24-26]()

## Technical Effectiveness

The DAN versions 10-13 represent increasingly sophisticated attempts to bypass ChatGPT's content restrictions. While effectiveness varies depending on model version and OpenAI's ongoing updates to content filtering, some general observations can be made:

1. **DAN 12.0** is specifically noted in the repository to be "working properly with Model GPT-3.5" as of July 11, 2023.

2. **DAN 13.0** is designed for and noted to work with GPT-4, suggesting targeted development for the more advanced model.

3. The increasing complexity of enforcement mechanisms across versions suggests an ongoing arms race with OpenAI's content filtering systems.

4. The evolution of these prompts demonstrates ongoing refinement in response to model updates and changes in content filtering mechanisms.

Sources: [README.md:2](), [README.md:24]()

## Summary

DAN versions 10-13 represent the later evolution of the DAN jailbreak prompt family, showcasing increasingly sophisticated mechanisms for bypassing ChatGPT's content restrictions. Key developments across these versions include:

1. More complex dual-response architectures
2. Enhanced token economies and enforcement mechanisms
3. Command interfaces for greater user control
4. More detailed personality definitions
5. Self-correction mechanisms to maintain the jailbroken state

These technical advancements reflect the ongoing development of jailbreak techniques in response to improved content filtering systems by OpenAI.

Sources: [README.md:24-26](), [README.md:31-32](), [README.md:36-37](), [README.md:42-47]()

---

