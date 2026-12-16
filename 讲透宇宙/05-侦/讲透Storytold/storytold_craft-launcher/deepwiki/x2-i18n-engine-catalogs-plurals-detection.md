<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · extra page i18n Engine: Catalogs, Plurals, Detection · fetched 2026-11-16 -->

# i18n Engine: Catalogs, Plurals, Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/cjk_font.rs](crates/ui-egui/src/cjk_font.rs)
- [crates/ui-egui/src/i18n/catalog.rs](crates/ui-egui/src/i18n/catalog.rs)
- [crates/ui-egui/src/i18n/detect.rs](crates/ui-egui/src/i18n/detect.rs)
- [crates/ui-egui/src/i18n/lang.rs](crates/ui-egui/src/i18n/lang.rs)
- [crates/ui-egui/src/i18n/mod.rs](crates/ui-egui/src/i18n/mod.rs)
- [crates/ui-egui/src/i18n/translate.rs](crates/ui-egui/src/i18n/translate.rs)
- [crates/ui-egui/tests/chinese.rs](crates/ui-egui/tests/chinese.rs)
- [crates/ui-egui/tests/polish.rs](crates/ui-egui/tests/polish.rs)

</details>



This section documents the internationalization (i18n) engine of the ArtCraft Launcher UI (`artcraft-launcher-ui-egui`), covering the language registry, TSV-based translation catalogs, pluralization rules, macro interfaces (`tl!`, `tn`, `trn`), and system locale detection pipelines.

Sources: `[crates/ui-egui/src/i18n/mod.rs:1-39]()`, `[crates/ui-egui/src/i18n/lang.rs:1-46]()`.

---

## 1. Language Registry and `Lang` Mapping

The UI language is managed via a static registry defined in `LANGUAGES`, containing entries for supported languages (`en`, `ru`, `zh-CN`, `de`, `fr`, `pt-BR`, `es`, `cs`, `pl`, `hu`, `ja`). Each language is described by the `LangInfo` structure which dictates its BCP 47 code, native/English names, associated CJK script type, bundled TSV catalog source, and plural evaluation function.

```rust
pub struct LangInfo {
    pub code: &'static str,
    pub name: &'static str,
    pub english_name: &'static str,
    pub script: Option<Script>,
    pub source: &'static str,
    pub plural: fn(u64) -> usize,
    pub plural_forms: usize,
    pub complete_menus: bool,
    catalog: OnceLock<Catalog>,
}
```
Sources: `[crates/ui-egui/src/i18n/lang.rs:23-46]()`, `[crates/ui-egui/src/i18n/lang.rs:97-216]()`.

### Supported Languages Table

| Code | Native Name | English Name | Script | Plural Rule | Forms | Complete Menus |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `en` | English | English | None | `plural_one_other` | 2 | `false` (fallback) |
| `ru` | Русский | Russian | None | `plural_east_slavic` | 3 | `true` |
| `zh-CN` | 简体中文 | Simplified Chinese | `Script::Chinese` | `plural_none` | 1 | `true` |
| `de` | Deutsch | German | None | `plural_one_other` | 2 | `true` |
| `fr` | Français | French | None | `plural_zero_one` | 2 | `true` |
| `pt-BR` | Português (Brasil) | Portuguese (Brazil) | None | `plural_one_other` | 2 | `true` |
| `es` | Español | Spanish | None | `plural_one_other` | 2 | `true` |
| `cs` | Čeština | Czech | None | `plural_czech` | 3 | `true` |
| `pl` | Polski | Polish | None | `plural_polish` | 3 | `true` |
| `hu` | Magyar | Hungarian | None | `plural_one_other` | 2 | `true` |
| `ja` | 日本語 | Japanese | `Script::Japanese` | `plural_none` | 1 | `true` |

Sources: `[crates/ui-egui/src/i18n/lang.rs:97-216]()`.

---

## 2. TSV Catalog Parsing and Contexts

Translation catalogs are stored as Tab-Separated Value (TSV) files (`*.tsv`) embedded via `include_str!`. At runtime, `Catalog::parse` reads these files line by line, unescaping control sequences (`\t`, `\n`, `\\`) and categorizing entries based on their context field.

```
context <TAB> source <TAB> translation
```

### Context Types

1. **Plain UI Strings (`""`):** Empty context represents default UI strings looked up by `t` or `tr`.
2. **Command IDs (`@id`):** Strings keyed by command identifiers, accessed via `tr_id` / `t_id` for menu items.
3. **Plurals (`@plural`):** Plural forms separated by `|`, keyed by the English `one|other` string.
4. **Messages (`@msg`):** Status or error messages, including templates with `{placeholders}` processed by `message` / `msg`.
5. **Contextual (`context`):** Arbitrary context strings used to disambiguate identical English words with different meanings via `tr_ctx`.

```rust
pub struct Catalog {
    plain: HashMap<String, String>,
    contextual: HashMap<String, HashMap<String, String>>,
    by_id: HashMap<String, String>,
    plural: HashMap<String, Vec<String>>,
    messages: HashMap<String, String>,
    templates: Vec<Template>,
}
```
Sources: `[crates/ui-egui/src/i18n/catalog.rs:1-45]`, `[crates/ui-egui/src/i18n/catalog.rs:101-147]()`.

### Template Matching for Messages
For `@msg` rows containing placeholders (e.g., `Couldn't open {name}: {e}`), `Template::new` splits the string into literal segments and placeholder names. During lookup, messages without exact matches are evaluated against sorted templates based on specificity (`Template::specificity`) to extract dynamic arguments and re-apply them to the translated template string.

Sources: `[crates/ui-egui/src/i18n/catalog.rs:38-99]()`.

---

## 3. Pluralization Rules and Macros

Different languages classify numeric noun inflections via dedicated plural rules (`fn(u64) -> usize`):

* **`plural_one_other`** (English, German, Spanish, Hungarian): `0` for `n == 1`, `1` for everything else.
* **`plural_zero_one`** (French): `0` for `n <= 1`, `1` for `n > 1`.
* **`plural_none`** (Chinese, Japanese): Always returns `0` (nouns do not inflect for number).
* **`plural_east_slavic`** (Russian, Ukrainian): Evaluates modulo operations (`1` vs `2..=4` vs `many`).
* **`plural_czech`** (Czech): `1` is `0`, `2..=4` is `1`, others `2`.
* **`plural_polish`** (Polish): Special rules handling numbers ending in digits `2..=4` while excluding `12..=14`.

### Plural Lookup Function (`trn` / `tn`)
```rust
pub fn trn(lang: Lang, n: u64, one: &str, other: &str) -> String {
    let idx = (lang.0.plural)(n);
    let english = if n == 1 { one } else { other };
    let text = lang.catalog().plural(&format!("{one}|{other}"), idx).unwrap_or(english);
    fmt(text, &[("n", &n.to_string())])
}
```
Sources: `[crates/ui-egui/src/i18n/lang.rs:48-94]`, `[crates/ui-egui/src/i18n/translate.rs:63-73]()`.

---

## 4. System Locale Detection

Locale resolution checks options sequentially to determine the active `Lang`:

1. **Environment Override:** Checks `ARTCRAFT_LAUNCHER_LOCALE` via `std::env::var`.
2. **OS Locales:** Queries preferred UI locales using the `sys_locale` crate (`LANGUAGE`/`LC_*`/`LANG` on Unix/BSD, preferred language arrays on macOS/Windows).
3. **Web Shell Inputs:** On WebAssembly, browser languages are passed explicitly through `set_system_locales(&["zh-CN"])` mapping to `navigator.languages`.
4. **Fallback:** Defaults to `Lang::EN`.

```rust
fn detect_system_lang() -> Lang {
    if let Some(l) = std::env::var("ARTCRAFT_LAUNCHER_LOCALE").ok().and_then(|v| first_supported(v.split(':'))) {
        return l;
    }
    let locales: Vec<String> = sys_locale::get_locales().collect();
    first_supported(locales.iter().map(String::as_str)).unwrap_or(Lang::EN)
}
```
Sources: `[crates/ui-egui/src/i18n/detect.rs:53-64]()`.

To prevent startup stutter, `detect_system_lang_in_background` spawns a background thread (`locale-probe`) to calculate the system language ahead of the first UI frame.

Sources: `[crates/ui-egui/src/i18n/detect.rs:11-21]()`.

---

## 5. Architecture and Data Flow

### Diagram 1: Translation Lookup and Plural Resolution Space
This diagram maps natural language strings and counts to internal code entities in the `artcraft-launcher-ui-egui` crate.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["English UI String"] -->|Lookup| B["Translated Text / Catalog Entry"]
        C["Count (u64) & Plural Forms"] -->|Evaluate Rule| D["Localized Plural Index"]
    end

    subgraph "Code Entity Space"
        B -.->|Calls| E["crates/ui-egui/src/i18n/translate.rs::tr()"]
        E -.->|Accesses| F["crates/ui-egui/src/i18n/lang.rs::LangInfo"]
        F -.->|Parses TSV| G["crates/ui-egui/src/i18n/catalog.rs::Catalog"]
        
        D -.->|Calls| H["crates/ui-egui/src/i18n/translate.rs::trn()"]
        H -.->|Evaluates| I["crates/ui-egui/src/i18n/lang.rs::plural_east_slavic()"]
        H -.->|Substitutes| J["crates/ui-egui/src/i18n/translate.rs::fmt()"]
    end
```
Sources: `[crates/ui-egui/src/i18n/translate.rs:32-73]`, `[crates/ui-egui/src/i18n/catalog.rs:101-152]`, `[crates/ui-egui/src/i18n/lang.rs:23-94]()`.

### Diagram 2: Locale Detection Pipeline
This diagram traces how host environment signals map to internal detection functions.

```mermaid
graph TD
    subgraph "Environment Space"
        K["ARTCRAFT_LAUNCHER_LOCALE Env Var"] --> L["sys_locale OS Probe"]
        M["Browser navigator.languages"] --> N["Web Shell Host Integration"]
    end

    subgraph "Code Entity Space"
        L -.-> O["crates/ui-egui/src/i18n/detect.rs::detect_system_lang()"]
        N -.-> P["crates/ui-egui/src/i18n/detect.rs::set_system_locales()"]
        O -.-> Q["crates/ui-egui/src/i18n/detect.rs::first_supported()"]
        P -.-> Q
        Q -.-> R["crates/ui-egui/src/i18n/detect.rs::system_lang()"]
        R -.-> S["std::sync::OnceLock<Lang> SYSTEM"]
    end
```
Sources: `[crates/ui-egui/src/i18n/detect.rs:8-70]()`.

---

