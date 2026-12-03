
import csv
import io
import json
import re
import os
import uuid

from datetime import datetime, timezone
from pathlib import Path

from flask import request, current_app
from flask_restx import Namespace, Resource, reqparse
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from services.mongodb_service import files_collection


upload_ns = Namespace(
    "Upload",
    description="Importation de fichiers CSV, JSON et TXT"
)

upload_parser = reqparse.RequestParser()
upload_parser.add_argument(
    "file",
    type=FileStorage,
    location="files",
    required=True,
    help="Fichier CSV, JSON ou TXT"
)

MAX_FILE_SIZE = 100 * 1024 * 1024

CSV_COLUMNS = [
    "event_id",
    "event_type",
    "order_id",
    "user_id",
    "product_id",
    "payment_method",
    "amount",
    "status",
    "timestamp",
    "service",
    "level",
    "message"
]

TXT_PATTERN = re.compile(
    r"^\S+\s+(TRACE|DEBUG|INFO|WARN|ERROR|FATAL)"
    r"\s+\S+\s+-\s+.+$"
)


def validate_file(content, extension):
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, "Le fichier doit être encodé en UTF-8"

    lines = [line for line in text.splitlines() if line.strip()]

    if not lines:
        return None, "Le fichier est vide"

    preview = []

    if extension == ".csv":
        reader = csv.reader(io.StringIO(text))
        rows = list(reader)

        if not rows or rows[0] != CSV_COLUMNS:
            return None, "Les colonnes CSV ne correspondent pas au pipeline"

        if len(rows) < 2:
            return None, "Le CSV ne contient aucune donnée"

        for row in rows[1:]:
            if len(row) != len(CSV_COLUMNS):
                return None, "Une ligne CSV possède un nombre incorrect de colonnes"

        preview = [
            dict(zip(CSV_COLUMNS, row))
            for row in rows[1:11]
        ]

    elif extension == ".json":
        for index, line in enumerate(lines):
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                return None, f"JSON invalide à la ligne {index + 1}"

            if not isinstance(obj, dict):
                return None, f"La ligne {index + 1} doit contenir un objet JSON"

            if index < 10:
                preview.append(obj)

    elif extension == ".txt":
        for index, line in enumerate(lines):
            if not TXT_PATTERN.match(line):
                return None, f"Format TXT invalide à la ligne {index + 1}"

            if index < 10:
                preview.append(line)

    return preview, None


@upload_ns.route("")
class FileUpload(Resource):

    @upload_ns.doc("upload_file")
    @upload_ns.expect(upload_parser)
    def post(self):
        args = upload_parser.parse_args()
        uploaded_file = args["file"]

        original_name = secure_filename(uploaded_file.filename or "")

        if not original_name:
            return {"error": "Nom de fichier invalide"}, 400

        extension = Path(original_name).suffix.lower()

        if extension not in [".csv", ".json", ".txt"]:
            return {
                "error": "Formats acceptés : CSV, JSON et TXT"
            }, 400

        content = uploaded_file.read()

        if not content:
            return {"error": "Le fichier est vide"}, 400

        if len(content) > MAX_FILE_SIZE:
            return {"error": "Taille maximale autorisée : 100 MB"}, 413

        preview, error = validate_file(content, extension)

        if error:
            return {"error": error}, 400

        project_root = Path(__file__).resolve().parents[2]
        upload_directory = project_root / "data" / "logs"
        upload_directory.mkdir(parents=True, exist_ok=True)

        stored_name = f"{uuid.uuid4().hex}_{original_name}"

        final_path = upload_directory / stored_name
        temporary_path = upload_directory / f"{stored_name}.part"

        try:
            with open(temporary_path, "wb") as file:
                file.write(content)

            os.replace(temporary_path, final_path)

            uploaded_at = datetime.now(timezone.utc)

            metadata = {
                "original_name": original_name,
                "stored_name": stored_name,
                "extension": extension,
                "size_bytes": len(content),
                "uploaded_at": uploaded_at,
                "status": "uploaded"
            }

            result = files_collection.insert_one(metadata)

            return {
                "message": "Fichier importé avec succès",
                "file_id": str(result.inserted_id),
                "filename": original_name,
                "stored_name": stored_name,
                "size_bytes": len(content),
                "preview": preview
            }, 201

        except Exception:
            if temporary_path.exists():
                temporary_path.unlink()

            current_app.logger.exception("Erreur pendant l'upload")
            return {
                "error": "Impossible d'enregistrer le fichier ou ses métadonnées"
            }, 500
