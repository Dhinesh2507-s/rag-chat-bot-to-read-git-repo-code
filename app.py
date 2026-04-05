from flask import Flask, request, jsonify, render_template, Response
import ollama
import os

from repo_explainer.ingestion.github_loader import clone_repo
from repo_explainer.ingestion.file_reader import read_repo_files
from repo_explainer.processing.chunker import chunk_text

app = Flask(__name__)

CURRENT_REPO = None
REPO_DATA = []


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat")
def chat():
    return render_template("chat.html")


@app.route("/set_repo", methods=["POST"])
def set_repo():
    global CURRENT_REPO, REPO_DATA

    data = request.json
    repo_url = data.get("repo")

    if not repo_url:
        return jsonify({"error": "No repository URL provided"}), 400

    try:
        CURRENT_REPO = repo_url
        print(f"Setting up repo: {repo_url}")

        # 🔹 Step 1: Clone repo
        path = clone_repo(repo_url)
        if not path or not os.path.exists(path):
            return jsonify({"error": "Failed to clone repository"}), 500

        # 🔹 Step 2: Read files
        files = read_repo_files(path)
        if not files:
            return jsonify({"error": "No readable code files found in repository"}), 400

        # 🔹 Step 3: Chunk data
        REPO_DATA = []
        for f in files:
            chunks = chunk_text(f["content"])
            for c in chunks:
                REPO_DATA.append({
                    "file": f["file"],
                    "content": c
                })

        print(f"Loaded {len(REPO_DATA)} chunks from {len(files)} files")
        return jsonify({"status": "repo processed", "chunks": len(REPO_DATA)})

    except Exception as e:
        print(f"Error processing repo: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question")

    if not REPO_DATA:
        return jsonify({"answer": "Please set a repository first."}), 400

    context = ""
    sample_size = min(10, len(REPO_DATA))
    for item in REPO_DATA[:sample_size]:
        context += f"--- File: {item['file']} ---\n{item['content']}\n\n"

    prompt = f"""
You are a GitHub repository assistant. 
Your goal is to explain technical details clearly using the context provided below.

Context:
{context}

Question:
{question}

Answer the question based on the provided context. If the answer isn't in the context, say you don't know based on the current files.
"""

    def generate():
        try:
            stream = ollama.chat(
                model='phi3',
                messages=[{"role": "user", "content": prompt}],
                stream=True,
            )
            for chunk in stream:
                content = chunk['message']['content']
                if content:
                    yield content
        except Exception as e:
            yield f"Error: {str(e)}"

    return Response(generate(), mimetype='text/plain')


if __name__ == "__main__":
    app.run(debug=True)