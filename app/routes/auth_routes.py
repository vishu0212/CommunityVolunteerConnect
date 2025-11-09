from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection

auth = Blueprint('auth', __name__, template_folder='../templates/auth')

# ----------------------------
# LOGIN
# ----------------------------
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM useraccount WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['passwordhash'], password):
            session['user_id'] = user['userid']
            session['role'] = user['role']
            session['firstname'] = user['firstname']
            session['lastname'] = user['lastname']
            session['email'] = user['email']

            flash("Login successful!", "success")

            if user['role'] == 'volunteer':
                return redirect(url_for('volunteer.dashboard'))
            elif user['role'] == 'organizationadmin':
                return redirect(url_for('organization.dashboard'))
            else:
                flash("Invalid role", "danger")
        else:
            flash("Invalid email or password", "danger")

    return render_template('auth/login.html')


# ----------------------------
# SIGNUP
# ----------------------------
@auth.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        firstname = request.form['firstname']
        lastname = request.form['lastname']
        email = request.form['email']
        phone = request.form.get('phone')
        role = request.form['role']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("⚠️ Passwords do not match!", "danger")
            return redirect(url_for('auth.signup'))

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM useraccount WHERE email = %s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            conn.close()
            flash("⚠️ Email already registered!", "danger")
            return redirect(url_for('auth.login'))

        cursor.execute("""
            INSERT INTO useraccount (firstname, lastname, email, phone, passwordhash, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (firstname, lastname, email, phone, hashed_password, role))
        conn.commit()

        if role == 'volunteer':
            cursor.execute("INSERT INTO volunteer (userid, gender) VALUES (LAST_INSERT_ID(), 'other')")
            conn.commit()

        cursor.close()
        conn.close()

        flash("✅ Account created successfully! Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/signup.html')


# ----------------------------
# LOGOUT
# ----------------------------
@auth.route('/logout')
def logout():
    session.clear()
    flash("👋 You have been logged out.", "info")
    return redirect(url_for('auth.login'))
