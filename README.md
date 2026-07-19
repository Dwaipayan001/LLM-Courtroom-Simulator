# LLM Courtroom Simulator (Graph-Based Version)

An interactive AI-powered courtroom simulation where multiple Large Language Models (LLMs) assume distinct legal roles (Prosecutor, Defense Counsel, Cross-Examiner, and Judge) to debate constitutional questions using a state graph architecture. The system implements iterative debate rounds with contextual grounding and generates audio outputs for an immersive experience.

## Overview

This graph-based implementation simulates a courtroom hearing using LangGraph to orchestrate debate rounds between specialized LLM agents. Each agent assumes a specific legal role and builds upon previous arguments across multiple rounds before a final judge delivers a neutral verdict. The system combines retrieval-augmented generation (RAG) with multi-agent dialogue to produce reasoned legal analysis.

## Features

- **Multi-Agent Debate Architecture**: Uses LangGraph state graph to orchestrate sequential agent invocation
- **Iterative Rounds**: Configurable debate rounds allowing agents to refine arguments based on prior exchanges
- **Role-Specialized LLMs**:
  - Prosecutor: DeepSeek V3.2 (via Hugging Face)
  - Defense Counsel: GPT-OSS 120B (via Databricks)
  - Cross-Examiner: Llama 4 Scout (via Groq)
  - Judge: Nemotron 3 Super (via NVIDIA AI Endpoints)
- **Contextual Grounding**: Retrieves relevant legal context from PDF documents using vector search
- **Audio Generation**: Converts each agent's arguments to speech with role-appropriate voices
- **Interactive Interface**: Streamlit-based UI for custom question input and debate visualization
- **Neutral Verdict Generation**: Judge synthesizes multi-round debate into a final, reasoned holding

## Architecture

```mermaid
graph TD
    A[Legal PDF Document] --> B[RAG Pipeline]
    B --> C[Context Retrieval]
    C --> D[LangGraph State Machine]
    D --> E[Prosecutor Agent]
    D --> F[Defense Agent]
    D --> G[Cross-Examiner Agent]
    D --> H[Judge Agent]
    E & F & G & H --> I[Debate History Updates]
    I --> J[Audio Generation]
    J --> K[MP3 Audio Files]
    K --> L[Streamlit Interface]
    L --> M[Custom Question Input]
    L --> N[Debate Visualization]
    L --> O[Audio Playback]
    L --> P[Final Verdict Display]
```

### Core Components

1. **State Management** (`state.py`):
   - Defines `LLMCouncilState` tracking session data, debate history, and round progression
   - Maintains context, user query, and agent outputs across rounds

2. **RAG Pipeline** (`graph_council.py`):
   - Loads and processes legal PDF documents
   - Uses HuggingFace embeddings for semantic search
   - Retrieves top-k relevant chunks for contextual grounding

3. **Specialized Agents**:
   - Each agent implements role-specific prompting and argument generation
   - Agents access full debate history and context for informed responses
   - Sequential invocation with state updates after each turn

4. **Audio Synthesis**:
   - Uses OpenAI's TTS with distinct voices per role:
     - Prosecutor: "coral"
     - Defense: "ballad"
     - Cross-Examiner: "sage"
     - Judge: "verse"

5. **Graph Orchestration**:
   - LangGraph StateGraph manages agent invocation sequence
   - Conditional edges control round progression based on iteration count
   - Configurable max_rounds parameter for debate depth

## Setup

### Prerequisites
- Python 3.8+
- API keys for:
  - Hugging Face (DeepSeek V3.2, embeddings)
  - Databricks (GPT-OSS 120b)
  - Groq (Llama 4 Scout)
  - NVIDIA (Nemotron 3 Super)
  - OpenAI (TTS service)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd LLM Courtroom Simulator
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Key dependencies:)*
   ```bash
   pip install streamlit langchain langchain-community langchain-core langchain-huggingface \
               langchain-nvidia-ai-endpoints langchain-groq databricks-langchain \
               python-dotenv pypdf langgraph openai
   ```

3. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` to include your API keys:
   ```
   HF_TOKEN=your_huggingface_token
   DATABRICKS_TOKEN=your_databricks_token
   GROQ_API_KEY=your_groq_key
   NVIDIA_API_KEY=your_nvidia_api_key
   OPENAI_API_KEY=your_openai_key
   ```

4. Ensure PDF documents are present:
   - `trump_court_doc.pdf` (primary legal context)
   - Optional: Additional PDFs for different contexts

## Usage

### Launch the Interactive Interface

```bash
streamlit run graph_app.py
```

This opens the Streamlit application where you can:

1. **Enter Custom Questions**: Type any constitutional or legal question in the chat input
2. **View Debate Proceedings**: See arguments from each role across configured rounds
3. **Listen to Audio**: Play generated audio for each agent's statements
4. **Review Final Verdict**: Examine the judge's synthesized, neutral holding
5. **Examine Debate History**: Expand sections to see detailed arguments from each round

### How It Works

#### 1. Initialization
- User submits a legal question via the Streamlit interface
- System retrieves relevant context from the PDF document using similarity search
- Initial state is created with question, context, and empty debate history

#### 2. Graph Execution
The LangGraph orchestrates this sequence:
1. **Prosecutor Agent**: Challenges the legality of the action in the question
2. **Defense Agent**: Argues for permissibility, building on prosecutor's points
3. **Cross-Examiner Agent**: Identifies weaknesses in both arguments
4. **Round Completion**: Increments round counter
5. **Repetition**: Continues debate rounds until max_rounds reached
6. **Judgment**: Judge analyzes full debate and delivers final verdict

#### 3. Agent Functioning
Each agent receives:
- System prompt defining their legal role and objectives
- User question and retrieved legal context
- Full debate history from previous rounds
- Specific instructions to reference prior arguments and build upon them

#### 4. Output Generation
- Text arguments stored in debate history
- Each argument converted to audio using TTS
- Final verdict from judge agent
- All outputs displayed in Streamlit interface with corresponding audio players

## Educational Applications

This tool enables exploration of:
- **Legal Reasoning Processes**: How different interpretive approaches analyze the same facts
- **Argument Evolution**: How positions develop and refine through rebuttal and cross-examination
- **Multi-Perspective Analysis**: Balancing advocacy with neutral judicial synthesis
- **AI in Legal Education**: Demonstrating LLM capabilities for structured legal discourse
- **Constitutional Interpretation**: Examining how arguments derive from textual analysis

## Sample Questions

Try questions like:
- "Can the president impose tariffs on countries according to his own will?"
- "Does executive authority extend to emergency powers without congressional approval?"
- "Are digital privacy rights protected under existing constitutional frameworks?"
- "What are the limits of presidential authority in international agreements?"
- "How should courts interpret ambiguous statutory language in new technological contexts?"

## Customization

### Modifying Debate Parameters
- Adjust `max_rounds` in `graph_app.py` for more or fewer debate iterations
- Change the `QUESTION` variable to test different legal issues
- Modify agent temperature settings for varying creativity vs. precision

### Changing Legal Context
- Replace `trump_court_doc.pdf` with any PDF containing relevant legal materials
- Ensure documents contain statutes, case law, constitutional provisions, or legal commentary

### Adjusting Model Selection
- Modify LLM initialization in `graph_council.py` to use different models/providers
- Update voice selections in `text_to_speech()` calls for different audio characteristics

### Extending Agent Roles
- Add new agent types (e.g., Expert Witness, Amicus Curiae) by:
  1. Creating new agent functions in `graph_council.py`
  2. Adding nodes to the StateGraph
  3. Integrating into the debate sequence
  4. Defining appropriate system prompts

## Technical Details

### Dependencies
- **LangGraph**: State graph orchestration for multi-agent workflows
- **LangChain**: LLM abstraction and RAG capabilities
- **Hugging Face**: Access to DeepSeek models and embeddings
- **Databricks**: GPT-OSS 120b model hosting
- **Groq**: Fast Llama model inference
- **NVIDIA AI Endpoints**: Nemotron 3 Super model access
- **OpenAI**: Text-to-speech synthesis
- **Streamlit**: Interactive web interface
- **FAISS**: Efficient vector similarity search for context retrieval

### Audio Features
- Format: MP3
- Role-specific voice selection for auditory distinction
- Concurrent-friendly generation (though currently sequential in graph)

## Future Enhancements

- [ ] Streaming argument generation for real-time debate viewing
- [ ] Configurable agent models via UI selection
- [ ] Persistent debate history saving and sharing
- [ ] Multi-language support for international legal questions
- [ ] Integration with legal citation databases and lookup
- [ ] Advanced RAG with reranking and hybrid search
- [ ] Customizable debate protocols (different round structures)
- [ ] Export options (transcripts, audio bundles, structured data)
- [ ] Visual debate mapping showing argument relationships
- [ ] Mobile-responsive interface improvements
- [ ] Accessibility enhancements (transcripts, screen reader support)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by the need for tools demonstrating multi-perspective legal reasoning
- Built using cutting-edge LLM technologies and orchestration frameworks
- Thanks to the open-source community for LangChain, LangGraph, Streamlit, and related tools
- Special appreciation to model providers making advanced LLMs accessible via APIs

---
*Explore legal questions through structured, multi-agent AI debate. Witness how arguments evolve and converge toward reasoned judicial conclusions.*