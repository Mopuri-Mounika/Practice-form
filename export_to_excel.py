from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from urllib.parse import quote_plus
from datetime import datetime
import pandas as pd
import io

app = Flask(__name__)
CORS(app)

# ===== MongoDB Atlas Connection =====
username = "MopuriMounika"              # your Atlas username
password = "Mounika2001"       # your Atlas password

encoded_username = quote_plus(username)
encoded_password = quote_plus(password)

uri = f"mongodb+srv://{encoded_username}:{encoded_password}@mounika.mpdsoj1.mongodb.net/"

try:
    client = MongoClient(uri)
    db = client["Practice"]        # database
    collection = db["Test"]        # collection
    print("✅ MongoDB connected successfully")
except Exception as e:
    print("❌ MongoDB connection failed:", e)


# ===== API: Save Attendance =====
@app.route("/api/attendance", methods=["POST"])
def save_attendance():
    try:
        data = request.json
        print("Incoming request:", data)

        name = data.get("name")
        department = data.get("department")

        if not name or not department:
            return jsonify({"error": "Missing required fields"}), 400

        employee = {
            "name": name,
            "department": department,
            "date": datetime.now()
        }

        result = collection.insert_one(employee)

        response = {
            "id": str(result.inserted_id),
            "name": name,
            "department": department,
            "date": employee["date"].isoformat()
        }

        return jsonify({"message": "Employee attendance saved ✅", "data": response}), 201

    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"error": str(e)}), 500


# ===== API: Get All Attendance =====
@app.route("/api/attendance", methods=["GET"])
def get_attendance():
    try:
        employees = []
        for emp in collection.find():
            employees.append({
                "id": str(emp["_id"]),
                "name": emp.get("name"),
                "department": emp.get("department"),
                "date": emp.get("date").isoformat() if emp.get("date") else None
            })

        return jsonify({"data": employees}), 200

    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"error": str(e)}), 500


# ===== API: Export to Excel =====
@app.route("/api/export", methods=["GET"])
def export_excel():
    try:
        data = list(collection.find())

        # Convert ObjectId and datetime for Excel
        for d in data:
            d["_id"] = str(d["_id"])
            if "date" in d:
                d["date"] = d["date"].strftime("%Y-%m-%d %H:%M:%S")

        df = pd.DataFrame(data)

        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name="attendance_export.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False)  # disable reloader bug
