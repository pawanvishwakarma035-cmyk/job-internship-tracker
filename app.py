from flask import Flask, render_template, request
import requests
from collections import Counter
import sqlite3

app = Flask(__name__)

def get_jobs():
    url = "https://remotive.com/api/remote-jobs"

    try:
        response = requests.get(url)

        if response.status_code == 200:
            return response.json()["jobs"]

    except:
        pass

    return []


@app.route("/")
def home():

    keyword = request.args.get("keyword", "")

    jobs = get_jobs()

    if keyword:
        jobs = [
            job for job in jobs
            if keyword.lower() in job["title"].lower()
        ]

    locations = [
        job["candidate_required_location"]
        for job in jobs
    ]

    top_locations = Counter(locations).most_common(5)

    return render_template(
        "index.html",
        jobs=jobs,
        keyword=keyword,
        total_jobs=len(jobs),
        top_locations=top_locations
    )


@app.route("/saved")
def saved():

    conn = sqlite3.connect("jobs.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM saved_jobs")

    jobs = cursor.fetchall()

    conn.close()

    return render_template(
        "saved.html",
        jobs=jobs
    )


if __name__ == "__main__":
    app.run(debug=True)