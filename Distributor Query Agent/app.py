from flask import Flask, render_template, request, jsonify
from agents.parser_agent import ParserAgent
from agents.classifier_agent import QueryClassifierAgent
from agents.answer_agent import AnswerAgent
import os

# Try to load dotenv if available, but don't fail if it's not installed
try:
    from dotenv import load_dotenv   # 👈 optional import for API key loading
    load_dotenv()
    dotenv_loaded = True
except Exception:
    dotenv_loaded = False

# Read API keys (if present)
openai_key = os.getenv("OPENAI_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

# Optional print — just for confirmation in terminal
if dotenv_loaded:
    print("✅ .env loaded (python-dotenv available)")
if openai_key:
    print("✅ OpenAI API key loaded successfully")
if gemini_key:
    print("✅ Gemini API key loaded successfully")

# ================================
# 💫 Flask App Setup
# ================================
app = Flask(__name__)

parser = ParserAgent()
classifier = QueryClassifierAgent()
answer = AnswerAgent(parser)

UPLOAD_FOLDER = os.path.join(os.getcwd(), "datasets")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================================
# 💫 Preload datasets at startup
# ================================
for fname in os.listdir(UPLOAD_FOLDER):
    if fname.lower().endswith((".xlsx", ".csv")):
        try:
            parser.load_file(os.path.join(UPLOAD_FOLDER, fname))
        except Exception:
            pass  # ignore preload errors

# Standardized user-facing not-found message
NOT_FOUND_MSG = "sorry it's not available"

# ================================
# 💫 Routes
# ================================

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"message": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"message": "No selected file"}), 400

    save_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(save_path)
    result = parser.load_file(save_path)

    # Return structured info for frontend
    key = os.path.basename(save_path).split('.')[0]
    df = parser.get_table(key)
    rows = len(df) if df is not None else 0
    return jsonify({"message": result, "dataset": key, "rows": rows})

@app.route("/datasets", methods=["GET"])
def list_datasets():
    info = []
    for name, df in parser.tables.items():
        info.append({"name": name, "rows": len(df), "columns": list(df.columns)})
    return jsonify({"datasets": info})

@app.route("/preview", methods=["GET"])
def preview_dataset():
    table = request.args.get("table")
    n = int(request.args.get("n", 5))
    if not table:
        return jsonify({"error": "table parameter required"}), 400
    if not parser.has_table(table):
        return jsonify({"error": f"Unknown table: {table}"}), 404
    df = parser.get_table(table)
    preview = df.head(n).fillna("").astype(str).to_dict(orient="records")
    return jsonify({"preview": preview, "rows": len(df), "columns": list(df.columns)})

@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.get_json()
    query = (data.get("query", "") or "").strip()

    # quick guard
    if not query:
        return jsonify({"type": "error", "text": NOT_FOUND_MSG})

    if query.lower() in ["exit", "quit"]:
        return jsonify({"type": "ok", "text": "👋 Bye! Have a great day!"})

    category = classifier.classify(query)
    # If classifier detected a dataset name and we have that table, prefer searching only that table
    table_arg = category if parser.has_table(category) else None
    result = answer.respond(query, category, table_arg)

    # Normalize the result into a predictable object the frontend expects
    # If result already follows our structure, use it. Otherwise convert.
    if isinstance(result, dict):
        if result.get("type") == "ok":
            return jsonify(result)
        else:
            # For any error/negative result show the exact message requested
            return jsonify({"type": "error", "text": NOT_FOUND_MSG})
    else:
        # result might be a plain string
        text = str(result) if result is not None else NOT_FOUND_MSG
        # If it looks like a failure message, map to the requested phrase
        failure_keywords = ["no matches", "no datasets", "not found", "error", "no matches found", "no matches in", "no matches found in"]
        if any(k in text.lower() for k in failure_keywords):
            return jsonify({"type": "error", "text": NOT_FOUND_MSG})
        return jsonify({"type": "ok", "text": text})

# ================================
# 💫 Run Flask app
# ================================
if __name__ == "__main__":
    app.run(debug=True)
