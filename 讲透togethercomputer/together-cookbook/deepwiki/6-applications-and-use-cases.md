<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 6 Applications and Use Cases · fetched 2026-12-02 -->

# Applications and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Knowledge_Graphs_with_Structured_Outputs.ipynb](Knowledge_Graphs_with_Structured_Outputs.ipynb)
- [PDF_to_Podcast.ipynb](PDF_to_Podcast.ipynb)
- [Structured_Text_Extraction_from_Images.ipynb](Structured_Text_Extraction_from_Images.ipynb)
- [Summarization_Evaluation.ipynb](Summarization_Evaluation.ipynb)
- [images/BERTScore.png](images/BERTScore.png)
- [images/MoA_podcast.mp4](images/MoA_podcast.mp4)
- [images/cluster.png](images/cluster.png)
- [images/structured_text_image.png](images/structured_text_image.png)
- [images/summarization.png](images/summarization.png)

</details>



This section explores practical applications built using Together AI's models, demonstrating real-world implementations that leverage the techniques covered elsewhere in the cookbook. The applications here show how to combine multiple AI capabilities into complete end-to-end solutions for various business and informational needs.

For information about general RAG systems, see [Retrieval-Augmented Generation (RAG)](#2). For agent workflows, see [Agent Workflows](#4). For search and embedding systems, see [Search and Embeddings](#5).

## Overview of Applications

The Together Cookbook demonstrates several stand-alone applications that solve specific business problems:

```mermaid
graph TD
    A["Together AI Applications"] --> B["PDF to Podcast"]
    A --> C["Text Extraction from Images"]
    A --> D["Knowledge Graph Generation"]
    A --> E["Summarization Evaluation"]
    
    B --> B1["PDF Text Extraction"]
    B --> B2["Script Generation with LLMs"]
    B --> B3["Text-to-Speech Conversion"]
    
    C --> C1["Vision Model Text Recognition"]
    C --> C2["Structured JSON Extraction"]
    C --> C3["Schema Validation"]
    
    D --> D1["Knowledge Graph Schema Definition"]
    D --> D2["LLM-based Node/Edge Extraction"]
    D --> D3["Graph Visualization"]
    
    E --> E1["Document Summarization"]
    E --> E2["BERTScore Evaluation"]
    E --> E3["Summary Quality Assessment"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: 
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

## PDF to Podcast

The PDF to Podcast application demonstrates converting PDF documents into podcast-style audio content, creating an engaging conversation between a host and guest that discusses the document's content.

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant PDFReader as "PDF Reader (PyPDF)"
    participant LLM as "Llama-3.1-70B with JSON Mode"
    participant TTS as "Text-to-Speech (Cartesia)"
    
    User->>PDFReader: Input PDF document
    PDFReader->>LLM: Extract text content
    LLM->>LLM: Generate structured dialogue script
    LLM->>TTS: Host and guest dialogue lines
    TTS->>User: Audio podcast
    
    Note over LLM: Uses DialogueItem and Dialogue Pydantic models
```

Sources:
- [PDF_to_Podcast.ipynb:228-241](). DialogueItem and Dialogue Pydantic models
- [PDF_to_Podcast.ipynb:421-437](). PDF text extraction function
- [PDF_to_Podcast.ipynb:326-339](). LLM function for script generation

### Implementation Details

The application works in three main stages:

1. **PDF Content Extraction**: Uses PyPDF to extract text content from a PDF document:

```python
def get_PDF_text(file: str):
    text = ''
    try:
        with Path(file).open("rb") as f:
            reader = PdfReader(f)
            text = "\n\n".join([page.extract_text() for page in reader.pages])
    except Exception as e:
        raise f"Error reading the PDF file: {str(e)}"
    return text
```

2. **Structured Dialogue Generation**: Uses Llama-3.1-70B with JSON mode to generate a conversation script following a specific Pydantic schema. The model generates a conversation between a host (Jane) and a guest discussing the PDF content:

```python
class DialogueItem(BaseModel):
    """A single dialogue item."""
    speaker: Literal["Host (Jane)", "Guest"]
    text: str

class Dialogue(BaseModel):
    """The dialogue between the host and guest."""
    scratchpad: str
    name_of_guest: str
    dialogue: List[DialogueItem]
```

3. **Text-to-Speech Conversion**: Converts the dialogue into audio using the Cartesia text-to-speech API, assigning different voices to the host and guest speakers.

### Use Cases

- Converting academic papers into accessible audio discussions
- Creating explanatory content from technical documents
- Making educational materials more engaging through conversation
- Accessibility applications for visual or reading impairments

Sources:
- [PDF_to_Podcast.ipynb:228-241](). Pydantic models
- [PDF_to_Podcast.ipynb:252-306](). System prompt for podcast generation
- [PDF_to_Podcast.ipynb:326-365](). LLM integration

## Text Extraction from Images

This application demonstrates how to extract structured text from images, particularly useful for applications like receipt processing, document digitization, and form data extraction.

### Architecture

```mermaid
flowchart TD
    A["Input Image"] --> B["meta-llama/Llama-3.2-90B-Vision-Instruct"]
    B --> C["Extracted Text Description"]
    C --> D["meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo with JSON Mode"]
    D --> E["Structured JSON Output"]
    
    subgraph "Pydantic Schema"
        F["Item"] --> G["Receipt"]
    end
    
    E -.-> G
    
    subgraph "Image Processing"
        A
        B
    end
    
    subgraph "Structured Data Extraction"
        C
        D
        E
    end
```

Sources:
- [Structured_Text_Extraction_from_Images.ipynb:129-137](). Pydantic schema definition
- [Structured_Text_Extraction_from_Images.ipynb:178-196](). Vision model extraction
- [Structured_Text_Extraction_from_Images.ipynb:268-284](). JSON structure extraction

### Implementation Details

The application follows a two-stage process:

1. **Raw Text Extraction from Images**: Uses Llama 3.2 90B Vision to analyze the image and extract raw text information:

```python
response = client.chat.completions.create(
    model="meta-llama/Llama-3.2-90B-Vision-Instruct-Turbo",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": getDescriptionPrompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": imageUrl,
                    },
                },
            ],
        }
    ],
)
```

2. **Structured Data Extraction**: Uses Llama 3.1 70B with JSON mode to convert the raw text into a structured format defined by Pydantic models:

```python
class Item(BaseModel):
    name: str
    price: float
    quantity: int = Field(default=1)

class Receipt(BaseModel):
    items: list[Item]
    total: float
```

The final output is a structured JSON object representing the extracted data from the image, which can be easily integrated into downstream applications.

### Use Cases

- Receipt and invoice processing
- ID document information extraction
- Form data digitization
- Business card scanning
- Document management and archiving

Sources:
- [Structured_Text_Extraction_from_Images.ipynb:129-137](). Data models
- [Structured_Text_Extraction_from_Images.ipynb:172-196](). Vision model integration
- [Structured_Text_Extraction_from_Images.ipynb:268-284](). JSON extraction

## Knowledge Graph Generation

This application demonstrates how to generate knowledge graphs from text using LLMs and structured output formats. It extracts entities and their relationships to create a visual representation of information.

### Architecture

```mermaid
flowchart TD
    A["Input Text"] --> B["meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"]
    B --> C["JSON Structure with Nodes and Edges"]
    C --> D["GraphViz Visualization"]
    
    subgraph "Pydantic Schema"
        E["Node(id, label)"] --> F["Edge(source, target, label)"]
        F --> G["KnowledgeGraph(nodes, edges)"]
    end
    
    subgraph "Knowledge Graph Generator"
        A
        B
        C
    end
    
    subgraph "Visualization"
        D
    end
    
    C -.-> G
    G -.-> D
```

Sources:
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:135-146](). Knowledge graph schema definitions
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:214-234](). LLM graph generation function
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:310-325](). Graph visualization function

### Implementation Details

The application has three main components:

1. **Knowledge Graph Schema Definition**: Uses Pydantic models to define the structure of nodes, edges, and the complete knowledge graph:

```python
class Node(BaseModel, frozen=True):
    id: int
    label: str

class Edge(BaseModel, frozen=True):
    source: int
    target: int
    label: str

class KnowledgeGraph(BaseModel):
    nodes: List[Node] = Field(..., default_factory=list)
    edges: List[Edge] = Field(..., default_factory=list)
```

2. **LLM-based Knowledge Graph Generation**: Uses Llama 3.1 70B with JSON mode to generate a knowledge graph from an input text, conforming to the defined schema:

```python
def generate_graph(input) -> KnowledgeGraph:
    extract = together.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": f"Build a knowledge graph to explain: {input}. Only answer in JSON.",
            }
        ],
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        response_format={
            "type": "json_object",
            "schema": KnowledgeGraph.model_json_schema(),
        },
    )
    output = json.loads(extract.choices[0].message.content)
    return output
```

3. **Graph Visualization**: Uses GraphViz to create a visual representation of the knowledge graph:

```python
def visualize_knowledge_graph(kg):
    dot = Digraph(comment="Knowledge Graph", format='png')
    # Add nodes
    for node in kg['nodes']:
        dot.node(str(node['id']), node['label'])
    # Add edges
    for edge in kg['edges']:
        dot.edge(str(edge['source']), str(edge['target']), label=edge['label'])
    # Render the graph
    output_path = dot.render("knowledge_graph", view=True)
```

### Use Cases

- Extracting entity relationships from documents
- Creating explainable representations of complex information
- Building knowledge bases from unstructured text
- Educational content visualization
- Research paper analysis

Sources:
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:135-146](). Knowledge graph schema definitions
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:214-234](). LLM graph generation function
- [Knowledge_Graphs_with_Structured_Outputs.ipynb:310-325](). Graph visualization function

## Summarization Evaluation

This application demonstrates how to generate summaries of documents and evaluate their quality using BERTScore, providing insights into which parts of the original document are preserved in the summary.

### Architecture

```mermaid
flowchart TD
    A["Input Document"] --> B["Document Chunking"]
    B --> C["LLM Summarization"]
    C --> D["Generated Summary"]
    D --> E["BERTScore Evaluation"]
    A --> E
    E --> F["Summary Quality Metrics"]
    
    subgraph "Document Processing"
        A
        B
    end
    
    subgraph "Summary Generation"
        C
        D
    end
    
    subgraph "Quality Evaluation"
        E
        F
    end
```

Sources:
- [Summarization_Evaluation.ipynb:42-49](). Introduction to summarization approaches
- [Summarization_Evaluation.ipynb:168-236](). Document processing and summary generation
- [Summarization_Evaluation.ipynb:257-286](). BERTScore evaluation

### Implementation Details

The application consists of three main stages:

1. **Document Processing**: Loads and processes the input document, potentially splitting it into chunks if it exceeds the model's context length.

2. **Summary Generation**: Uses an LLM to generate a concise summary of the document:

```python
def summarize_text(input_text, system_prompt):
    response = client.chat.completions.create(
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": input_text}
        ],
        temperature=0.7,
        max_tokens=1024
    )
    return response.choices[0].message.content
```

3. **BERTScore Evaluation**: Evaluates how well the summary captures different parts of the original document using BERTScore, which measures semantic similarity between text segments:

```python
def calculate_bert_scores(chunks, summary):
    P, R, F1 = bert_score.score(
        [summary] * len(chunks),
        chunks,
        lang="en",
        rescale_with_baseline=True
    )
    return P.numpy(), R.numpy(), F1.numpy()
```

The application visualizes the BERTScore results, showing which parts of the original document are well-represented in the summary and which parts might be missing.

### Use Cases

- Evaluating summary quality for document processing systems
- Improving summarization prompts through evaluation
- Understanding information loss in text summarization
- Developing better document summarization techniques
- Research on text compression and information retention

Sources:
- [Summarization_Evaluation.ipynb:42-49](). Summarization techniques overview
- [Summarization_Evaluation.ipynb:168-236](). Document handling and summarization
- [Summarization_Evaluation.ipynb:257-286](). Evaluation with BERTScore

## Integration Patterns

The applications presented in this section can be integrated together or with other components from the Together Cookbook to create more complex solutions.

```mermaid
graph TD
    A["RAG Systems"] --> B["Knowledge Graph Generation"]
    C["Agent Workflows"] --> D["PDF to Podcast"]
    E["Search & Embeddings"] --> F["Summarization Evaluation"]
    G["Vision Models"] --> H["Text Extraction from Images"]
    
    B --> I["Enhanced Document Understanding"]
    D --> I
    F --> I
    H --> I
    
    subgraph "Together API Integration Points"
        J["Text Generation Models"]
        K["Vision-Language Models"]
        L["Embedding Models"]
        M["JSON Mode"]
    end
    
    J --- D
    J --- B
    J --- F
    K --- H
    L --- F
    M --- B
    M --- H
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

## Conclusion

The applications demonstrated in this section showcase how to build practical solutions using Together AI's models. They serve as starting points for developing custom applications that combine multiple AI capabilities to solve specific business problems.

Key takeaways from these applications include:

1. Using JSON mode and Pydantic models for structured output generation
2. Combining vision and language models for multimodal applications
3. Evaluating AI-generated content quality with metrics like BERTScore
4. Visualizing complex information with techniques like knowledge graphs
5. Converting between different content formats (text to audio, image to text)

These applications can be extended and adapted to meet specific requirements for various industries and use cases.

Sources:
- PDF_to_Podcast.ipynb
- Structured_Text_Extraction_from_Images.ipynb
- Knowledge_Graphs_with_Structured_Outputs.ipynb
- Summarization_Evaluation.ipynb

---

