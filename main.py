
from flask import Flask, render_template, request, jsonify
import json
import base64
import urllib.request

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    photo = request.files.get("photo")

    if photo is None or photo.filename == "":
        return jsonify({"error": "Сначала выбери фотографию!"}), 400

    try:
        image_data = base64.b64encode(
            photo.read()
        ).decode("utf-8")

        request_data = {
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Прочитай условие задачи на изображении. "
                        "Реши её на языке Free Pascal. "
                        "Сначала покажи полный код программы "
                        "в блоке ```pascal. "
                        "Все переменные объявляй до begin. "
                        "Используй правильный синтаксис Free Pascal. "
                        "Затем дай краткое пошаговое объяснение "
                        "на русском языке. "
                        "Если текст на изображении неразборчив, "
                        "сообщи об этом."
                    ),
                    "images": [image_data]
                }
            ],
            "think": False,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 1000
            }
        }

        ollama_request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(request_data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(
            ollama_request,
            timeout=180
        ) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result["message"]["content"]

        return jsonify({"answer": answer})

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    print("PascalAi запущен!")
    app.run(host="127.0.0.1", port=5000, debug=True)
