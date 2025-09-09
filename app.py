from flask import Flask, render_template, request, redirect, url_for
import string
import random
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('CREATE TABLE IF NOT EXISTS urls (id INTEGER PRIMARY KEY AUTOINCREMENT, original_url TEXT NOT NULL, short_id TEXT NOT NULL UNIQUE)')
    conn.commit()
    conn.close()

init_db()

def generate_short_id(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for i in range(length))

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        original_url = request.form['url']
        if not original_url:
            return render_template('index.html', error="URL cannot be empty.")

        conn = get_db_connection()

        # Check if URL already exists
        existing_url = conn.execute('SELECT short_id FROM urls WHERE original_url = ?', (original_url,)).fetchone()
        if existing_url:
            short_url = request.host_url + 'upgradojha' + existing_url['short_id']
            conn.close()
            return render_template('index.html', short_url=short_url)

        # If not, create a new short URL
        while True:
            short_id = generate_short_id()
            # Check for collisions
            if conn.execute('SELECT id FROM urls WHERE short_id = ?', (short_id,)).fetchone() is None:
                break

        conn.execute('INSERT INTO urls (original_url, short_id) VALUES (?, ?)', (original_url, short_id))
        conn.commit()
        conn.close()

        short_url = request.host_url + 'upgradojha' + short_id
        return render_template('index.html', short_url=short_url)

    return render_template('index.html')

@app.route('/upgradojha<short_id>')
def redirect_to_url(short_id):
    conn = get_db_connection()
    url_data = conn.execute('SELECT original_url FROM urls WHERE short_id = ?', (short_id,)).fetchone()
    conn.close()

    if url_data:
        return redirect(url_data['original_url'])
    else:
        return 'URL not found', 404

if __name__ == '__main__':
    app.run(debug=True)
