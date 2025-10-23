from flask import Flask, request, render_template, redirect, url_for, send_from_directory
import os, uuid

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store file info: {id: (filename, password)}
file_map = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    password = request.form.get('password')

    if file and password:
        unique_id = str(uuid.uuid4())
        filename = unique_id + "_" + file.filename
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        file_map[unique_id] = (filename, password)

        download_url = request.host_url + 'access/' + unique_id
        return render_template('success.html', download_url=download_url)
    return "Missing file or password", 400

@app.route('/access/<unique_id>', methods=['GET', 'POST'])
def access(unique_id):
    if request.method == 'POST':
        entered_password = request.form.get('password')
        file_info = file_map.get(unique_id)

        if file_info and entered_password == file_info[1]:
            return send_from_directory(UPLOAD_FOLDER, file_info[0], as_attachment=True)
        return "Incorrect password", 403

    return render_template('password.html', file_id=unique_id)

if __name__ == '__main__':
    app.run(debug=True)