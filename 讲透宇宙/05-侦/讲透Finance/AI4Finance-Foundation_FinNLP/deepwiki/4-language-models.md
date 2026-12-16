<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinNLP · page 4 Language Models · fetched 2026-11-12 -->

# Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FinNLP/docs/index.md](docs/FinNLP/docs/index.md)
- [docs/FinNLP/docs/zh/index.md](docs/FinNLP/docs/zh/index.md)
- [docs/FinNLP/site/index.html](docs/FinNLP/site/index.html)
- [docs/FinNLP/site/zh/index.html](docs/FinNLP/site/zh/index.html)
- [finnlp/large_language_models/embeddings/__init__.py](finnlp/large_language_models/embeddings/__init__.py)
- [finnlp/large_language_models/embeddings/bert.py](finnlp/large_language_models/embeddings/bert.py)

</details>



This page provides documentation on the language models component of FinNLP, detailing how natural language processing models are integrated, fine-tuned, and applied to financial data. This serves as the bridge between raw financial data and actionable financial applications.

For information about specific embedding models like BERT and FinBERT, see [Embeddings](#4.1).
For benchmarking and evaluation of language models, see [Benchmarks](#4.2).
For detailed implementation of fine-tuning techniques, see [Fine-tuning Methods](#4.3).

## Overview of Language Models in FinNLP

FinNLP's language model architecture supports multiple approaches to working with large language models (LLMs) in the financial domain. The system is designed for flexibility, allowing users to leverage pre-trained models, fine-tune models specifically for financial tasks, or integrate with external LLM APIs.

### Language Model Processing Flow

```mermaid
flowchart TB
    subgraph "Data_Sources"
        fin_news["Financial News"]
        soc_media["Social Media"]
        comp_filing["Company Filings"]
        trends["Market Trends"]
    end

    subgraph "Data_Engineering"
        clean["DataCleaning"]
        token["Tokenization"]
        prompt["PromptEngineering"]
    end

    subgraph "LLM_Component"
        subgraph "PreTrainedModels"
            llama["LLaMA"]
            gpt["GPT Models"]
            chatglm["ChatGLM"]
        end
        
        subgraph "FineTuning"
            lora["LoRAAdapter"]
            rlsp["RLSPTrainer"]
        end
        
        subgraph "LLMAPIs"
            openai["OpenAIClient"]
            anthropic["AnthropicClient"]
            huggingface["HuggingFaceClient"]
        end
    end

    subgraph "Applications"
        robo["RoboAdvisor"]
        quant["QuantitativeTrading"]
        lowcode["LowCodeDevelopment"]
    end

    fin_news --> clean
    soc_media --> clean
    comp_filing --> clean
    trends --> clean
    
    clean --> token
    token --> prompt
    
    prompt --> PreTrainedModels
    prompt --> LLMAPIs
    
    PreTrainedModels --> FineTuning
    FineTuning --> Applications
    LLMAPIs --> Applications
```

Sources: 
- The documentation shows the overall data flow in the system architecture

## Types of Language Models

FinNLP incorporates three main types of language models to serve different use cases and computational requirements:

### 1. Pre-trained Models

Base models that have been trained on large general text corpora, serving as foundations for financial applications:

- **Open-source models**: LLaMA, Falcon, ChatGLM
- **Foundational encoders**: BERT variants for financial text understanding
- **Generative models**: GPT-style models for text generation

### 2. Fine-tuned Models 

Models specifically adapted to financial tasks through additional training on financial data:

- **Domain-adapted models**: Base models fine-tuned on financial corpus
- **Task-specific models**: Models optimized for sentiment analysis, entity recognition, or other specific financial NLP tasks
- **Lightweight adaptations**: Models enhanced via techniques like LoRA that preserve most pre-trained weights while adapting for financial tasks

### 3. LLM APIs

External API services that provide access to state-of-the-art models without requiring local infrastructure:

- **Commercial APIs**: OpenAI GPT, Anthropic Claude, Cohere
- **Hosted open-source models**: Models accessible through providers like HuggingFace

Sources:
- Documentation sections on Models (Ⅲ. Models section in index files)

## Fine-tuning Approaches

FinNLP implements specialized fine-tuning approaches designed specifically for financial applications:

### Fine-tuning Architecture

```mermaid
flowchart LR
    subgraph "Data_Preparation"
        fin_news["FinancialNews"]
        soc_media["SocialMedia"]
        price_data["StockPriceData"]
        sent_labels["SentimentLabels"]
    end

    subgraph "Base_Models"
        base_llm["PreTrainedLLM"]
    end

    subgraph "Fine_Tuning_Methods"
        lora_module["LoRA_Adapter"]
        rlsp_module["RLSP_Trainer"]
    end

    subgraph "Training_Signals"
        market_feedback["MarketFeedback"]
        sent_feedback["SentimentFeedback"]
    end

    subgraph "Fine_Tuned_Models"
        fin_llm["FinancialLLM"]
        trading_llm["TradingOptimizedLLM"]
    end

    fin_news --> sent_labels
    soc_media --> sent_labels
    price_data --> market_feedback

    base_llm --> lora_module
    sent_labels --> lora_module
    lora_module --> fin_llm

    fin_llm --> rlsp_module
    market_feedback --> rlsp_module
    rlsp_module --> trading_llm
```

### 1. Low-Rank Adaptation (LoRA)

LoRA is a parameter-efficient fine-tuning technique that significantly reduces computational requirements while maintaining performance:

- **Efficient adaptation**: Reduces trainable parameters from billions (6.17B) to millions (3.67M)
- **Market-driven labeling**: Uses stock price movements to create automatic sentiment labels
- **Focused improvement**: Specifically enhances model performance for financial sentiment analysis

The LoRA approach uses the following workflow:
1. Collect financial news and corresponding stock price movements
2. Apply thresholds to categorize price changes into positive, negative, or neutral labels
3. Fine-tune base models using these labels with low-rank matrix adaptations
4. Evaluate on financial sentiment benchmarks

### 2. Reinforcement Learning on Stock Prices (RLSP)

RLSP is an innovative approach that uses market performance as a feedback signal:

- **Market-based optimization**: Replaces human feedback with stock price movements
- **Autonomous learning**: Models learn to generate analysis that correlates with actual market behavior
- **Trading alignment**: Optimizes model outputs for financial decision-making effectiveness

The RLSP workflow:
1. Start with a fine-tuned language model
2. Generate text predictions about financial instruments
3. Use subsequent stock price movements as reward signals
4. Update the model to maximize expected returns

Sources:
- Documentation sections on Fine-tuning Methods (Ⅲ.1 and Ⅲ.2 in index files)

## Model Performance and Evaluation

FinNLP language models are evaluated on several financial NLP benchmarks:

| Benchmark | Description | Metrics |
|-----------|-------------|---------|
| Twitter Financial News Sentiment (TFNS) | Sentiment analysis of financial tweets | Accuracy, F1 Score |
| News with GPT Instructions (NWGI) | Financial news analysis with specific instructions | Accuracy, F1 Score |
| FiQA-2018 | Financial opinion mining and question answering | Accuracy, F1 Score |
| Financial Phrasebank | Sentiment analysis of financial news | Accuracy, F1 Score |

Performance improvement after fine-tuning:

| Model | Base Performance | After LoRA Fine-tuning | After RLSP |
|-------|------------------|------------------------|------------|
| ChatGLM | Mostly neutral predictions | Improved positive/negative detection | Trading-optimized outputs |
| GPT Models | General financial knowledge | Domain-specific financial analysis | Market-aligned predictions |

Sources:
- Documentation sections on Models and Applications (Ⅲ and Ⅳ)

## Applications of Language Models

The language models in FinNLP power three main application categories:

### 1. Robo Advisor

Language models analyze financial news, trends, and company data to provide investment recommendations:

- News content analysis for investment implications
- Automatic generation of investment rationales
- Portfolio recommendations based on natural language understanding

### 2. Quantitative Trading

Models generate trading signals from textual data:

- Sentiment factor construction from news and social media
- Trading signal generation from language model outputs
- Integration of text-based signals with price-based factors

### 3. Low-code Development

Models assist in generating financial analysis code:

- Code generation for financial data analysis
- Assistance in factor development
- Automated documentation generation

Sources:
- Documentation sections on Applications (Ⅳ.1, Ⅳ.2, and Ⅳ.3 in index files)

## Integration with Other Components

Language models in FinNLP interface with other system components:

```mermaid
flowchart TD
    subgraph "Data_Sources_Module"
        news_downloader["NewsDownloader"]
        social_downloader["SocialMediaDownloader"]
        company_downloader["CompanyAnnouncementDownloader"]
        trend_downloader["TrendDownloader"]
    end

    subgraph "Data_Engineering_Module"
        cleaning["DataCleaning"]
        tokens["Tokenization"]
        prompts["PromptEngineering"]
    end

    subgraph "LLM_Module"
        embeddings["EmbeddingsService"]
        fine_tuning["FineTuningService"]
        benchmarks["BenchmarkService"]
        inference["InferenceService"]
    end

    subgraph "Applications_Module"
        robo_advisor["RoboAdvisorService"]
        quant_trading["QuantTradingService"]
        code_gen["CodeGenerationService"]
    end

    Data_Sources_Module --> Data_Engineering_Module
    Data_Engineering_Module --> LLM_Module
    LLM_Module --> Applications_Module
```

The language model component maintains clear interfaces with:

1. **Data Engineering**: Receives processed text and prompt templates
2. **Applications**: Provides language understanding and generation capabilities
3. **Data Sources**: Indirectly consumes various financial data types

Sources:
- The high-level system architecture diagrams in the documentation

## Current Limitations and Future Directions

The current language model implementation in FinNLP has some limitations:

1. **Model performance**: Models often default to neutral predictions for financial news
2. **Domain adaptation**: General-purpose LLMs require significant adaptation for finance
3. **Real-time processing**: Processing streaming data presents latency challenges

Future development directions include:

1. Integration of more specialized financial language models
2. Enhanced multimodal capabilities combining text with price data
3. Improved explainability for financial predictions
4. More parameter-efficient fine-tuning methods

Sources:
- Documentation sections on models and their performance (Ⅲ)

---

