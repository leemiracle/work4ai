<!-- source: DeepWiki mcp.deepwiki.com · repo sindresorhus/awesome · page 4 Badge System · fetched 2026-11-19 -->

# Badge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)
- [media/badge.ai](media/badge.ai)
- [media/badge.svg](media/badge.svg)
- [media/mentioned-badge.sketch](media/mentioned-badge.sketch)
- [media/mentioned-badge.svg](media/mentioned-badge.svg)

</details>



The badge system provides visual identity markers for awesome lists and featured projects through two badge types hosted at awesome.re. The system consists of five SVG badge variants: three awesome badges ([media/badge.svg](), [media/badge-flat.svg](), [media/badge-flat2.svg]()) for lists and two mentioned badges ([media/mentioned-badge.svg](), [media/mentioned-badge-flat.svg]()) for projects. Implementation follows standardized markdown patterns defined in [awesome.md:11-53]().

Related pages: [The Awesome Philosophy](#1.2), [Contributing to Awesome](#2), [Badge Usage Guidelines](#4.1), [Badge Assets and Variants](#4.2).

## Badge Types and File Structure

### Awesome Badge Files

**Purpose**: Identifies lists meeting awesome standards defined in [awesome.md:1-86]().

**File Structure**:
```
media/
├── badge.svg          # Regular variant (default)
├── badge-flat.svg     # Flat variant
├── badge-flat2.svg    # Alternative flat variant
└── badge.ai           # Source design file
```

**Markdown Implementation**:
```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)
```

**Usage Requirements** (from [awesome.md:19]()):
- Placement: Top of list README, next to title
- Modification: Prohibited per [awesome.md:29]()
- Eligibility: Lists included in [readme.md]() or allowed for private lists

Sources: [awesome.md:11-30](), [media/badge.svg:1-2](), [media/badge-flat.svg](), [media/badge-flat2.svg]()

### Mentioned Badge Files

**Purpose**: Indicates project featured in an awesome list (not for lists themselves, per [awesome.md:33]()).

**File Structure**:
```
media/
├── mentioned-badge.svg       # Regular variant
├── mentioned-badge-flat.svg  # Flat variant
└── mentioned-badge.sketch    # Source design file
```

**Markdown Template**:
```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge-flat.svg)](https://github.com/<INSERT LIST URL>)
```

**Implementation Example** (from [awesome.md:48]()):
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

**Requirements**:
- Placeholders: Must fill `<INSERT LIST NAME>` and `<INSERT LIST URL>` from [awesome.md:38-42]()
- Usage: Optional for projects per [awesome.md:51]()
- Modification: Prohibited per [awesome.md:53]()

Sources: [awesome.md:31-53](), [media/mentioned-badge.svg:1-2](), [media/mentioned-badge-flat.svg]()

## Badge Markdown Syntax Bridge

This diagram maps badge types to their markdown implementations and hosting URLs:

```mermaid
graph LR
    subgraph "Badge Files"
        BSvg["media/badge.svg"]
        BFlat["media/badge-flat.svg"]
        BFlat2["media/badge-flat2.svg"]
        MSvg["media/mentioned-badge.svg"]
        MFlat["media/mentioned-badge-flat.svg"]
    end
    
    subgraph "Hosted URLs"
        URL1["awesome.re/badge.svg"]
        URL2["awesome.re/badge-flat.svg"]
        URL3["awesome.re/badge-flat2.svg"]
        URL4["awesome.re/mentioned-badge.svg"]
        URL5["awesome.re/mentioned-badge-flat.svg"]
    end
    
    subgraph "Markdown Syntax"
        MD1["[![Awesome](URL)](awesome.re)"]
        MD2["[![Mentioned in LIST](URL)](github.com/LIST_URL)"]
    end
    
    subgraph "Implementation Location"
        List["Awesome List README.md"]
        Project["Featured Project README.md"]
    end
    
    BSvg --> URL1
    BFlat --> URL2
    BFlat2 --> URL3
    MSvg --> URL4
    MFlat --> URL5
    
    URL1 --> MD1
    URL2 --> MD1
    URL3 --> MD1
    URL4 --> MD2
    URL5 --> MD2
    
    MD1 --> List
    MD2 --> Project
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

## Badge Visual Specifications

### SVG Technical Details

**Awesome Badge** ([media/badge.svg:1]()):
- Dimensions: 110×20 pixels
- Format: SVG with embedded styles
- Colors: `#CCA6C4` (left section), `#494368` (right section)
- Text: "awesome" in left section
- Structure: Uses `<mask>`, `<linearGradient>`, and `<path>` elements

**Mentioned Badge** ([media/mentioned-badge.svg:1]()):
- Dimensions: 110×20 pixels  
- Format: SVG with embedded filters and gradients
- Colors: `#CCA6C4` (left section), `#494368` (right section)
- Text: "mentioned in" (left), "Awesome" (right)
- Effects: Uses `<filter>`, `<linearGradient>`, and shadow effects

### Design Source Files

| Badge Type | Source File | Format | Purpose |
|------------|-------------|--------|---------|
| Awesome | [media/badge.ai]() | Adobe Illustrator | Editable source for badge.svg variants |
| Mentioned | [media/mentioned-badge.sketch]() | Sketch | Editable source for mentioned-badge.svg variants |

### Badge Variant Comparison

```mermaid
graph TD
    subgraph "Awesome Badge Variants"
        Regular["badge.svg<br/>Default style with gradients"]
        Flat["badge-flat.svg<br/>Flat design variant"]
        Flat2["badge-flat2.svg<br/>Alternative flat design"]
    end
    
    subgraph "Mentioned Badge Variants"
        MRegular["mentioned-badge.svg<br/>Default style with shadow"]
        MFlat["mentioned-badge-flat.svg<br/>Flat design variant"]
    end
    
    subgraph "Selection Criteria"
        Choice["List maintainer or project owner choice"]
        Style["Match repository aesthetic"]
    end
    
    Choice --> Regular
    Choice --> Flat
    Choice --> Flat2
    Choice --> MRegular
    Choice --> MFlat
    Style --> Choice
```

Sources: [media/badge.svg:1](), [media/badge-flat.svg](), [media/badge-flat2.svg](), [media/mentioned-badge.svg:1](), [media/mentioned-badge-flat.svg]()

## Badge Implementation Rules

### awesome.md Specification Compliance

The following rules from [awesome.md]() govern badge usage:

**Awesome Badge Rules**:
1. **Placement**: "Add an awesome badge to the top of your list, right next to the title" ([awesome.md:19]())
2. **Modification**: "The badges should not be modified in any way" ([awesome.md:29]())
3. **Eligibility**: "You are allowed to use the badge on lists not included here and also on private lists" ([awesome.md:27]())
4. **Linking**: Must link to `https://awesome.re` ([awesome.md:22-24]())

**Mentioned Badge Rules**:
1. **Audience**: "This badge is intended for projects featured in an Awesome list (**not for Awesome lists themselves**)" ([awesome.md:33]())
2. **Template**: Must fill placeholders: `<INSERT LIST NAME>` and `<INSERT LIST URL>` ([awesome.md:38-42]())
3. **Modification**: "The badges should not be modified in any way" ([awesome.md:53]())
4. **Optional**: "It's totally optional for projects" ([awesome.md:33]())
5. **Encouragement**: "If you're an Awesome list maintainer, you could encourage projects in your list to add the badge" ([awesome.md:51]())

### Implementation Enforcement

```mermaid
graph TD
    subgraph "Badge Addition Workflow"
        Maintainer["List Maintainer"]
        Project["Project Owner"]
    end
    
    subgraph "Awesome Badge Process"
        AddList["Add list to readme.md"]
        PlaceBadge["Place badge in list README"]
        LinkAwesome["Link to awesome.re"]
        CheckMod["Verify no modifications"]
    end
    
    subgraph "Mentioned Badge Process"
        Featured["Project featured in list"]
        Optional["Project owner decides"]
        FillTemplate["Fill template placeholders"]
        LinkList["Link to github.com/LIST_URL"]
        CheckModM["Verify no modifications"]
    end
    
    Maintainer --> AddList
    AddList --> PlaceBadge
    PlaceBadge --> LinkAwesome
    LinkAwesome --> CheckMod
    
    Maintainer -.->|"Encourages"| Optional
    Featured --> Optional
    Optional -->|"If yes"| FillTemplate
    FillTemplate --> LinkList
    LinkList --> CheckModM
```

Sources: [awesome.md:11-53]()

### Placeholder Substitution Example

**Template** ([awesome.md:40-42]()):
```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
```

**Substitution Steps**:
1. Replace `<INSERT LIST NAME>` with list display name (e.g., "Node.js")
2. Replace `<INSERT LIST URL>` with GitHub repository path (e.g., "sindresorhus/awesome-nodejs")

**Result** ([awesome.md:48]()):
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:38-49]()

## Badge Ecosystem Integration

### File Reference Network

```mermaid
graph TB
    subgraph "Repository Files"
        AwesomeMd["awesome.md<br/>Lines 11-53: Badge specs"]
        ReadmeMd["readme.md<br/>Lists 1000+ repositories"]
        ContribMd["contributing.md<br/>Contribution workflow"]
        MediaDir["media/<br/>Badge SVG files"]
    end
    
    subgraph "External Hosting"
        AwesomeRe["awesome.re domain<br/>Badge CDN endpoint"]
    end
    
    subgraph "Consumer Repositories"
        Lists["Awesome List READMEs<br/>Contains badge.svg reference"]
        Projects["Project READMEs<br/>Contains mentioned-badge.svg"]
    end
    
    AwesomeMd -->|"Defines syntax"| Lists
    AwesomeMd -->|"Defines syntax"| Projects
    MediaDir -->|"Hosted at"| AwesomeRe
    AwesomeRe -->|"Referenced by"| Lists
    AwesomeRe -->|"Referenced by"| Projects
    ReadmeMd -.->|"Links to"| Lists
    ContribMd -.->|"References"| AwesomeMd
```

Sources: [awesome.md:11-53](), [readme.md](), [contributing.md]()

### Badge URL Pattern

| Component | Pattern | Example |
|-----------|---------|---------|
| Protocol | `https://` | `https://` |
| Domain | `awesome.re` | `awesome.re` |
| Badge Path | `/badge.svg` or `/mentioned-badge.svg` | `/badge-flat.svg` |
| Link Target | `(https://awesome.re)` or `(https://github.com/USER/REPO)` | `(https://awesome.re)` |

**Full Awesome Badge Syntax**:
```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
```

**Full Mentioned Badge Syntax**:
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

## Technical Implementation Details

### Badge Variants and URLs

The badge system provides multiple visual styles to accommodate different design preferences:

| Badge Type | Regular | Flat | Flat Alternative |
|------------|---------|------|------------------|
| Awesome | `https://awesome.re/badge.svg` | `https://awesome.re/badge-flat.svg` | `https://awesome.re/badge-flat2.svg` |
| Mentioned | `https://awesome.re/mentioned-badge.svg` | `https://awesome.re/mentioned-badge-flat.svg` | N/A |

### Markdown Implementation Patterns

```markdown
# Awesome Badge Implementation
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)

# Mentioned Badge Template
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge-flat.svg)](https://github.com/<INSERT LIST URL>)

# Mentioned Badge Example
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

---

