
from flask import Flask, render_template, request, jsonify
import os
import base64
from google import genai
from google.genai import types

app = Flask(__name__)

client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    photo = request.files.get("photo")

    if photo is None or photo.filename == "":
        return jsonify({"error": "Сначала выбери фотографию!"}), 400

    try:
        image_data = photo.read()

        prompt = (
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
        )

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=[
                types.Part.from_text(text=prompt),
                types.Part.from_bytes(
                    data=image_data,
                    mime_type=photo.mimetype or "image/jpeg"
                )
            ]
        )

        return jsonify({"answer": response.text})

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    print("PascalAi запущен!")
    app.run(host="127.0.0.1", port=5000, debug=True)
