<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page String Decoder · fetched 2026-11-16 -->

# String Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/stringDecoder.js](client/js/stringDecoder.js)

</details>



The String Decoder utility pane (`client/js/stringDecoder.js`) provides an interactive interface for analysts to inspect, transform, and decode obfuscated string literals encountered during deobfuscation workflows. It supports standard encoding formats (Hex, Unicode, Base64, URL encoding, ROT13), safe JavaScript evaluation, and arbitrary custom transformation scripts, alongside direct line-level integration with the Monaco editor.

---

## 1. Initialization and Event Binding

The decoder component is anchored by the `StringDecoder` singleton object. Initialization occurs via the `init()` method, which sets up DOM event listeners and binds editor interaction hooks.

```javascript
  init() {
    this.setupEventListeners();
    this.setupEditorLineClick();
  },
```
*[client/js/stringDecoder.js:9-12]*

User actions—such as typing into the decoder input field, clicking decode buttons, altering custom script text, or switching the active decoder radio button—trigger immediate UI updates or re-evaluations via `setupEventListeners()` [client/js/stringDecoder.js:17-52](). When the active decoding strategy is set to custom, changes to `#decoder-custom-script` automatically re-trigger the decoding pipeline [client/js/stringDecoder.js:38-43]().

Sources: `client/js/stringDecoder.js:9-52`

---

## 2. Built-in Decoding Formats

The core routing logic resides in the `decode()` function, which reads the current input value and selected decode type, processes the text, and writes the output or formatting errors to the output element (`#decoder-output`) [client/js/stringDecoder.js:88-137]().

```mermaid
graph TD
    A["decode()"] --> B{"getDecodeType()"}
    B -->|"hex"| C["decodeHex()"]
    B -->|"unicode"| D["decodeUnicode()"]
    B -->|"base64"| E["decodeBase64()"]
    B -->|"url"| F["decodeUrl()"]
    B -->|"rot13"| G["decodeRot13()"]
    B -->|"eval"| H["decodeEval()"]
    B -->|"custom"| I["decodeCustom()"]
    C --> J["OutputElement"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```
*Figure 1: Control flow of `StringDecoder.decode()` routing requests to specific decoder implementations.*

Sources: `client/js/stringDecoder.js:88-137`

### Hex and Unicode Handlers
* **`decodeHex(input)`**: Parses escape sequences such as `\xNN`, space-separated `0xNN` bytes, or raw contiguous hexadecimal strings, converting them via `String.fromCharCode()` [client/js/stringDecoder.js:189-213]().
* **`decodeUnicode(input)`**: Decodes `\uNNNN`, ES6 `\u{NNNN}` code points, and `U+NNNN` formats via `String.fromCharCode()` and `String.fromCodePoint()` [client/js/stringDecoder.js:218-235]().

Sources: `client/js/stringDecoder.js:189-235`

---

## 3. Dynamic Evaluation and Custom Scripts

For complex obfuscation schemes where static decoding is insufficient, the string decoder offers evaluation and custom script sandboxing.

* **`decodeEval(input)`**: Evaluates the input string directly as a JavaScript expression within a `try...catch` block, converting the result to a string representation [client/js/stringDecoder.js:142-150]().
* **`decodeCustom(input)`**: Dynamically constructs a function instance using `new Function('input', script)` where `input` is passed as an argument, allowing custom JavaScript transformations to execute against the input buffer [client/js/stringDecoder.js:155-170]().

```javascript
  decodeCustom(input) {
    const script = document.getElementById('decoder-custom-script')?.value || '';
    
    if (!script.trim()) {
      return input;
    }
    
    try {
      const fn = new Function('input', script);
      const result = fn(input);
      return result !== undefined ? String(result) : '';
    } catch (e) {
      throw new Error(`Custom script error: ${e.message}`);
    }
  },
```
*[client/js/stringDecoder.js:155-170]*

Sources: `client/js/stringDecoder.js:142-170`

---

## 4. Editor Line Integration

The string decoder integrates directly with the main source editors by listening to click events dispatched from the editor manager.

```mermaid
graph TD
    A["EditorManager"] -->|"editor-line-clicked"| B["window.addEventListener"]
    B -->|"EventDetail(line,content,source)"| C["StringDecoder.setupEditorLineClick()"]
    C -->|"setInput(content)"| D["DecoderInputDOM"]
    D -->|"input event"| E["StringDecoder.decode()"]
```
*Figure 2: Event flow bridging editor line selections to the String Decoder input field.*

When an analyst clicks a line in the Monaco editor, a custom `editor-line-clicked` event is fired. The `StringDecoder` captures this event, extracts the line content, and populates the decoder input field for immediate inspection [client/js/stringDecoder.js:57-64]().

Additionally, processed outputs can be copied to the system clipboard via `copyOutput()`, which interfaces with `navigator.clipboard` and logs success or error states through `App.log()` [client/js/stringDecoder.js:175-184]().

Sources: `client/js/stringDecoder.js:57-64`, `client/js/stringDecoder.js:175-184`

---

