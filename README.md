# Ask the Web — Gemini chatbot

A small, local web chatbot with a dark interface. It uses the Gemini API with Google Search grounding so answers can use current public web information and return source links.

## Features
- No login or account system in this app.
- No chat history is saved. Messages only remain in the open browser tab; refreshing clears them.
- Dark, responsive interface.
- Gemini API calls happen on the Python backend. The API key is not sent to the browser.
- Google Search grounding and source links when Gemini returns grounding metadata.

## Requirements
- Windows, macOS or Linux
- Python 3.10 or newer
- A Gemini API key. Create one in [Google AI Studio](https://aistudio.google.com/apikey).
- Internet connection

## Windows setup
1. Extract the ZIP folder.
2. Open the extracted `gemini_web_chatbot` folder.
3. In File Explorer, click the address bar, type `cmd`, and press Enter.
4. Create a virtual environment:

   ```bat
   py -m venv .venv
   ```

5. Activate it:

   ```bat
   .venv\Scripts\activate
   ```

6. Install dependencies:

   ```bat
   pip install -r requirements.txt
   ```

7. Copy `.env.example` and rename the copy to `.env`.
8. Open `.env` in Notepad and replace the placeholder with your Gemini API key.
9. Start the app:

   ```bat
   py app.py
   ```

10. Open http://127.0.0.1:5000 in your browser.

## Stop the app
Go to the terminal window and press `Ctrl + C`.

## Notes
- The app does not include a search-history feature, login, database or analytics.
- The app uses Google's built-in Search grounding. Search access, model availability, API quotas and pricing depend on your Google AI Studio/API account and Google's current terms. Free-tier availability and limits can change.
- Grounding sources are shown when the API returns source metadata. Not every answer necessarily has sources.
- Keep `.env` private. Never upload it to GitHub or share your API key. If a key is exposed, revoke it and create a new one.
- This is a learning/demo project, not a production-hardened public service. Do not expose the local Flask server directly to the internet.
