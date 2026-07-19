## Importing Necessary packages #
import os
import asyncio
from dotenv import load_dotenv
from openai import OpenAI
from prompts import DEFENCE_COUNSEL_PROMPT, PROSECUTOR_PROMPT, JUDGE_PROMPT, CROSS_EXAMINER_PROMPT
from state import LLMCouncilState

# Langchain Imports
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from databricks_langchain import ChatDatabricks
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_openai import OpenAIEmbeddings
from langchain_huggingface.embeddings import HuggingFaceEndpointEmbeddings

from langgraph.graph import StateGraph, START, END
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("LLM_Council")



load_dotenv()

loader = PyPDFLoader("trump_court_doc.pdf")
docs = loader.load()

QUESTION = "Can the president impose tariffs on countries according to his own will?"

# embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
logger.info("[SETUP] Setting up LLM and Embeddings")
embeddings = HuggingFaceEndpointEmbeddings(model="ibm-granite/granite-embedding-small-english-r2",
                                           huggingfacehub_api_token=os.getenv("HF_TOKEN"),
                                           task="feature-extraction")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len,
)

chunks = text_splitter.split_documents(docs)

vectorstore = FAISS.from_documents(chunks, embeddings)

## Setting up the LLMs
prosecutor_llm = ChatHuggingFace(llm=HuggingFaceEndpoint(
    repo_id="deepseek-ai/DeepSeek-V3.2",
    task="text-generation",
    do_sample=False,
    repetition_penalty=1.03,
    huggingfacehub_api_token=os.getenv("HF_TOKEN"),
    provider="auto",  # let Hugging Face choose the best provider for you
))
defence_llm = ChatDatabricks(
            model="databricks-gpt-oss-120b",
            temperature=0,
            timeout=30.0,  # Timeout in seconds
            max_retries=3,  # Maximum number of retries
        )
cross_llm = ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct",temperature=0.3)

judge_llm = ChatNVIDIA(
            model="nvidia/nemotron-3-super-120b-a12b",
            api_key=os.getenv("NVIDIA_API_KEY"), 
            max_completion_tokens=5000,
            temperature=1,
            top_p=1,
            chat_template_kwargs={"enable_thinking":True},
        )

tts_llm = OpenAI()

logger.info("[SETUP] Setting up LLM and Embeddings Completed")

def text_to_speech(text, voice, file):
    with tts_llm.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice=voice,
        input=text,
        response_format="mp3"
    ) as response:
        response.stream_to_file(file)

def retrieve_context(user_query : str):
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})
    relevant_docs = retriever.invoke(user_query)
    CONTEXT = "\n\n".join([doc.page_content for doc in relevant_docs])
    return CONTEXT




### Prosecutor agent
def prosecutor_agent(state : LLMCouncilState) -> LLMCouncilState:
    logger.info(f"[Prosecutor] Agent Starting | Round {state.get('round_index')}")
    prompt = PROSECUTOR_PROMPT
    user_query = state.get("user_query")
    round_number = state.get("round_index") + 1
    context = state.get("context","")
    debate_history = state.get("debate_history")
    prior_debate_context = ""

    if debate_history:
        last_round = debate_history[-1]

        prior_debate_context = f"""

            Previous Round :

            Prosecutor : {last_round.get("prosecutor")}
            Defence : {last_round.get("defence")}
            Cross : {last_round.get("cross")}
        """
    human_prompt = f"""

        User Query
        {user_query}

        Context
        {context}


        Round : {round_number}

        Prior Round Context : {prior_debate_context}

        Deliver your argument Clearly

    """
        # prosecutor_response = prosecutor_llm.chat.completions.create(
        #     model="deepseek-ai/DeepSeek-V3.2",
        #     messages=[
        #         {"role" : "system", "content" : prompt},
        #         {"role" : "user", "content" : human_prompt}
        #     ]
        # ).choices[0].message.content
    prosecutor_response = prosecutor_llm.invoke([SystemMessage(content=prompt),
                                                    HumanMessage(content=human_prompt)])

    if round_number > len(debate_history):
        debate_history.append({
            "round" : round_number,
            "prosecutor" : prosecutor_response.content,
            "defence" : None,
            "cross" : None
        })
    else:
    # Should not happen normally, but safe overwrite
        debate_history[-1]["prosecutor"] = prosecutor_response.content
    
    text_to_speech(text=prosecutor_response.content,voice="coral",file=f"graph_audio/prosecutor_{round_number}.mp3")

    logger.info(f"[Prosecutor] Agent Finished | Round {state.get("round_index")}")

    # ---------- Return Updated State ----------
    return {
        **state,
        "debate_history": debate_history
    }


### defence Agent Setup
def defence_agent(state: LLMCouncilState) -> LLMCouncilState:

    logger.info(f"[Defence] Agent Starting | Round {state.get("round_index")}")
    prompt = DEFENCE_COUNSEL_PROMPT

    user_query = state.get("user_query")
    round_number = state.get("round_index") + 1
    context = state.get("context", "")
    debate_history = state.get("debate_history", [])

    # Safety check
    if not debate_history:
        raise ValueError("Defence called before Prosecutor created a round.")

    last_round = debate_history[-1]

    prior_debate_context = f"""
        Previous Round:

        Prosecutor: {last_round.get("prosecutor")}
        Defence: {last_round.get("defence")}
        Cross: {last_round.get("cross")}
"""

    human_prompt = f"""
        User Query:
        {user_query}

        Context:
        {context}

        Round: {round_number}

        Prior Round Context:
        {prior_debate_context}

        Deliver your argument clearly.
    """

    defence_response = defence_llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=human_prompt)
    ])

    debate_history[-1]["defence"] = defence_response.content

    text_to_speech(text=defence_response.content,voice="ballad",file=f"graph_audio/defence_{round_number}.mp3")

    logger.info(f"[Defence] Agent Starting | Round {state.get("round_index")}")

    return {
        **state,
        "debate_history": debate_history
    }

### Cross Agent
def cross_agent(state : LLMCouncilState) -> LLMCouncilState:
    logger.info(f"[Cross] Agent Starting | Round {state.get("round_index")}")
    prompt = CROSS_EXAMINER_PROMPT
    
    user_query = state.get("user_query")
    round_number = state.get("round_index") + 1
    context = state.get("context","")
    debate_history = state.get("debate_history",[])

    if not debate_history:
        raise ValueError("Cross called before a round was created.")
    
    last_round = debate_history[-1]

    prosecutor_argument = last_round.get("prosecutor","")
    defence_argument = last_round.get("defence","")

    human_prompt = f"""

    User Query : 
    {user_query}

    Context:
    {context}

    Round:
    {round_number}

    Prosecutor Argument:
    {prosecutor_argument}

    Defence Argument:
    {defence_argument}

    You are the Cross Examiner. Identify Logical Weaknesses, contradictions, hidden assumptions,
    or areas needing clarification in BOTH sides.

    Be sharp, analytical and neutral.
"""
    
    cross_response = cross_llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=human_prompt)
    ])

    debate_history[-1]['cross'] = cross_response.content

    text_to_speech(text=cross_response.content,voice="sage",file=f"graph_audio/cross_{round_number}.mp3")

    logger.info(f"[Cross] Agent Starting | Round {state.get("round_index")}")

    return {
        **state,
        "debate_history" : debate_history
    }


### Judge Agent
def judge_agent(state : LLMCouncilState) -> LLMCouncilState:
    logger.info(f"Judge Agent Starting")
    prompt = JUDGE_PROMPT
    
    user_query = state.get("user_query")
    # round_number = state.get("round_index") + 1
    context = state.get("context","")
    debate_history = state.get("debate_history",[])

    if not debate_history:
        raise ValueError("Cross called before a round was created.")


    debate_text = ""

    for round_data in debate_history:
        debate_text += f"""
            Round {round_data.get("round")}:

            Prosecutor:
            {round_data.get("prosecutor", "")}

            Defence:
            {round_data.get("defence", "")}

            Cross:
            {round_data.get("cross", "")}

            ----------------------------------------
        """

        human_prompt = f"""
            User Query:
            {user_query}

            Context:
            {context}

            Full Debate Transcript:
            {debate_text}

            You are the Judge.
            Analyze the complete debate across all rounds.
            Weigh logical strength, consistency, and responses to cross examination.

            Deliver a final, neutral, well-reasoned verdict.
        """

    
    judge_response = judge_llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=human_prompt)
    ])

    text_to_speech(text=judge_response.content,voice="verse",file=f"graph_audio/final_verdict.mp3")

    logger.info(f"Judge Agent Finished")


    return {
        **state,
        "final_verdict" : judge_response.content
    }

def increment_round(state: LLMCouncilState) -> LLMCouncilState:
    return {
        **state,
        "round_index": state["round_index"] + 1
    }

def should_continue(state: LLMCouncilState) -> str:
    if state["round_index"] < state["max_rounds"]:
        return "prosecutor"
    else:
        return "judge"
    
def validate_before_judge(state: LLMCouncilState) -> str:
    if state["round_index"] >= state["max_rounds"]:
        return "judge"
    return "prosecutor"


### Building the Graph

graph = StateGraph(LLMCouncilState)
graph.add_node("prosecutor",prosecutor_agent)
graph.add_node("defence",defence_agent)
graph.add_node("cross",cross_agent)
graph.add_node("judge",judge_agent)
graph.add_node("increment_round",increment_round)

graph.add_edge(START,"prosecutor")
graph.add_edge("prosecutor","defence")
graph.add_edge("defence","cross")
graph.add_edge("cross","increment_round")

graph.add_conditional_edges(
    "increment_round",
    should_continue,
    {"prosecutor" : "prosecutor",
     "judge":"judge"}
)

graph.add_edge("judge",END)

app = graph.compile()


# initial_state = {
#     "session_id" : "123",
#     "user_query" : QUESTION,
#     "context" : retrieve_context(user_query=QUESTION),
#     "debate_history" : [],
#     "round_index" : 0,
#     "max_rounds" : 2,
#     "final_verdict" : None
# }

# from pprint import pprint

# pprint(app.invoke(initial_state))





