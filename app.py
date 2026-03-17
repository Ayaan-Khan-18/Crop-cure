from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.utils import secure_filename
import os
import json
import sqlite3
from utils import predict_disease
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
DB_PATH = os.path.join(os.getcwd(), "data", "database.db")

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                crop TEXT,
                disease TEXT NOT NULL,
                remedy TEXT NOT NULL,
                image_path TEXT,
                prediction TEXT NOT NULL,
                filename TEXT NOT NULL,
                predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message TEXT NOT NULL,
                rating INTEGER NOT NULL,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        c.execute('''
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        
init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        action = request.form.get('action')
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if action == 'register':
            try:
                hashed_pw = generate_password_hash(password)
                with sqlite3.connect(DB_PATH) as conn:
                    c = conn.cursor()
                    c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, hashed_pw))
                    conn.commit()
                flash("Registered successfully! Please login.", "success")
                return redirect('/')
            except sqlite3.IntegrityError:
                flash("Email already registered!", "error")
        elif action == 'login':
            with sqlite3.connect(DB_PATH) as conn:
                c = conn.cursor()
                c.execute("SELECT * FROM users WHERE email = ?", (email,))
                user = c.fetchone()

            if user and check_password_hash(user[3], password):
                session['user_id'] = user[0]
                session['user_name'] = user[1]
                return redirect('/home')
            else:
                flash("Invalid email or password!", "error")

    return render_template('index.html')

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect('/')
    return render_template('home.html', name=session['user_name'])

@app.route('/disease-checker', methods=['GET', 'POST'])
def disease_checker():
    if 'user_id' not in session:
        return redirect('/')

    if request.method == 'POST':
        if 'image' not in request.files:
            flash("No file part", "error")
            return redirect(request.url)

        file = request.files['image']
        if file.filename == '':
            flash("No selected file", "error")
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash("Only .jpg, .jpeg, and .png files are allowed", "error")
            return redirect(request.url)

        crop = request.form.get('crop')
        if not crop:
            flash("Please select a crop type.", "error")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        prediction, remedy, confidence = predict_disease(filepath, crop)

        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute('''
                INSERT INTO uploads (user_id, crop, disease, remedy, image_path, prediction, filename)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                session['user_id'], crop, prediction, remedy, filepath, prediction, filename
            ))
            conn.commit()

        return render_template(
            'disease-checker.html',
            prediction=prediction,
            remedy=remedy,
            confidence=confidence,
            image=filename
        )

    return render_template('disease-checker.html')

@app.route('/beforeDisease', methods=['GET', 'POST'])
def before_disease():
    with open('data/corn_pre_disease_solutions.json') as f:
        corn_pre_data = json.load(f)
    with open('data/pea_pre_disease_solutions.json') as f:
        pea_pre_data = json.load(f)

    crop_diseases = {
        'corn': [d['Disease'] for d in corn_pre_data],
        'pea': [d['Disease'] for d in pea_pre_data]
    }

    selected_crop = request.form.get('crop')
    selected_disease = request.form.get('disease')
    selected_data = None

    if selected_crop and selected_disease:
        data_list = corn_pre_data if selected_crop == 'corn' else pea_pre_data
        for item in data_list:
            if item['Disease'] == selected_disease:
                selected_data = item
                break

    return render_template(
        'beforeDisease.html',
        crop_diseases=crop_diseases,
        selected_crop=selected_crop,
        selected_disease=selected_disease,
        remedy_data=selected_data
    )

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if 'user_id' not in session:
        return redirect('/')

    if request.method == 'POST':
        message = request.form.get('message')
        rating = request.form.get('rating')

        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO feedback (user_id, message, rating) VALUES (?, ?, ?)",
                      (session['user_id'], message, rating))
            conn.commit()

        flash("Thank you for your feedback!", "success")
        return redirect('/feedback')

    return render_template('feedback.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)", (name, email, message))
            conn.commit()

        flash("Your message has been sent successfully!", "success")
        return redirect('/contact')

    contact_info = {
        "phone": "+91 9876543210",
        "email": "support@cropcure.com",
        "address": "AgriTech Hub, Pune, India"
    }
    return render_template("contact.html", contact_info=contact_info)

if __name__ == '__main__':
    app.run(debug=True, threaded=False)