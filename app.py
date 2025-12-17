import os
from dotenv import load_dotenv
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_experimental.sql import SQLDatabaseChain

# Load environment variables
load_dotenv()

# Build Snowflake connection URI
uri = (
    f"snowflake://{os.getenv('SNOWFLAKE_USER')}:{os.getenv('SNOWFLAKE_PASSWORD')}@{os.getenv('SNOWFLAKE_ACCOUNT')}/"
    f"{os.getenv('SNOWFLAKE_DATABASE')}/{os.getenv('SNOWFLAKE_SCHEMA')}?warehouse={os.getenv('SNOWFLAKE_WAREHOUSE')}"
)

os.environ["OPENAI_API_KEY"]=os.getenv("OPENAI_API_KEY")

# Initialize database wrapper
db = SQLDatabase.from_uri(uri)

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))

# Create SQL chain
db_chain = SQLDatabaseChain.from_llm(llm, db, verbose=True)

# Streamlit UI
st.title("💬 Snowflake Chatbot")
st.write("Ask me questions about your Snowflake data!")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Chat input
user_input = st.chat_input("Type your question here...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.chat_message("user").write(user_input)

    # Simple greeting / fallback logic
    greetings = ["hi", "hello", "hey", "good morning", "good evening", "thanks"]
    if user_input.lower().strip() in greetings:
        response = "Hello 👋! How can I help you with your Snowflake data today?"
    else:
        try:
            response = db_chain.run(user_input)
        except Exception:
            response = "I couldn’t process that as a database query. Could you rephrase?"

    st.session_state.messages.append({"role": "assistant", "content": response})
    st.chat_message("assistant").write(response)

