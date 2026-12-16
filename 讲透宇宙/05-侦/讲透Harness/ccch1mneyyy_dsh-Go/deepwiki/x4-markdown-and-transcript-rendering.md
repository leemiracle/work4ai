<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · extra page Markdown and Transcript Rendering · fetched 2026-11-13 -->

# Markdown and Transcript Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/en-09-appearance.md](app/assets/skills/dsh-go-guide/en-09-appearance.md)
- [app/assets/skills/dsh-go-guide/zh-09-appearance.md](app/assets/skills/dsh-go-guide/zh-09-appearance.md)
- [app/lib/ui/bots/bot_chat_kit.dart](app/lib/ui/bots/bot_chat_kit.dart)
- [app/lib/ui/chat/chat_header.dart](app/lib/ui/chat/chat_header.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui.dart](app/lib/ui/chat/dsh_ui/dsh_ui.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_model.dart](app/lib/ui/chat/dsh_ui/dsh_ui_model.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_reply.dart](app/lib/ui/chat/dsh_ui/dsh_ui_reply.dart)
- [app/lib/ui/chat/dsh_ui/dsh_ui_widgets.dart](app/lib/ui/chat/dsh_ui/dsh_ui_widgets.dart)
- [app/lib/ui/chat/render/markdown_body.dart](app/lib/ui/chat/render/markdown_body.dart)
- [app/lib/ui/chat/render/stream_repair.dart](app/lib/ui/chat/render/stream_repair.dart)
- [app/lib/ui/chat/render/table_syntax.dart](app/lib/ui/chat/render/table_syntax.dart)
- [app/lib/ui/chat/widgets/assistant_message.dart](app/lib/ui/chat/widgets/assistant_message.dart)
- [app/lib/ui/chat/widgets/thinking_pill.dart](app/lib/ui/chat/widgets/thinking_pill.dart)
- [app/test/chat/chat_header_measurement_test.dart](app/test/chat/chat_header_measurement_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_chat_test.dart](app/test/chat/dsh_ui/dsh_ui_chat_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_golden_test.dart](app/test/chat/dsh_ui/dsh_ui_golden_test.dart)
- [app/test/chat/dsh_ui/dsh_ui_model_test.dart](app/test/chat/dsh_ui/dsh_ui_model_test.dart)
- [app/test/chat/goldens/components_dark.png](app/test/chat/goldens/components_dark.png)
- [app/test/chat/goldens/components_light.png](app/test/chat/goldens/components_light.png)
- [app/test/chat/markdown_syntax_test.dart](app/test/chat/markdown_syntax_test.dart)
- [app/test/chat/process_geometry_test.dart](app/test/chat/process_geometry_test.dart)
- [app/test/chat/stream_motion_test.dart](app/test/chat/stream_motion_test.dart)
- [app/test/chat/stream_repair_incremental_test.dart](app/test/chat/stream_repair_incremental_test.dart)
- [app/test/chat/thinking_collapse_test.dart](app/test/chat/thinking_collapse_test.dart)
- [docs/guide/en/09-appearance.md](docs/guide/en/09-appearance.md)
- [docs/guide/zh/09-appearance.md](docs/guide/zh/09-appearance.md)

</details>



## Purpose and Scope

This page documents the chat transcript rendering subsystem in DSH Go, centered around the `MarkdownBody` pipeline (`[app/lib/ui/chat/render/markdown_body.dart:53-90]`), streaming text repair (`[app/lib/ui/chat/render/stream_repair.dart:22-55]`), syntax normalization for math and tables (`[app/lib/ui/chat/render/math_syntax.dart:1-81]`, `[app/lib/ui/chat/render/table_syntax.dart:10-101]`), custom `dsh-ui` block embedding, assistant message wrappers (`[app/lib/ui/chat/widgets/assistant_message.dart:31-88]`), and structural folding/caching mechanisms.

---

## 1. MarkdownBody Pipeline and Theming

The `MarkdownBody` widget (`[app/lib/ui/chat/render/markdown_body.dart:53-61]`) serves as the core renderer for assistant messages, secondary reasoning text, and rich output blocks. It relies on the underlying `gpt_markdown` package while enforcing application-specific themes, custom block tags, and performance caches.

### Theme Caching via Expando
To avoid expensive recalculations of `GptMarkdownThemeData` during high-frequency list rebuilds, theme configurations are cached using `Expando` maps partitioned by locale and table tint style (`[app/lib/ui/chat/render/markdown_body.dart:77-90]`):

```dart
static GptMarkdownThemeData _themeFor(ThemeData theme, bool secondary, L10n l10n, TableTint tint) {
  final cache = (secondary ? _secondaryThemes : _themes).putIfAbsent(
    '${l10n.localeName}|${tint.name}',
    () => Expando<GptMarkdownThemeData>('markdownTheme'),
  );
  return cache[theme] ??= _buildTheme(theme, l10n, secondary: secondary, tint: tint);
}
```

### HTML Tag Extensions
Unsupported or custom HTML tags parsed within model outputs are handled via `_htmlTags`, mapping tags like `<details>` to custom block builders such as `MarkdownDisclosure.build` (`[app/lib/ui/chat/render/markdown_body.dart:38-41]`):

```dart
final Map<String, HtmlTag?> _htmlTags = {
  'details': const HtmlTag.block(MarkdownDisclosure.build),
  'summary': const HtmlTag.block(),
};
```

Sources: `[app/lib/ui/chat/render/markdown_body.dart:38-176]()`

---

## 2. Stream Repair and Syntax Normalization

When responses stream in real-time, raw markdown chunks may contain unclosed syntax elements (such as `**bold`, incomplete code fences, or half-written tables) that cause layout jumps or rendering errors.

### Streaming Markdown Repair
The function `repairStreamingMarkdown` (`[app/lib/ui/chat/render/stream_repair.dart:22-25]`) and stateful class `StreamingMarkdownRepair` (`[app/lib/ui/chat/render/stream_repair.dart:34-55]`) inspect only the final block of the active stream. They close open emphasis markers, withhold partial links/images, and hold back incomplete table headers until the delimiter row is completed.

```mermaid
graph TD
    A["RawStreamChunk"] --> B["StreamingMarkdownRepair.repair"]
    B --> C["_BlockScan"]
    C --> D{"Open Code Fence?"}
    D -- Yes --> E["Stream Code As-Is"]
    D -- No --> F["_unfinishedTableAt"]
    F --> G["_dropPartialLastLine"]
    G --> H["_repairInline"]
    H --> I["RenderedMarkdownBlock"]

    subgraph "Code Entity Space"
    B
    C
    _repairWithScan["_repairWithScan"]
    end
```
Sources: `[app/lib/ui/chat/render/stream_repair.dart:22-122]()`, `[app/test/chat/stream_repair_incremental_test.dart:32-55]()`

### Math Normalization and Currency Protection
Mathematical delimiters (`$`, `$$`, `\(`. `\)` ) are normalized via `normalizeMath` (`[app/lib/ui/chat/render/math_syntax.dart:1-81]`). A dedicated currency guard prevents regular prose containing price indicators (e.g., `$5 and $10`) from being incorrectly parsed as inline math equations.

Sources: `[app/test/chat/markdown_syntax_test.dart:10-81]()`

---

## 3. Table and Grid Formatting Enhancements

Pipe tables arriving from model responses require pre-processing to match GitHub-flavored markdown standards and ensure proper cell styling.

### Table Header Boldness
Because `gpt_markdown` inherits body text weight inside table cells, `boldTableHeaders` (`[app/lib/ui/chat/render/table_syntax.dart:10-36]`) scans table blocks and explicitly wraps header cell contents in markdown bold syntax (`**...**`) prior to parsing:

```dart
String boldTableHeaders(String source) {
  if (!source.contains('|') || !source.contains('-')) return source;
  final lines = source.split('\n');
  // ... scans lines, matches delimiter row via _isDelimiterRow, and applies _boldRow
  return changed ? lines.join('\n') : source;
}
```

### Table Paragraph Separation
To prevent tables written flush against preceding paragraphs from being swallowed as plain text lines, `blankLineBeforeTables` (`[app/lib/ui/chat/render/table_syntax.dart:71-101]`) detects glued tables and automatically injects an intervening newline.

Sources: `[app/lib/ui/chat/render/table_syntax.dart:10-145]()`

---

## 4. Assistant Message Widgets & dsh-ui Blocks

Assistant messages are rendered as full-width, borderless blocks without avatars or signatures (Claude-style UI) via the `AssistantMessage` widget (`[app/lib/ui/chat/widgets/assistant_message.dart:31-69]`):

```mermaid
graph TD
    A["AssistantChatItem"] --> B["AssistantMessage.build"]
    B --> C{"ReasoningNotEmpty?"}
    C -- Yes --> D["ThinkingPill"]
    C -- No --> E["_markdown"]
    D --> E
    E --> F["MarkdownBody(repairBareViews: true)"]
    F --> G["ExpandReveal(ReplyActionRow)"]

    subgraph "Code Entity Space"
    B
    _markdown["_AssistantMessageState._markdown"]
    ThinkingPill["ThinkingPill"]
    ReplyActionRow["ReplyActionRow"]
    end
```
Sources: `[app/lib/ui/chat/widgets/assistant_message.dart:31-150]()`

### Markdown Subtree Caching
To optimize performance during high-frequency stream updates (rebuilding every 32ms), `_AssistantMessageState._markdown` caches the constructed `MarkdownBody` widget instance when text and streaming flags remain unchanged (`[app/lib/ui/chat/widgets/assistant_message.dart:78-88]`):

```dart
Widget _markdown(String text, bool streaming) {
  if (_body == null || _bodyText != text || _bodyStreaming != streaming) {
    _body = MarkdownBody(text: text, streaming: streaming, selectable: false, repairBareViews: true);
    _bodyText = text;
    _bodyStreaming = streaming;
  }
  return _body!;
}
```

Sources: `[app/lib/ui/chat/widgets/assistant_message.dart:78-88]()`

---

## 5. Row Folding and State Caches

To keep long execution logs and model thought processes clean, DSH Go implements automatic row folding.

- **Thinking and Reasoning**: When a model streams its internal thoughts, `ThinkingPill` (`[app/lib/ui/chat/widgets/thinking_pill.dart]`) displays a compact fixed-height view showing the latest three lines.
- **Completion Folding**: Upon response completion, reasoning and tool call logs automatically collapse into a single summary line if user settings dictate ("完成后收起过程", `[docs/guide/zh/09-appearance.md:22-22]`), maintaining widget state consistency across list commits (`[app/test/chat/stream_motion_test.dart:60-95]()`).

Sources: `[app/test/chat/stream_motion_test.dart:60-95]()`, `[docs/guide/zh/09-appearance.md:17-23]()`

---

