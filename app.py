import os
from flask import Flask, request, send_from_directory, render_template, redirect, url_for, session, abort
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLS_FOLDER = os.path.join(BASE_DIR, 'tools')
KEY_FILE = os.path.join(BASE_DIR, 'adjwajdwajwa.txt')
SECRET_KEY_FILE = os.path.join(BASE_DIR, 'secret_key.key')

app = Flask(__name__, static_folder='static', template_folder='templates')


def load_or_create_secret_key(filename: str = SECRET_KEY_FILE) -> bytes:
    if os.path.exists(filename):
        with open(filename, 'rb') as f:
            key = f.read()
    else:
        key = os.urandom(32)
        with open(filename, 'wb') as f:
            f.write(key)
    return key


app.secret_key = load_or_create_secret_key()
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'


def ensure_folders_and_files() -> None:
    os.makedirs(TOOLS_FOLDER, exist_ok=True)
    if not os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'w') as f:
            f.write('ENIGMA-EXAMPLE-KEY-12345\n')
    # Create a sample tool file if folder is empty
    if not any(os.scandir(TOOLS_FOLDER)):
        example_path = os.path.join(TOOLS_FOLDER, 'example.txt')
        with open(example_path, 'w') as f:
            f.write('This is a sample tool file. Replace with your own files.')


def load_keys() -> set:
    ensure_folders_and_files()
    with open(KEY_FILE, 'r') as f:
        keys = [line.strip() for line in f if line.strip()]
    return set(keys)


valid_keys = load_keys()


def login_required(view_func):
    def wrapper(*args, **kwargs):
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        return view_func(*args, **kwargs)
    wrapper.__name__ = view_func.__name__  # preserve function name for Flask
    return wrapper


@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        key = request.form.get('key', '').strip()
        if key in valid_keys:
            session['authenticated'] = True
            return redirect(url_for('list_tools'))
        else:
            error = 'Key tidak valid!'
    return render_template('login.html', error=error)


@app.route('/tools')
@login_required
def list_tools():
    try:
        files = [entry.name for entry in os.scandir(TOOLS_FOLDER) if entry.is_file()]
        files.sort()
    except FileNotFoundError:
        files = []
    return render_template('list.html', files=files)


@app.route('/download/<path:filename>')
@login_required
def download_file(filename: str):
    # Prevent path traversal
    if '/' in filename or '\\' in filename:
        abort(400)
    safe_name = secure_filename(filename)
    file_path = os.path.join(TOOLS_FOLDER, safe_name)
    if not (os.path.isfile(file_path) and os.path.commonpath([TOOLS_FOLDER, os.path.abspath(file_path)]) == os.path.abspath(TOOLS_FOLDER)):
        abort(404)
    return send_from_directory(TOOLS_FOLDER, safe_name, as_attachment=True)


@app.route('/logout')
@login_required
def logout():
    session.pop('authenticated', None)
    return redirect(url_for('login'))


if __name__ == '__main__':
    # Ensure structure exists before running
    ensure_folders_and_files()
    app.run(host='0.0.0.0', port=2519, debug=True)