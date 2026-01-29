

from flask import Flask, request, jsonify
import psycopg2
import bcrypt
import jwt
import datetime
from config import *



app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY

# -------------------- DATABASE CONNECTION --------------------
def get_db_connection():
    return psycopg2.connect(
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

# -------------------- USER REGISTRATION --------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json(force=True)

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    hashed_password = bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password)
        )
        conn.commit()
        return jsonify({"message": "User registered successfully"}), 201

    except psycopg2.Error:
        conn.rollback()
        return jsonify({"error": "User already exists"}), 400

    finally:
        cur.close()
        conn.close()

# -------------------- USER LOGIN --------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json(force=True)

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, password FROM users WHERE email = %s", (email,))
    user = cur.fetchone()

    cur.close()
    conn.close()

    if not user:
        return jsonify({"error": "Invalid email or password"}), 401

    user_id, stored_password = user

    if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
        token = jwt.encode(
            {
                "user_id": user_id,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            },
            app.config['SECRET_KEY'],
            algorithm="HS256"
        )

        return jsonify({"token": token})

    return jsonify({"error": "Invalid email or password"}), 401

# -------------------- PROTECTED DASHBOARD --------------------
@app.route('/dashboard', methods=['GET'])
def dashboard():
    auth_header = request.headers.get('Authorization')

    if not auth_header:
        return jsonify({"error": "Authorization token missing"}), 403

    try:
        token = auth_header.split(" ")[1]   # Bearer <token>
        jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        return jsonify({"message": "Welcome to Codec Technology Secure Dashboard"})

    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token expired"}), 401

    except Exception:
        return jsonify({"error": "Invalid token"}), 401

# -------------------- LOGOUT --------------------
@app.route('/logout', methods=['POST'])
def logout():
    return jsonify({"message": "Logout successful. Delete token from client side"})

# -------------------- RUN APPLICATION --------------------

@app.route('/')
def home():
    return """
    <h2>Secure Authentication System</h2>
    <p>Internship Project – Codec Technology</p>
    <p>Use Postman or Curl to test APIs.</p>
    """


if __name__ == '__main__':
    app.run(debug=True)
