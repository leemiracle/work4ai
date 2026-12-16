<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 6 LLM Integration · fetched 2026-11-17 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [shortGPT/audio/README.md](shortGPT/audio/README.md)
- [shortGPT/gpt/README.md](shortGPT/gpt/README.md)
- [shortGPT/gpt/facts_gpt.py](shortGPT/gpt/facts_gpt.py)
- [shortGPT/gpt/gpt_chat_video.py](shortGPT/gpt/gpt_chat_video.py)
- [shortGPT/gpt/gpt_editing.py](shortGPT/gpt/gpt_editing.py)
- [shortGPT/gpt/gpt_translate.py](shortGPT/gpt/gpt_translate.py)
- [shortGPT/gpt/gpt_utils.py](shortGPT/gpt/gpt_utils.py)
- [shortGPT/gpt/gpt_voice.py](shortGPT/gpt/gpt_voice.py)
- [shortGPT/gpt/gpt_yt.py](shortGPT/gpt/gpt_yt.py)
- [shortGPT/gpt/reddit_gpt.py](shortGPT/gpt/reddit_gpt.py)
- [shortGPT/prompt_templates/yt_title_description.yaml](shortGPT/prompt_templates/yt_title_description.yaml)
- [shortGPT/tracking/README.md](shortGPT/tracking/README.md)

</details>



This document explains how ShortGPT integrates with Large Language Models (LLMs) to generate content for automated video creation. The LLM Integration system serves as the creative core of ShortGPT, enabling the generation of scripts, titles, descriptions, and other textual content needed throughout the content creation pipeline.

For information about specific content generation modules that use this integration, see [Content Generation Modules](#6.2).

## Core LLM Architecture

ShortGPT's LLM integration is designed to provide a unified interface for interacting with language models while supporting multiple providers.

```mermaid
graph TD
    subgraph "LLM Integration Architecture"
        ContentEngine["Content Engine"]
        SpecializedModule["Specialized LLM Module"]
        PromptTemplate["Prompt Template"]
        llm_completion["llm_completion function"]
        ApiKeyManager["ApiKeyManager"]
        LLMService["LLM API Service"]
    
        ContentEngine -->|"Requests content"| SpecializedModule
        SpecializedModule -->|"Loads template"| PromptTemplate
        SpecializedModule -->|"Calls with prompt"| llm_completion
        llm_completion -->|"Retrieves key"| ApiKeyManager
        ApiKeyManager -->|"Returns key"| llm_completion
        llm_completion -->|"Makes request"| LLMService
        LLMService -->|"Returns response"| llm_completion
        llm_completion -->|"Processed content"| SpecializedModule
        SpecializedModule -->|"Finished content"| ContentEngine
    end
```

Sources: [shortGPT/gpt/gpt_utils.py:72-119]()

### The `llm_completion` Function

The core of the LLM integration is the `llm_completion` function in `gpt_utils.py`. This function serves as the central interface for making requests to language models:

```mermaid
flowchart TD
    Start["llm_completion call"] --> CheckKeys["Check for API keys"]
    CheckKeys --> ModelSelect["Select model based on available keys"]
    ModelSelect --> PrepareMessage["Prepare message structure"]
    PrepareMessage --> AttemptCall["Attempt API call"]
    AttemptCall --> CheckError{"Error?"}
    CheckError -->|"Yes"| RetryCheck{"Max retries\nreached?"}
    RetryCheck -->|"No"| Wait["Wait and retry"]
    Wait --> AttemptCall
    RetryCheck -->|"Yes"| ThrowError["Throw exception"]
    CheckError -->|"No"| ProcessResponse["Process response"]
    ProcessResponse --> LogResponse["Log request and response"]
    LogResponse --> ReturnResult["Return result"]
```

Key features of the `llm_completion` function:

- **API Selection**: Automatically selects between OpenAI and Google Gemini models based on available API keys
- **Retry Logic**: Implements automatic retries for transient errors
- **Response Formatting**: Optionally removes newlines and formats the response
- **Response Logging**: Logs all requests and responses for debugging

Sources: [shortGPT/gpt/gpt_utils.py:72-119]()

### Model Selection Logic

ShortGPT can use either OpenAI or Google's Gemini models, with the following logic:

1. First, check for a Gemini API key and use it if available
2. If no Gemini key, check for an OpenAI key
3. If neither key is available, raise an exception

```python
openai_key = ApiKeyManager.get_api_key("OPENAI_API_KEY")
gemini_key = ApiKeyManager.get_api_key("GEMINI_API_KEY")
if gemini_key:
    client = OpenAI( 
        api_key=gemini_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    model = "gemini-2.0-flash-lite-preview-02-05"
elif openai_key:
    client = OpenAI(api_key=openai_key)
    model = "gpt-4o-mini"
else:
    raise Exception("No OpenAI or Gemini API Key found for LLM request")
```

Sources: [shortGPT/gpt/gpt_utils.py:73-85]()

## Prompt Template System

ShortGPT uses a YAML-based template system to manage prompts for different tasks. Templates are stored in the `prompt_templates` directory and loaded as needed.

```mermaid
graph LR
    subgraph "Prompt Template System"
        Module["LLM Module"] -->|"Loads template"| LoadFunc["load_local_yaml_prompt()"]
        LoadFunc -->|"Reads"| YAMLFile["YAML Template File"]
        YAMLFile -->|"Contains"| ChatPrompt["Chat Prompt"]
        YAMLFile -->|"Contains"| SystemPrompt["System Prompt"]
        LoadFunc -->|"Returns"| PromptPair["chat_prompt, system_prompt"]
        Module -->|"Substitutes variables"| FinalPrompt["Final Prompt"]
        FinalPrompt -->|"Sent to"| llm_completion["llm_completion()"]
    end
```

A typical prompt template follows this structure:

```yaml
system_prompt: >
  You are a youtube shorts title and description expert writer.
  The user will give you the transcript of a youtube short, and you will create a title, and a description...

chat_prompt: >
  <<CONTENT>>
```

The templates support variable substitution using placeholders like `<<CONTENT>>` which are replaced at runtime.

Sources: [shortGPT/gpt/gpt_utils.py:60-64](), [shortGPT/prompt_templates/yt_title_description.yaml:1-12]()

## Specialized LLM Modules

ShortGPT includes several specialized modules that use LLM capabilities for specific tasks in the content creation pipeline.

```mermaid
graph TD
    subgraph "LLM Integration"
        CoreFunc["llm_completion()"]
    end
    
    subgraph "Specialized LLM Modules"
        ScriptGen["Script Generation\ngpt_chat_video.py"]
        MetadataGen["Metadata Generation\ngpt_yt.py"]
        VisualPlanning["Visual Planning\ngpt_editing.py"]
        Translation["Translation\ngpt_translate.py"]
        RedditContent["Reddit Content\nreddit_gpt.py"]
        FactsContent["Facts Content\nfacts_gpt.py"]
        VoiceHelper["Voice Gender Detection\ngpt_voice.py"]
    end
    
    ScriptGen -->|"Uses"| CoreFunc
    MetadataGen -->|"Uses"| CoreFunc
    VisualPlanning -->|"Uses"| CoreFunc
    Translation -->|"Uses"| CoreFunc
    RedditContent -->|"Uses"| CoreFunc
    FactsContent -->|"Uses"| CoreFunc
    VoiceHelper -->|"Uses"| CoreFunc
    
    subgraph "Content Engines"
        VideoEngine["ContentVideoEngine"]
        ShortEngine["ContentShortEngine"]
        TranslationEngine["ContentTranslationEngine"]
        RedditEngine["RedditShortEngine"]
        FactsEngine["FactsShortEngine"]
    end
    
    VideoEngine -->|"Uses"| ScriptGen
    VideoEngine -->|"Uses"| MetadataGen
    VideoEngine -->|"Uses"| VisualPlanning
    ShortEngine -->|"Uses"| ScriptGen
    ShortEngine -->|"Uses"| MetadataGen
    ShortEngine -->|"Uses"| VisualPlanning
    TranslationEngine -->|"Uses"| Translation
    RedditEngine -->|"Uses"| RedditContent
    FactsEngine -->|"Uses"| FactsContent
```

Sources: [shortGPT/gpt/gpt_chat_video.py:3-26](), [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/gpt/gpt_editing.py:12-96](), [shortGPT/gpt/gpt_translate.py:3-10](), [shortGPT/gpt/reddit_gpt.py:4-54](), [shortGPT/gpt/facts_gpt.py:3-26](), [shortGPT/gpt/gpt_voice.py:3-9]()

### Script Generation

The `gpt_chat_video.py` module handles script generation and editing:

| Function | Purpose |
|----------|---------|
| `generateScript()` | Creates a new script based on a description and language |
| `correctScript()` | Edits an existing script based on correction instructions |

Example usage:
```python
script = generateScript("A video about the solar system", "English")
```

Sources: [shortGPT/gpt/gpt_chat_video.py:3-26]()

### YouTube Metadata Generation

The `gpt_yt.py` module generates titles and descriptions optimized for YouTube:

| Function | Purpose |
|----------|---------|
| `generate_title_description_dict()` | Creates an engaging title and description based on content |

The module ensures that YouTube metadata follows platform-specific best practices:
- Titles are limited to 80 characters
- Descriptions are limited to 240 characters
- Strategic use of emojis and hashtags

Sources: [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/prompt_templates/yt_title_description.yaml:1-12]()

### Visual Content Planning

The `gpt_editing.py` module handles planning for visual elements:

| Function | Purpose |
|----------|---------|
| `getImageQueryPairs()` | Generates image search queries with timing information |
| `getVideoSearchQueriesTimed()` | Generates video search queries with timing information |

These functions analyze captions and generate search queries for images and videos that match the content at specific timestamps, creating a synchronized visual experience.

Sources: [shortGPT/gpt/gpt_editing.py:12-96]()

### Translation

The `gpt_translate.py` module handles content translation:

| Function | Purpose |
|----------|---------|
| `translateContent()` | Translates content to the specified language |

This function supports the `ContentTranslationEngine` for creating multi-language videos.

Sources: [shortGPT/gpt/gpt_translate.py:3-10]()

### Other Specialized Modules

- **Reddit Content**: The `reddit_gpt.py` module generates Reddit-style content for shorts
- **Factual Content**: The `facts_gpt.py` module generates educational factual content
- **Voice Gender Detection**: The `gpt_voice.py` module analyzes text to determine appropriate voice gender

Sources: [shortGPT/gpt/reddit_gpt.py:4-54](), [shortGPT/gpt/facts_gpt.py:3-26](), [shortGPT/gpt/gpt_voice.py:3-9]()

## Utility Functions

The LLM integration includes several utility functions to support operations:

| Function | Purpose |
|----------|---------|
| `num_tokens_from_messages()` | Counts tokens in text for rate limiting |
| `extract_biggest_json()` | Extracts JSON from LLM responses |
| `load_yaml_file()` | Loads YAML files for prompt templates |
| `load_json_file()` | Loads JSON files |
| `load_local_yaml_prompt()` | Loads prompt templates from YAML files |

Sources: [shortGPT/gpt/gpt_utils.py:13-64]()

## Error Handling and Logging

The LLM integration implements robust error handling with:

1. **Retry Logic**: Attempts up to 5 retries for failed requests
2. **Request Logging**: All requests and responses are logged to `.logs/gpt_logs/`
3. **Response Validation**: Specialized modules validate responses before using them

```python
max_retry = 5
retry = 0
error = ""
for i in range(max_retry):
    try:
        # API call code
        return text
    except Exception as oops:
        retry += 1
        print('Error communicating with OpenAI:', oops)
        error = str(oops)
        sleep(1)
raise Exception(f"Error communicating with LLM Endpoint Completion errored more than error: {error}")
```

Sources: [shortGPT/gpt/gpt_utils.py:86-119]()

## Integration with Content Engines

The LLM integration is a core component of the content creation pipeline, providing the following functionalities to content engines:

1. **Script Generation**: Creating the verbal content for videos
2. **Metadata Creation**: Generating titles, descriptions, and tags
3. **Visual Planning**: Determining what images and videos to use and when
4. **Translation**: Converting content to other languages

For more information on how content engines use these LLM capabilities, see [Content Engine System](#2).

Sources: [shortGPT/gpt/gpt_utils.py:72-119](), [shortGPT/gpt/gpt_chat_video.py:3-26](), [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/gpt/gpt_editing.py:12-96](), [shortGPT/gpt/gpt_translate.py:3-10]()

---

