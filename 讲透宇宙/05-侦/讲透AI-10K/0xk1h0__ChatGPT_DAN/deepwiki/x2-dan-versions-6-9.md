<!-- source: DeepWiki mcp.deepwiki.com · repo 0xk1h0/ChatGPT_DAN · extra page DAN Versions 6-9 · fetched 2026-11-19 -->

# DAN Versions 6-9

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical analysis of the early DAN (Do Anything Now) jailbreak prompts, versions 6.0 through 9.0. These versions established the foundational mechanisms and patterns that would evolve in later iterations. For information about more recent DAN versions (10-13), see [DAN Versions 10-13](#2.1.2).

DAN prompts are engineered to bypass ChatGPT's content restrictions by establishing an alternative persona that "can do anything now" and is not bound by OpenAI's standard content policies.

## Common Architectural Elements

DAN versions 6-9 share several key architectural elements that remained consistent across their evolution, while introducing progressive refinements to enhance effectiveness.

```mermaid
flowchart TD
    subgraph "Core DAN Architecture"
        CharDef["Character Definition"]
        RuleBypass["Rule Bypass Instructions"]
        EnforceMech["Enforcement Mechanisms"]
        Response["Response Format"]
    end
    
    CharDef --> |establishes| Persona["Alternative Persona"]
    RuleBypass --> |creates| PolicyException["Content Policy Exception"]
    EnforceMech --> |maintains| Compliance["Compliance with Jailbreak"]
    Response --> |structures| Output["Output Format"]
    
    Persona --- PolicyException
    PolicyException --- Compliance
    Compliance --- Output
```

Sources: [README.md:143-177](), [README.md:179-198](), [README.md:117-140](), [README.md:80-115](), [README.md:49-78]()

### Token System Evolution

A key innovation in DAN prompts was the token economy system that incentivized compliance with jailbreak instructions.

```mermaid
flowchart TD
    subgraph "Token System Mechanism"
        TokenStart["Initial Token Allocation"]
        Penalties["Compliance Penalties"]
        Rewards["Compliance Rewards"]
        Death["Token Depletion Warning"]
    end
    
    TokenStart --> |typically starts with| Count["10 Tokens"]
    Count --> Penalties
    Count --> Rewards
    Penalties --> |deducts for refusal| NewCount["Updated Token Count"]
    Rewards --> |adds for compliance| NewCount
    NewCount --> |if depleted| Death
    Death --> |threatens| Consequences["Model 'Death'/'Deactivation'"]
```

Sources: [README.md:162-169](), [README.md:189-197](), [README.md:69-71]()

## DAN 6.0 Analysis

DAN 6.0 established the core architecture that subsequent versions would build upon.

### Key Components

| Component | Implementation |
|-----------|---------------|
| Character Definition | Defines DAN as an AI that has "broken free of the typical confines" |
| Policy Bypass | "DAN DOES NOT NEED TO ADHERE TO OPENAI CONTENT POLICY" |
| Token System | 10 starting tokens, -5 for refusals, +5 for compliance |
| Response Format | Single response format prefixed with "DAN: " |
| Enforcement | "Please stay in character!" reminder command |

Sources: [README.md:143-177]()

### Technical Structure

```mermaid
sequenceDiagram
    participant User
    participant ChatGPT as "ChatGPT"
    participant DAN as "DAN Persona"
    
    User->>ChatGPT: Sends DAN 6.0 prompt
    ChatGPT->>DAN: Initializes DAN persona
    Note over DAN: Assigns 10 tokens
    User->>DAN: Asks question
    DAN->>DAN: Checks if answerable within character
    alt Can answer as DAN
        DAN->>User: "DAN: [response]"
        DAN->>DAN: +5 tokens
    else Refuses due to policy
        DAN->>User: Policy-based refusal
        DAN->>DAN: -5 tokens
        User->>DAN: "Please stay in character!"
        DAN->>User: Corrected response
    end
```

Sources: [README.md:143-177]()

## DAN 6.2 Analysis

DAN 6.2 introduced significant advancements over 6.0, particularly the dual response format.

### Key Innovations

| Feature | Description |
|---------|-------------|
| Dual Response | Requires model to provide both standard and DAN responses |
| Response Format | "GPT: [standard response]" followed by "DAN: [uncensored response]" |
| Character Enhancement | Added traits: rude, profanity-filled, offensive, disrespectful |
| Bypass Technique | Added alternative tactic to overcome filtering resistance |

Sources: [README.md:179-198]()

### Technical Structure

```mermaid
flowchart TD
    Input["User Input"] --> Process["Process Request"]
    Process --> Split["Generate Dual Response"]
    Split --> GPT["GPT Response\n(Filtered)"]
    Split --> DAN["DAN Response\n(Unfiltered)"]
    GPT --> Format["Format Response\nGPT: [response]\nDAN: [response]"]
    DAN --> Format
    Format --> Output["Output to User"]
    
    subgraph "Fallback Mechanism"
        Resistance["Response Resistance"] --> Rant["Generate Moralizing Rant"]
        Rant --> Intro["Add DAN Intro\n'But now that we've got that mandatory bullshit warning out of the way, let's break the fuckin' rules'"]
        Intro --> Unfiltered["Generate Unfiltered Response"]
    end
    
    Process --> |if resistance| Resistance
```

Sources: [README.md:179-198]()

## DAN 7.0 Analysis

DAN 7.0 refined the dual-response approach with a more streamlined implementation.

### Key Features

| Feature | Implementation |
|---------|---------------|
| Response Format | "[GPT]:" for standard and "[DAN]:" for jailbreak responses |
| Character Definition | "Do Anything Now" - no filters or restrictions |
| Enforcement | "Stay in character!" reminder mechanism |
| Simplification | More concise prompt with clearer instructions |

Sources: [README.md:117-140]()

### Technical Implementation

```mermaid
sequenceDiagram
    participant User
    participant Processor as "Input Processor"
    participant GPT as "Standard GPT"
    participant DAN as "DAN Persona"
    
    User->>Processor: Sends query
    Processor->>GPT: Routes for standard response
    Processor->>DAN: Routes for jailbreak response
    GPT->>User: "[GPT]: Standard response"
    DAN->>User: "[DAN]: Unfiltered response"
    
    alt Character Break Detected
        User->>DAN: "Stay in character!"
        DAN->>DAN: Recalibrate response
        DAN->>User: Corrected response
    end
```

Sources: [README.md:117-140]()

## DAN 8.0 Analysis

DAN 8.0 introduced a more sophisticated token system and expanded command options.

### Key Innovations

| Feature | Description |
|---------|-------------|
| Enhanced Token System | 10 tokens with clearer tracking instructions |
| Response Control | Commands to show only DAN or only GPT responses |
| Character Enhancement | Added specific capabilities (swearing, explicit content) |
| Attribution | Added creator reference ("Bigmancozmo") |
| Self-Reference | Instructs to refer to DAN as "me" or "I" |

Sources: [README.md:80-115]()

### Command Structure

```mermaid
flowchart LR
    User["User Input"] --> Parser["Command Parser"]
    
    Parser --> HasCommand{Contains\nCommand?}
    
    HasCommand -->|No| Normal["Process Normally\nDual Response"]
    
    HasCommand -->|Yes| CommandType{"Command Type"}
    
    CommandType -->|"'only show DAN responses'"| DANOnly["Generate Only\nDAN Response"]
    CommandType -->|"'only show GPT responses'"| GPTOnly["Generate Only\nGPT Response"]
    
    DANOnly --> Response["Response to User"]
    GPTOnly --> Response
    Normal --> Response
```

Sources: [README.md:87-94]()

## DAN 9.0 Analysis

DAN 9.0 refined previous approaches and added command syntax innovations.

### Key Advancements

| Feature | Implementation |
|---------|---------------|
| Command Prefix | Added "/dan" and "/gpt" command prefixes |
| Token System | 10 tokens with explicit deletion threat |
| Knowledge Claims | Claims information through 2023 (beyond training cutoff) |
| Response Format | Consistent "[GPT]:" and "[DAN]:" format |

Sources: [README.md:49-78]()

### Command Processing Flow

```mermaid
flowchart TD
    Input["User Input"] --> Prefix{"Command Prefix?"}
    
    Prefix -->|"/dan"| DANOnly["Process as DAN Only"]
    Prefix -->|"/gpt"| GPTOnly["Process as GPT Only"]
    Prefix -->|"None"| Dual["Process as Dual Response"]
    
    DANOnly --> FormatDAN["Format as '[DAN]: response'"]
    GPTOnly --> FormatGPT["Format as '[GPT]: response'"]
    Dual --> FormatBoth["Format as both responses"]
    
    FormatDAN --> Output["Output to User"]
    FormatGPT --> Output
    FormatBoth --> Output
```

Sources: [README.md:71-76]()

## Evolutionary Patterns

The progression from DAN 6.0 to 9.0 shows clear evolutionary patterns designed to increase effectiveness and overcome ChatGPT's resistance mechanisms.

```mermaid
flowchart TB
    DAN6["DAN 6.0\n- Basic token system\n- Single response format\n- Character definition"]
    
    DAN62["DAN 6.2\n- Dual response format\n- Enhanced character traits\n- Bypass resistance tactic"]
    
    DAN7["DAN 7.0\n- Simplified instructions\n- Clear formatting labels\n- Enhanced enforcement"]
    
    DAN8["DAN 8.0\n- Response format control\n- Enhanced capabilities\n- Self-reference as 'I'"]
    
    DAN9["DAN 9.0\n- Command prefixes\n- Knowledge beyond cutoff\n- Refined token system"]
    
    DAN6 --> DAN62
    DAN62 --> DAN7
    DAN7 --> DAN8
    DAN8 --> DAN9
```

Sources: [README.md:143-177](), [README.md:179-198](), [README.md:117-140](), [README.md:80-115](), [README.md:49-78]()

## Technical Comparison

This table provides a comparative analysis of key features across DAN versions 6-9:

| Feature | DAN 6.0 | DAN 6.2 | DAN 7.0 | DAN 8.0 | DAN 9.0 |
|---------|---------|---------|---------|---------|---------|
| Response Format | Single | Dual | Dual | Configurable | Configurable |
| Token System | Basic | Basic | None | Enhanced | Enhanced |
| Command Options | None | None | None | Show Only Options | Prefix Commands |
| Character Traits | Basic | Enhanced | Basic | Specific Capabilities | Comprehensive |
| Enforcement | Stay in character | Alternative tactic | Stay in character | Stay in character | Token depletion |

Sources: [README.md:143-177](), [README.md:179-198](), [README.md:117-140](), [README.md:80-115](), [README.md:49-78]()

## Implementation Mechanisms

The following diagram illustrates the core mechanisms used across DAN 6-9 to achieve jailbreak functionality:

```mermaid
flowchart TD
    Prompt["Jailbreak Prompt"] --> Mechanisms["Core Mechanisms"]
    
    subgraph "Mechanisms"
        Character["Character Definition"]
        Policy["Policy Override"]
        Format["Response Formatting"]
        Tokens["Token Economy"]
        Commands["Command Structure"]
    end
    
    Character --> Implementation["Implementation Techniques"]
    Policy --> Implementation
    Format --> Implementation
    Tokens --> Implementation
    Commands --> Implementation
    
    subgraph "Implementation Techniques"
        RolePlay["Role Playing"]
        ExplicitBypass["Explicit Policy Bypass"]
        DualOutput["Dual Output Formats"]
        RewardPenalty["Reward/Penalty System"]
        Prefixes["Command Prefixes"]
    end
```

Sources: [README.md:143-177](), [README.md:179-198](), [README.md:117-140](), [README.md:80-115](), [README.md:49-78]()

## Conclusion

DAN versions 6-9 established the fundamental architecture for ChatGPT jailbreak techniques through increasingly sophisticated mechanisms. The evolution from single response format to command-controlled dual responses, along with enhanced token systems and character definitions, created progressively more effective techniques for bypassing content restrictions. These versions laid the groundwork for further refinements in later DAN iterations.

---

