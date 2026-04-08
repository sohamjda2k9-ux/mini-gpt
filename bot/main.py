# app.py
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

def load_book(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return file.read()

def get_answer(book_text, question):
    # Very simple match (you can improve later with NLP)
    sentences = book_text.split('.')
    results = [s for s in sentences if any(q in s.lower() for q in question.lower().split())]
    return results[0] if results else "Sorry, I couldn't find an answer."

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    topic = data.get("topic")
    question = data.get("question")

    file_map = {
        "data": "data_science.txt",
        "psychology": "psychology.txt",
        "english": "english_tutor.txt"
    }

    book_file = file_map.get(topic)
    if not book_file or not os.path.exists(book_file):
        return jsonify({"answer": "Book not found."})

    book_text = load_book(book_file)
    answer = get_answer(book_text, question)
    return jsonify({"answer": answer})

if __name__ == '__main__':
    app.run(debug=True)
