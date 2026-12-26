import os
import time

import psycopg2
from flask import Flask, request, render_template_string, redirect, url_for

DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "vitals")
DB_USER = os.environ.get("DB_USER", "vitals")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "vitals_password")

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Patient Vitals Tracker</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      max-width: 1000px;
      margin: 30px auto;
      padding: 0 15px;
    }
    .card {
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 16px;
      margin: 16px 0;
    }
    .muted {
      color: #666;
      font-size: 14px;
    }
    .success {
      color: green;
      font-weight: bold;
    }
    .error {
      color: red;
      font-weight: bold;
    }
    input, textarea {
      padding: 8px;
      margin: 5px 5px 5px 0;
      width: 220px;
    }
    textarea {
      width: 470px;
      height: 70px;
    }
    button {
      padding: 10px 18px;
      background: #0f6cbd;
      color: white;
      border: none;
      border-radius: 4px;
      cursor: pointer;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th, td {
      border: 1px solid #ddd;
      padding: 8px;
      text-align: left;
      font-size: 14px;
    }
    th {
      background: #f4f4f4;
    }
  </style>
</head>
<body>
  <h1>Patient Vitals Tracker</h1>
  <p class="muted">
    Demo healthcare application for recording basic patient vitals.
    Not for real clinical use.
  </p>
  <p class="muted">
    Database status: {{ db_status }}
  </p>

  {% if saved %}
    <p class="success">Vitals record saved successfully.</p>
  {% endif %}

  {% if error %}
    <p class="error">{{ error|e }}</p>
  {% endif %}

  <div class="card">
    <h2>Add Vitals Record</h2>
    <form method="post">
      <input type="text" name="patient_name" placeholder="Patient name"
             value="{{ form.get('patient_name', '')|e }}" required>

      <input type="number" name="age" placeholder="Age"
             value="{{ form.get('age', '')|e }}">

      <input type="number" name="pulse" placeholder="Pulse per minute"
             value="{{ form.get('pulse', '')|e }}" required>

      <input type="number" name="systolic" placeholder="Systolic BP"
             value="{{ form.get('systolic', '')|e }}" required>

      <input type="number" name="diastolic" placeholder="Diastolic BP"
             value="{{ form.get('diastolic', '')|e }}" required>

      <input type="number" step="any" name="temperature" placeholder="Temperature °C"
             value="{{ form.get('temperature', '')|e }}" required>

      <input type="number" name="oxygen_saturation" placeholder="Oxygen saturation %"
             value="{{ form.get('oxygen_saturation', '')|e }}" required>

      <br>

      <textarea name="notes" placeholder="Notes">{{ form.get('notes', '')|e }}</textarea>

      <br>

      <button type="submit">Save Vitals</button>
    </form>
  </div>

  <div class="card">
    <h2>Recent Vitals Records</h2>
    <table>
      <tr>
        <th>Time</th>
        <th>Patient</th>
        <th>Age</th>
        <th>Pulse</th>
        <th>BP</th>
        <th>Temp °C</th>
        <th>O2 %</th>
        <th>Notes</th>
      </tr>

      {% for row in records %}
        <tr>
          <td>{{ row[0] }}</td>
          <td>{{ row[1]|e }}</td>
          <td>{{ row[2] if row[2] is not none else '-' }}</td>
          <td>{{ row[3] }}</td>
          <td>{{ row[4] }}/{{ row[5] }}</td>
          <td>{{ row[6] }}</td>
          <td>{{ row[7] }}</td>
          <td>{{ row[8]|e }}</td>
        </tr>
      {% else %}
        <tr>
          <td colspan="8">No vitals records found.</td>
        </tr>
      {% endfor %}
    </table>
  </div>
</body>
</html>
"""


def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=3
    )


def init_db():
    last_error = None

    for attempt in range(1, 31):
        try:
            conn = get_conn()
            cur = conn.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS vitals (
                    id SERIAL PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    patient_name VARCHAR(120) NOT NULL,
                    age INTEGER,
                    pulse INTEGER,
                    systolic INTEGER,
                    diastolic INTEGER,
                    temperature NUMERIC(4,1),
                    oxygen_saturation INTEGER,
                    notes TEXT
                );
            """)

            conn.commit()
            cur.close()
            conn.close()
            return

        except psycopg2.Error as e:
            last_error = e
            time.sleep(1)

    raise RuntimeError(f"Could not connect to database: {last_error}")


def optional_int(value, label):
    value = (value or "").strip()
    if value == "":
        return None

    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{label} must be a whole number.")


def required_int(value, label):
    value = (value or "").strip()
    if value == "":
        raise ValueError(f"{label} is required.")

    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{label} must be a whole number.")


def required_float(value, label):
    value = (value or "").strip()
    if value == "":
        raise ValueError(f"{label} is required.")

    try:
        return float(value)
    except ValueError:
        raise ValueError(f"{label} must be a number.")


@app.route("/", methods=["GET", "POST"])
def home():
    error = None
    saved = request.args.get("saved")
    form = {}

    if request.method == "POST":
        form = request.form

        try:
            patient_name = request.form.get("patient_name", "").strip()
            if not patient_name:
                raise ValueError("Patient name is required.")

            age = optional_int(request.form.get("age"), "Age")
            pulse = required_int(request.form.get("pulse"), "Pulse")
            systolic = required_int(request.form.get("systolic"), "Systolic BP")
            diastolic = required_int(request.form.get("diastolic"), "Diastolic BP")
            temperature = required_float(request.form.get("temperature"), "Temperature")
            oxygen_saturation = required_int(request.form.get("oxygen_saturation"), "Oxygen saturation")
            notes = request.form.get("notes", "").strip()

            conn = get_conn()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO vitals (
                    patient_name,
                    age,
                    pulse,
                    systolic,
                    diastolic,
                    temperature,
                    oxygen_saturation,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    patient_name,
                    age,
                    pulse,
                    systolic,
                    diastolic,
                    temperature,
                    oxygen_saturation,
                    notes
                )
            )

            conn.commit()
            cur.close()
            conn.close()

            return redirect(url_for("home", saved=1))

        except ValueError as e:
            error = str(e)

        except psycopg2.Error as e:
            error = f"Database error: {e}"

    records = []
    db_status = "Disconnected"

    try:
        conn = get_conn()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                created_at,
                patient_name,
                age,
                pulse,
                systolic,
                diastolic,
                temperature,
                oxygen_saturation,
                notes
            FROM vitals
            ORDER BY created_at DESC, id DESC
            LIMIT 20;
        """)

        records = cur.fetchall()
        db_status = "Connected"

        cur.close()
        conn.close()

    except psycopg2.Error as e:
        if not error:
            error = f"Could not load records: {e}"

    return render_template_string(
        PAGE,
        records=records,
        error=error,
        saved=saved,
        form=form,
        db_status=db_status
    )


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)