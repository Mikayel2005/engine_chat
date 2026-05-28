from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_FILE = 'chat_history.db'


def init_db():
    """Создание таблицы сообщений в БД SQLite"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                recipient TEXT NOT NULL,
                text TEXT NOT NULL
            )
        ''')
        conn.commit()
    print("[БД] База данных успешно инициализирована.")


# Инициализируем базу данных при старте программы
init_db()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/send_message', methods=['POST'])
def send_message():
    """Прием сообщения от клиента или админа"""
    try:
        data = request.json
        sender = data.get('sender', '').strip()
        recipient = data.get('recipient', '').strip()
        text = data.get('text', '').strip()

        if text and sender and recipient:
            with sqlite3.connect(DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute('INSERT INTO messages (sender, recipient, text) VALUES (?, ?, ?)',
                               (sender, recipient, text))
                conn.commit()
            print(f"[Сообщение] {sender} -> {recipient}: {text}")
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "Заполните все поля"}), 400
    except Exception as e:
        print(f"[Ошибка] Ошибка при отправке сообщения: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/get_admin_chats')
def get_admin_chats():
    """Отдает список всех уникальных пользователей, которые писали админу или которым писал админ"""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            # Находим всех, кто писал Админу или кому писал Админ
            cursor.execute('''
                SELECT DISTINCT sender FROM messages WHERE sender != 'Admin'
                UNION
                SELECT DISTINCT recipient FROM messages WHERE recipient != 'Admin'
            ''')
            rows = cursor.fetchall()
            users = [row[0] for row in rows]
        return jsonify(users)
    except Exception as e:
        print(f"[Ошибка] Не удалось получить список чатов: {e}")
        return jsonify([]), 500


@app.route('/get_messages')
def get_messages():
    """Запрос истории сообщений между конкретной парой людей"""
    try:
        sender = request.args.get('sender', '').strip()
        recipient = request.args.get('recipient', '').strip()

        if not sender or not recipient:
            return jsonify([])

        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT sender, text FROM messages 
                WHERE (sender = ? AND recipient = ?) OR (sender = ? AND recipient = ?)
                ORDER BY id ASC
            ''', (sender, recipient, recipient, sender))
            rows = cursor.fetchall()

            # ИСПРАВЛЕНО: Четко разбираем кортеж row на row[0] (отправитель) и row[1] (текст)
            history = [{"sender": row[0], "text": row[1]} for row in rows]
        return jsonify(history)
    except Exception as e:
        print(f"[Ошибка] Не удалось загрузить историю сообщений: {e}")
        return jsonify([]), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)







