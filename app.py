import os
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # original file up to 100 MB

ALLOWED = {"mp3", "m4a", "wav", "ogg", "webm", "mp4", "mpeg", "mpga", "flac"}
TRANSCRIBE_MODEL = os.getenv("TRANSCRIBE_MODEL", "gpt-4o-mini-transcribe")
TRANSLATE_MODEL = os.getenv("TRANSLATE_MODEL", "gpt-4.1-mini")

def extract_segment(src: Path, dst: Path, start: float, duration: float):
    # Re-encode the selected interval so it is broadly accepted by the transcription API.
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", str(start), "-i", str(src), "-t", str(duration),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k",
        str(dst)
    ]
    subprocess.run(cmd, check=True, capture_output=True)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/process")
def process():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify(error="La clé API OpenAI n'est pas configurée sur le serveur."), 503

    audio = request.files.get("audio")
    if not audio or not audio.filename:
        return jsonify(error="Choisis un fichier audio."), 400

    filename = secure_filename(audio.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED:
        return jsonify(error="Format non pris en charge. Essaie MP3, M4A, WAV, OGG, WEBM, MP4 ou FLAC."), 400

    try:
        start = max(0.0, float(request.form.get("start", "0")))
        end = float(request.form.get("end", "0"))
        if end <= start:
            return jsonify(error="La fin doit être après le début."), 400
        if end - start > 180:
            return jsonify(error="Découpe un extrait de 3 minutes maximum à la fois."), 400

        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / f"source.{ext}"
            seg = Path(td) / "segment.mp3"
            audio.save(src)

            try:
                extract_segment(src, seg, start, end - start)
            except (subprocess.CalledProcessError, FileNotFoundError):
                return jsonify(error="Impossible de découper ce fichier. Vérifie son format et réessaie."), 400

            client = OpenAI(api_key=api_key)
            with open(seg, "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model=TRANSCRIBE_MODEL,
                    file=f,
                    response_format="text",
                    temperature=0
                )
            english_text = str(transcript).strip()

            if not english_text:
                return jsonify(error="Aucune parole clairement reconnue dans cet extrait.", english="", french=""), 200

            # Translation is kept separate from the source transcript. It must not add missing content.
            response = client.responses.create(
                model=TRANSLATE_MODEL,
                instructions=(
                    "You are a literal English-to-French translator. Translate only the supplied transcript. "
                    "Do not add, infer, repair, or invent words or facts. Preserve meaning, repetitions, "
                    "unfinished phrases, and uncertainty markers. If a phrase is unclear in the source, "
                    "keep it marked as unclear; do not guess. Return only the French translation."
                ),
                input=english_text
            )
            french_text = response.output_text.strip()
            return jsonify(english=english_text, french=french_text, start=start, end=end)

    except ValueError:
        return jsonify(error="Les temps de début et de fin doivent être des nombres de secondes."), 400
    except Exception:
        return jsonify(error="Le traitement a échoué. Vérifie ta connexion, le crédit API et réessaie avec un extrait plus court."), 500

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Le fichier dépasse 100 Mo."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
