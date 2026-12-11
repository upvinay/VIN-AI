import os
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / '.env', override=True)
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32768
KB = (BASE / 'knowledge_base.json').read_text(encoding='utf-8')
PROMPT = (BASE / 'system_prompt.txt').read_text(encoding='utf-8')

@app.get('/')
def home():
    return render_template('index.html')

@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='Invalid request.'), 400
    question = data.get('message')
    if not isinstance(question, str) or not question.strip() or len(question) > 2000:
        return jsonify(error='Enter a question of 1–2000 characters.'), 400
    language = data.get('language', 'auto')
    if language not in ('auto', 'en', 'hi', 'hinglish'):
        language = 'auto'
    key = os.getenv('GEMINI_API_KEY', '')
    if not key or key == 'your_api_key_here':
        return jsonify(error='Set GEMINI_API_KEY in the .env file and restart Flask.'), 503
    try:
        client = genai.Client(api_key=key)
        model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
        # Classify and answer in one structured request; enforce rejection on server.
        result = client.models.generate_content(
            model=model,
            contents=json.dumps({'question': question, 'language_preference': language}, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=PROMPT + '\nKnowledge base:\n' + KB + '\nClassify the question as in_scope, out_of_scope, or unknown (related but unsupported). Greetings and clarifications are in_scope. Return JSON with status, language (en, hi, hinglish), and answer. Do not answer unrelated questions.',
                response_mime_type='application/json',
                response_schema={'type':'OBJECT','properties':{'status':{'type':'STRING','enum':['in_scope','out_of_scope','unknown']},'language':{'type':'STRING','enum':['en','hi','hinglish']},'answer':{'type':'STRING'}},'required':['status','language','answer']},
                temperature=0.2,
                max_output_tokens=4096,
            ))
        parsed = json.loads(result.text)
        lang = parsed['language']
        if lang not in ('en','hi','hinglish'):
            raise ValueError('Invalid language')
        status = parsed['status']
        if status == 'out_of_scope':
            answer = {'en':'Sorry, I can only help with questions about ONLINE EXAMINATION SYSTEM. Is there anything about the app I can help you with?', 'hi':'माफ़ कीजिए, मैं सिर्फ ONLINE EXAMINATION SYSTEM से जुड़े सवालों में मदद कर सकता हूँ। क्या आप ऐप के बारे में कुछ पूछना चाहेंगे?', 'hinglish':'Maaf kijiye, main sirf ONLINE EXAMINATION SYSTEM se jude sawalon mein madad kar sakta hoon. Kya aap app ke baare mein kuch poochna chahenge?'}[lang]
        elif status == 'unknown':
            answer = {'en':'I do not have this information yet. Please contact your institution administrator.', 'hi':'यह जानकारी अभी उपलब्ध नहीं है। कृपया अपने संस्थान के Administrator से संपर्क करें।', 'hinglish':'Iski jaankari abhi available nahi hai. Kripya apne institution ke Administrator se sampark karein.'}[lang]
        elif status == 'in_scope' and isinstance(parsed['answer'], str) and parsed['answer'].strip():
            answer = parsed['answer']
        else:
            raise ValueError('Invalid response')
        code = {'out_of_scope': 'OUT_OF_SCOPE', 'unknown': 'INFORMATION_NOT_AVAILABLE'}.get(status, 'OK')
        if code != 'OK':
            answer = code + ': ' + answer
        return jsonify(answer=answer, language=lang, code=code)
    except Exception as exc:
        app.logger.warning('Gemini request failed: %s', type(exc).__name__)
        return jsonify(error='Gemini request failed. Check API key, model availability, quota and internet connection.'), 502

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
