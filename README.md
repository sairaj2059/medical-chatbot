# Medical Chatbot

A Flask chatbot that answers questions using MedlinePlus summaries.

## Run locally

1. Install dependencies: `pip install -r requirements.txt`
2. Add `GEMINI_API_KEY=your_key` to a `.env` file.
3. Build the index: `python store_index.py`
4. Start the app: `python app.py`
5. Open http://127.0.0.1:5000.

The index uses the dated MedlinePlus URL in `src/helper.py`.
