import re
from flask import Flask, render_template, request, jsonify
from logic import get_lemma, get_rhymes, split_word_syllables, scan_verse

pt_capo = Flask(__name__)

@pt_capo.route('/')
def index():
    return render_template('index.html')

@pt_capo.route('/api/rhymer', methods=['POST'])
def find_rhymes():
    data = request.get_json(silent=True) or {}
    form = str(data.get('form', '')).strip().lower()
    cgram = str(data.get('cgram', '')).strip().lower()

    if len(form) < 2 and not cgram:
        return jsonify({'rhymes': []})

    return jsonify({'rhymes': get_rhymes(form, cgram)})

@pt_capo.route('/api/syllables', methods=['POST'])
def syllable_splitter():
    data = request.get_json(silent=True) or {}
    text = str(data.get('word', '')).strip().lower()

    if not text or ' ' in text or len(text) > 50:
        return jsonify({'error': 'A palavra deve ter entre 1 e 50 caracteres, sem espaços.'}), 400
    if re.search(r"[^a-zA-ZáéíóúâêîôûãõàèüäëïöçÁÉÍÓÚÂÊÎÔÛÃÕÀÈÜÄËÏÖÇ-]", text):
        return jsonify({'error': 'Apenas letras, acentos e hífenes são permitidos.'}), 400

    return jsonify({'syllables': split_word_syllables(text)})

@pt_capo.route('/api/scansion', methods=['POST'])
def verse_scansion():
    data = request.get_json(silent=True) or {}
    verse = str(data.get('verse', '')).strip()
    if not verse or len(verse) > 200:
        return jsonify({'error': 'O verso deve ter entre 1 e 200 caracteres.'}), 400
    return jsonify(scan_verse(verse))

@pt_capo.route('/api/lemma', methods=['POST'])
def search_lemma():
    data = request.get_json(silent=True) or {}
    form = str(data.get('form', '')).strip().lower()
    if not form:
        return jsonify({'found': False})
    
    results = get_lemma(form)
    if results:
        return jsonify({'found': True, 'form': form, 'results': results})
    return jsonify({'found': False, 'form': form})

@pt_capo.route('/sw.js')
def service_worker():
    response = pt_capo.send_static_file('sw.js')
    response.headers['Content-Type'] = 'application/javascript'
    response.headers['Service-Worker-Allowed'] = '/'
    return response
