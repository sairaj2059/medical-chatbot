"""Simple Flask interface for the MedlinePlus retrieval chain."""

import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from langchain_chroma import Chroma
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from src.helper import BASE_DIR, COLLECTION_NAME, DB_PATH, download_embeddings
from src.prompt import system_prompt

load_dotenv(BASE_DIR / ".env")
app = Flask(__name__)
rag_chain = None


def get_rag_chain():
    global rag_chain
    if rag_chain is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Set GEMINI_API_KEY in your .env file.")
        if not (DB_PATH / "chroma.sqlite3").exists():
            raise ValueError("The index is missing. Run python store_index.py first.")

        vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=download_embeddings(),
            persist_directory=str(DB_PATH),
            create_collection_if_not_exists=False,
        )
        retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite", google_api_key=api_key, temperature=0.2
        )
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt), ("user", "{input}")
        ])
        question_answer_chain = create_stuff_documents_chain(llm, prompt)
        rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    return rag_chain


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/ask")
def ask():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    if not isinstance(question, str) or not question.strip():
        return jsonify(error="Please enter a question."), 400
    try:
        response = get_rag_chain().invoke({"input": question.strip()})
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Could not answer question")
        return jsonify(error="Unable to answer right now. Check the server logs and try again."), 500

    sources = list(dict.fromkeys(
        (doc.metadata.get("title", "Source"), doc.metadata.get("url"))
        for doc in response.get("context", []) if doc.metadata.get("url")
    ))
    return jsonify(answer=response["answer"], sources=[{"title": title, "url": url} for title, url in sources])


if __name__ == "__main__":
    app.run()
