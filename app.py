from flask import Flask, render_template, request, redirect, send_from_directory
import os
import sqlite3

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# Create database
def init_db():
    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            filename TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes")
    notes = cursor.fetchall()
    conn.close()

    return render_template("notes.html", notes=notes)


@app.route("/upload", methods=["GET","POST"])
def upload():
    if request.method == "POST":
        subject = request.form["subject"]
        file = request.files["file"]

        if file:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)

            conn = sqlite3.connect("notes.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO notes (subject, filename) VALUES (?,?)",
                (subject, file.filename)
            )
            conn.commit()
            conn.close()

            return redirect("/")

    return render_template("upload.html")


@app.route("/download/<filename>")
def download(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("notes.db")
    cursor = conn.cursor()

    cursor.execute("SELECT filename FROM notes WHERE id=?", (id,))
    file = cursor.fetchone()

    if file:
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file[0])

        if os.path.exists(filepath):
            os.remove(filepath)

    cursor.execute("DELETE FROM notes WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)