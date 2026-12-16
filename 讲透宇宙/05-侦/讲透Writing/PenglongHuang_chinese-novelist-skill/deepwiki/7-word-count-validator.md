<!-- source: DeepWiki mcp.deepwiki.com · repo PenglongHuang/chinese-novelist-skill · page 7 Word Count Validator · fetched 2026-11-12 -->

# Word Count Validator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SKILL.md
- references/content-expansion.md
- scripts/check_chapter_wordcount.py

</details>



This page documents `scripts/check_chapter_wordcount.py`, the Python utility that enforces the minimum chapter length requirement during Stage 3 of the novel generation workflow. It covers the script's CLI interface, its two operating modes, the character counting algorithm, content extraction logic, the result data structure, and the output it produces.

For the Stage 3 loop that invokes this script, see [Stage 3: Automated Chapter Generation](#3.3). For the content expansion techniques referenced in the script's failure output, see [Content Expansion Techniques](#6.9).

---

## Role in the Workflow

The validator is invoked **twice per chapter** during Stage 3: once immediately after the chapter is drafted, and again after the polishing pass. If either check returns a word count below the minimum threshold, the skill must apply content expansion techniques and rewrite before continuing.

**Invocation points in `SKILL.md`:**

| Step | SKILL.md location | Purpose |
|------|-------------------|---------|
| After initial draft | [SKILL.md:153]() | Catch under-length chapters before polishing |
| After polishing pass | [SKILL.md:165]() | Confirm polishing did not reduce content below threshold |

**Diagram: Script Position in Chapter Production Pipeline**

```mermaid
flowchart TD
    WRITE["Write chapter body\n(3000–5000 Chinese chars target)"]
    CHECK1["check_chapter_wordcount.py\n&lt;chapter_file&gt;"]
    EXPAND["Apply content-expansion.md\ntechniques, rewrite"]
    POLISH["Polishing pass\n(remove AI-style artifacts)"]
    CHECK2["check_chapter_wordcount.py\n&lt;chapter_file&gt;"]
    DONE["Chapter complete"]

    WRITE --> CHECK1
    CHECK1 -->|"status == 'fail'"| EXPAND
    EXPAND --> WRITE
    CHECK1 -->|"status == 'pass'"| POLISH
    POLISH --> CHECK2
    CHECK2 -->|"status == 'fail'"| EXPAND
    CHECK2 -->|"status == 'pass'"| DONE
```

Sources: [SKILL.md:153](), [SKILL.md:165](), [scripts/check_chapter_wordcount.py:1-10]()

---

## CLI Interface

The script is invoked via the command line and supports two modes, selected by whether the first argument is `--all`.

```
# Single-file mode
python scripts/check_chapter_wordcount.py <file_path> [min_words]

# Batch mode
python scripts/check_chapter_wordcount.py --all <directory> [min_words]
```

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `file_path` | Yes (single mode) | — | Path to a `.md` chapter file |
| `--all` | Yes (batch mode) | — | Flag to enable directory scan |
| `directory` | Yes (batch mode) | — | Directory containing chapter files |
| `min_words` | No | `3000` | Minimum Chinese character count to pass |

Examples from the usage string [SKILL.md:185-192]():

```bash
python scripts/check_chapter_wordcount.py novels/故事/第01章.md
python scripts/check_chapter_wordcount.py novels/故事/第01章.md 3500
python scripts/check_chapter_wordcount.py --all novels/故事
python scripts/check_chapter_wordcount.py --all novels/故事 3500
```

Sources: [scripts/check_chapter_wordcount.py:146-174](), [SKILL.md:183-193]()

---

## Function Map

**Diagram: Functions and Their Relationships**

```mermaid
flowchart TD
    main["main()"]
    check_chapter["check_chapter(\nfile_path, min_words=3000\n) -> dict"]
    check_all["check_all_chapters(\ndirectory, pattern, min_words\n) -> list"]
    extract["extract_content_from_chapter(\nfile_path: Path\n) -> str"]
    count["count_chinese_words(\ntext: str\n) -> int"]
    print_results["print_results(\nresults: list, min_words\n)"]

    main -->|"--all flag"| check_all
    main -->|"single file"| check_chapter
    check_all -->|"iterates glob results"| check_chapter
    check_chapter --> extract
    extract --> count
    main --> print_results
    check_all --> print_results
```

Sources: [scripts/check_chapter_wordcount.py:20-174]()

---

## Content Extraction: `extract_content_from_chapter`

[scripts/check_chapter_wordcount.py:35-52]()

The function reads the file and locates the first heading line (`#...`) that also contains the character `章` (chapter). Everything after that line is treated as the body content to be measured.

**Algorithm:**

1. Read entire file as UTF-8 text.
2. Split into lines.
3. Scan lines for the first line starting with `#` and containing `章`.
4. Record `content_start = i + 1` (the line immediately after the heading).
5. Return `'\n'.join(lines[content_start:])`.

This means the chapter title itself is excluded from the word count. All subsequent content — including section metadata at the end of the chapter template — is included. This reflects the expectation that chapter files follow the structure defined by `references/chapter-template.md`.

Sources: [scripts/check_chapter_wordcount.py:35-52]()

---

## Character Counting: `count_chinese_words`

[scripts/check_chapter_wordcount.py:20-32]()

The function counts **CJK Unified Ideographs** only — punctuation, Latin characters, numbers, and spaces are excluded. The approach is:

1. Strip Markdown formatting syntax from the text.
2. Apply a regex to find all characters in the Unicode range `\u4e00`–`\u9fff`.
3. Return the length of the resulting list.

### Markdown Stripping Rules

| Construct | Regex pattern | Effect |
|-----------|---------------|--------|
| Headings | `#{1,6}\s*` | Removes `#` symbols |
| Bold | `\*\*(.*?)\*\*` | Keeps inner text |
| Italic | `\*(.*?)\*` | Keeps inner text |
| Strikethrough | `~~(.*?)~~` | Keeps inner text |
| Inline code | `` `(.*?)` `` | Keeps inner text |
| Links | `\[(.*?)\]\(.*?\)` | Keeps link label text |

After stripping, the character count regex is:

```python
chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
```

This range corresponds to the CJK Unified Ideographs block, which covers standard simplified and traditional Chinese characters used in prose.

Sources: [scripts/check_chapter_wordcount.py:20-32]()

---

## Single-File Check: `check_chapter`

[scripts/check_chapter_wordcount.py:55-82]()

`check_chapter(file_path, min_words=3000)` returns a result dictionary for one file.

### Result Dictionary Schema

| Key | Type | Values | Description |
|-----|------|--------|-------------|
| `file` | `str` | Any path string | Resolved file path |
| `exists` | `bool` | `True` / `False` | Whether the file was found on disk |
| `word_count` | `int` | ≥ 0 | Count of Chinese characters in body content |
| `status` | `str` | `'pass'` / `'fail'` / `'error'` | Validation outcome |
| `message` | `str` | Human-readable | Word count result or error description |

**Status assignment:**

```
status = 'pass' if word_count >= min_words else 'fail'
```

If the file does not exist, `exists` is set to `False`, `status` to `'error'`, and `word_count` to `0`.

Sources: [scripts/check_chapter_wordcount.py:55-82]()

---

## Batch Mode: `check_all_chapters`

[scripts/check_chapter_wordcount.py:85-99]()

`check_all_chapters(directory, pattern='第*.md', min_words=3000)` scans a directory for chapter files and runs `check_chapter` on each.

- Files are found using `Path.glob(pattern)`, where the default pattern `第*.md` matches the naming convention for chapter files (e.g., `第01章-标题.md`).
- Results are sorted by filename before processing.
- Returns a `list` of result dictionaries, one per matched file.

Sources: [scripts/check_chapter_wordcount.py:85-99]()

---

## Output: `print_results`

[scripts/check_chapter_wordcount.py:102-143]()

`print_results(results, min_words=3000)` formats a report to stdout.

### Per-Chapter Output

| Condition | Icon | Detail |
|-----------|------|--------|
| File not found | `❌` | Error message from `result['message']` |
| `status == 'pass'` | `✅` | `字数: N (✓ 达标)` |
| `status == 'fail'` | `⚠️` | `字数: N (✗ 不足，需要至少 M 字)` |

### Summary Line

```
总计: N 章 | P 章达标 | F 章不足 | 总字数: T
```

### Failure Hint Block

When any chapter fails, the script prints a list of expansion techniques and a reference to the content expansion guide:

```
⚠️  有 F 章内容不足 M 字，建议使用扩充技巧:
   - 添加细节描写（环境、心理、动作）
   - 增加对话场景
   - 扩展人物内心活动
   - 补充背景故事

   参考: references/content-expansion.md
```

This directly links the tool's output to the `references/content-expansion.md` guide (see [Content Expansion Techniques](#6.9) for full documentation of those techniques).

Sources: [scripts/check_chapter_wordcount.py:102-143]()

---

## Platform Compatibility

The script includes a Windows compatibility fix at startup [scripts/check_chapter_wordcount.py:13-17]():

```python
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
```

This re-wraps `stdout` and `stderr` as UTF-8 streams to prevent encoding errors when printing Chinese characters on Windows terminals that default to a different code page.

Sources: [scripts/check_chapter_wordcount.py:13-17]()

---

## Summary Diagram: Data Flow Through the Validator

```mermaid
flowchart LR
    FILE["Chapter .md file\nnovels/[name]/第XX章-title.md"]

    subgraph "extract_content_from_chapter()"
        READLINE["Read file as UTF-8"]
        SCAN["Scan lines for\nfirst '#' + '章' heading"]
        SLICE["Slice content after heading line"]
    end

    subgraph "count_chinese_words()"
        STRIP["Strip Markdown syntax\n(headings, bold, italic, links...)"]
        REGEX["findall r'[\\u4e00-\\u9fff]'"]
        COUNT["Return len(matches)"]
    end

    subgraph "check_chapter()"
        COMPARE["word_count >= min_words?"]
        DICT["Return result dict\n{file, exists, word_count, status, message}"]
    end

    PRINT["print_results()\nFormatted report + expansion hints"]

    FILE --> READLINE --> SCAN --> SLICE --> STRIP --> REGEX --> COUNT --> COMPARE --> DICT --> PRINT
```

Sources: [scripts/check_chapter_wordcount.py:20-82](), [scripts/check_chapter_wordcount.py:102-143]()