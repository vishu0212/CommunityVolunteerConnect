from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from db import get_db_connection

volunteer = Blueprint("volunteer", __name__, template_folder="../templates/volunteer")

# ---------------------------------
# Volunteer Dashboard
# ---------------------------------
@volunteer.route("/dashboard")
def dashboard():
    if "user_id" not in session or session.get("role") != "volunteer":
        flash("Please log in as a volunteer.", "warning")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Volunteer Info
    cursor.execute("""
        SELECT ua.userid, ua.firstname, ua.lastname, ua.email, ua.phone,
               v.volunteerid, v.gender, v.address
        FROM useraccount ua
        JOIN volunteer v ON ua.userid = v.userid
        WHERE ua.userid = %s
    """, (user_id,))
    volunteer_data = cursor.fetchone()
    if not volunteer_data:
        flash("Volunteer profile not found.", "danger")
        return redirect(url_for("auth.login"))

    # Activities
    cursor.execute("""
        SELECT vo.title, vs.status, vs.signupdate
        FROM volunteersignup vs
        JOIN volunteeropportunity vo ON vs.opportunityid = vo.opportunityid
        WHERE vs.volunteerid = %s
        ORDER BY vs.signupdate DESC
    """, (volunteer_data["volunteerid"],))
    activities = cursor.fetchall()

    # Open Opportunities
    cursor.execute("""
        SELECT opportunityid, title, location, startdate, enddate, status
        FROM volunteeropportunity
        WHERE status = 'open'
        ORDER BY startdate ASC
    """)
    opportunities = cursor.fetchall()

    # Volunteers List
    cursor.execute("""
        SELECT ua.firstname, ua.lastname, ua.email,
               COALESCE(GROUP_CONCAT(DISTINCT s.skillname SEPARATOR ', '), 'None') AS skills,
               COALESCE(GROUP_CONCAT(DISTINCT ia.interestname SEPARATOR ', '), 'None') AS interests
        FROM volunteer v
        JOIN useraccount ua ON ua.userid = v.userid
        LEFT JOIN volunteerskill vs ON v.volunteerid = vs.volunteerid
        LEFT JOIN skill s ON vs.skillid = s.skillid
        LEFT JOIN userinterest ui ON ua.userid = ui.userid
        LEFT JOIN interestarea ia ON ui.interestid = ia.interestid
        GROUP BY ua.userid
    """)
    volunteers = cursor.fetchall()

    # Skills & Interests
    cursor.execute("SELECT s.skillname FROM volunteerskill vs JOIN skill s ON vs.skillid = s.skillid WHERE vs.volunteerid = %s", (volunteer_data["volunteerid"],))
    volunteer_data["skills"] = [r["skillname"] for r in cursor.fetchall()]
    cursor.execute("SELECT ia.interestname FROM userinterest ui JOIN interestarea ia ON ui.interestid = ia.interestid WHERE ui.userid = %s", (user_id,))
    volunteer_data["interests"] = [r["interestname"] for r in cursor.fetchall()]

    cursor.close()
    conn.close()

    return render_template(
        "volunteer_dashboard.html",
        volunteer=volunteer_data,
        activities=activities,
        opportunities=opportunities,
        volunteers=volunteers
    )


# ---------------------------------
# Update Profile
# ---------------------------------
@volunteer.route("/update/<int:volunteer_id>", methods=["POST"])
def update_profile(volunteer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE volunteer
        SET phone=%s, address=%s, gender=%s
        WHERE volunteerid=%s
    """, (request.form["phone"], request.form["address"], request.form["gender"], volunteer_id))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Profile updated successfully!", "success")
    return redirect(url_for("volunteer.dashboard"))


# ---------------------------------
# Update Skills & Interests
# ---------------------------------
@volunteer.route("/update_skills_interests/<int:volunteer_id>", methods=["POST"])
def update_skills_interests(volunteer_id):
    skill = request.form.get("skill", "").strip()
    interest = request.form.get("interest", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT userid FROM volunteer WHERE volunteerid=%s", (volunteer_id,))
    user_row = cursor.fetchone()
    if not user_row:
        flash("Volunteer not found.", "danger")
        return redirect(url_for("volunteer.dashboard"))
    userid = user_row[0]

    # Clear previous skills/interests
    cursor.execute("DELETE FROM volunteerskill WHERE volunteerid=%s", (volunteer_id,))
    cursor.execute("DELETE FROM userinterest WHERE userid=%s", (userid,))

    # Insert new skill
    if skill:
        cursor.execute("SELECT skillid FROM skill WHERE skillname=%s", (skill,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO skill (skillname) VALUES (%s)", (skill,))
            conn.commit()
            cursor.execute("SELECT LAST_INSERT_ID()")
            row = cursor.fetchone()
        skill_id = row[0]
        cursor.execute("INSERT INTO volunteerskill (volunteerid, skillid) VALUES (%s, %s)", (volunteer_id, skill_id))

    # Insert new interest
    if interest:
        cursor.execute("SELECT interestid FROM interestarea WHERE interestname=%s", (interest,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO interestarea (interestname) VALUES (%s)", (interest,))
            conn.commit()
            cursor.execute("SELECT LAST_INSERT_ID()")
            row = cursor.fetchone()
        interest_id = row[0]
        cursor.execute("INSERT INTO userinterest (userid, interestid) VALUES (%s, %s)", (userid, interest_id))

    conn.commit()
    cursor.close()
    conn.close()
    flash("Skills & Interests updated successfully!", "success")
    return redirect(url_for("volunteer.dashboard"))


# ---------------------------------
# Sign Up for Opportunity
# ---------------------------------
@volunteer.route("/signup/<int:id>")
def signup_opportunity(id):
    if "user_id" not in session:
        flash("Please log in to sign up.", "warning")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT volunteerid FROM volunteer WHERE userid=%s", (user_id,))
    v = cursor.fetchone()
    if not v:
        flash("Volunteer not found.", "danger")
        return redirect(url_for("volunteer.dashboard"))
    volunteer_id = v[0]

    cursor.execute("""
        INSERT INTO volunteersignup (volunteerid, opportunityid, status)
        VALUES (%s, %s, 'pending')
        ON DUPLICATE KEY UPDATE status='pending'
    """, (volunteer_id, id))

    conn.commit()
    cursor.close()
    conn.close()
    flash("Signed up successfully!", "success")
    return redirect(url_for("volunteer.dashboard"))
