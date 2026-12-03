"""Helpers for loading and splitting MedlinePlus summaries."""

import io
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

from bs4 import BeautifulSoup
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "medlineplus_summaries"
URL = "https://medlineplus.gov/xml/mplus_topics_compressed_2026-12-01.zip"


def load_documents():
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        root = ET.fromstring(archive.read(archive.namelist()[0]))

    documents = []
    for topic in root.iter("health-topic"):
        if topic.get("language") != "English":
            continue
        title = topic.get("title")
        url = topic.get("url")
        summary = BeautifulSoup(topic.findtext("full-summary") or "", "html.parser").get_text(" ", strip=True)
        if not title or not url or not summary:
            continue
        aliases = [alias.text for alias in topic.findall("also-called") if alias.text]
        text = f"{title}. Also called: {', '.join(aliases)}. {summary}"
        documents.append(Document(page_content=text, metadata={
            "title": title, "url": url, "source": "MedlinePlus.gov"
        }))
    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150, add_start_index=True)
    chunks = splitter.split_documents(documents)
    for chunk in chunks:
        if not chunk.page_content.startswith(chunk.metadata["title"]):
            chunk.page_content = f'{chunk.metadata["title"]}\n{chunk.page_content}'
    return chunks


def download_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
