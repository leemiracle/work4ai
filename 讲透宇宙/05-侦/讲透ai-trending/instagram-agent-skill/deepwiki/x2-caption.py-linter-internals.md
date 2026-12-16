<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · extra page caption.py Linter Internals · fetched 2026-12-01 -->

# caption.py Linter Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-caption/caption.py](skills/ig-caption/caption.py)

</details>



This page covers the technical internals of `skills/ig-caption/caption.py`, the local Python utility used to lint Instagram captions against feed constraints without relying on posting APIs [skills/ig-caption/caption.py:1-22](). It details the text analysis pipeline, the regex pattern definitions, the visual feed emulator, and the rule-based PASS/WARN/FAIL evaluation logic.

---

## 1. Pipeline Architecture: `analyse()` and `render()`

The linter operates by ingesting raw caption text (either from a file, standard input, or clipboard) and passing it through a dual-phase execution pipeline: text extraction/metric computation (`analyse()`) and visual feed rendering (`render_box()`) [skills/ig-caption/caption.py:61-149]().

```mermaid
graph TD
    Input["Raw Caption Text"] --> Read["Text Ingestion stdin/file"]
    Read --> Strip["Text Stripping & Normalization"]
    Strip --> VisWin["visible_window text, cut"]
    Strip --> Metrics["Extraction Regex Matchers"]
    VisWin --> RenderBox["render_box window, truncated"]
    Metrics --> Analyse["analyse text, cut, keywords"]
    VisWin --> Analyse
    Analyse --> Verdicts["Check Evaluation PASS/WARN/FAIL"]
    
    subgraph NaturalLanguageSpace
        Input
    end

    subgraph CodeEntitySpace
        Read
        Strip
        VisWin
        Metrics
        RenderBox
        Analyse
        Verdicts
    end
```

### Text Extraction and Windowing
- `visible_window(text, cut)`: Extracts the characters visible in the Instagram feed before the `... more` cutoff [skills/ig-caption/caption.py:61-64](). Instagram cuts mid-word; `visible_window` preserves this behavior by slicing strings directly at `cut` (defaulting to `TRUNCATE = 125` characters) [skills/ig-caption/caption.py:31]().
- `render_box(window, truncated, out, width)`: Formats the visible text into an ASCII bounding box (`width=52`) to simulate the mobile feed experience for the reviewer [skills/ig-caption/caption.py:67-76]().

Sources: `[skills/ig-caption/caption.py:30-76]()`

---

## 2. Regex Patterns and Lexical Constants

`caption.py` defines global configuration limits, regular expression matching engines, and regex-based intent structures to parse caption semantics.

```mermaid
graph TD
    Consts["Global Limits LIMIT=2200, TRUNCATE=125, HASHTAG_LIMIT=5"] --> Matchers
    Matchers --> HashRE["HASHTAG_RE r'(?:^|\s)(#[A-Za-z0-9_]+)'"]
    Matchers --> MentionRE["MENTION_RE r'(?:^|\s)(@[A-Za-z0-9_.]+)'"]
    Matchers --> LinkRE["LINK_RE URL & Domain Pattern"]
    Matchers --> EmojiRE["EMOJI_RE Unicode Range Matcher"]
    Matchers --> ConcreteRE["CONCRETE_RE Numbers & Capitalized Words"]
    Matchers --> AskPatterns["ASKS Array of CTA Regex Patterns"]
    Matchers --> FillerTags["FILLER_TAGS Set of Generic Hashtags"]

    subgraph NaturalLanguageSpace
        AskPatterns
        FillerTags
    end

    subgraph CodeEntitySpace
        Consts
        HashRE
        MentionRE
        LinkRE
        EmojiRE
        ConcreteRE
    end
```

### Constant and Pattern Specifications
- **Hard Limits**: `LIMIT = 2200` (Instagram maximum character limit), `TRUNCATE = 125` (feed preview window), and `HASHTAG_LIMIT = 5` (Instagram's cap per post/reel) [skills/ig-caption/caption.py:30-36]().
- **Entity Extractors**:
  - `HASHTAG_RE`: Matches hashtag tokens prefixed with whitespace or start-of-line [skills/ig-caption/caption.py:38]().
  - `MENTION_RE`: Matches account handles (`@username`) [skills/ig-caption/caption.py:39]().
  - `LINK_RE`: Captures HTTP/HTTPS URLs, `www.` links, and common TLD domains (`.com`, `.ai`, `.app`, etc.) [skills/ig-caption/caption.py:40-41]().
  - `EMOJI_RE`: Scans the Unicode emoji block ranges (`[\U0001F300-\U0001FAFF]`) [skills/ig-caption/caption.py:42]().
  - `CONCRETE_RE`: Identifies digits, currency amounts, or capitalized word sequences in the visible window to verify hook concreteness [skills/ig-caption/caption.py:43]().
- **Call-to-Action (CTA) Asks (`ASKS`)**: Tuple list of compiled regex patterns mapped to semantic CTA categories (e.g., comment keyword, DM me, save this, share this, follow, link in bio, swipe/tap, answer a question) [skills/ig-caption/caption.py:45-54]().
- **Filler Tags (`FILLER_TAGS`)**: A lookup set containing generic algorithmic tags (e.g., `#viral`, `#fyp`, `#explore`, `#trending`) that dilute topic relevance [skills/ig-caption/caption.py:56-58]().

Sources: `[skills/ig-caption/caption.py:30-58]()`

---

## 3. Check Panel and Verdict Rules

The `analyse()` function iterates through extracted tokens and evaluates structural compliance, returning an array of check dictionaries containing the check name, status (`PASS`, `WARN`, or `FAIL`), and a diagnostic detail string [skills/ig-caption/caption.py:79-149]().

| Check Name | Status Conditions | Evaluation Criteria |
| :--- | :--- | :--- |
| `LENGTH` | `FAIL` / `PASS` | Evaluates if total character count exceeds `LIMIT = 2200` [skills/ig-caption/caption.py:100-102](). |
| `FIRST LINE` | `FAIL` / `WARN` / `PASS` | Fails if the caption opens blank or on a hashtag/mention. Warns if the first line exceeds the `TRUNCATE` window (mid-thought cut). Passes if it lands whole within the window [skills/ig-caption/caption.py:104-114](). |
| `HOOK IS CONCRETE` | `PASS` / `WARN` | Passes if `CONCRETE_RE` matches numbers, currency, or proper nouns in the `visible_window()`; warns otherwise [skills/ig-caption/caption.py:116-118](). |
| `HASHTAGS` | `FAIL` / `WARN` / `PASS` | Fails if tag count exceeds `HASHTAG_LIMIT` (5). Warns if at the cap with generic tags or if generic filler tags are present. Passes otherwise [skills/ig-caption/caption.py:120-130](). |
| `TAG PLACEMENT` | `PASS` / `WARN` | Warns if any hashtag appears inside the visible window (wasting feed real estate); passes if placed below the fold [skills/ig-caption/caption.py:132-138](). |
| `LINKS` | `WARN` / `PASS` | Warns if any non-clickable URLs or web links are present in the caption body [skills/ig-caption/caption.py:140-142](). |
| `ONE ASK` | `PASS` / `WARN` | Passes if exactly one CTA (`ASKS`) is detected. Warns if zero or multiple CTAs are found [skills/ig-caption/caption.py:144-149](). |

Sources: `[skills/ig-caption/caption.py:79-149]()`

---

