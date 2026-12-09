<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · extra page Text Filters and Cleaners · fetched 2026-11-28 -->

# Text Filters and Cleaners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/ops/filter/average_line_length_filter.py](data_juicer/ops/filter/average_line_length_filter.py)
- [data_juicer/ops/filter/character_repetition_filter.py](data_juicer/ops/filter/character_repetition_filter.py)
- [data_juicer/ops/filter/flagged_words_filter.py](data_juicer/ops/filter/flagged_words_filter.py)
- [data_juicer/ops/filter/general_field_filter.py](data_juicer/ops/filter/general_field_filter.py)
- [data_juicer/ops/filter/maximum_line_length_filter.py](data_juicer/ops/filter/maximum_line_length_filter.py)
- [data_juicer/ops/filter/perplexity_filter.py](data_juicer/ops/filter/perplexity_filter.py)
- [data_juicer/ops/filter/stopwords_filter.py](data_juicer/ops/filter/stopwords_filter.py)
- [data_juicer/ops/filter/word_repetition_filter.py](data_juicer/ops/filter/word_repetition_filter.py)
- [data_juicer/ops/filter/words_num_filter.py](data_juicer/ops/filter/words_num_filter.py)
- [data_juicer/ops/mapper/clean_copyright_mapper.py](data_juicer/ops/mapper/clean_copyright_mapper.py)
- [data_juicer/ops/mapper/clean_email_mapper.py](data_juicer/ops/mapper/clean_email_mapper.py)
- [data_juicer/ops/mapper/clean_html_mapper.py](data_juicer/ops/mapper/clean_html_mapper.py)
- [data_juicer/ops/mapper/clean_ip_mapper.py](data_juicer/ops/mapper/clean_ip_mapper.py)
- [data_juicer/ops/mapper/clean_links_mapper.py](data_juicer/ops/mapper/clean_links_mapper.py)
- [data_juicer/ops/mapper/fix_unicode_mapper.py](data_juicer/ops/mapper/fix_unicode_mapper.py)
- [data_juicer/ops/mapper/remove_bibliography_mapper.py](data_juicer/ops/mapper/remove_bibliography_mapper.py)
- [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py](data_juicer/ops/mapper/remove_repeat_sentences_mapper.py)
- [data_juicer/ops/mapper/replace_content_mapper.py](data_juicer/ops/mapper/replace_content_mapper.py)
- [data_juicer/ops/mapper/text_chunk_mapper.py](data_juicer/ops/mapper/text_chunk_mapper.py)
- [tests/ops/filter/test_average_line_length_filter.py](tests/ops/filter/test_average_line_length_filter.py)
- [tests/ops/filter/test_general_field_filter.py](tests/ops/filter/test_general_field_filter.py)
- [tests/ops/filter/test_maximum_line_length_filter.py](tests/ops/filter/test_maximum_line_length_filter.py)
- [tests/ops/filter/test_ngram_streaming_frequency.py](tests/ops/filter/test_ngram_streaming_frequency.py)
- [tests/ops/grouper/test_naive_reverse_grouper.py](tests/ops/grouper/test_naive_reverse_grouper.py)
- [tests/ops/mapper/test_clean_copyright_mapper.py](tests/ops/mapper/test_clean_copyright_mapper.py)
- [tests/ops/mapper/test_clean_email_mapper.py](tests/ops/mapper/test_clean_email_mapper.py)
- [tests/ops/mapper/test_clean_html_mapper.py](tests/ops/mapper/test_clean_html_mapper.py)
- [tests/ops/mapper/test_clean_ip_mapper.py](tests/ops/mapper/test_clean_ip_mapper.py)
- [tests/ops/mapper/test_clean_links_mapper.py](tests/ops/mapper/test_clean_links_mapper.py)
- [tests/ops/mapper/test_expand_macro_mapper.py](tests/ops/mapper/test_expand_macro_mapper.py)
- [tests/ops/mapper/test_punctuation_normalization_mapper.py](tests/ops/mapper/test_punctuation_normalization_mapper.py)
- [tests/ops/mapper/test_remove_bibliography_mapper.py](tests/ops/mapper/test_remove_bibliography_mapper.py)
- [tests/ops/mapper/test_remove_header_mapper.py](tests/ops/mapper/test_remove_header_mapper.py)
- [tests/ops/mapper/test_remove_repeat_sentences_mapper.py](tests/ops/mapper/test_remove_repeat_sentences_mapper.py)
- [tests/ops/mapper/test_replace_content_mapper.py](tests/ops/mapper/test_replace_content_mapper.py)
- [tests/ops/mapper/test_text_chunk_mapper.py](tests/ops/mapper/test_text_chunk_mapper.py)
- [tools/fmt_conversion/multimodal/absolute_path_to_relative_path.py](tools/fmt_conversion/multimodal/absolute_path_to_relative_path.py)

</details>



This page details the text quality filters and cleaning mappers available in Data-Juicer. Text filters are used to remove low-quality text samples based on various metrics, while text cleaning mappers modify text content to improve its quality or consistency.

## Text Quality Filters

Data-Juicer provides several filters to assess and improve the quality of text data. These filters typically compute a specific metric for each text sample and then retain samples whose metric falls within a user-defined range.

### Flagged Words Filter

The `FlaggedWordFilter` [data_juicer/ops/filter/flagged_words_filter.py:23-35]() identifies and filters samples based on the ratio of "flagged" or "bad" words they contain. This is useful for removing content that might be offensive, inappropriate, or simply undesirable for a given task.

**Implementation Details:**
*   **Word Lists:** The filter uses pre-defined lists of flagged words, which can be language-specific or merged from multiple languages [data_juicer/ops/filter/flagged_words_filter.py:81-86](). These lists are loaded from asset files [data_juicer/ops/filter/flagged_words_filter.py:81]().
*   **Tokenization:** If `tokenization` is enabled, a SentencePiece model is used to tokenize the text into words [data_juicer/ops/filter/flagged_words_filter.py:87-89](). Otherwise, a simpler word splitting mechanism is used.
*   **Word Refinement:** Words are refined by converting them to lowercase and stripping special characters [data_juicer/ops/filter/flagged_words_filter.py:119-126](). Optional word augmentation is supported for languages like Chinese and Vietnamese [data_juicer/ops/filter/flagged_words_filter.py:65-68]().
*   **Ratio Calculation:** The `flagged_words_ratio` is computed as the number of flagged words divided by the total number of words in the sample [data_juicer/ops/filter/flagged_words_filter.py:130-134]().
*   **Filtering Logic:** Samples are kept if their `flagged_words_ratio` is between `min_ratio` and `max_ratio` [data_juicer/ops/filter/flagged_words_filter.py:144-149]().

**Key Parameters:**
*   `lang`: Language of the flagged words (e.g., "en", "zh", "all") [data_juicer/ops/filter/flagged_words_filter.py:41]().
*   `tokenization`: Whether to use a model for tokenization [data_juicer/ops/filter/flagged_words_filter.py:42]().
*   `min_ratio`, `max_ratio`: The acceptable range for the flagged word ratio [data_juicer/ops/filter/flagged_words_filter.py:43-44]().
*   `use_words_aug`: Whether to augment words for certain languages [data_juicer/ops/filter/flagged_words_filter.py:46]().

**Data Flow:**
```mermaid
graph TD
    A[Input Samples] --> B{compute_stats_batched};
    B --> C{Tokenize Text (if enabled)};
    C --> D{Refine Words (lowercase, strip chars, augment)};
    D --> E{Count Flagged Words};
    E --> F{Calculate flagged_words_ratio};
    F --> G[Store ratio in Stats];
    G --> H{process_batched};
    H --> I{Check ratio against min/max};
    I --> J[Keep/Filter Samples];
```
**Title: FlaggedWordFilter Data Flow**
Sources: [data_juicer/ops/filter/flagged_words_filter.py:90-149]()

### Word Repetition Filter

The `WordRepetitionFilter` [data_juicer/ops/filter/word_repetition_filter.py:19-28]() filters samples based on the repetition ratio of word-level N-grams. High repetition can indicate low-quality or boilerplate text.

**Implementation Details:**
*   **N-gram Calculation:** The filter calculates word-level N-grams of a specified length (`rep_len`) [data_juicer/ops/filter/word_repetition_filter.py:98-100]().
*   **Frequency Counting:** It counts the frequency of each unique N-gram [data_juicer/ops/filter/word_repetition_filter.py:100]().
*   **Ratio Calculation:** The `word_rep_ratio` is the sum of frequencies of N-grams that appear more than once, divided by the total sum of all N-gram frequencies [data_juicer/ops/filter/word_repetition_filter.py:107-109]().
*   **Tokenization and Refinement:** Similar to `FlaggedWordFilter`, it supports tokenization using a SentencePiece model and word refinement [data_juicer/ops/filter/word_repetition_filter.py:70-96]().

**Key Parameters:**
*   `rep_len`: The length of the word N-grams to consider for repetition [data_juicer/ops/filter/word_repetition_filter.py:36]().
*   `min_ratio`, `max_ratio`: The acceptable range for the word repetition ratio [data_juicer/ops/filter/word_repetition_filter.py:37-38]().
*   `lang`: Language for tokenization [data_juicer/ops/filter/word_repetition_filter.py:34]().
*   `tokenization`: Whether to use a model for tokenization [data_juicer/ops/filter/word_repetition_filter.py:35]().

**Code Entity Relationship:**
```mermaid
classDiagram
    direction LR
    class Filter {
        +compute_stats_batched()
        +process_batched()
    }
    class WordRepetitionFilter {
        -n: PositiveInt
        -min_ratio: float
        -max_ratio: float
        -model_key: str
        -lang: str
        +__init__()
        +compute_stats_batched()
        +process_batched()
    }
    class get_words_from_document {
        +get_words_from_document(text, token_func)
    }
    class words_refinement {
        +words_refinement(words, lower_case, strip_chars)
    }
    class prepare_model {
        +prepare_model(model_type, lang)
    }
    class get_model {
        +get_model(model_key)
    }

    Filter <|-- WordRepetitionFilter
    WordRepetitionFilter ..> get_words_from_document : uses
    WordRepetitionFilter ..> words_refinement : uses
    WordRepetitionFilter ..> prepare_model : uses
    WordRepetitionFilter ..> get_model : uses
    WordRepetitionFilter ..> Fields : uses
    WordRepetitionFilter ..> InterVars : uses
    WordRepetitionFilter ..> StatsKeys : uses
```
**Title: WordRepetitionFilter Class Diagram**
Sources: [data_juicer/ops/filter/word_repetition_filter.py:19-118]()

### Character Repetition Filter

The `CharacterRepetitionFilter` [data_juicer/ops/filter/character_repetition_filter.py:13-22]() operates similarly to the `WordRepetitionFilter` but at the character level. It filters samples based on the repetition ratio of character-level N-grams.

**Implementation Details:**
*   **N-gram Calculation:** It generates character N-grams of length `rep_len` from the text [data_juicer/ops/filter/character_repetition_filter.py:57-58]().
*   **Frequency Counting:** It counts the occurrences of each character N-gram [data_juicer/ops/filter/character_repetition_filter.py:59]().
*   **Ratio Calculation:** The `char_rep_ratio` is calculated based on the frequencies of character N-grams, specifically considering the most frequent N-grams [data_juicer/ops/filter/character_repetition_filter.py:65-74]().

**Key Parameters:**
*   `rep_len`: The length of the character N-grams [data_juicer/ops/filter/character_repetition_filter.py:27]().
*   `min_ratio`, `max_ratio`: The acceptable range for the character repetition ratio [data_juicer/ops/filter/character_repetition_filter.py:27]().

Sources: [data_juicer/ops/filter/character_repetition_filter.py:13-83]()

### Stopwords Filter

The `StopWordsFilter` [data_juicer/ops/filter/stopwords_filter.py:22-32]() filters samples based on the ratio of stopwords they contain. Stopwords are common words (e.g., "the", "is", "a") that often carry little semantic meaning and can be indicative of low-quality text if present in excessively high or low ratios.

**Implementation Details:**
*   **Stopword Lists:** Similar to `FlaggedWordFilter`, it loads language-specific or merged lists of stopwords from asset files [data_juicer/ops/filter/stopwords_filter.py:77-82]().
*   **Tokenization and Refinement:** It uses a SentencePiece model for tokenization (if enabled) and refines words [data_juicer/ops/filter/stopwords_filter.py:92-125]().
*   **Ratio Calculation:** The `stopwords_ratio` is the number of stopwords divided by the total number of words [data_juicer/ops/filter/stopwords_filter.py:126-130]().
*   **Filtering Logic:** Samples are kept if their `stopwords_ratio` is within `min_ratio` and `max_ratio` [data_juicer/ops/filter/stopwords_filter.py:138-139]().

**Key Parameters:**
*   `lang`: Language of the stopwords [data_juicer/ops/filter/stopwords_filter.py:38]().
*   `tokenization`: Whether to use a model for tokenization [data_juicer/ops/filter/stopwords_filter.py:39]().
*   `min_ratio`, `max_ratio`: The acceptable range for the stopword ratio [data_juicer/ops/filter/stopwords_filter.py:40-41]().
*   `use_words_aug`: Whether to augment words [data_juicer/ops/filter/stopwords_filter.py:43]().

Sources: [data_juicer/ops/filter/stopwords_filter.py:22-139]()

### Perplexity Filter

The `PerplexityFilter` [data_juicer/ops/filter/perplexity_filter.py:17-24]() filters samples based on their perplexity score, which measures how well a language model predicts a sample. Lower perplexity generally indicates higher quality and more fluent text.

**Implementation Details:**
*   **Language Models:** It uses a SentencePiece tokenizer [data_juicer/ops/filter/perplexity_filter.py:42]() and a KenLM language model [data_juicer/ops/filter/perplexity_filter.py:43]() to compute perplexity. These models are prepared and retrieved using `prepare_model` and `get_model` utilities [data_juicer/utils/model_utils.py:5-6]().
*   **Tokenization:** Text is tokenized into words using the SentencePiece model [data_juicer/ops/filter/perplexity_filter.py:56-61]().
*   **Perplexity Calculation:** The KenLM model scores the tokenized text, and the perplexity is derived from these scores [data_juicer/ops/filter/perplexity_filter.py:66-71]().
*   **Filtering Logic:** Samples are kept if their perplexity score is within `min_ppl` and `max_ppl` [data_juicer/ops/filter/perplexity_filter.py:78-81]().

**Key Parameters:**
*   `lang`: Language of the text for model selection [data_juicer/ops/filter/perplexity_filter.py:29]().
*   `min_ppl`, `max_ppl`: The acceptable range for the perplexity score [data_juicer/ops/filter/perplexity_filter.py:29]().

Sources: [data_juicer/ops/filter/perplexity_filter.py:17-81]()

### Words Number Filter

The `WordsNumFilter` [data_juicer/ops/filter/words_num_filter.py:15-24]() filters samples based on their total word count. This is useful for removing very short or excessively long texts that might not be suitable for certain tasks.

**Implementation Details:**
*   **Tokenization:** It uses a SentencePiece model for tokenization (if enabled) to count words [data_juicer/ops/filter/words_num_filter.py:68-74]().
*   **Word Refinement:** Words are refined by stripping special characters [data_juicer/ops/filter/words_num_filter.py:77]().
*   **Word Count:** The `num_words` is simply the length of the refined word list [data_juicer/ops/filter/words_num_filter.py:78]().
*   **Filtering Logic:** Samples are kept if their word count is within `min_num` and `max_num` [data_juicer/ops/filter/words_num_filter.py:84-87]().

**Key Parameters:**
*   `lang`: Language for tokenization [data_juicer/ops/filter/words_num_filter.py:30]().
*   `tokenization`: Whether to use a model for tokenization [data_juicer/ops/filter/words_num_filter.py:31]().
*   `min_num`, `max_num`: The acceptable range for the number of words [data_juicer/ops/filter/words_num_filter.py:32-33]().

Sources: [data_juicer/ops/filter/words_num_filter.py:15-87]()

### Maximum Line Length Filter

The `MaximumLineLengthFilter` [data_juicer/ops/filter/maximum_line_length_filter.py:11-21]() filters samples based on the length of their longest line. This can help remove malformed or excessively long lines that might indicate low-quality data.

**Implementation Details:**
*   **Line Splitting:** The text is split into individual lines [data_juicer/ops/filter/maximum_line_length_filter.py:55]().
*   **Length Calculation:** The length of each line is calculated, and the maximum among them is determined [data_juicer/ops/filter/maximum_line_length_filter.py:58-59]().
*   **Filtering Logic:** Samples are kept if their maximum line length is within `min_len` and `max_len` [data_juicer/ops/filter/maximum_line_length_filter.py:64-67]().

**Key Parameters:**
*   `min_len`, `max_len`: The acceptable range for the maximum line length [data_juicer/ops/filter/maximum_line_length_filter.py:25]().

Sources: [data_juicer/ops/filter/maximum_line_length_filter.py:11-67]()

## Text Cleaning Mappers

Text cleaning mappers modify the content of text samples to improve their quality, consistency, or suitability for downstream tasks.

### Text Chunk Mapper

The `TextChunkMapper` [data_juicer/ops/mapper/text_chunk_mapper.py:15-31]() splits input text into smaller chunks based on maximum length and/or a specified split pattern. This is crucial for processing very long documents that exceed model input limits.

**Implementation Details:**
*   **Splitting Logic:**
    *   If only `split_pattern` is provided, the text is split by the pattern [data_juicer/ops/mapper/text_chunk_mapper.py:113-115]().
    *   If only `max_len` is provided, the text is split into chunks of `max_len` with an optional `overlap_len` [data_juicer/ops/mapper/text_chunk_mapper.py:116-129]().
    *   If both are provided, it attempts to split by pattern first, but forces a cut if `max_len` is exceeded, incorporating `overlap_len` [data_juicer/ops/mapper/text_chunk_mapper.py:83-109]().
*   **Length Calculation:** Text length can be calculated either by character count or by token count using a Hugging Face tokenizer (if `tokenizer` is specified) [data_juicer/ops/mapper/text_chunk_mapper.py:75-80]().
*   **Output:** Each original sample can be mapped to multiple new samples, each containing a text chunk. Other fields are duplicated for each new chunk [data_juicer/ops/mapper/text_chunk_mapper.py:140-143]().

**Key Parameters:**
*   `max_len`: Maximum length of each chunk. If `tokenizer` is specified, this refers to token count; otherwise, character count [data_juicer/ops/mapper/text_chunk_mapper.py:37]().
*   `split_pattern`: Regular expression pattern to split the text [data_juicer/ops/mapper/text_chunk_mapper.py:38]().
*   `overlap_len`: Overlap length between consecutive chunks when splitting by `max_len` [data_juicer/ops/mapper/text_chunk_mapper.py:39]().
*   `tokenizer`: Name of a Hugging Face tokenizer to use for length calculation [data_juicer/ops/mapper/text_chunk_mapper.py:40]().

**Example Usage (from tests):**
Splitting by newline:
```python
# ds_list = [{'text': "Today is Sunday and it's a happy day!\nSur la plateforme MT4, ..."}]
op = TextChunkMapper(split_pattern='\n')
# Result: two samples, one for each line
```
Sources: [tests/ops/mapper/test_text_chunk_mapper.py:49-50]()

Splitting by max length:
```python
# ds_list = [{'text': "Today is Sunday and it's a happy day!"}]
op = TextChunkMapper(max_len=20, split_pattern=None)
# Result: two samples, "Today is Sunday and " and "it's a happy day!"
```
Sources: [tests/ops/mapper/test_text_chunk_mapper.py:121-122]()

### Clean HTML Mapper

The `CleanHtmlMapper` [data_juicer/ops/mapper/clean_html_mapper.py:17-23]() removes HTML tags from text samples, converting HTML content into plain text.

**Implementation Details:**
*   **HTML Parsing:** It uses the `selectolax` library (specifically `selectolax.parser.HTMLParser`) to parse HTML and extract its text content [data_juicer/ops/mapper/clean_html_mapper.py:46]().
*   **Specific Replacements:** Before parsing, it performs specific replacements for `<li>` and `<ol>` tags to convert them into newline and bullet points, improving readability [data_juicer/ops/mapper/clean_html_mapper.py:42-45]().

Sources: [data_juicer/ops/mapper/clean_html_mapper.py:17-50]()

### Remove Repeat Sentences Mapper

The `RemoveRepeatSentencesMapper` [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:33-42]() identifies and removes duplicate sentences within a text sample. This helps in reducing redundancy and improving text quality.

**Implementation Details:**
*   **Sentence Tokenization:** It first splits the text into lines, and then each line into sentences using a regex-based `split_sentence` function [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:9-14, 106-113](). Custom tokenizers can also be provided [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:81-88]().
*   **Normalization:** Sentences are optionally converted to lowercase and special characters are removed before checking for duplicates [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:115-119]().
*   **Deduplication:** A hash set (`hash_set`) is used to track unique sentences. Only sentences not already in the set are retained [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:122-124]().
*   **Minimum Length:** Sentences shorter than `min_repeat_sentence_length` are not deduplicated [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:120-121]().

**Key Parameters:**
*   `lowercase`: Whether to convert sentences to lowercase for comparison [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:48]().
*   `ignore_special_character`: Whether to ignore special characters during comparison [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:49]().
*   `min_repeat_sentence_length`: Minimum length of sentences to consider for deduplication [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:50]().
*   `tokenizer`: A custom callable or lambda string for sentence tokenization [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:51]().

Sources: [data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:33-129]()

### Other Text Cleaning Mappers

Data-Juicer includes several other mappers for specific text cleaning tasks:

*   `CleanEmailMapper`: Removes or masks email addresses from text [data_juicer/ops/mapper/clean_email_mapper.py]().
*   `CleanLinksMapper`: Removes or masks URLs/links from text [data_juicer/ops/mapper/clean_links_mapper.py]().
*   `CleanIPMapper`: Removes or masks IP addresses from text [data_juicer/ops/mapper/clean_ip_mapper.py]().
*   `CleanCopyrightMapper`: Removes common copyright notices [data_juicer/ops/mapper/clean_copyright_mapper.py]().
*   `RemoveBibliographyMapper`: Removes bibliography sections [data_juicer/ops/mapper/remove_bibliography_mapper.py]().
*   `FixUnicodeMapper`: Fixes common Unicode encoding issues [data_juicer/ops/mapper/fix_unicode_mapper.py]().
*   `ReplaceContentMapper`: Replaces specific patterns in the text with a given string [data_juicer/ops/mapper/replace_content_mapper.py]().

These mappers generally follow a similar pattern: they define a `process_batched` method that iterates through text samples and applies regular expressions or string manipulations to clean the content.

Sources:
[data_juicer/ops/filter/flagged_words_filter.py:1-149]()
[data_juicer/ops/filter/word_repetition_filter.py:1-118]()
[data_juicer/ops/filter/character_repetition_filter.py:1-83]()
[data_juicer/ops/filter/stopwords_filter.py:1-139]()
[data_juicer/ops/filter/perplexity_filter.py:1-81]()
[data_juicer/ops/filter/words_num_filter.py:1-87]()
[data_juicer/ops/filter/maximum_line_length_filter.py:1-68]()
[data_juicer/ops/mapper/text_chunk_mapper.py:1-147]()
[tests/ops/mapper/test_text_chunk_mapper.py:1-235]()
[data_juicer/ops/mapper/clean_html_mapper.py:1-50]()
[data_juicer/ops/mapper/remove_repeat_sentences_mapper.py:1-129]()
[data_juicer/ops/mapper/clean_email_mapper.py]()
[data_juicer/ops/mapper/clean_links_mapper.py]()
[data_juicer/ops/mapper/clean_ip_mapper.py]()
[data_juicer/ops/mapper/clean_copyright_mapper.py]()
[data_juicer/ops/mapper/remove_bibliography_mapper.py]()
[data_juicer/ops/mapper/fix_unicode_mapper.py]()
[data_juicer/ops/mapper/replace_content_mapper.py]()
[data_juicer/utils/model_utils.py:5-6]()

---

