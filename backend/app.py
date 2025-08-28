# app.py
import os
import sys


# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import sqlite3
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from chains.motivation_graph import build_motivation_graph

load_dotenv()

app = Flask(__name__)

# Setup DB (SQLite for now)
DB_FILE = "motivation.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mood TEXT,
            goal TEXT,
            quote TEXT,
            plan TEXT,
            tip TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

graph = build_motivation_graph()

@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    mood = data.get("mood")
    goal = data.get("goal")

    if not mood or not goal:
        return jsonify({"error": "mood and goal are required"}), 400

    # Run LangGraph workflow
    final_state = graph.invoke({"mood": mood, "goal": goal})

    # Save to DB
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO entries (mood, goal, quote, plan, tip)
        VALUES (?, ?, ?, ?, ?)
    ''', (mood, goal, final_state["quote"], final_state["plan"], final_state["tip"]))
    conn.commit()
    conn.close()

    return jsonify(final_state)

@app.route("/history", methods=["GET"])
def history():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, mood, goal, quote, plan, tip, created_at FROM entries ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    history = [
        {
            "id": r[0],
            "mood": r[1],
            "goal": r[2],
            "quote": r[3],
            "plan": r[4],
            "tip": r[5],
            "created_at": r[6]
        }
        for r in rows
    ]
    return jsonify(history)

if __name__ == "__main__":
    # Example: Run on localhost, port 9000
    app.run(debug=True, host="127.0.0.1", port=9000)
