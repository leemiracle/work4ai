<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · extra page hookscore.py and the Five-Property Hook Panel · fetched 2026-12-01 -->

# hookscore.py and the Five-Property Hook Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-reel/hooks.json](skills/ig-reel/hooks.json)
- [skills/ig-reel/hookscore.py](skills/ig-reel/hookscore.py)

</details>



## Purpose and Scope

`skills/ig-reel/hookscore.py` is a programmatic utility designed to evaluate the first line of an Instagram Reel against five local heuristics [skills/ig-reel/hookscore.py:3-10](). Operating entirely locally via text analysis, it measures properties common to high-retention hooks—such as optimal word count, concrete markers, stakes, front-loaded payloads, and target orientation [skills/ig-reel/hookscore.py:6-10](). It functions as a local linter and ranker for hooks defined in files like `skills/ig-reel/hooks.json` or supplied via standard input/CLI arguments [skills/ig-reel/hookscore.py:26-31, skills/ig-reel/hooks.json:1-4]().

Sources: `[skills/ig-reel/hookscore.py:3-31]()`, `[skills/ig-reel/hooks.json:1-4]()`

---

## The Five-Property Scoring Architecture

The scoring script analyzes raw text strings using regex patterns and lookup sets to assign a score between `0` and `100` across its evaluation panel [skills/ig-reel/hookscore.py:24, 39-89]().

### 1. Length Check (`check_length`)
The `check_length(text)` function evaluates whether a hook can land before a user scrolls away, assuming a spoken speed of approximately 165 words per minute (`2.75` words per second) [skills/ig-reel/hookscore.py:121-135](). 
- **Ideal Word Count**: Between `5` and `12` words yield a maximum score of `100.0` [skills/ig-reel/hookscore.py:127-128]().
- **Penalties**: Word counts below `5` or above `12` incur linear score deductions [skills/ig-reel/hookscore.py:129-132](). Character lengths exceeding `60` characters (impacting two-line on-screen text display) subtract an additional `12` points [skills/ig-reel/hookscore.py:133-134]().

### 2. Specificity Check (`check_specificity`)
The `check_specificity(text)` function counts concrete markers using `NUMBER_RE`, `PROPER_RE`, `SPOKEN_NUMBERS`, and `MONEY_WORDS` [skills/ig-reel/hookscore.py:40-64, 138-148]().
- **Metrics**: Detects digits, currency symbols, percentages, proper nouns, and spelled-out quantities (e.g., "twenty grand", "zero dollars") [skills/ig-reel/hookscore.py:40-64, 140-143]().
- **Scoring**: Zero concrete markers return a base score of `15.0`; each detected marker increases the score via `clamp(45 + hits * 30)` [skills/ig-reel/hookscore.py:145]().

### 3. Stakes Check (`check_stakes`)
The `check_stakes(text)` function evaluates tension, cost, negation, and risk by matching tokens against the `STAKES` set [skills/ig-reel/hookscore.py:67-79, 151-155](). Words like `stop`, `lost`, `mistake`, `nobody`, and `secret` signal a consequence or an unconventional truth that encourages the viewer to keep watching [skills/ig-reel/hookscore.py:67-79]().

Sources: `[skills/ig-reel/hookscore.py:39-89]`, `[skills/ig-reel/hookscore.py:121-155]()`

---

## Data Flow and Evaluation Pipeline

Input hook text enters the script via CLI arguments, file inputs (`hooks.txt`), or stdin, where it is normalized and passed through regex matchers and heuristic scoring functions `[skills/ig-reel/hookscore.py:26-31, 116-120]()`.

```mermaid
graph TD
    A["CLI / Stdin Input"] --> B["words(text) [skills/ig-reel/hookscore.py:116]"]
    B --> C["check_length(text) [skills/ig-reel/hookscore.py:121]"]
    B --> D["check_specificity(text) [skills/ig-reel/hookscore.py:138]"]
    B --> E["check_stakes(text) [skills/ig-reel/hookscore.py:151]"]
    C --> F["clamp(score) [skills/ig-reel/hookscore.py:112]"]
    D --> F
    E --> F
    F --> G["Ranked Hook Panel Output"]

    sub-1["Natural Language Space to Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[skills/ig-reel/hookscore.py:26-31]`, `[skills/ig-reel/hookscore.py:112-155]()`

---

## Dealbreakers and Penalties

The scoring pipeline also inspects hooks for fatal anti-patterns using the `DEALBREAKERS` rule list [skills/ig-reel/hookscore.py:98-109](). If a hook contains disallowed constructs, specific penalty messages and score adjustments are triggered.

```mermaid
graph TD
    H["Raw Hook String"] --> I{"DEALBREAKERS Match [skills/ig-reel/hookscore.py:98]"}
    I -->|Match Found| J["Trigger DEALBREAKER Penalty [skills/ig-reel/hookscore.py:99-108]"]
    I -->|No Match| K["Pass to Heuristic Checks [skills/ig-reel/hookscore.py:121]"]
    J --> L["'stop scrolling' / Preambles / Greetings / Hashtags / Emojis [skills/ig-reel/hookscore.py:99-108]"]
    
    sub-2["Dealbreaker Filtering Architecture"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Recognized dealbreakers include:
- Opening with explicit retention demands like `"stop scrolling"` [skills/ig-reel/hookscore.py:99-100]().
- Video preambles such as `"in this video"` or `"I'm going to show you"` [skills/ig-reel/hookscore.py:101-102]().
- Conversational greetings (`"hey"`, `"hi"`, `"welcome"`) [skills/ig-reel/hookscore.py:103-104]() via `HASHTAG_RE` and `EMOJI_RE` [skills/ig-reel/hookscore.py:47-49, 105-108]().

Sources: `[skills/ig-reel/hookscore.py:47-49]`, `[skills/ig-reel/hookscore.py:98-109]()`

---

