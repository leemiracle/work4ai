<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · extra page Knowledge Extraction and Aggregation Operators · fetched 2026-11-28 -->

# Knowledge Extraction and Aggregation Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/ops/mapper/extract_entity_attribute_mapper.py](data_juicer/ops/mapper/extract_entity_attribute_mapper.py)
- [data_juicer/ops/mapper/extract_entity_relation_mapper.py](data_juicer/ops/mapper/extract_entity_relation_mapper.py)
- [data_juicer/ops/mapper/extract_event_mapper.py](data_juicer/ops/mapper/extract_event_mapper.py)
- [data_juicer/ops/mapper/extract_keyword_mapper.py](data_juicer/ops/mapper/extract_keyword_mapper.py)
- [data_juicer/ops/mapper/extract_nickname_mapper.py](data_juicer/ops/mapper/extract_nickname_mapper.py)
- [data_juicer/ops/mapper/extract_support_text_mapper.py](data_juicer/ops/mapper/extract_support_text_mapper.py)
- [data_juicer/ops/mapper/query_intent_detection_mapper.py](data_juicer/ops/mapper/query_intent_detection_mapper.py)
- [data_juicer/ops/mapper/query_sentiment_detection_mapper.py](data_juicer/ops/mapper/query_sentiment_detection_mapper.py)
- [data_juicer/ops/mapper/query_topic_detection_mapper.py](data_juicer/ops/mapper/query_topic_detection_mapper.py)
- [data_juicer/utils/compress.py](data_juicer/utils/compress.py)
- [demos/role_playing_system_prompt/README_ZH.md](demos/role_playing_system_prompt/README_ZH.md)
- [demos/role_playing_system_prompt/role_playing_system_prompt.yaml](demos/role_playing_system_prompt/role_playing_system_prompt.yaml)
- [demos/role_playing_system_prompt/system_prompt_generator.py](demos/role_playing_system_prompt/system_prompt_generator.py)
- [tests/ops/aggregator/test_entity_attribute_aggregator.py](tests/ops/aggregator/test_entity_attribute_aggregator.py)
- [tests/ops/aggregator/test_nested_aggregator.py](tests/ops/aggregator/test_nested_aggregator.py)
- [tests/ops/mapper/test_dialog_intent_detection_mapper.py](tests/ops/mapper/test_dialog_intent_detection_mapper.py)
- [tests/ops/mapper/test_dialog_sentiment_detection_mapper.py](tests/ops/mapper/test_dialog_sentiment_detection_mapper.py)
- [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py](tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py)
- [tests/ops/mapper/test_dialog_topic_detection_mapper.py](tests/ops/mapper/test_dialog_topic_detection_mapper.py)
- [tests/ops/mapper/test_extract_entity_attribute_mapper.py](tests/ops/mapper/test_extract_entity_attribute_mapper.py)
- [tests/ops/mapper/test_extract_entity_relation_mapper.py](tests/ops/mapper/test_extract_entity_relation_mapper.py)
- [tests/ops/mapper/test_extract_event_mapper.py](tests/ops/mapper/test_extract_event_mapper.py)
- [tests/ops/mapper/test_extract_keyword_mapper.py](tests/ops/mapper/test_extract_keyword_mapper.py)
- [tests/ops/mapper/test_extract_nickname_mapper.py](tests/ops/mapper/test_extract_nickname_mapper.py)
- [tests/ops/mapper/test_extract_support_text_mapper.py](tests/ops/mapper/test_extract_support_text_mapper.py)
- [tests/ops/mapper/test_relation_identity_mapper.py](tests/ops/mapper/test_relation_identity_mapper.py)

</details>



This page details the knowledge extraction and aggregation operators within Data-Juicer. These operators are crucial for transforming raw text data into structured knowledge, enabling deeper analysis and more effective use in downstream tasks. This includes mappers for extracting entities, relations, events, and keywords, as well as specialized mappers for dialog analysis, and operators for grouping and aggregating extracted information.

## Knowledge Extraction Mappers

Knowledge extraction mappers leverage Large Language Models (LLMs) to identify and extract specific types of information from text. These mappers typically interact with an API model to process text and return structured metadata.

### Extract Entity Attribute Mapper

The `ExtractEntityAttributeMapper` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:18-207]() is designed to extract attributes for specified entities from text. It uses an API model to generate attribute descriptions and supporting text.

**Implementation Details:**
*   **Class:** `ExtractEntityAttributeMapper` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:18-207]()
*   **Input:** Text data, a list of `query_entities`, and `query_attributes`.
*   **Output:** Populates metadata fields such as `MetaKeys.main_entities`, `MetaKeys.attributes`, `MetaKeys.attribute_descriptions`, and `MetaKeys.attribute_support_texts` with the extracted information.
*   **LLM Interaction:** It constructs prompts using `system_prompt_template` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:31-48]() and `input_template` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:50](), sends them to an API model (e.g., `gpt-4o` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:56]()), and parses the response.
*   **Parsing:** The `parse_output` method [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:141-154]() uses regular expressions (`attr_pattern_template` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:51]() and `demo_pattern` [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:52]()) to extract the attribute description and supporting text.
*   **Retry Mechanism:** Includes a `try_num` parameter [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:70]() for retrying API calls and parsing in case of errors.
*   **Early Exit:** If the target metadata fields already exist for a sample, the operator skips processing [tests/ops/mapper/test_extract_entity_attribute_mapper.py:117-141]().

**Data Flow:**

```mermaid
graph TD
    A[Input Sample] --> B{Check Existing MetaKeys};
    B -- "MetaKeys.main_entities, MetaKeys.attributes, MetaKeys.attribute_descriptions, MetaKeys.attribute_support_texts exist" --> C[Return Sample Unchanged];
    B -- "MetaKeys missing or empty" --> D[Iterate query_entities];
    D --> E[Iterate query_attributes];
    E --> F[Construct System Prompt];
    F --> G[Construct Input Prompt];
    G --> H[Call API Model];
    H -- "Raw Output" --> I[Parse Output];
    I -- "Attribute, Demos" --> J[Append to MetaKeys];
    J --> E;
    E --> D;
    D --> K[Output Sample with Enriched Meta];
```
**Title: Extract Entity Attribute Mapper Data Flow**
Sources:
- [data_juicer/ops/mapper/extract_entity_attribute_mapper.py:18-207]()
- [tests/ops/mapper/test_extract_entity_attribute_mapper.py:117-141]()

### Extract Event Mapper

The `ExtractEventMapper` extracts event descriptions and relevant characters from text.

**Implementation Details:**
*   **Class:** `ExtractEventMapper` [data_juicer/ops/mapper/extract_event_mapper.py:16-75]()
*   **Input:** Text data.
*   **Output:** Stores event descriptions in `MetaKeys.event_description` and relevant characters in `MetaKeys.relevant_characters` within the sample's metadata [tests/ops/mapper/test_extract_event_mapper.py:59-67]().
*   **LLM Interaction:** Similar to `ExtractEntityAttributeMapper`, it uses an API model to perform the extraction.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_extract_event_mapper.py:91-97]() extracts event descriptions and character lists from the model's response.

Sources:
- [data_juicer/ops/mapper/extract_event_mapper.py:16-75]()
- [tests/ops/mapper/test_extract_event_mapper.py:59-67]()
- [tests/ops/mapper/test_extract_event_mapper.py:91-97]()

### Extract Keyword Mapper

The `ExtractKeywordMapper` [data_juicer/ops/mapper/extract_keyword_mapper.py:16-147]() identifies and extracts keywords from text.

**Implementation Details:**
*   **Class:** `ExtractKeywordMapper` [data_juicer/ops/mapper/extract_keyword_mapper.py:16-147]()
*   **Input:** Text data.
*   **Output:** Stores a list of keywords in `MetaKeys.keyword` [tests/ops/mapper/test_extract_keyword_mapper.py:110-111]() in the sample's metadata.
*   **LLM Interaction:** Uses an API model for keyword extraction.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_extract_keyword_mapper.py:18-25]() extracts keywords from the model's output, handling various output formats.
*   **Early Exit:** Skips processing if keywords already exist in metadata [tests/ops/mapper/test_extract_keyword_mapper.py:46-58]().

Sources:
- [data_juicer/ops/mapper/extract_keyword_mapper.py:16-147]()
- [tests/ops/mapper/test_extract_keyword_mapper.py:18-25]()
- [tests/ops/mapper/test_extract_keyword_mapper.py:46-58]()

### Extract Nickname Mapper

The `ExtractNicknameMapper` [data_juicer/ops/mapper/extract_nickname_mapper.py:16-178]() extracts nicknames and their relationships between characters from text.

**Implementation Details:**
*   **Class:** `ExtractNicknameMapper` [data_juicer/ops/mapper/extract_nickname_mapper.py:16-178]()
*   **Input:** Text data.
*   **Output:** Stores extracted nicknames, source entities, target entities, and relation descriptions in `MetaKeys.nickname` [tests/ops/mapper/test_extract_nickname_mapper.py:38-39]() within the sample's metadata.
*   **LLM Interaction:** Leverages an API model for nickname extraction.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_extract_nickname_mapper.py:73-86]() extracts structured nickname information from the model's response. It includes logic to discard mismatches [tests/ops/mapper/test_extract_nickname_mapper.py:88-99]() and cases where the nickname is identical to the target entity [tests/ops/mapper/test_extract_nickname_mapper.py:101-111]().
*   **Early Exit:** Skips processing if nicknames already exist [tests/ops/mapper/test_extract_nickname_mapper.py:122-142]().

Sources:
- [data_juicer/ops/mapper/extract_nickname_mapper.py:16-178]()
- [tests/ops/mapper/test_extract_nickname_mapper.py:38-39]()
- [tests/ops/mapper/test_extract_nickname_mapper.py:73-86]()
- [tests/ops/mapper/test_extract_nickname_mapper.py:88-99]()
- [tests/ops/mapper/test_extract_nickname_mapper.py:101-111]()
- [tests/ops/mapper/test_extract_nickname_mapper.py:122-142]()

### Extract Entity Relation Mapper

The `ExtractEntityRelationMapper` extracts relationships between entities in a text.

**Implementation Details:**
*   **Class:** `ExtractEntityRelationMapper`
*   **Input:** Text data, and optionally `query_entities` to focus on specific entities.
*   **Output:** Stores extracted relations, source entities, target entities, and relation descriptions in metadata.
*   **LLM Interaction:** Uses an API model to identify and describe relationships.
*   **Parsing:** Parses the model's output to extract structured relation information.

Sources:
- data_juicer/ops/mapper/extract_entity_relation_mapper.py

### Relation Identity Mapper

The `RelationIdentityMapper` [data_juicer/ops/mapper/relation_identity_mapper.py:16-169]() identifies the relationship between two specified entities.

**Implementation Details:**
*   **Class:** `RelationIdentityMapper` [data_juicer/ops/mapper/relation_identity_mapper.py:16-169]()
*   **Input:** Text data, `source_entity`, and `target_entity`.
*   **Output:** Stores the identified relationship in `MetaKeys.role_relation` [tests/ops/mapper/test_relation_identity_mapper.py:58-59]() in the sample's metadata.
*   **LLM Interaction:** Uses an API model to determine the relationship.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_relation_identity_mapper.py:22-27]() extracts the relationship string from the model's response.
*   **Edge Cases:** Handles cases where `source_entity` or `target_entity` are `None` [tests/ops/mapper/test_relation_identity_mapper.py:46-71]() and skips processing if the relation already exists [tests/ops/mapper/test_relation_identity_mapper.py:73-87]().

Sources:
- [data_juicer/ops/mapper/relation_identity_mapper.py:16-169]()
- [tests/ops/mapper/test_relation_identity_mapper.py:22-27]()
- [tests/ops/mapper/test_relation_identity_mapper.py:46-71]()
- [tests/ops/mapper/test_relation_identity_mapper.py:73-87]()

### Extract Support Text Mapper

The `ExtractSupportTextMapper` extracts text segments that support a given query.

**Implementation Details:**
*   **Class:** `ExtractSupportTextMapper`
*   **Input:** Text data and a `query`.
*   **Output:** Stores the extracted supporting text segments in metadata.
*   **LLM Interaction:** Uses an API model to identify relevant text.
*   **Parsing:** Parses the model's output to extract the supporting text.

Sources:
- data_juicer/ops/mapper/extract_support_text_mapper.py
- tests/ops/mapper/test_extract_support_text_mapper.py

## Dialog Analysis Mappers

These mappers are specifically designed to analyze conversational data, extracting insights about intent, sentiment, and topics.

### Dialog Intent Detection Mapper

The `DialogIntentDetectionMapper` [data_juicer/ops/mapper/dialog_intent_detection_mapper.py:16-224]() analyzes dialog turns to detect the intent behind each utterance.

**Implementation Details:**
*   **Class:** `DialogIntentDetectionMapper` [data_juicer/ops/mapper/dialog_intent_detection_mapper.py:16-224]()
*   **Input:** Dialog history (a list of `(user_utterance, agent_response)` pairs), and optionally a `query` and `response` for the current turn.
*   **Output:** Stores detected intents in `MetaKeys.dialog_intent_labels` and their analysis in `MetaKeys.dialog_intent_labels_analysis` [tests/ops/mapper/test_dialog_intent_detection_mapper.py:35-36]().
*   **LLM Interaction:** Uses an API model to perform intent detection.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_dialog_intent_detection_mapper.py:14-18]() extracts the intent analysis and label from the model's response.
*   **Configuration:** Supports `max_round` [tests/ops/mapper/test_dialog_intent_detection_mapper.py:98-102]() to limit the number of dialog turns analyzed and `intent_candidates` [tests/ops/mapper/test_dialog_intent_detection_mapper.py:186-188]() to guide the model.

Sources:
- [data_juicer/ops/mapper/dialog_intent_detection_mapper.py:16-224]()
- [tests/ops/mapper/test_dialog_intent_detection_mapper.py:14-18]()
- [tests/ops/mapper/test_dialog_intent_detection_mapper.py:35-36]()
- [tests/ops/mapper/test_dialog_intent_detection_mapper.py:98-102]()
- [tests/ops/mapper/test_dialog_intent_detection_mapper.py:186-188]()

### Dialog Sentiment Detection Mapper

The `DialogSentimentDetectionMapper` analyzes the sentiment of dialog turns.

**Implementation Details:**
*   **Class:** `DialogSentimentDetectionMapper`
*   **Input:** Dialog history, and optionally a `query` and `response`.
*   **Output:** Stores detected sentiment labels and their analysis in metadata.
*   **LLM Interaction:** Uses an API model for sentiment detection.
*   **Parsing:** Extracts sentiment labels and analysis from the model's response.

Sources:
- data_juicer/ops/mapper/dialog_sentiment_detection_mapper.py
- tests/ops/mapper/test_dialog_sentiment_detection_mapper.py

### Dialog Sentiment Intensity Mapper

The `DialogSentimentIntensityMapper` [data_juicer/ops/mapper/dialog_sentiment_intensity_mapper.py:16-190]() quantifies the intensity of sentiment in dialog turns.

**Implementation Details:**
*   **Class:** `DialogSentimentIntensityMapper` [data_juicer/ops/mapper/dialog_sentiment_intensity_mapper.py:16-190]()
*   **Input:** Dialog history, and optionally a `query` and `response`.
*   **Output:** Stores sentiment intensity scores in `MetaKeys.dialog_sentiment_intensity` and their analysis in `MetaKeys.dialog_sentiment_intensity_analysis` [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:34-35]().
*   **LLM Interaction:** Uses an API model to determine sentiment intensity.
*   **Parsing:** The `parse_output` method [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:14-18]() extracts the sentiment analysis and score.
*   **Configuration:** Supports `max_round` [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:98-102]() to limit analysis to recent turns.

Sources:
- [data_juicer/ops/mapper/dialog_sentiment_intensity_mapper.py:16-190]()
- [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:14-18]()
- [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:34-35]()
- [tests/ops/mapper/test_dialog_sentiment_intensity_mapper.py:98-102]()

### Dialog Topic Detection Mapper

The `DialogTopicDetectionMapper` [data_juicer/ops/mapper/dialog_topic_detection_mapper.py:16-228]() identifies the main topics discussed in dialog turns.

**Implementation Details:**
*   **Class:** `DialogTopicDetectionMapper` [data_juicer/ops/mapper/dialog_topic_detection_mapper.py:16-228]()
*   **Input:** Dialog history, and optionally a `query` and `response`.
*   **Output:** Stores detected topics in `MetaKeys.dialog_topic_labels` and their analysis in `MetaKeys.dialog_topic_labels_analysis` [tests/ops/mapper/test_dialog_topic_detection_mapper.py:39-40]().
*   **LLM Interaction:** Uses an API model for topic detection.
*   **Configuration:** Supports `max_round` [tests/ops/mapper/test_dialog_topic_detection_mapper.py:106-110]() and `topic_candidates` [tests/ops/mapper/test_dialog_topic_detection_mapper.py:189-191]() for guided topic extraction.
*   **Early Exit:** Skips processing if topic labels already exist [tests/ops/mapper/test_dialog_topic_detection_mapper.py:22-28]().

Sources:
- [data_juicer/ops/mapper/dialog_topic_detection_mapper.py:16-228]()
- [tests/ops/mapper/test_dialog_topic_detection_mapper.py:22-28]()
- [tests/ops/mapper/test_dialog_topic_detection_mapper.py:39-40]()
- [tests/ops/mapper/test_dialog_topic_detection_mapper.py:106-110]()
- [tests/ops/mapper/test_dialog_topic_detection_mapper.py:189-191]()

### Query Intent Detection Mapper

The `QueryIntentDetectionMapper` detects the intent of a single query.

**Implementation Details:**
*   **Class:** `QueryIntentDetectionMapper`
*   **Input:** A single query string.
*   **Output:** Stores the detected intent and its analysis in metadata.
*   **LLM Interaction:** Uses an API model for intent detection.

Sources:
- data_juicer/ops/mapper/query_intent_detection_mapper.py

### Query Sentiment Detection Mapper

The `QuerySentimentDetectionMapper` detects the sentiment of a single query.

**Implementation Details:**
*   **Class:** `QuerySentimentDetectionMapper`
*   **Input:** A single query string.
*   **Output:** Stores the detected sentiment and its analysis in metadata.
*   **LLM Interaction:** Uses an API model for sentiment detection.

Sources:
- data_juicer/ops/mapper/query_sentiment_detection_mapper.py

### Query Topic Detection Mapper

The `QueryTopicDetectionMapper` detects the topic of a single query.

**Implementation Details:**
*   **Class:** `QueryTopicDetectionMapper`
*   **Input:** A single query string.
*   **Output:** Stores the detected topic and its analysis in metadata.
*   **LLM Interaction:** Uses an API model for topic detection.

Sources:
- data_juicer/ops/mapper/query_topic_detection_mapper.py

## Aggregation Operators

Aggregation operators combine information, often extracted by mappers, into a more concise or summarized form.

### Nested Aggregator

The `NestedAggregator` [data_juicer/ops/aggregator/nested_aggregator.py:16-153]() aggregates a list of nested documents (e.g., event descriptions) into a single, summarized document.

**Implementation Details:**
*   **Class:** `NestedAggregator` [data_juicer/ops/aggregator/nested_aggregator.py:16-153]()
*   **Input:** A sample containing a list of dictionaries in its `Fields.meta` field, where each dictionary has an `input_key` (default `MetaKeys.event_description`) [tests/ops/aggregator/test_nested_aggregator.py:63-67]().
*   **Output:** Stores the aggregated text in `Fields.batch_meta` under the `output_key` (default `MetaKeys.event_description`) [tests/ops/aggregator/test_nested_aggregator.py:53-55]().
*   **LLM Interaction:** Uses an API model to perform the aggregation/summarization.
*   **Token Limiting:** Supports `max_token_num` [tests/ops/aggregator/test_nested_aggregator.py:112-114]() to control the length of the input to the LLM.
*   **Early Exit:** Skips processing if the `output_key` already exists in `Fields.batch_meta` [tests/ops/aggregator/test_nested_aggregator.py:30-37]().

**Data Flow:**

```mermaid
graph TD
    A[Input Sample] --> B{Check Existing Batch Meta};
    B -- "BatchMetaKeys.event_description exists" --> C[Return Sample Unchanged];
    B -- "BatchMetaKeys missing or empty" --> D[Extract Sub-documents from Fields.meta];
    D --> E[Concatenate Sub-documents];
    E --> F{Check Token Limit};
    F -- "Exceeds max_token_num" --> G[Truncate Concatenated Text];
    F -- "Within limit" --> H[Prepare Prompt for API Model];
    H --> I[Call API Model];
    I -- "Aggregated Text" --> J[Store in Fields.batch_meta];
    J --> K[Output Sample with Aggregated Meta];
```
**Title: Nested Aggregator Data Flow**
Sources:
- [data_juicer/ops/aggregator/nested_aggregator.py:16-153]()
- [tests/ops/aggregator/test_nested_aggregator.py:30-37]()
- [tests/ops/aggregator/test_nested_aggregator.py:53-55]()
- [tests/ops/aggregator/test_nested_aggregator.py:63-67]()
- [tests/ops/aggregator/test_nested_aggregator.py:112-114]()

### Entity Attribute Aggregator

The `EntityAttributeAggregator` [data_juicer/ops/aggregator/entity_attribute_aggregator.py:16-172]() aggregates attributes for a specific entity from multiple sub-documents.

**Implementation Details:**
*   **Class:** `EntityAttributeAggregator` [data_juicer/ops/aggregator/entity_attribute_aggregator.py:16-172]()
*   **Input:** A sample containing a list of dictionaries in its `Fields.meta` field, an `entity`, and an `attribute`.
*   **Output:** Stores the aggregated attribute description in `Fields.batch_meta` under the `output_key` (default `BatchMetaKeys.entity_attribute`) [tests/ops/aggregator/test_entity_attribute_aggregator.py:40-41]().
*   **LLM Interaction:** Uses an API model to summarize the attribute from the provided sub-documents.
*   **Token and Word Limiting:** Supports `max_token_num` [tests/ops/aggregator/test_entity_attribute_aggregator.py:116]() and `word_limit` [tests/ops/aggregator/test_entity_attribute_aggregator.py:137]() to control the input length.
*   **Parsing:** The `parse_output` method [tests/ops/aggregator/test_entity_attribute_aggregator.py:20-24]() extracts the attribute description from the model's response.
*   **Validation:** Requires `entity` and `attribute` to be specified [tests/ops/aggregator/test_entity_attribute_aggregator.py:33-35]().

Sources:
- [data_juicer/ops/aggregator/entity_attribute_aggregator.py:16-172]()
- [tests/ops/aggregator/test_entity_attribute_aggregator.py:20-24]()
- [tests/ops/aggregator/test_entity_attribute_aggregator.py:33-35]()
- [tests/ops/aggregator/test_entity_attribute_aggregator.py:40-41]()
- [tests/ops/aggregator/test_entity_attribute_aggregator.py:116]()
- [tests/ops/aggregator/test_entity_attribute_aggregator.py:137]()

## Grouper Operators

Grouper operators are used to group related data points together, often based on extracted knowledge. While no specific grouper implementations are detailed in the provided snippets, their role would typically involve:

*   **Clustering:** Grouping similar entities, events, or dialog turns.
*   **Relationship-based Grouping:** Grouping entities connected by specific relations.
*   **Topic-based Grouping:** Grouping documents or dialogs that share common topics.

These operators would likely leverage the metadata generated by the knowledge extraction mappers to perform their grouping logic.

Sources:
- demos/role_playing_system_prompt/role_playing_system_prompt.yaml
- demos/role_playing_system_prompt/system_prompt_generator.py
- demos/role_playing_system_prompt/README_ZH.md

---

