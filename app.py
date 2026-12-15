import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024

API_KEY = os.getenv('GEMINI_API_KEY', '').strip()
MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash').strip()

@app.get('/')
def index():
    return render_template('index.html')

@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True) or {}
    question = (data.get('message') or '').strip()
    if not question:
        return jsonify({'error': 'Please enter a question.'}), 400
    if len(question) > 8000:
        return jsonify({'error': 'Your question is too long. Please keep it under 8,000 characters.'}), 400
    if not API_KEY:
        return jsonify({'error': 'Gemini API key is missing. Add it to the .env file and restart the app.'}), 500

    try:
        client = genai.Client(api_key=API_KEY)
        response = client.models.generate_content(
            model=MODEL,
            contents=question,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                system_instruction=(
                    'You are a helpful web research assistant. Answer the user clearly and accurately. '
                    'Use Google Search grounding when useful, especially for current or factual questions. '
                    'If sources are available, make claims traceable to them. If information is uncertain, say so. '
                    'Do not pretend you searched if no search was performed.'
                ),
            ),
        )
        answer = response.text or 'I could not generate a text response. Please try again.'
        sources = []
        seen = set()
        try:
            candidate = response.candidates[0]
            metadata = getattr(candidate, 'grounding_metadata', None)
            chunks = getattr(metadata, 'grounding_chunks', None) if metadata else None
            for chunk in chunks or []:
                web = getattr(chunk, 'web', None)
                if not web:
                    continue
                uri = getattr(web, 'uri', None)
                title = getattr(web, 'title', None) or uri
                if uri and uri not in seen:
                    seen.add(uri)
                    sources.append({'title': title, 'url': uri})
        except (AttributeError, IndexError, TypeError):
            pass
        return jsonify({'answer': answer, 'sources': sources})
    except Exception as exc:
        # Avoid returning secrets or full internal tracebacks to the browser.
        message = str(exc)
        if 'API_KEY_INVALID' in message or 'invalid api key' in message.lower():
            message = 'The Gemini API key appears to be invalid. Check the key in your .env file.'
        elif 'RESOURCE_EXHAUSTED' in message or 'quota' in message.lower():
            message = 'The API quota or rate limit has been reached. Check your Gemini API usage and limits.'
        else:
            message = 'The request failed. Check your internet connection, API key, model setting and Gemini API availability.'
        app.logger.exception('Gemini request failed')
        return jsonify({'error': message}), 502

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.getenv('PORT', '5000')), debug=False)
