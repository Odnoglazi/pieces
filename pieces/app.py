import os
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True) or {}
    base_url = (data.get('base_url') or '').rstrip('/')
    api_key  = data.get('api_key') or ''
    payload  = data.get('payload') or {}

    if not base_url or not api_key:
        return jsonify({'error': 'Не указан base_url или api_key'}), 400

    url = f'{base_url}/chat/completions'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    if 'openrouter.ai' in base_url:
        headers['HTTP-Referer'] = 'http://localhost:5000'
        headers['X-Title'] = 'Pieces'

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
    except Exception as e:
        return jsonify({'error': f'Ошибка соединения: {str(e)}'}), 502

    try:
        body = resp.json()
    except ValueError:
        return jsonify({'error': f'Некорректный ответ API: {resp.text[:500]}'}), 502

    return jsonify(body), resp.status_code

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)