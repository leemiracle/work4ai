<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Composer & Dictation · fetched 2026-11-13 -->

# Composer & Dictation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation-language.tsx](components/dictation-language.tsx)
- [components/dictation-preference.ts](components/dictation-preference.ts)
- [components/dictation.tsx](components/dictation.tsx)
- [components/file-path-chip.tsx](components/file-path-chip.tsx)
- [components/path-input-dom.ts](components/path-input-dom.ts)
- [components/path-input.tsx](components/path-input.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [src/core/file-paths.ts](src/core/file-paths.ts)
- [tests/dictation-flow.test.tsx](tests/dictation-flow.test.tsx)
- [tests/dictation-language.test.ts](tests/dictation-language.test.ts)
- [tests/dictation-picker.test.tsx](tests/dictation-picker.test.tsx)
- [tests/dictation-preference.test.ts](tests/dictation-preference.test.ts)
- [tests/file-path-chip.test.tsx](tests/file-path-chip.test.tsx)
- [tests/file-paths.test.ts](tests/file-paths.test.ts)
- [tests/path-input.test.tsx](tests/path-input.test.tsx)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)

</details>



## Purpose & Scope
This page details the implementation of the chat composer textarea, the `enterAction` decision state machine, file path chips (`FilePathChip`, `PathText`), the DOM path input manipulation core (`components/path-input-dom.ts`), the voice dictation streaming architecture (`components/dictation.tsx`), the dictation language picker (`components/dictation-language.tsx`), and the window-level focus hygiene/enter-submits mechanics.

---

## 1. The Chat Composer & `enterAction` State Machine

The chat composer manages text entry, dynamic button rendering (Send vs. Stop vs. Next Problem), and action routing via `enterAction` [components/composer.tsx:24-37](). 

The `enterAction` function evaluates session state (`busy`, `canSend`, `nextProblem`) to determine the exact intent of a carriage return or primary button click:
* **`busy` with text (`canSend: true`)**: Resolves to `"send"`, allowing live instruction steering [components/composer.tsx:35]().
* **`busy` without text (`canSend: false`)**: Resolves to `"stop"` to abort the active stream [components/composer.tsx:35]().
* **Idle with text (`canSend: true`)**: Resolves to `"send"` [components/composer.tsx:36]().
* **Practice pause (`nextProblem: true`)**: Resolves to `"next"` on an empty composer, providing a keyboard-first move-on signal [components/composer.tsx:37]().
* **Default idle**: Resolves to `"none"` [components/composer.tsx:38]().

```mermaid
title "Natural Language Space to Code Entity Space: enterAction Evaluation Flow"
graph TD
    Start["User Presses Enter / Click"] --> CheckBusy{"state.busy"}
    CheckBusy -->|True| CheckCanSend["state.canSend"]
    CheckBusy -->|False| CheckNextProblem["state.nextProblem"]
    
    CheckCanSend -->|True| ActionSend["Return: send"]
    CheckCanSend -->|False| ActionStop["Return: stop"]
    
    CheckNextProblem -->|True| CheckEmpty["Empty Composer?"]
    CheckNextProblem -->|False| CheckIdle["state.canSend ? send : none"]
    
    CheckEmpty -->|True| ActionNext["Return: next"]
    CheckEmpty -->|False| ActionSend2["Return: send"]
```
Sources: `components/composer.tsx:24-37`, `tests/render-composer.test.tsx:14-118`

---

## 2. File Path Chips & PathInput DOM Core

The composer supports embedded file paths, rendering them as interactive or atomic chips (`FilePathChip`) without filesystem probing or normalization [src/core/file-paths.ts:6-14]().

Key utilities for file path processing and DOM projection:
* `quoteFilePath`: Wraps rooted paths using safe backtick delimiters and CommonMark spacing rules [src/core/file-paths.ts:20-27]().
* `parseFilePaths`: Scans text strings for backtick-wrapped rooted path tokens, yielding typed `FilePathPart` segments [src/core/file-paths.ts:35-77]().
* `FilePathChip`: Pure presentation component rendering type-specific file icons (`fileIcon`) or folder icons (`isDirectoryReference`) alongside truncated basenames [components/file-path-chip.tsx:15-50]().
* `readPathInput`: Traverses the DOM tree inside editable path containers to project exact lossless text content [components/path-input-dom.ts:16-56]().

```mermaid
title "Natural Language Space to Code Entity Space: File Path Parsing & Chip Rendering"
graph TD
    RawText["Raw Learner Input Text"] --> Parse["parseFilePaths(text)"]
    Parse -->|FilePathPart[]| CheckKind{"part.kind === 'path'"}
    CheckKind -->|Yes| Chip["FilePathChip({path})"]
    CheckKind -->|No| Text["Plain Text Part"]
    
    Chip --> Icon["isDirectoryReference() / fileIcon()"]
    Chip --> Label["filePathLabel(path)"]
```
Sources: `src/core/file-paths.ts:1-103`, `components/file-path-chip.tsx:13-50`, `components/path-input-dom.ts:54-56`

---

## 3. Voice Dictation Architecture & Streaming Pattern

Voice dictation connects directly to Deepgram's streaming WebSocket endpoint (`DG_URL`), bypassing intermediate server proxies for audio chunks while utilizing short-lived auth tokens [components/dictation.tsx:12-21]().

Key architectural components include:
* **Token Minting**: Short-lived tokens are minted via `/api/stt/token` to protect the root `DEEPGRAM_API_KEY` [components/dictation.tsx:119-127]().
* **Queue-Don't-Drop**: Audio frames captured prior to WebSocket `OPEN` state are buffered and flushed sequentially, preventing initial speech loss [components/dictation.tsx:66-74]().
* **Meter Tuning**: Rolling history (`METER_CELLS = 48`) with dB mapping floor (`-50`) and ceiling (`-10`) [components/dictation.tsx:96-100]().

```mermaid
title "Natural Language Space to Code Entity Space: Dictation & Token Flow"
graph TD
    UserMic["Learner Voice Audio"] -->|AudioWorklet| Capture["public/worklets/pcm-capture.js"]
    Capture -->|Linear16 16kHz Stream| Buffer["Queue-Don't-Drop Buffer"]
    
    TokenRoute["GET /api/stt/token"] -->|Mint Token| WSS["WebSocket: wss://api.deepgram.com/v1/listen"]
    Buffer -->|Flush on OPEN| WSS
    WSS -->|Final Transcripts| PrimaryInput["Primary Transcription Input Registry"]
```
Sources: `components/dictation.tsx:8-131`

---

## 4. Dictation Language Picker

The dictation language picker (`DictationLanguageSetting`, `DictationLanguagePicker`) allows learners to select their spoken language preference from the model/settings interface [components/dictation-language.tsx:14-25]().

* **Preference Integration**: Consumes `useDictationLanguage` to persist and load language settings via `/api/settings/dictation` [components/dictation-language.tsx:15-26]().
* **Active State Guard**: Disables language selection while dictation is actively running (`useDictationActive`) [components/dictation-language.tsx:16-18]().
* **Searchable Menu**: Renders a `SearchMenuList` inside a `MenuShell` anchored to the trigger button for filtering through `DICTATION_LANGUAGES` [components/dictation-language.tsx:74-106]().

Sources: `components/dictation-language.tsx:1-108`, `tests/dictation-picker.test.tsx:1-134`

---

## 5. Focus Hygiene, Global Enter Submits & Keyboard Interop

To ensure seamless keyboard navigation and prevent stray button focus from intercepting submission intents, LearnHarness implements a global window listener and focus cleanup rules [components/enter-submits.ts:1-78]().

* **Global Enter Submits**: `useEnterSubmits` listens at the window level, allowing plain `Enter` presses from anywhere outside a typing surface or native button to trigger submission [components/enter-submits.ts:60-78]().
* **Button Native Enter Rules**: `buttonKeepsNativeEnter` evaluates whether an active button preserves native activation (e.g., keyboard-walked `:focus-visible` or elements inside `OVERLAY_ROOTS` like menus and dialogs) [components/enter-submits.ts:42-58]().
* **Focus Hygiene**: `blurAfterPointerClick` immediately blurs transient transcript buttons (like thinking toggles) after pointer clicks, ensuring subsequent `Enter` presses submit data rather than toggling UI elements [components/focus-hygiene.ts:1-32]().

```mermaid
title "Focus Hygiene and Enter Routing"
graph TD
    KeyDown["Window Keydown Event"] --> CheckEnter{="Enter"}
    CheckEnter -->|No| Ignore["Skip"]
    CheckEnter -->|Yes| CheckModifier{"Modifier Key Present?"}
    
    CheckModifier -->|Yes| Ignore
    CheckModifier -->|No| CheckTyping{"isTypingSurface(e)"}
    
    CheckTyping -->|True| NativeField["Let Field Handle Enter"]
    CheckTyping -->|False| CheckButton{"Target is BUTTON?"}
    
    CheckButton -->|No| GlobalSubmit["Execute submit() callback"]
    CheckButton -->|Yes| CheckNative{"buttonKeepsNativeEnter()"}
    
    CheckNative -->|True| NativeButton["Preserve Native Activation"]
    CheckNative -->|False| GlobalSubmit
```
Sources: `components/enter-submits.ts:38-78`, `components/focus-hygiene.ts:21-32`, `docs/keyboard.md:25-39`

---

