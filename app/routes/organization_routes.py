from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db_connection


organization = Blueprint("organization", __name__, url_prefix="/organization")

# -----------------------------
# 🏠 ORGANIZATION DASHBOARD
# -----------------------------
@organization.route("/dashboard")
def dashboard():
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Get organization info
    cursor.execute("SELECT * FROM organization WHERE userid = %s", (session["user_id"],))
    org = cursor.fetchone()

    # Get all opportunities created by this organization
    opportunities = []
    if org:
        cursor.execute("""
            SELECT * FROM volunteeropportunity
            WHERE orgid = %s
            ORDER BY startdate DESC
        """, (org["orgid"],))
        opportunities = cursor.fetchall()

    # Get volunteer signups with volunteer info (but no skills/interests inline)
    signups = []
    if org:
        cursor.execute("""
            SELECT 
                s.volunteerid,
                s.opportunityid,
                s.status,
                s.signupdate,
                vo.title,
                ua.firstname AS volunteer_name,
                ua.email AS volunteer_email,
                v.phone AS volunteer_phone,
                v.address AS volunteer_address
            FROM volunteersignup s
            JOIN volunteer v ON s.volunteerid = v.volunteerid
            JOIN useraccount ua ON v.userid = ua.userid
            JOIN volunteeropportunity vo ON s.opportunityid = vo.opportunityid
            WHERE vo.orgid = %s
            ORDER BY s.signupdate DESC
        """, (org["orgid"],))
        signups = cursor.fetchall()

    cursor.close()
    conn.close()

    stats = {
        "total_opportunities": len(opportunities),
        "total_signups": len(signups)
    }

    return render_template(
        "organization/dashboard.html",
        organization=org,
        opportunities=opportunities,
        signups=signups,
        stats=stats
    )


# -----------------------------
# ➕ ADD ORGANIZATION
# -----------------------------
@organization.route("/add", methods=["GET", "POST"])
def add():
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO organization (userid, orgname, contactname, contactemail, contactphone, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            session["user_id"],
            request.form["orgname"],
            request.form["contactname"],
            request.form["contactemail"],
            request.form["contactphone"],
            request.form["address"]
        ))
        conn.commit()
        cursor.close()
        conn.close()
        flash("✅ Organization profile created successfully!", "success")
        return redirect(url_for("organization.dashboard"))

    return render_template("organization/add.html")


# -----------------------------
# ✏️ EDIT ORGANIZATION
# -----------------------------
@organization.route("/edit/<int:org_id>", methods=["GET", "POST"])
def edit(org_id):
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM organization WHERE orgid = %s", (org_id,))
    org = cursor.fetchone()

    if not org:
        flash("Organization not found.", "warning")
        cursor.close()
        conn.close()
        return redirect(url_for("organization.dashboard"))

    if request.method == "POST":
        cursor.execute("""
            UPDATE organization
            SET orgname=%s, contactname=%s, contactemail=%s, contactphone=%s, address=%s
            WHERE orgid=%s
        """, (
            request.form["orgname"],
            request.form["contactname"],
            request.form["contactemail"],
            request.form["contactphone"],
            request.form["address"],
            org_id
        ))
        conn.commit()
        flash("✅ Organization profile updated successfully!", "success")
        cursor.close()
        conn.close()
        return redirect(url_for("organization.dashboard"))

    cursor.close()
    conn.close()
    return render_template("organization/edit.html", organization=org)


# -----------------------------
# 🗑️ DELETE ORGANIZATION
# -----------------------------
@organization.route("/delete/<int:org_id>", methods=["POST"])
def delete(org_id):
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM organization WHERE orgid = %s", (org_id,))
        conn.commit()
        flash("🗑️ Organization deleted successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting organization: {e}", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("auth.logout"))


# -----------------------------
# 🔄 UPDATE SIGNUP STATUS
# -----------------------------
@organization.route("/update_signup_status", methods=["POST"])
def update_signup_status():
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    volunteerid = request.form.get("volunteerid")
    opportunityid = request.form.get("opportunityid")
    status = request.form.get("status")

    if not (volunteerid and opportunityid and status):
        flash("Missing parameters.", "warning")
        return redirect(url_for("organization.dashboard"))

    valid_statuses = ('pending', 'accepted', 'completed', 'cancelled')
    if status not in valid_statuses:
        flash("Invalid status.", "danger")
        return redirect(url_for("organization.dashboard"))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE volunteersignup
            SET status = %s
            WHERE volunteerid = %s AND opportunityid = %s
        """, (status, volunteerid, opportunityid))
        if cursor.rowcount == 0:
            flash("No signup found.", "warning")
        else:
            conn.commit()
            flash(f"✅ Status updated to {status}.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("organization.dashboard"))


# -----------------------------
# 👤 VIEW VOLUNTEER DETAILS
# -----------------------------
@organization.route("/view_volunteer/<int:volunteer_id>")
def view_volunteer(volunteer_id):
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Volunteer basic info
    cursor.execute("""
        SELECT ua.firstname, ua.lastname, ua.email, v.phone, v.address
        FROM volunteer v
        JOIN useraccount ua ON v.userid = ua.userid
        WHERE v.volunteerid = %s
    """, (volunteer_id,))
    volunteer = cursor.fetchone()

    if not volunteer:
        flash("Volunteer not found.", "warning")
        cursor.close()
        conn.close()
        return redirect(url_for("organization.dashboard"))

    # Get volunteer skills
    cursor.execute("""
        SELECT s.skillname
        FROM skill s
        JOIN volunteerskill vs ON s.skillid = vs.skillid
        WHERE vs.volunteerid = %s
    """, (volunteer_id,))
    skills = [row["skillname"] for row in cursor.fetchall()]

    # Get volunteer interests
    cursor.execute("""
        SELECT ia.interestname
        FROM interestarea ia
        JOIN userinterest ui ON ia.interestid = ui.interestid
        WHERE ui.userid = (
            SELECT userid FROM volunteer WHERE volunteerid = %s
        )
    """, (volunteer_id,))
    interests = [row["interestname"] for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return render_template(
        "organization/view_volunteer.html",
        volunteer=volunteer,
        skills=skills,
        interests=interests
    )

