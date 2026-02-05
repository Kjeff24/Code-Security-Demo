from flask import Flask, request, render_template_string, redirect, send_file
import sqlite3
import os
import subprocess

app = Flask(__name__)

# Hardcoded Credentials
AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
DB_PASSWORD = "admin123"
API_KEY = "sk-1234567890abcdef"

# Weak Authentication
USERS = {
    "admin": "admin",
    "user": "password"
}

def get_db():
    conn = sqlite3.connect('vulnerable.db')
    return conn

@app.route('/')
def index():
    return render_template_string('''
        <h1>Vulnerable Security Training App</h1>
        <ul>
            <li><a href="/login">Login (Weak Auth)</a></li>
            <li><a href="/search">Search (SQL Injection)</a></li>
            <li><a href="/comment">Comment (XSS)</a></li>
            <li><a href="/user">User Profile (IDOR)</a></li>
            <li><a href="/ping">Ping (Command Injection)</a></li>
            <li><a href="/upload">File Upload</a></li>
            <li><a href="/redirect">Redirect</a></li>
            <li><a href="/config">Config (Info Disclosure)</a></li>
        </ul>
    ''')

# SQL Injection - FIXED
@app.route('/search')
def search():
    query = request.args.get('q', '')
    if query:
        conn = get_db()
        cursor = conn.cursor()
        sql = "SELECT * FROM users WHERE username LIKE ?"
        cursor.execute(sql, (f'%{query}%',))
        results = cursor.fetchall()
        conn.close()
        return render_template_string(f'<h2>Results:</h2><pre>{results}</pre>')
    return '<form><input name="q"><button>Search</button></form>'

# XSS
@app.route('/comment', methods=['GET', 'POST'])
def comment():
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        return render_template_string(f'<h2>Your comment:</h2><div>{comment}</div>')
    return '<form method="post"><textarea name="comment"></textarea><button>Submit</button></form>'

# IDOR
@app.route('/user')
def user_profile():
    user_id = request.args.get('id', '1')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
    user = cursor.fetchone()
    conn.close()
    return render_template_string(f'<h2>User Profile:</h2><pre>{user}</pre>')

# Command Injection
@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    if host:
        result = subprocess.check_output(f'ping -c 1 {host}', shell=True)
        return render_template_string(f'<pre>{result.decode()}</pre>')
    return '<form><input name="host" placeholder="hostname"><button>Ping</button></form>'

# Weak Authentication & Plaintext Password Storage
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in USERS and USERS[username] == password:
            return f'Welcome {username}! Session: {username}_{password}'
        return 'Invalid credentials'
    return '<form method="post"><input name="username"><input name="password" type="password"><button>Login</button></form>'

# Insecure File Upload
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['file']
        filename = file.filename
        file.save(f'/tmp/{filename}')
        return f'File uploaded: {filename}'
    return '<form method="post" enctype="multipart/form-data"><input type="file" name="file"><button>Upload</button></form>'

# Unvalidated Redirect
@app.route('/redirect')
def redirect_page():
    url = request.args.get('url', '/')
    return redirect(url)

# Information Disclosure
@app.route('/config')
def config():
    return render_template_string(f'''
        <h2>Configuration</h2>
        <pre>
        AWS_ACCESS_KEY: {AWS_ACCESS_KEY}
        AWS_SECRET_KEY: {AWS_SECRET_KEY}
        DB_PASSWORD: {DB_PASSWORD}
        API_KEY: {API_KEY}
        </pre>
    ''')

if __name__ == '__main__':
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT)''')
    cursor.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123', 'admin@example.com')")
    cursor.execute("INSERT OR IGNORE INTO users VALUES (2, 'user', 'password', 'user@example.com')")
    conn.commit()
    conn.close()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
