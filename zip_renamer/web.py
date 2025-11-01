"""Flask application factory for the ZIP processing service."""
from __future__ import annotations

import io
import os
from flask import Flask, Response, flash, redirect, render_template_string, request, send_file, url_for

from .processing import process_zip_archive


UPLOAD_FORM_TEMPLATE = """
<!doctype html>
<html lang="ru">
<head>
    <meta charset="utf-8" />
    <title>ZIP Rename Utility</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 2rem; }
        form { display: flex; flex-direction: column; gap: 1rem; max-width: 400px; }
        input[type="file"] { padding: 0.5rem; }
        button { padding: 0.5rem 1rem; cursor: pointer; }
        .flash { color: red; }
    </style>
</head>
<body>
    <h1>Переименование файлов в ZIP</h1>
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <ul class="flash">
          {% for message in messages %}
            <li>{{ message }}</li>
          {% endfor %}
        </ul>
      {% endif %}
    {% endwith %}
    <form action="{{ url_for('upload') }}" method="post" enctype="multipart/form-data">
        <label for="zip_file">Выберите ZIP файл:</label>
        <input id="zip_file" name="zip_file" type="file" accept=".zip" required>
        <button type="submit">Загрузить и обработать</button>
    </form>
</body>
</html>
"""


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("APP_SECRET_KEY", "unsafe-development-key")

    @app.get("/")
    def index() -> str:
        return render_template_string(UPLOAD_FORM_TEMPLATE)

    @app.post("/upload")
    def upload() -> Response:
        file_storage = request.files.get("zip_file")
        if file_storage is None or file_storage.filename == "":
            flash("Не выбран файл для загрузки")
            return redirect(url_for("index"))

        try:
            processed_zip = process_zip_archive(file_storage.stream)
        except ValueError as exc:
            flash(str(exc))
            return redirect(url_for("index"))

        return send_file(
            io.BytesIO(processed_zip),
            mimetype="application/zip",
            as_attachment=True,
            download_name="result.zip",
        )

    return app
