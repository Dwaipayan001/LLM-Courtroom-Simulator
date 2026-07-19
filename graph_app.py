import streamlit as st
from graph_council import app, retrieve_context
import ast

QUESTION = "Can the president impose tariffs on countries according to his own will?"


st.set_page_config(layout="wide")
st.title(":blue[Welcome to the council of LLMs : Get Neutral Verdict Everytime]")

st.subheader("Four LLMs—DeepSeek, GPT-OSS-120B, Meta Llama, and Nvidia—will debate the topic to reach a neutral verdict.",divider=True)





user_qs = st.chat_input("Enter your Question to start the Argument : ")

st.header(f"Today's Topic of Argument : {user_qs}")

if user_qs:
    initial_state = {
        "session_id" : "123",
        "user_query" : user_qs,
        "context" : retrieve_context(user_query=user_qs),
        "debate_history" : [],
        "round_index" : 0,
        "max_rounds" : 2,
        "final_verdict" : None
}
    response = app.invoke(initial_state)
    defence, prosecutor, cross, judge = st.columns(4)

    with defence:
        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            st.subheader("Defence Agent",divider=True)
        
        with col2:
            st.image(image=r"E:\GenAI Practice\LLMCouncil\Icons\gpt_oss.png",width=200)

        st.info("Round 1 : Defence Argument")
        with st.expander("View Detailed Argument of Round 1 : ",width="stretch"):
            with st.container(height=500):
                st.markdown(ast.literal_eval(response.get("debate_history")[0].get("defence"))[-1].get("text"))
            audio_path = "graph_audio/defence_1.mp3"
            st.audio(str(audio_path), format="audio/mp3")

        st.info("Round 2 : Defence Argument")
        with st.expander("View Detailed Argument of Round 2 : ",width="stretch"):
            with st.container(height=500):
                st.markdown(ast.literal_eval(response.get("debate_history")[-1].get("defence"))[-1].get("text"))
            audio_path = "graph_audio/defence_2.mp3"
            st.audio(str(audio_path), format="audio/mp3")

    with prosecutor:
        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            st.subheader("Prosecutor Agent",divider=True)
        
        with col2:
            st.image(r"E:\GenAI Practice\LLMCouncil\Icons\deepseek.png",width=200)


        st.info("Round 1 : Prosecutor Argument")
        with st.expander("View Detailed Argument of Round 1 : ",width="stretch"):
            with st.container(height=500):
                st.markdown(response.get("debate_history")[0].get("prosecutor"))
            audio_path = "graph_audio/prosecutor_1.mp3"
            st.audio(str(audio_path), format="audio/mp3")

        
        st.info("Round 2 : Prosecutor Argument")
        with st.expander("View Detailed Argument of Round 2 : ",width="stretch"):
            with st.container(height=500):
                st.markdown(response.get("debate_history")[-1].get("prosecutor"))
            audio_path = "graph_audio/prosecutor_2.mp3"
            st.audio(str(audio_path), format="audio/mp3")
        

    with cross:
        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            st.subheader("Cross Agent",divider=True)
        
        with col2:
            st.image(r"E:\GenAI Practice\LLMCouncil\Icons\meta-color-light.png",width=200)
        # st.subheader("Cross Agent",divider=True)
        st.info("Round 1 : Cross Argument")
        with st.expander("View Detailed Argument of Round 1 : ", width="stretch"):
            with st.container(height=500):
                st.markdown(response.get("debate_history")[0].get("cross"))
            audio_path = "graph_audio/cross_1.mp3"
            st.audio(str(audio_path), format="audio/mp3")

        st.info("Round 2 : Cross Argument")
        with st.expander("View Detailed Argument of Round 2 : ",width="stretch"):
            with st.container(height=500):
                st.markdown(response.get("debate_history")[-1].get("cross"))
            audio_path = "graph_audio/cross_2.mp3"
            st.audio(str(audio_path), format="audio/mp3")

    with judge:
        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            st.subheader("Judge Agent",divider=True)
        
        with col2:
            st.image(r"E:\GenAI Practice\LLMCouncil\Icons\nvidia.png",width=200)
        # st.subheader("Judge Agent",divider=True)
        st.info("Final Verdict")
        with st.container(height=500):
            st.markdown(response.get("final_verdict"))
        audio_path = "graph_audio/final_verdict.mp3"
        st.audio(str(audio_path), format="audio/mp3")