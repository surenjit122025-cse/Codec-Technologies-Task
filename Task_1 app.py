# ==============================
# AI POWERED CHATBOT PROJECT
# Internship Project - Codec Technology
# ==============================

import sqlite3
import nltk
from nltk.tokenize import word_tokenize
from flask import Flask, request, jsonify, render_template_string

# ------------------------------
# Download NLTK Data (Safe)
# ------------------------------
nltk.download('punkt')
nltk.download('punkt_tab')

# ------------------------------
# Initialize Flask App
# ------------------------------
app = Flask(__name__)

# ------------------------------
# FAQ Data
# ------------------------------
FAQ_DATA = {
    "hi": "Hello! How can I help you today?",
    "hello": "Hi there! How may I assist you?",
    "hours": "Our working hours are 9 AM to 6 PM, Monday to Friday.",
    "contact": "You can contact us at support@codec.com",
    "services": "We provide software development and IT training services.",
    "bye": "Thank you for chatting with us. Have a great day 😊"
}

# ------------------------------
# Database Setup
# ------------------------------
def init_db():
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            bot_response TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_chat(user_msg, bot_msg):
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_logs (user_message, bot_response) VALUES (?, ?)",
        (user_msg, bot_msg)
    )
    conn.commit()
    conn.close()

init_db()

# ------------------------------
# Chatbot Logic (ERROR FREE)
# ------------------------------
def chatbot_response(user_input):
    tokens = word_tokenize(user_input.lower())

    for key in FAQ_DATA:
        if key in tokens:
            return FAQ_DATA[key]

    return "Thank you for your query. Our support team will contact you soon."

# ------------------------------
# Web UI
# ------------------------------
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Chatbot</title>
    <style>
        body {
            font-family: Arial;
            background: #f4f4f4;
            text-align: center;
            padding: 30px;
        }
        #chatbox {
            width: 50%;
            margin: auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
        }
        input {
            width: 80%;
            padding: 10px;
        }
        button {
            padding: 10px 15px;
            background: #007BFF;
            color: white;
            border: none;
            cursor: pointer;
        }
        #response {
            margin-top: 20px;
            font-weight: bold;
        }
    </style>
</head>
<body>

<div id="chatbox">
    <h2>🤖 AI Customer Support Chatbot</h2>
    <input id="message" placeholder="Type your message here">
    <button onclick="sendMessage()">Send</button>
    <div id="response"></div>
</div>

<script>
function sendMessage() {
    let msg = document.getElementById("message").value;
    fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: msg})
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("response").innerText =
            "Bot: " + data.response;
    });
}
</script>

</body>
</html>
"""

# ------------------------------
# Routes
# ------------------------------
@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]
    bot_reply = chatbot_response(user_message)
    save_chat(user_message, bot_reply)
    return jsonify({"response": bot_reply})

# ------------------------------
# Run Server
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True)
