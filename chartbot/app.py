
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
import os

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

os.makedirs("static", exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()
        question = data["question"]

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=question,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            )
        )

        answer = ""
        image_url = None

        for part in response.parts:
            if part.text:
                answer += part.text

            elif part.inline_data:
                image = part.as_image()
                image.save("static/generated.png")
                image_url = "/static/generated.png"

        return jsonify({
            "answer": answer,
            "image": image_url
        })

    except Exception as e:
        return jsonify({"answer": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
