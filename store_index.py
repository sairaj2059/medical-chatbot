"""Download MedlinePlus summaries and store their embeddings in Chroma."""

from langchain_chroma import Chroma

from src.helper import COLLECTION_NAME, DB_PATH, download_embeddings, load_documents, split_documents


def main():
    documents = load_documents()
    chunks = split_documents(documents)
    if not chunks:
        raise ValueError("No MedlinePlus summaries were found; the index was not created.")
    print(f"Split {len(documents)} topics into {len(chunks)} chunks.")

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=download_embeddings(),
        persist_directory=str(DB_PATH),
        collection_metadata={"hnsw:space": "cosine"},
    )
    ids = [f"{chunk.metadata['url']}#{chunk.metadata['start_index']}" for chunk in chunks]
    batch_size = 500
    for i in range(0, len(chunks), batch_size):
        vector_store.add_documents(chunks[i:i + batch_size], ids=ids[i:i + batch_size])
        print(f"Indexed {min(i + batch_size, len(chunks))}/{len(chunks)}")


if __name__ == "__main__":
    main()
