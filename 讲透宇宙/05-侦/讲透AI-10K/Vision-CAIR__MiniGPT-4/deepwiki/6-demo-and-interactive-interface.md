<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 6 Demo and Interactive Interface · fetched 2026-11-19 -->

# Demo and Interactive Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [demo.py](demo.py)
- [demo_v2.py](demo_v2.py)
- [minigpt4/conversation/conversation.py](minigpt4/conversation/conversation.py)

</details>



This page explains the interactive demo systems included in the MiniGPT-4 repository that allow users to interact with the models through user-friendly interfaces. These demos enable visual-language conversations where users can upload images and chat with the model about the content. For details about the model architecture, see [Model Architecture](#2), and for information about running inference and training, see [Running MiniGPT-4/v2](#7).

## Overview of Demo Systems

MiniGPT-4 provides two demo interfaces:

1. **Basic Demo** (demo.py) - A simple interface for image-text conversations with MiniGPT-4
2. **Advanced Demo** (demo_v2.py) - A more sophisticated interface for MiniGPT-v2 with visual grounding capabilities

Both demos use [Gradio](https://gradio.app/) to create web interfaces that allow users to upload images, enter text prompts, and receive responses from the model. The interfaces handle conversation state management, image processing, and response generation.

```mermaid
flowchart TD
    subgraph "Demo Applications"
        Demo["Basic Demo (demo.py)"]
        DemoV2["Advanced Demo (demo_v2.py)"]
    end
    
    subgraph "Conversation System"
        Chat["Chat Class
        - ask()
        - answer()
        - encode_img()
        - stream_answer()"]
        
        Conversation["Conversation Class
        - get_prompt()
        - append_message()
        - to_gradio_chatbot()"]
    end
    
    subgraph "Model Integration"
        Model["MiniGPT4/v2 Model"]
        VisProcessor["Vision Processor"]
        LLMIntegration["LLM Generation"]
    end
    
    subgraph "User Interface (Gradio)"
        ImageUpload["Image Upload"]
        TextInput["Text Input"]
        Chatbot["Chatbot Display"]
        TaskSelect["Task Selection (v2 only)"]
        VisTools["Visualization Tools (v2 only)"]
    end
    
    Demo --> Chat
    DemoV2 --> Chat
    
    Chat --> Conversation
    Chat --> Model
    
    Model --> VisProcessor
    Model --> LLMIntegration
    
    Demo --> ImageUpload
    Demo --> TextInput
    Demo --> Chatbot
    
    DemoV2 --> ImageUpload
    DemoV2 --> TextInput
    DemoV2 --> Chatbot
    DemoV2 --> TaskSelect
    DemoV2 --> VisTools
```

Sources: [demo.py](), [demo_v2.py](), [minigpt4/conversation/conversation.py]()

## Conversation Management System

The conversation system manages the dialogue between users and the model. It provides structures to maintain conversation history, format prompts, and handle the interaction between images and text.

### Key Components

1. **Conversation Class**: Maintains conversation state and history
   - Stores system prompts, roles, and messages
   - Formats prompt templates for different LLM types (Vicuna, Llama2)
   - Converts conversation to Gradio chatbot format

2. **Chat Class**: Handles the interaction logic between user, images, and model
   - Processes image inputs
   - Manages conversation flow
   - Generates model responses
   - Provides real-time streaming of responses

```mermaid
classDiagram
    class Conversation {
        +string system
        +List~string~ roles
        +List~List~string~~ messages
        +int offset
        +SeparatorStyle sep_style
        +string sep
        +string sep2
        +get_prompt()
        +append_message(role, message)
        +to_gradio_chatbot()
        +copy()
    }
    
    class Chat {
        +Model model
        +VisProcessor vis_processor
        +string device
        +StoppingCriteria stopping_criteria
        +ask(text, conv)
        +answer(conv, img_list, params)
        +stream_answer(conv, img_list, params)
        +encode_img(img_list)
        +upload_img(image, conv, img_list)
    }
    
    class SeparatorStyle {
        <<enumeration>>
        SINGLE
        TWO
    }
    
    Conversation -- SeparatorStyle : uses
    Chat -- Conversation : manages
```

Sources: [minigpt4/conversation/conversation.py:16-138](), [minigpt4/conversation/conversation.py:139-233]()

## Running the Demo Interfaces

### Basic Demo (MiniGPT-4)

The basic demo provides a clean interface for image-based conversations with MiniGPT-4. It allows users to upload an image and chat with the model about it.

To launch the basic demo:

```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

For the Llama2 version:

```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

The interface includes:
- Image upload panel
- Chat display
- Text input area
- Controls for beam search and temperature settings

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Interface"
    participant Chat as "Chat System"
    participant Model as "MiniGPT-4 Model"
    
    User->>Gradio: Upload image
    Gradio->>Chat: upload_img()
    Chat->>Model: encode_img()
    
    User->>Gradio: Enter text message
    Gradio->>Chat: ask(text, conv)
    Chat->>Chat: append_message to conversation
    
    Gradio->>Chat: answer(conv, img_list, params)
    Chat->>Model: get_context_emb(prompt, img_list)
    Model->>Chat: Return embeddings
    Chat->>Model: Generate text from embeddings
    Model->>Chat: Return generated text
    Chat->>Gradio: Update chatbot display
    Gradio->>User: Show model response
```

Sources: [demo.py:121-171](), [minigpt4/conversation/conversation.py:151-194]()

### Advanced Demo (MiniGPT-v2)

The advanced demo (demo_v2.py) provides a more sophisticated interface with visual grounding capabilities. It allows users to:
- Upload images and chat about them
- Generate grounded image descriptions
- Perform object detection
- Use referring expressions
- Identify objects with bounding boxes
- Ask visual questions

To launch the advanced demo:

```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

The interface includes all the basic demo features plus:
- Task selection shortcuts
- Bounding box visualization
- Interactive drawing tools
- Task-specific instructions

Sources: [demo_v2.py:519-647](), [README.md:136-151]()

## Key Features and Functionalities

### Basic Conversation

The basic functionality in both demos allows users to upload images and chat with the model about them. The conversation flow is:

1. User uploads an image
2. User enters a prompt/question about the image
3. Model generates a response based on the image and prompt
4. Conversation continues as user adds more messages

Sources: [demo.py:83-120](), [minigpt4/conversation/conversation.py:151-194]()

### Visual Grounding (Advanced Demo)

The advanced demo includes visual grounding capabilities that allow the model to identify and locate objects in images. Key functionalities include:

1. **Grounding**: Generating detailed image descriptions with object locations
2. **Referring**: Locating objects based on textual descriptions
3. **Detection**: Identifying multiple objects in an image
4. **Identify**: Determining what's in a user-drawn bounding box
5. **VQA**: Answering visual questions about the image

```mermaid
flowchart TD
    subgraph "Visual Grounding Pipeline"
        Upload["Image Upload"]
        Process["Image Processing
        - resize
        - normalize"]
        Encode["Image Encoding
        - extract visual features"]
        
        subgraph "Grounding Commands"
            Grounding["[grounding] command
            - Generate descriptions with locations"]
            Refer["[refer] command
            - Locate referred objects"]
            Detect["[detection] command
            - Find all instances of object"]
            Identify["[identify] command
            - Identify drawn region"]
        end
        
        Visualize["Visualization
        - Draw bounding boxes
        - Color-code objects
        - Render text labels"]
        
        Response["Model Response 
        with Visual Grounding"]
    end
    
    Upload --> Process
    Process --> Encode
    Encode --> Grounding
    Encode --> Refer
    Encode --> Detect
    Encode --> Identify
    
    Grounding --> Visualize
    Refer --> Visualize
    Detect --> Visualize
    Identify --> Visualize
    
    Visualize --> Response
```

Sources: [demo_v2.py:189-380](), [demo_v2.py:499-515]()

### Bounding Box Visualization

The advanced demo includes robust visualization tools for bounding boxes. The process involves:

1. Extracting bounding box coordinates from model responses
2. Scaling coordinates to match the displayed image size
3. Drawing colored rectangles around identified objects
4. Adding text labels with background highlights
5. Handling overlapping bounding boxes and labels

Key functions include:
- `visualize_all_bbox_together()`: Renders all detected objects with bounding boxes
- `mask2bbox()`: Converts mask drawings to bounding box coordinates
- `extract_substrings()`: Parses model output to find bounding box information

Sources: [demo_v2.py:81-380]()

## User Interface Components and Workflow

### Basic Demo Interface

The basic demo interface is organized into a simple layout:

| Component | Purpose |
|-----------|---------|
| Image Upload | Upload and display images for analysis |
| Chatbot Display | Show conversation history between user and model |
| Text Input | Enter prompts and questions |
| Control Panel | Adjust parameters like beam search and temperature |
| Restart Button | Clear conversation and start over |

The workflow is linear:
1. Upload image
2. Type message
3. Receive response
4. Continue conversation or reset

Sources: [demo.py:129-169]()

### Advanced Demo Interface

The advanced demo has a more complex interface with additional components:

| Component | Purpose |
|-----------|---------|
| Image Upload with Drawing | Upload images and draw bounding boxes |
| Task Shortcuts | Quick access to different visual grounding capabilities |
| Task Instructions | Contextual help for each task type |
| Temperature Control | Adjust model response randomness |
| Example Gallery | Pre-loaded examples demonstrating capabilities |
| Visualization Display | Show annotated images with bounding boxes |

The workflow is task-oriented:
1. Upload image
2. Select task type (grounding, referring, detection, etc.)
3. Type appropriate prompt for the task
4. View visual results and text response
5. Continue conversation or try another task

Sources: [demo_v2.py:541-644]()

## Technical Implementation

### Conversation State Management

Both demos manage conversation state through the Conversation class, which:
- Maintains a list of messages with roles (human/assistant)
- Formats messages according to the LLM's expected prompt structure
- Tracks conversation history and converts it to Gradio's format

The system prompts and separators are tailored to the model type (Vicuna vs. Llama2):

```python
# Vicuna prompt format
CONV_VISION_Vicuna0 = Conversation(
    system="Give the following image: <Img>ImageContent</Img>. "
           "You will be able to see the image once I provide it to you. Please answer my questions.",
    roles=("Human: ", "Assistant: "),
    messages=[],
    offset=2,
    sep_style=SeparatorStyle.SINGLE,
    sep="###",
)

# Llama2 prompt format
CONV_VISION_LLama2 = Conversation(
    system="Give the following image: <Img>ImageContent</Img>. "
           "You will be able to see the image once I provide it to you. Please answer my questions.",
    roles=("<s>[INST] ", " [/INST] "),
    messages=[],
    offset=2,
    sep_style=SeparatorStyle.SINGLE,
    sep="",
)
```

Sources: [minigpt4/conversation/conversation.py:110-137]()

### Image Processing Pipeline

The demo interfaces handle image processing through:

1. **Upload**: Converting uploaded images to PIL Image format
2. **Processing**: Applying vision processor transformations (resize, normalize)
3. **Encoding**: Extracting visual features using the model's encoder
4. **Storage**: Maintaining visual features in the img_list for conversation

The Chat class includes methods to handle these steps:
- `upload_img()`: Adds image to conversation and img_list
- `encode_img()`: Processes image and extracts embeddings

Sources: [minigpt4/conversation/conversation.py:210-232](), [demo_v2.py:115-139]()

### Response Generation and Streaming

The demos support two modes of response generation:

1. **Standard Generation**: Get complete response before displaying
2. **Streaming Generation**: Display tokens as they're generated

The streaming implementation uses TextIteratorStreamer and threading for real-time display:

```python
def stream_answer(self, conv, img_list, **kargs):
    generation_kwargs = self.answer_prepare(conv, img_list, **kargs)
    streamer = TextIteratorStreamer(self.model.llama_tokenizer, skip_special_tokens=True)
    generation_kwargs['streamer'] = streamer
    thread = Thread(target=self.model_generate, kwargs=generation_kwargs)
    thread.start()
    return streamer
```

Sources: [minigpt4/conversation/conversation.py:196-203](), [demo_v2.py:464-480]()

### Visual Grounding Functions

The advanced demo implements several specialized functions for visual grounding:

1. **Bounding Box Extraction**: Parsing model outputs to find coordinates
2. **Coordinate Scaling**: Converting between model space (100x100) and display space
3. **Visualization**: Drawing boxes and labels on images
4. **Overlap Handling**: Managing overlapping labels and boxes
5. **Color Coding**: Assigning consistent colors to detected objects

Key utility functions include:
- `extract_substrings()`: Extract object-bounding box pairs from text
- `mask2bbox()`: Convert user-drawn masks to bounding boxes
- `visualize_all_bbox_together()`: Render annotated images

Sources: [demo_v2.py:81-191](), [demo_v2.py:189-380]()

## Conclusion

The MiniGPT-4/v2 demo interfaces provide intuitive ways to interact with the models' visual-language capabilities. The basic demo offers a simple chat experience, while the advanced demo showcases sophisticated visual grounding features. Both demos effectively demonstrate the models' ability to understand and communicate about visual content.

For more details about specific interfaces, see [Basic Demo Interface](#6.1) and [Advanced Visual Grounding Demo](#6.2).

---

