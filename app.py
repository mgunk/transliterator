import sqlite3
import time
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Словарь для транслитерации
TRANSLIT_DICT = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd',
    'е': 'e', 'ё': 'yo', 'ж': 'zh', 'з': 'z', 'и': 'i',
    'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n',
    'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't',
    'у': 'u', 'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch',
    'ш': 'sh', 'щ': 'shch', 'ъ': '', 'ы': 'y', 'ь': '',
    'э': 'e', 'ю': 'yu', 'я': 'ya',
    # Заглавные буквы
    'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D',
    'Е': 'E', 'Ё': 'Yo', 'Ж': 'Zh', 'З': 'Z', 'И': 'I',
    'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M', 'Н': 'N',
    'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T',
    'У': 'U', 'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch',
    'Ш': 'Sh', 'Щ': 'Shch', 'Ъ': '', 'Ы': 'Y', 'Ь': '',
    'Э': 'E', 'Ю': 'Yu', 'Я': 'Ya'
}

def transliterate(text):
    """Функция транслитерации текста"""
    result = []
    for char in text:
        if char in TRANSLIT_DICT:
            result.append(TRANSLIT_DICT[char])
        else:
            result.append(char)
    return ''.join(result)

# Инициализация SQLite
def init_db():
    """Инициализирует базу данных и создаёт таблицу, если её нет"""
    conn = sqlite3.connect('translit_db.db', check_same_thread=False)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original TEXT NOT NULL,
            transliterated TEXT NOT NULL,
            timestamp REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def save_to_db(original, transliterated):
    """Сохраняет пару в базу данных"""
    conn = sqlite3.connect('translit_db.db', check_same_thread=False)
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO translations (original, transliterated, timestamp) VALUES (?, ?, ?)',
        (original, transliterated, time.time())
    )
    conn.commit()
    conn.close()

def get_last_n_records(n):
    """Получает последние N записей из базы"""
    conn = sqlite3.connect('translit_db.db', check_same_thread=False)
    cursor = conn.cursor()

    cursor.execute(
        'SELECT transliterated FROM translations ORDER BY timestamp DESC LIMIT ?',
        (n,)
    )
    records = [row[0] for row in cursor.fetchall()]
    conn.close()
    return records

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/api', methods=['POST'])
def api_translit():
    """API-эндпоинт для транслитерации"""
    try:
        data = request.json
        if not data or 'data' not in data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        original_text = data['data']
        transliterated_text = transliterate(original_text)

        # Сохраняем в базу данных
        save_to_db(original_text, transliterated_text)

        return jsonify({
            'status': 'success',
            'data': transliterated_text
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/history', methods=['GET'])
def history():
    """Эндпоинт для получения истории последних N запросов"""
    try:
        # Получаем параметр n из запроса, по умолчанию 5
        n = request.args.get('n', 5, type=int)
        if n <= 0:
            n = 5

        records = get_last_n_records(n)

        return jsonify({
            'data': records
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    # Инициализируем базу данных при запуске
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)