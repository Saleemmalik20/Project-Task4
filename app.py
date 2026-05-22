from flask import Flask, request, jsonify, session, send_from_directory
from flask_bcrypt import Bcrypt
from flask_session import Session
from flask_cors import CORS
import mysql.connector

app = Flask(__name__, static_folder='static')

# Secret Key
app.secret_key = "your_secret_key_here"

# Session Configuration
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"

Session(app)
bcrypt = Bcrypt(app)
CORS(app, supports_credentials=True)

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Saleem@786",
    database="auth_system"
)

cursor = db.cursor(dictionary=True)


@app.route('/')
def home():
    return send_from_directory('static', 'login.html')


@app.route('/login.html')
def login_page():
    return send_from_directory('static', 'login.html')

@app.route('/register.html')
def register_page():
    return send_from_directory('static', 'register.html')

@app.route('/dashboard.html')
def dashboard_page():
    return send_from_directory('static', 'dashboard.html')


@app.route('/register', methods=['POST'])
def register():

    data = request.get_json()

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({
            "error": "All fields are required"
        }), 400

    # Check existing user
    cursor.execute(
        "SELECT * FROM users WHERE email=%s OR username=%s",
        (email, username)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return jsonify({
            "error": "User already exists"
        }), 409

    # Hash Password
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    # Insert User
    cursor.execute(
        """
        INSERT INTO users (username, email, password)
        VALUES (%s, %s, %s)
        """,
        (username, email, hashed_password)
    )

    db.commit()

    return jsonify({
        "message": "Registration successful"
    }), 201


@app.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({
            "error": "Username and password required"
        }), 400

    cursor.execute(
        "SELECT * FROM users WHERE username=%s",
        (username,)
    )

    user = cursor.fetchone()

    if not user:
        return jsonify({
            "error": "Invalid username or password"
        }), 401

    # Verify Password
    if bcrypt.check_password_hash(user['password'], password):

        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']

        return jsonify({
            "message": "Login successful",
            "username": user['username'],
            "role": user['role']
        }), 200

    return jsonify({
        "error": "Invalid username or password"
    }), 401


@app.route('/logout')
def logout():

    session.clear()

    return jsonify({
        "message": "Logged out successfully"
    }), 200


@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return jsonify({
            "error": "Unauthorized"
        }), 401

    return jsonify({
        "message": f"Welcome, {session['username']}!",
        "username": session['username'],
        "role": session['role']
    }), 200


@app.route('/profile')
def profile():

    if 'user_id' not in session:
        return jsonify({
            "error": "Unauthorized"
        }), 401

    cursor.execute(
        """
        SELECT username, email, role, created_at
        FROM users
        WHERE id=%s
        """,
        (session['user_id'],)
    )

    user = cursor.fetchone()

    return jsonify(user), 200


if __name__ == '__main__':
    app.run(debug=True)