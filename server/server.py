from flask import Flask, request, redirect, render_template, send_from_directory
from pathlib import Path
import uuid
from generate_pmc_files import generate_pmc_file
from run_procmon_scan import run_procmon_scan
import re

app = Flask(__name__)

# Configure the upload folder and allowed file extensions
UPLOAD_FOLDER = Path('uploads')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folder exists
UPLOAD_FOLDER.mkdir(exist_ok=True)

def run_procmon(file_path):
    generate_pmc_file(file_path)
    return run_procmon_scan(file_path)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    id = request.args.get('uuid')
    if id:
        id = uuid.UUID(id)
    else:
        id = uuid.uuid4()

    file_dir = UPLOAD_FOLDER / str(id)
    file_dir.mkdir(exist_ok=True)
    binary = None
    for k, v in request.files.items():
        file = v
        if file.filename.endswith('.exe'):
            binary = file.filename
        file_path = file_dir / file.filename
        file.save(file_path)

    binary = request.args.get('binary',binary)
    assert re.match(r'[A-Za-z0-9\._-]+\.exe', binary)
    binary_path = file_dir / binary
    output_logfile = file_dir / "output.txt"
    # Remove logfile before running procmon
    output_logfile.unlink(missing_ok=True)
    run_procmon(binary_path)
    return [str(x).replace('\\','/') for x in file_dir.iterdir()]


@app.route('/uploads/<path:path>')
def serve_uploads(path):
    return send_from_directory(UPLOAD_FOLDER, path)

if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0")
