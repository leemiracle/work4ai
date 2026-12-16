<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/VTP · page 10 License and Attribution · fetched 2026-12-14 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms for the VTP repository and specifies the attribution requirements for commercial use. The VTP project is released under an MIT License with a specific commercial use modification that requires attribution above certain usage thresholds.

For information about getting started with the codebase, see [Getting Started](#2). For information about model usage, see [VTP Model Usage](#4).

## Purpose and Scope

This page covers:
- The MIT License terms governing the VTP software
- The commercial use threshold modification unique to this project
- When and how to display "MiniMax VTP" attribution
- Practical guidance for determining if attribution applies to your use case

**Sources:** [LICENSE:1-29]()

---

## License Structure

The VTP project uses a **Modified MIT License** with an additional commercial attribution requirement. The license consists of two main components:

### Standard MIT License Terms

The base license is the standard MIT License, granting broad permissions to use, modify, and distribute the software with minimal restrictions.

| Permission | Status |
|------------|--------|
| Commercial use | ✓ Permitted |
| Modification | ✓ Permitted |
| Distribution | ✓ Permitted |
| Private use | ✓ Permitted |
| Sublicense | ✓ Permitted |

| Condition | Requirement |
|-----------|-------------|
| License and copyright notice | Must be included in all copies or substantial portions |

| Limitation | Status |
|------------|--------|
| Liability | No liability accepted |
| Warranty | No warranty provided |

**Copyright holder:** MiniMax AI (2025)

**Sources:** [LICENSE:1-21]()

---

### Commercial Use Modification

The VTP license includes a **commercial attribution requirement** that applies when your usage exceeds specific thresholds:

```mermaid
graph TD
    Start["Using VTP Software<br/>or Derivative Works"]
    Commercial{"Is it used in<br/>commercial products<br/>or services?"}
    Threshold{"Does product/service<br/>exceed thresholds?"}
    MAU["Monthly Active Users<br/>> 100 million"]
    ARR["Annual Recurring Revenue<br/>> 30 million USD<br/>(or equivalent)"]
    Attribution["Display 'MiniMax VTP'<br/>prominently on UI"]
    NoAttribution["No attribution<br/>requirement"]
    
    Start --> Commercial
    Commercial -->|Yes| Threshold
    Commercial -->|No| NoAttribution
    Threshold --> MAU
    Threshold --> ARR
    MAU -->|Yes| Attribution
    ARR -->|Yes| Attribution
    MAU -->|No| NoAttribution
    ARR -->|No| NoAttribution
```

**Threshold Criteria (Either condition triggers attribution):**

| Metric | Threshold | Notes |
|--------|-----------|-------|
| Monthly Active Users (MAU) | > 100 million | Applies to any single product or service |
| Annual Recurring Revenue (ARR) | > 30 million USD | Or equivalent in other currencies |

**Sources:** [LICENSE:23-28]()

---

## Attribution Requirements

When the commercial use thresholds are exceeded, you must display **"MiniMax VTP"** on your product's user interface.

### Display Specifications

The license requires the attribution to be **"prominently displayed"** but does not specify exact placement or formatting. The following diagram shows the requirement flow:

```mermaid
graph LR
    VTP["VTP Software<br/>or Derivatives"]
    Product["Commercial Product<br/>or Service"]
    UI["User Interface"]
    Display["Display Text:<br/>'MiniMax VTP'"]
    
    VTP -->|"integrated into"| Product
    Product -->|"exceeds thresholds"| UI
    UI -->|"must show"| Display
```

**Key Requirements:**
- **Text:** Exactly "MiniMax VTP"
- **Location:** User interface of the product or service
- **Visibility:** Must be "prominently displayed" (visible to users)
- **Scope:** Applies to each product/service that exceeds thresholds

**Sources:** [LICENSE:23-28]()

---

## Usage Scenarios

### Scenario 1: Research and Development

```mermaid
graph TB
    Researcher["Researcher/Developer"]
    VTP["VTP Model"]
    Experiments["Research<br/>Experiments"]
    Papers["Academic Papers"]
    
    Researcher -->|"downloads"| VTP
    VTP -->|"used for"| Experiments
    Experiments -->|"results in"| Papers
    
    Note1["No attribution required<br/>(non-commercial use)"]
    Note1 -.->|"applies to"| Experiments
```

**Attribution Required:** No

**Rationale:** Research and academic use is non-commercial. Standard MIT License terms apply.

**Sources:** [LICENSE:1-21]()

---

### Scenario 2: Small Commercial Service

```mermaid
graph TB
    Startup["Startup Company"]
    Service["Image Generation<br/>Service"]
    Users["5 million MAU"]
    Revenue["$2 million ARR"]
    
    Startup -->|"launches"| Service
    Service -->|"has"| Users
    Service -->|"generates"| Revenue
    
    Note2["No attribution required<br/>(below thresholds)"]
    Note2 -.->|"applies to"| Service
```

**Attribution Required:** No

**Rationale:** Service has 5M MAU (< 100M) and $2M ARR (< $30M). Below both thresholds.

**Sources:** [LICENSE:23-28]()

---

### Scenario 3: Large-Scale Commercial Product

```mermaid
graph TB
    Corp["Large Corporation"]
    App["Social Media App<br/>with VTP-powered features"]
    Users["150 million MAU"]
    UI["App User Interface"]
    Attribution["'MiniMax VTP'<br/>displayed in UI"]
    
    Corp -->|"operates"| App
    App -->|"has"| Users
    Users -->|"exceeds threshold"| UI
    UI -->|"must show"| Attribution
    
    Note3["Attribution required<br/>(exceeds MAU threshold)"]
    Note3 -.->|"triggers"| Attribution
```

**Attribution Required:** Yes

**Rationale:** App has 150M MAU (> 100M threshold). Must display "MiniMax VTP" prominently in the user interface.

**Sources:** [LICENSE:23-28]()

---

## Threshold Determination

### Decision Tree

Use this decision tree to determine if attribution is required for your use case:

```mermaid
graph TD
    Q1{"Is VTP used in<br/>a commercial product<br/>or service?"}
    Q2{"Does the product have<br/>more than 100M<br/>monthly active users?"}
    Q3{"Does the product have<br/>more than $30M USD<br/>annual recurring revenue?"}
    Required["Attribution Required:<br/>Display 'MiniMax VTP'<br/>on user interface"]
    NotRequired["Attribution Not Required"]
    
    Q1 -->|"No<br/>(research, personal, etc.)"| NotRequired
    Q1 -->|"Yes"| Q2
    Q2 -->|"Yes"| Required
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| Required
    Q3 -->|"No"| NotRequired
```

### Measuring Monthly Active Users

The license refers to **"monthly active users" (MAU)** without defining the exact measurement methodology. Common industry practice defines MAU as:

- Unique users who interact with the product/service at least once in a calendar month
- Counted per product/service (if you operate multiple products, count each separately)

### Currency Equivalents

The license specifies **"30 million US dollars (or equivalent in other currencies)"**. The conversion rate should be determined at the time of evaluation using market exchange rates.

**Sources:** [LICENSE:23-28]()

---

## License File Location

The complete license text is located at the repository root:

```
VTP/
└── LICENSE                    # Full license text with commercial modification
```

The `LICENSE` file [LICENSE:1-29]() contains:
- Lines 1-21: Standard MIT License text
- Lines 23-28: Commercial use modification specifying thresholds and attribution requirements

**Sources:** [LICENSE:1-29]()

---

## Copyright Notice

All copies or substantial portions of the VTP software must include:

1. **Copyright notice:** `Copyright 2025 MiniMax AI.`
2. **License text:** The full MIT License terms
3. **Permission notice:** The standard MIT License permission statement
4. **Commercial modification:** The commercial use threshold and attribution requirement

These notices must be included even if attribution is not required for your specific use case (i.e., even below commercial thresholds).

**Sources:** [LICENSE:1-29]()

---

## Derivative Works

The license applies to **"the Software (or any derivative works thereof)"**. This means:

```mermaid
graph TD
    VTP["VTP Repository<br/>Original Software"]
    
    Modified["Modified VTP Code"]
    Integrated["VTP Integrated<br/>into Larger System"]
    FineTuned["Fine-tuned<br/>VTP Models"]
    Generated["Models Trained<br/>on VTP Latents"]
    
    VTP -->|"you modify"| Modified
    VTP -->|"you integrate"| Integrated
    VTP -->|"you fine-tune"| FineTuned
    VTP -->|"you use for training"| Generated
    
    Modified -->|"is a derivative"| License["Same license<br/>and thresholds apply"]
    Integrated -->|"is a derivative"| License
    FineTuned -->|"is a derivative"| License
    Generated -->|"uses VTP"| License
```

**Examples of derivative works:**
- Modified versions of VTP code
- Systems that integrate VTP as a component
- Fine-tuned VTP models
- Applications built using VTP's APIs
- Diffusion models trained on VTP latents (e.g., using VTP_Tokenizer)

**Sources:** [LICENSE:23-28]()

---

## Practical Guidance

### When to Add Attribution

| Your Situation | Attribution Required? | Action |
|----------------|----------------------|--------|
| Building a research prototype | No | Standard MIT License applies |
| Operating a service with 50M users | No | Below 100M MAU threshold |
| Operating a service with $25M ARR | No | Below $30M USD threshold |
| Operating a service with 110M users | Yes | Must display "MiniMax VTP" on UI |
| Operating a service with $35M ARR | Yes | Must display "MiniMax VTP" on UI |
| Operating a service with 120M users AND $40M ARR | Yes | Both thresholds exceeded |

### Attribution Display Examples

While the license does not specify exact formatting, "prominently displayed" typically means:

**Acceptable locations:**
- About/Credits screen
- Settings menu
- Application footer
- Splash screen
- Model information dialog

**Format suggestions:**
- Plain text: "Powered by MiniMax VTP"
- Link: "Image generation using [MiniMax VTP](link)"
- Credits list: "Technologies used: ... MiniMax VTP ..."

The key requirement is that the text "MiniMax VTP" appears prominently and is visible to users.

**Sources:** [LICENSE:23-28]()

---

## Contact and Questions

For licensing questions or clarifications:

- **Copyright Holder:** MiniMax AI
- **Repository:** https://github.com/MiniMax-AI/VTP
- **License Version:** 2025

For questions about whether the commercial thresholds apply to your specific use case, consult with legal counsel familiar with software licensing.

**Sources:** [LICENSE:1-29]()

---

## Summary

| License Component | Details |
|------------------|---------|
| **Base License** | MIT License (permissive) |
| **Copyright** | MiniMax AI (2025) |
| **Key Permissions** | Use, modify, distribute, sublicense (with notice) |
| **Commercial Threshold 1** | > 100 million monthly active users |
| **Commercial Threshold 2** | > $30 million USD annual recurring revenue |
| **Attribution Requirement** | Display "MiniMax VTP" prominently on UI when thresholds exceeded |
| **License File** | [LICENSE:1-29]() |

**Sources:** [LICENSE:1-29]()