from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db_connection

opportunity = Blueprint("opportunity", __name__, url_prefix="/opportunity")

# --------------------------
# 📋 LIST OPPORTUNITIES
# --------------------------
@opportunity.route("/list")
def list_opportunities():
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM organization WHERE userid = %s", (session["user_id"],))
    org = cursor.fetchone()

    opportunities = []
    if org:
        cursor.execute(
            "SELECT * FROM volunteeropportunity WHERE orgid = %s ORDER BY startdate DESC",
            (org["orgid"],)
        )
        opportunities = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("opportunity/list_opportunities.html", organization=org, opportunities=opportunities)

# --------------------------
# ➕ ADD OPPORTUNITY
# --------------------------
@opportunity.route("/add", methods=["GET", "POST"], endpoint="add_opportunity")
def add_opportunity():
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT orgid, orgname FROM organization WHERE userid = %s", (session["user_id"],))
    org = cursor.fetchone()

    if not org:
        flash("Please create your organization profile first.", "warning")
        cursor.close()
        conn.close()
        return redirect(url_for("organization.dashboard"))

    if request.method == "POST":
        cursor.execute("""
            INSERT INTO volunteeropportunity (orgid, title, description, location, startdate, enddate, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'open')
        """, (
            org["orgid"],
            request.form["title"],
            request.form["description"],
            request.form["location"],
            request.form["startdate"],
            request.form["enddate"]
        ))
        conn.commit()
        flash("✅ Opportunity added successfully!", "success")
        cursor.close()
        conn.close()
        return redirect(url_for("opportunity.list_opportunities"))

    cursor.close()
    conn.close()
    return render_template("opportunity/add_opportunity.html", organization=org)

# --------------------------
# ✏️ EDIT OPPORTUNITY
# --------------------------
@opportunity.route("/edit/<int:opportunity_id>", methods=["GET", "POST"])
def edit_opportunity(opportunity_id):
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM volunteeropportunity WHERE opportunityid = %s", (opportunity_id,))
    opportunity = cursor.fetchone()

    if not opportunity:
        flash("Opportunity not found.", "warning")
        cursor.close()
        conn.close()
        return redirect(url_for("opportunity.list_opportunities"))

    if request.method == "POST":
        cursor.execute("""
            UPDATE volunteeropportunity
            SET title=%s, description=%s, location=%s, startdate=%s, enddate=%s
            WHERE opportunityid=%s
        """, (
            request.form["title"],
            request.form["description"],
            request.form["location"],
            request.form["startdate"],
            request.form["enddate"],
            opportunity_id,
        ))
        conn.commit()
        flash("✅ Opportunity updated successfully!", "success")
        cursor.close()
        conn.close()
        return redirect(url_for("opportunity.list_opportunities"))

    cursor.close()
    conn.close()
    return render_template("opportunity/edit_opportunity.html", opportunity=opportunity)

# --------------------------
# 🗑️ DELETE OPPORTUNITY
# --------------------------
@opportunity.route("/delete/<int:opportunity_id>", methods=["POST"])
def delete_opportunity(opportunity_id):
    if session.get("role") != "organizationadmin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM volunteeropportunity WHERE opportunityid = %s", (opportunity_id,))
        conn.commit()
        flash("🗑️ Opportunity deleted successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting opportunity: {e}", "danger")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("opportunity.list_opportunities"))

# --------------------------
# 📄 VIEW OPPORTUNITY DETAILS
# --------------------------
@opportunity.route("/view/<int:opportunity_id>")
def view_opportunity(opportunity_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM volunteeropportunity WHERE opportunityid = %s", (opportunity_id,))
    opportunity = cursor.fetchone()
    cursor.close()
    conn.close()

    if not opportunity:
        flash("Opportunity not found.", "warning")
        return redirect(url_for("opportunity.list_opportunities"))

    return render_template("opportunity/view_opportunity.html", opportunity=opportunity)
