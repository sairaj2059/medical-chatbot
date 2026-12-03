# Medical Chatbot

A simple Flask chatbot that answers health questions using MedlinePlus summaries and Google Gemini.

## How it works

1. The indexing script downloads MedlinePlus health topic summaries, splits them into chunks, and stores their embeddings in Chroma.
2. When you ask a question, the app retrieves relevant chunks and sends them to Gemini to generate an answer.
3. The app displays the answer and the retrieved source links.

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root and add your Gemini API key:

   ```text
   GEMINI_API_KEY=your_key
   ```

3. Build the local index:

   ```bash
   python store_index.py
   ```

4. Start the app:

   ```bash
   python app.py
   ```

5. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Project structure

- `store_index.py` — downloads the summaries and builds the vector index.
- `src/helper.py` — functions for loading, splitting, and embedding documents.
- `src/prompt.py` — instructions used to generate answers.
- `app.py` — Flask routes and the question-answering chain.
- `templates/` and `static/` — the user interface.
- `research/trials.ipynb` — the original notebook experiment.

## Limitations

The app searches MedlinePlus summaries in the local index, not complete web pages. The source URL in `src/helper.py` points to a dated release; update it and rebuild the index when you need newer data. Answers are for general information and are not a substitute for professional medical advice.
