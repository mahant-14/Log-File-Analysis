from flask import Flask, render_template, request, send_file
import os, subprocess, csv
import matplotlib.pyplot as plt
from collections import Counter, defaultdict

app = Flask(__name__)

UPLOAD_DIR = "uploads"
PROCESSED_DIR = "processed"
PLOT_DIR = "static/plots"

@app.route("/", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["logfile"]
        path = os.path.join(UPLOAD_DIR, file.filename)
        file.save(path)

        subprocess.run(["bash", "scripts/validate_log.sh", path], check=True)
        subprocess.run(["bash", "scripts/parse_log.sh", path, "processed/full.csv"])

        return render_template("display.html", csv_file="processed/full.csv")

    return render_template("upload.html")

@app.route("/display")
def display():
    rows = []
    with open("processed/full.csv") as f:
        reader = csv.reader(f)
        rows = list(reader)
    return render_template("display.html", rows=rows)

@app.route("/plots", methods=["GET", "POST"])
def plots():
    csv_file = "processed/full.csv"

    if request.method == "POST":
        subprocess.run([
            "bash", "scripts/filter_log.sh",
            "processed/full.csv",
            request.form["from"],
            request.form["to"],
            "processed/filtered.csv"
        ])
        csv_file = "processed/filtered.csv"

    timestamps = []
    levels = []
    events = []

    with open(csv_file) as f:
        reader = csv.DictReader(f)
        for row in reader:
            timestamps.append(row["timestamp"])
            levels.append(row["level"])
            events.append(row["event_id"])

    # Events per second
    time_count = Counter(timestamps)
    plt.figure()
    plt.plot(time_count.keys(), time_count.values())
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{PLOT_DIR}/events_time.png")
    plt.clf()

    # Level distribution
    level_count = Counter(levels)
    plt.figure()
    plt.pie(level_count.values(), labels=level_count.keys(), autopct='%1.1f%%')
    plt.savefig(f"{PLOT_DIR}/level_dist.png")
    plt.clf()

    # Event code distribution
    event_count = Counter(events)
    plt.figure()
    plt.bar(event_count.keys(), event_count.values())
    plt.savefig(f"{PLOT_DIR}/event_code.png")
    plt.clf()

    return render_template("plots.html")

@app.route("/download/csv")
def download_csv():
    return send_file("processed/full.csv", as_attachment=True)

@app.route("/download/plot/<name>")
def download_plot(name):
    return send_file(f"{PLOT_DIR}/{name}", as_attachment=True)

if __name__ == "__main__":
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(PLOT_DIR, exist_ok=True)
    app.run(debug=True)
