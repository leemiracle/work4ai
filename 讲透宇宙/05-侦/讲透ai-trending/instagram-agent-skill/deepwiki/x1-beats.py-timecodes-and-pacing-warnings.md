<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · extra page beats.py: Timecodes and Pacing Warnings · fetched 2026-12-01 -->

# beats.py: Timecodes and Pacing Warnings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-reel/beats.py](skills/ig-reel/beats.py)

</details>



## Purpose and Scope
`beats.py` converts raw Instagram Reel script text into a timed beat sheet prior to recording [skills/ig-reel/beats.py:3-4](). It estimates line durations via words-per-minute (WPM) calculations, generates running timecodes, and applies a suite of diagnostic rules to flag edit-killing pacing defects: hooks exceeding the 3-second attention threshold, static frames lacking visual changes, consecutive abstract blocks, duration deltas against a target, and loop potential [skills/ig-reel/beats.py:5-9]().

Sources: [skills/ig-reel/beats.py:1-22]()

---

## Command Line Interface and Usage
The script accepts raw text files or piped standard input, allowing flexible integration into drafting workflows [skills/ig-reel/beats.py:16-22]().

```bash
python3 skills/ig-reel/beats.py script.txt
python3 skills/ig-reel/beats.py script.txt --target 30
python3 skills/ig-reel/beats.py script.txt --wpm 185 --target 45
pbpaste | python3 skills/ig-reel/beats.py -
python3 skills/ig-reel/beats.py script.txt --json
```

Default parameters evaluate scripts at `165` WPM (words per minute), with a `3.0`-second hook window (`HOOK_WINDOW`), a `4.0`-second maximum beat duration before flagging static frames (`MAX_BEAT`), and an abstract run threshold of `3` consecutive beats (`ABSTRACT_RUN`) [skills/ig-reel/beats.py:11-14](), [skills/ig-reel/beats.py:40-42]().

Sources: [skills/ig-reel/beats.py:11-43]()

---

## Core Regex Patterns and Lexical Constants
To parse text into discrete words, sentences, and checkable data points, `beats.py` defines precise regular expressions and a stopword filter [skills/ig-reel/beats.py:29-38]().

*   `WORD_RE`: Matches alphanumeric tokens, dollar signs, percent signs, and apostrophes [skills/ig-reel/beats.py:29-29](). Currency formatting such as `$18,000` is handled by stripping internal commas before word counting so that spoken numbers map correctly to temporal estimates [skills/ig-reel/beats.py:46-47]().
*   `SENT_RE`: Splits text blocks on terminal punctuation (`.`, `!`, `?`) [skills/ig-reel/beats.py:30-30]().
*   `CONCRETE_RE`: Identifies checkable entities: monetary values (`$\s?\d`), numeric strings (`\b\d[\d,.]*\b`), and capitalized proper nouns (`(?<!^)\b[A-Z][a-z]{2,}\b`) [skills/ig-reel/beats.py:31-31]().
*   `STOPWORDS`: A set of common English articles, pronouns, prepositions, and auxiliary verbs excluded during loop detection comparisons [skills/ig-reel/beats.py:32-38]().

Sources: [skills/ig-reel/beats.py:29-38]()

---

## Architectural Data Flow
The analysis pipeline transforms raw input strings into structured beat dictionaries containing start times, durations, word counts, concrete data densities, structural labels, and warning flags [skills/ig-reel/beats.py:85-175]().

```mermaid
graph TD
    A["RawScriptInput"] --> B["split_beats(raw, wps)"]
    B --> C["analyse(raw, wpm, target)"]
    C --> D["WordCounting&DurationAssignment"]
    C --> E["StructuralLabeling(HOOK, MID, CTA)"]
    C --> F["PacingWarningEvaluation"]
    C --> G["LoopDetection"]
    F --> H["BeatSheetOutputDict"]
    G --> H
    
    Sources: [skills/ig-reel/beats.py:60-175]
```

### Script Parsing & Beat Splitting
The function `split_beats(raw, wps)` evaluates raw lines [skills/ig-reel/beats.py:60-82](). If a line's duration exceeds `1.5` times `MAX_BEAT`, it decomposes the paragraph into individual sentences using `SENT_RE`, grouping them into logical beats that respect the `MAX_BEAT` temporal ceiling [skills/ig-reel/beats.py:66-81]().

Sources: [skills/ig-reel/beats.py:60-82]()

---

## Pacing Warning Heuristics and Rules
The `analyse()` function checks four distinct failure modes that degrade viewer retention [skills/ig-reel/beats.py:85-175]().

```mermaid
graph TD
    I["analyse(raw, wpm, target)"] --> J["HookWindowCheck"]
    I --> K["StaticFrameCheck"]
    I --> L["AbstractRunCheck"]
    I --> M["LoopDetectionCheck"]
    
    J --> J1["Flag if Beat 1 > 3.0s or lacks concrete data"]
    K --> K1["Flag if any beat duration > 4.0s"]
    L --> L1["Flag if 3+ consecutive beats have 0 concrete items"]
    M --> M1["Check overlap of non-stopword hook and final beat"]
    
    Sources: [skills/ig-reel/beats.py:118-158]
```

1.  **Hook Window Violation**: If the first beat exceeds `HOOK_WINDOW` (`3.0s`) or contains zero concrete items (`concrete == 0`), the script flags that the hook fires after viewers have scrolled away [skills/ig-reel/beats.py:119-126]().
2.  **Static Frames**: Any individual beat with `dur > MAX_BEAT` (`4.0s`) generates a static frame warning, indicating an extended span on a single visual idea [skills/ig-reel/beats.py:128-135]().
3.  **Abstract Runs**: If `ABSTRACT_RUN` (`3`) consecutive beats pass without containing a number, price, or proper noun (`concrete == 0`), a warning notes the lack of checkable substance [skills/ig-reel/beats.py:137-146]().
4.  **Loop/Replay Detection**: Compares non-stopword tokens in the first beat against the final beat [skills/ig-reel/beats.py:148-157](). Matching terms validate a loop structure, providing seamless replays that drive algorithmic reach [skills/ig-reel/beats.py:152-154]().

Sources: [skills/ig-reel/beats.py:118-175]()

---

