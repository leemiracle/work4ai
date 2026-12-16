<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 6 Content Classification · fetched 2026-11-16 -->

# Content Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.rst](docs/source/api.rst)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_classifiers.py](tests/functional/test_classifiers.py)
- [tests/functional/test_misc_chrome.py](tests/functional/test_misc_chrome.py)
- [tests/functional/test_misc_firefox.py](tests/functional/test_misc_firefox.py)
- [tests/functional/test_misc_ie100.py](tests/functional/test_misc_ie100.py)
- [tests/functional/test_misc_ie110.py](tests/functional/test_misc_ie110.py)
- [tests/functional/test_misc_ie60.py](tests/functional/test_misc_ie60.py)
- [tests/functional/test_misc_ie70.py](tests/functional/test_misc_ie70.py)
- [tests/functional/test_misc_ie90.py](tests/functional/test_misc_ie90.py)
- [tests/functional/test_misc_safari.py](tests/functional/test_misc_safari.py)
- [tests/functional/test_webtracking.py](tests/functional/test_webtracking.py)
- [tests/samples/misc/testHTMLAudioElement.html](tests/samples/misc/testHTMLAudioElement.html)
- [thug/Classifier/BaseClassifier.py](thug/Classifier/BaseClassifier.py)
- [thug/Classifier/CookieClassifier.py](thug/Classifier/CookieClassifier.py)
- [thug/Classifier/HTMLClassifier.py](thug/Classifier/HTMLClassifier.py)
- [thug/Classifier/ImageClassifier.py](thug/Classifier/ImageClassifier.py)
- [thug/Classifier/JSClassifier.py](thug/Classifier/JSClassifier.py)
- [thug/Classifier/SampleClassifier.py](thug/Classifier/SampleClassifier.py)
- [thug/Classifier/TextClassifier.py](thug/Classifier/TextClassifier.py)
- [thug/Classifier/URLClassifier.py](thug/Classifier/URLClassifier.py)
- [thug/Classifier/VBSClassifier.py](thug/Classifier/VBSClassifier.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/thug.py](thug/thug.py)

</details>



This page documents Thug's YARA-based content classification and filtering system. It covers `BaseClassifier`, the eight specialized classifier classes, rule and filter file loading, custom callbacks, and domain whitelisting. For information on how classification results are persisted to MongoDB, Elasticsearch, or JSON, see the Logging System [7](). For browser emulation context that produces the content being classified, see Core Analysis Engine [4]().

---

## Architecture Overview

All classifiers share a common base and are instantiated as module-level attributes on the `log` object during `ThugAPI` initialization.

**Diagram: Classifier Class Hierarchy**

```mermaid
classDiagram
    class BaseClassifier {
        +list matches
        +dict custom_classifiers
        +dict _rules
        +dict _filters
        +int rules_namespace_id
        +int filters_namespace_id
        +init_rules()
        +init_filters()
        +add_rule(rule_file)
        +add_filter(filter_file)
        +discard_url_match(url, match)
        +discard_meta_domain_whitelist(url, values)
        +add_customclassifier(method)
        +reset_customclassifiers()
        +reset_matches()
    }
    class HTMLClassifier {
        +_classifier = "HTML Classifier"
        +default_rule_file = "rules/htmlclassifier.yar"
        +default_filter_file = "rules/htmlfilter.yar"
        +classify(url, html)
    }
    class JSClassifier {
        +_classifier = "JS Classifier"
        +default_rule_file = "rules/jsclassifier.yar"
        +default_filter_file = "rules/jsfilter.yar"
        +classify(url, js)
    }
    class VBSClassifier {
        +_classifier = "VBS Classifier"
        +default_rule_file = "rules/vbsclassifier.yar"
        +default_filter_file = "rules/vbsfilter.yar"
        +classify(url, vbs)
    }
    class URLClassifier {
        +_classifier = "URL Classifier"
        +default_rule_file = "rules/urlclassifier.yar"
        +default_filter_file = "rules/urlfilter.yar"
        +classify(url)
    }
    class SampleClassifier {
        +_classifier = "Sample Classifier"
        +default_rule_file = "rules/sampleclassifier.yar"
        +default_filter_file = "rules/samplefilter.yar"
        +classify(url, sample)
    }
    class CookieClassifier {
        +_classifier = "Cookie Classifier"
        +default_rule_file = "rules/cookieclassifier.yar"
        +default_filter_file = "rules/cookiefilter.yar"
        +classify(url, cookie)
    }
    class TextClassifier {
        +_classifier = "Text Classifier"
        +default_rule_file = "rules/textclassifier.yar"
        +default_filter_file = "rules/textfilter.yar"
        +classify(url, text)
    }
    class ImageClassifier {
        +_classifier = "Image Classifier"
        +default_rule_file = "rules/imageclassifier.yar"
        +default_filter_file = "rules/imagefilter.yar"
        +classify(url, image)
    }

    BaseClassifier <|-- HTMLClassifier
    BaseClassifier <|-- JSClassifier
    BaseClassifier <|-- VBSClassifier
    BaseClassifier <|-- URLClassifier
    BaseClassifier <|-- SampleClassifier
    BaseClassifier <|-- CookieClassifier
    BaseClassifier <|-- TextClassifier
    BaseClassifier <|-- ImageClassifier
```

Sources: [thug/Classifier/BaseClassifier.py](), [thug/Classifier/HTMLClassifier.py](), [thug/Classifier/JSClassifier.py](), [thug/Classifier/URLClassifier.py](), [thug/Classifier/VBSClassifier.py](), [thug/Classifier/SampleClassifier.py](), [thug/Classifier/CookieClassifier.py](), [thug/Classifier/TextClassifier.py](), [thug/Classifier/ImageClassifier.py]()

---

## Specialized Classifiers

Each classifier is registered on the `log` object at startup and has a corresponding entry in `ThugAPI.classifiers_map`.

| Key in `classifiers_map` | `log` attribute | Class | Input type |
|---|---|---|---|
| `"html"` | `log.HTMLClassifier` | `HTMLClassifier` | HTML page source |
| `"js"` | `log.JSClassifier` | `JSClassifier` | JavaScript source |
| `"vbs"` | `log.VBSClassifier` | `VBSClassifier` | VBScript source |
| `"url"` | `log.URLClassifier` | `URLClassifier` | URL string |
| `"sample"` | `log.SampleClassifier` | `SampleClassifier` | Binary file bytes |
| `"cookie"` | `log.CookieClassifier` | `CookieClassifier` | Cookie string |
| `"text"` | `log.TextClassifier` | `TextClassifier` | Plain text content |
| `"image"` | `log.ImageClassifier` | `ImageClassifier` | Image bytes |

Sources: [thug/ThugAPI/ThugAPI.py:103-122]()

---

## BaseClassifier

`BaseClassifier` in [thug/Classifier/BaseClassifier.py]() provides all shared mechanics. Subclasses declare `default_rule_file`, `default_filter_file`, and `_classifier` as class attributes. They implement `classify()`.

### Rule and Filter Loading

`BaseClassifier` maintains two parallel namespace maps — one for classification rules and one for filter rules. Each loaded file occupies a distinct YARA namespace to prevent identifier collisions.

**Diagram: YARA Namespace Accumulation**

```mermaid
flowchart LR
    subgraph "init_rules()"
        DR["default_rule_file\ne.g. rules/htmlclassifier.yar"]
        NS0["_rules['namespace0'] = path"]
        C0["yara.compile(filepaths=_rules)"]
        DR --> NS0 --> C0
    end

    subgraph "add_rule(rule_file)"
        NF["rule_file path"]
        NSN["_rules['namespaceN'] = path\nrules_namespace_id += 1"]
        CN["yara.compile(filepaths=_rules)\n(recompiles all)"]
        NF --> NSN --> CN
    end

    subgraph "init_filters()"
        DF["default_filter_file\ne.g. rules/htmlfilter.yar"]
        FNS0["_filters['namespace0'] = path"]
        FC0["yara.compile(filepaths=_filters)"]
        DF --> FNS0 --> FC0
    end

    subgraph "add_filter(filter_file)"
        FF["filter_file path"]
        FNSN["_filters['namespaceN'] = path\nfilters_namespace_id += 1"]
        FCN["yara.compile(filepaths=_filters)"]
        FF --> FNSN --> FCN
    end
```

Sources: [thug/Classifier/BaseClassifier.py:41-111]()

- Default rule/filter files are resolved relative to `log.configuration_path`. If the file does not exist, a warning is emitted and no rules are loaded.
- Each call to `add_rule()` or `add_filter()` increments the namespace counter and recompiles the full set.

### Domain Whitelisting

`discard_meta_domain_whitelist(url, values)` [thug/Classifier/BaseClassifier.py:113-140]() is called when a YARA rule match contains a `domain_whitelist` metadata field. It:

1. Parses the URL with `urlparse` and extracts the `netloc`, stripping any port.
2. Splits `values` on commas and iterates over each domain entry.
3. Returns `True` (discard the match) if the URL's netloc equals the domain or ends with `.{domain}`, handling both bare domains and leading-dot patterns.

This allows YARA rules to carry inline whitelists of known-benign domains where a signature may produce false positives.

### Custom Classifier Callbacks

`add_customclassifier(method)` stores a callable in `self.custom_classifiers`. When `classify()` encounters a confirmed match, it invokes all registered callbacks in addition to the built-in logging path. `reset_customclassifiers()` clears the dict.

Sources: [thug/Classifier/BaseClassifier.py]()

---

## Classification Flow

**Diagram: classify() Execution Path (HTML example)**

```mermaid
flowchart TD
    INPUT["classify(url, html)"]
    IGNORE["HTMLInspector.check_ignore_handler(html)\n(HTMLClassifier only)"]
    YARAMATCH["self.rules.match(data=content)"]
    DEDUP["(url, match) in self.matches?"]
    FILTER["discard_url_match(url, match)\n(runs self.filters against url)"]
    META["match.meta has domain_whitelist?\ndiscard_meta_domain_whitelist(url, values)"]
    LOG["log.ThugLogging.log_classifier(url, match, ...)"]
    CUSTOM["Invoke custom_classifiers callbacks"]

    INPUT --> IGNORE
    IGNORE -->|"not ignored"| YARAMATCH
    IGNORE -->|"ignored"| END["return"]
    YARAMATCH --> DEDUP
    DEDUP -->|"already seen"| YARAMATCH
    DEDUP -->|"new match"| FILTER
    FILTER -->|"filtered"| YARAMATCH
    FILTER -->|"not filtered"| META
    META -->|"whitelisted"| YARAMATCH
    META -->|"not whitelisted"| LOG
    LOG --> CUSTOM
    CUSTOM --> YARAMATCH
```

Sources: [thug/Classifier/HTMLClassifier.py:33-80](), [thug/Classifier/BaseClassifier.py:87-165]()

The `HTMLClassifier.classify()` has an additional pre-check via `log.HTMLInspector.check_ignore_handler(html)` before running YARA. Other classifiers skip this step.

### YARA Rule Metadata

YARA rules used with Thug can embed metadata fields that influence match handling:

| Metadata key | Effect |
|---|---|
| `domain_whitelist` | Comma-separated list of domains; match is discarded if URL belongs to any listed domain |
| `etag` | HTTP ETag value associated with the rule; stored and logged alongside the match to identify specific cached resource versions |

---

## Integration with ThugAPI

**Diagram: ThugAPI → Classifier Wiring**

```mermaid
flowchart LR
    subgraph "ThugAPI.__init_classifiers()"
        INIT["log.HTMLClassifier = HTMLClassifier()\nlog.JSClassifier = JSClassifier()\nlog.VBSClassifier = VBSClassifier()\nlog.URLClassifier = URLClassifier()\nlog.SampleClassifier = SampleClassifier()\nlog.TextClassifier = TextClassifier()\nlog.CookieClassifier = CookieClassifier()\nlog.ImageClassifier = ImageClassifier()"]
        MAP["classifiers_map = {\n 'html': log.HTMLClassifier,\n 'js': log.JSClassifier, ...\n}"]
        INIT --> MAP
    end

    subgraph "ThugAPI Public Methods"
        AR["add_htmlclassifier(rule)\nadd_jsclassifier(rule)\nadd_urlclassifier(rule)\n..."]
        AF["add_htmlfilter(f)\nadd_jsfilter(f)\nadd_urlfilter(f)\n..."]
        ACC["add_customclassifier(cls_type, method)"]
        RCC["reset_customclassifiers()"]
        RCM["__reset_classifiers_matches()\ncalled at start of run_local/run_remote"]
    end

    MAP --> AR
    MAP --> AF
    MAP --> ACC
    MAP --> RCC
    MAP --> RCM
```

Sources: [thug/ThugAPI/ThugAPI.py:103-122](), [thug/ThugAPI/ThugAPI.py:387-462]()

### Method Reference

| ThugAPI method | Delegates to | Effect |
|---|---|---|
| `add_htmlclassifier(rule)` | `log.HTMLClassifier.add_rule(rule)` | Appends a YARA rule file to HTML classification |
| `add_urlclassifier(rule)` | `log.URLClassifier.add_rule(rule)` | Appends a YARA rule file to URL classification |
| `add_jsclassifier(rule)` | `log.JSClassifier.add_rule(rule)` | Appends a YARA rule file to JS classification |
| `add_vbsclassifier(rule)` | `log.VBSClassifier.add_rule(rule)` | Appends a YARA rule file to VBS classification |
| `add_sampleclassifier(rule)` | `log.SampleClassifier.add_rule(rule)` | Appends a YARA rule file to sample classification |
| `add_cookieclassifier(rule)` | `log.CookieClassifier.add_rule(rule)` | Appends a YARA rule file to cookie classification |
| `add_textclassifier(rule)` | `log.TextClassifier.add_rule(rule)` | Appends a YARA rule file to text classification |
| `add_imageclassifier(rule)` | `log.ImageClassifier.add_rule(rule)` | Appends a YARA rule file to image classification |
| `add_htmlfilter(f)` | `log.HTMLClassifier.add_filter(f)` | Appends a YARA filter file to HTML filtering |
| `add_urlfilter(f)` | `log.URLClassifier.add_filter(f)` | Appends a YARA filter file to URL filtering |
| *(and so on for each type)* | | |
| `add_customclassifier(cls_type, method)` | `classifiers_map[cls_type].add_customclassifier(method)` | Registers a Python callback for a specific classifier type |
| `reset_customclassifiers()` | All classifiers | Clears all custom callbacks from every classifier |

The CLI equivalents are `--htmlclassifier`, `--urlclassifier`, `--jsclassifier`, etc. (accepting comma-separated file paths) and `--htmlfilter`, `--urlfilter`, etc. These are defined in [thug/thug.py:376-430]().

### Match Lifecycle

At the start of each `run_local()` or `run_remote()` call, `__reset_classifiers_matches()` is called [thug/ThugAPI/ThugAPI.py:460-462](), which invokes `reset_matches()` on every classifier. This empties the `self.matches` list so that deduplication is session-scoped, not global.

---

## Configuration Path for Default Rules

Default rule and filter files are resolved against `log.configuration_path`, which is set during `ThugAPI.__init_conf()`. The standard layout expects files at paths such as:

```
<configuration_path>/rules/htmlclassifier.yar
<configuration_path>/rules/htmlfilter.yar
<configuration_path>/rules/jsclassifier.yar
<configuration_path>/rules/jsfilter.yar
... (one pair per classifier)
```

If a default file does not exist at the expected path, `init_rules()` or `init_filters()` emits a warning and leaves `self.rules` / `self.filters` uninitialized. The classifier will then produce no matches until at least one rule file is successfully loaded via `add_rule()` or `add_filter()`.

Sources: [thug/Classifier/BaseClassifier.py:41-85]()

---

## Custom Classifier Usage Example

The test suite demonstrates the full configuration pattern:

```python
# From tests/functional/test_classifiers.py
thug.reset_customclassifiers()
thug.add_customclassifier("html", self.catchall)
thug.add_customclassifier("url", self.catchall)
thug.add_customclassifier("js", self.catchall)
thug.add_customclassifier("vbs", self.catchall)
thug.add_customclassifier("sample", self.catchall)
thug.add_customclassifier("cookie", self.catchall)
thug.add_customclassifier("text", self.catchall)
thug.add_customclassifier("image", self.catchall)

thug.add_htmlclassifier("/path/to/html_signature_12.yar")
thug.add_imageclassifier("/path/to/image_signature_14.yar")
thug.add_imageclassifier("/path/to/image_signature_15.yar")
```

A custom classifier callback receives the same arguments as the built-in logging call. If `cls_type` is not one of the eight valid keys, `add_customclassifier()` emits a warning and is a no-op [thug/ThugAPI/ThugAPI.py:435-442]().

Sources: [thug/ThugAPI/ThugAPI.py:435-446](), [tests/functional/test_classifiers.py:51-90]()

---

