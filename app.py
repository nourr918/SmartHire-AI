from flask import Flask, render_template, request
import mysql.connector
import os
import re


app = Flask(__name__)

UPLOAD_FOLDER = "cvs"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# =========================
# DB CONNECTION
# =========================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="done8",
    database="SmartHire"
)

cursor = conn.cursor()



# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# RANK PAGE
# =========================
@app.route("/rank", methods=["POST"])
def rank():

    top_n = int(request.form["top_n"])


    cursor.execute("""
        SELECT name, score, skills, years_experience
        FROM candidates
        ORDER BY score DESC
        LIMIT %s
    """, (top_n,))

    data = cursor.fetchall()
    clean_data = []

    for row in data:
     name = row[0]
     score = float(row[1])
     skills = row[2]
     years = row[3]

     clean_data.append((name, score, years, skills))

    data = clean_data

    return render_template("results.html", data=data)



# =========================
# CHATBOT
# =========================
@app.route("/chatbot", methods=["POST"])
def chatbot():

    query = request.form["query"].lower()

    # ================= TOP N =================
    if "top" in query:

        numbers = re.findall(r'\d+', query)
        top_n = int(numbers[0]) if numbers else 5

        cursor.execute("""
            SELECT name, score, years_experience, skills
            FROM candidates
            ORDER BY score DESC
            LIMIT %s
        """, (top_n,))

        results = cursor.fetchall()

        response = f"🏆 Top {top_n} Candidates:\n\n"

        for i, r in enumerate(results, 1):
            response += f"""
{i}. {r[0]}
Score: {round(r[1],2)}
Experience: {r[2]} years
Skills: {r[3]}

"""

        return response


    # ================= SKILLS =================
    skills_list = [
    "hr",
    "human resources",
    "recruitment",
    "payroll",
    "training",
    "excel",
    "leadership",
    "communication",
    "employee relations",
    "performance management",
    "staffing",
    "interviewing",
    "customer service",
    "administration",
    "microsoft office"
]

    for skill in skills_list:
        if skill in query:

            cursor.execute("""
                SELECT name, score, years_experience, skills
                FROM candidates
                WHERE LOWER(skills) LIKE %s
                ORDER BY score DESC
            """, ('%' + skill + '%',))

            results = cursor.fetchall()

            response = f"💻 Candidates with {skill}:\n\n"

            for r in results:
                response += f"""
Name: {r[0]}
Score: {round(r[1],2)}
Experience: {r[2]} years
Skills: {r[3]}

"""

            return response


    # ================= EXPERIENCE =================
    if "experience" in query or "years" in query:

        years = re.findall(r'\d+', query)
        if years:

            y = int(years[0])

            cursor.execute("""
                SELECT name, score, years_experience
                FROM candidates
                WHERE years_experience >= %s
                ORDER BY score DESC
            """, (y,))

            results = cursor.fetchall()

            response = f"📊 Candidates with {y}+ years experience:\n\n"

            for r in results:
                response += f"""
Name: {r[0]}
Score: {round(r[1],2)}
Experience: {r[2]}
"""

            return response

        return "Please specify years."


    # ================= WHY =================
    if "why" in query or "rank" in query:

        cursor.execute("""
            SELECT name, score, years_experience, skills
            FROM candidates
            ORDER BY score DESC
            LIMIT 1
        """)

        best = cursor.fetchone()

        return f"""
🏆 {best[0]} is ranked first because:

- Highest score: {round(best[1],2)}
- Experience: {best[2]} years
- Skills: {best[3]}

This candidate best matches job requirements.
"""


    # ================= UNKNOWN =================
    return """
I can help you with:
- Top candidates
- Skills search
- Experience filtering
- Ranking explanation

Try:
• top 5 cvs
• python candidates
• why is top candidate ranked first
"""


# =========================
# CHAT PAGE
# =========================
@app.route("/chat")
def chat_page():
    return render_template("chatbot.html")


if __name__ == "__main__":
    app.run(debug=True)