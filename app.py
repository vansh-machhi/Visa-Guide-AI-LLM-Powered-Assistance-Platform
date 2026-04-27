from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from groq import Groq
import re
import json
import os
import hashlib
import uuid

app = Flask(__name__)
app.secret_key = "visaassist_secret_key_2025"

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

groq_client = Groq(api_key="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")

PASSPORT_DATA = {
    "new_adult_normal": {"title": "New Passport (Adult) – Normal", "price": "₹2,500", "processing": "25–30 Days", "documents": ["Aadhaar Card","PAN Card","Birth Proof (Birth Certificate / Leaving Certificate)","Address Proof (Rent Agreement / Electricity Bill etc.)","10th Marksheet"]},
    "new_adult_tatkal": {"title": "New Passport (Adult) – Tatkal", "price": "₹4,500", "processing": "3–5 Days", "documents": ["Aadhaar Card","PAN Card","Birth Proof","Address Proof","10th Marksheet","Driving Licence / Voter ID / Bank Passbook (additional proof)"]},
    "new_minor": {"title": "New Passport (Minor) – Normal [Below 14 Years]", "price": "₹2,000", "processing": "25–30 Days", "documents": ["Birth Certificate","Parents Aadhaar","Parents Passport (if available)","Address Proof"]},
    "renewal": {"title": "Passport Renewal", "price": "₹2,500", "processing": "15–25 Days", "documents": ["Old Passport","Aadhaar Card","Address Proof (if changed)"]},
    "lost_damaged": {"title": "Lost / Damaged Passport (Reissue)", "price": "₹4,500", "processing": "30–45 Days", "documents": ["FIR Copy","Old Passport Copy (if available)","Aadhaar Card","Address Proof"]},
    "surrender": {"title": "Passport Surrender / Cancellation", "price": "₹1,500", "processing": "7–10 Days", "documents": ["Indian Passport Copy","Reason Letter","Aadhaar Card"]},
    "name_change": {"title": "Change of Name on Passport", "price": "₹0 (Govt. fee waived)", "processing": "3–6 Weeks", "documents": ["Original Passport + self-attested copies of first & last pages","Passport Seva reissue application form","Proof of name change (Marriage Certificate / Gazette / Affidavit)","Address & ID proof (Aadhaar, Voter ID, PAN etc.)","2 recent passport-size photographs","Police verification documents (may be required)"]},
    "address_change": {"title": "Change of Address on Passport", "price": "₹0 (Govt. fee waived)", "processing": "7–14 Working Days", "documents": ["Original Passport + self-attested copies","Passport Seva reissue application form","Aadhaar Card with new address","Voter ID card","Recent Utility Bills (not older than 3 months)","Bank Statement / Passbook showing new address"]},
}

VISA_TYPES = ["Tourist Visa", "Student Visa", "Work Visa", "Business Visa", "Family / Dependent Visa"]
COUNTRIES = ["Germany", "Italy", "UK", "Canada", "USA", "Australia"]
VISA_SECTIONS = ["Required Documents", "Financial Requirements", "Eligibility Criteria", "Visa Duration"]

def clean_response(text):
    text = re.sub(r"#{1,6}\s*", "", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    return text.strip()

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        data = request.get_json()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        users = load_users()
        user = users.get(email)
        if not user or user["password"] != hash_password(password):
            return jsonify({"success": False, "error": "Invalid email or password."}), 401
        session["user"] = {"id": user["id"], "name": user["name"], "email": email}
        return jsonify({"success": True})
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        data = request.get_json()
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        confirm = data.get("confirm", "")
        if not name or not email or not password:
            return jsonify({"success": False, "error": "All fields are required."}), 400
        if len(password) < 6:
            return jsonify({"success": False, "error": "Password must be at least 6 characters."}), 400
        if password != confirm:
            return jsonify({"success": False, "error": "Passwords do not match."}), 400
        users = load_users()
        if email in users:
            return jsonify({"success": False, "error": "An account with this email already exists."}), 409
        user_id = str(uuid.uuid4())[:8]
        users[email] = {"id": user_id, "name": name, "password": hash_password(password)}
        save_users(users)
        session["user"] = {"id": user_id, "name": name, "email": email}
        return jsonify({"success": True})
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", passport_data=PASSPORT_DATA, visa_types=VISA_TYPES, countries=COUNTRIES, visa_sections=VISA_SECTIONS, user=session["user"])

@app.route("/api/passport-info", methods=["POST"])
def passport_info():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    key = data.get("key")
    if key not in PASSPORT_DATA:
        return jsonify({"error": "Invalid passport type"}), 400
    return jsonify(PASSPORT_DATA[key])

@app.route("/api/visa-info", methods=["POST"])
def visa_info():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    visa_type = data.get("visa_type")
    visa_to = data.get("visa_to")
    visa_from = data.get("visa_from")
    section = data.get("section")
    if not all([visa_type, visa_to, visa_from, section]):
        return jsonify({"error": "Missing parameters"}), 400
    prompt = (f"Provide information about {section} for a {visa_type} from {visa_from} to {visa_to}. Respond in plain text only. No markdown, no bold, no headings. Be concise and accurate.")
    response = groq_client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "user", "content": prompt}])
    return jsonify({"response": clean_response(response.choices[0].message.content)})

@app.route("/api/chat", methods=["POST"])
def chat():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    messages = data.get("messages", [])
    if not messages:
        return jsonify({"error": "No messages provided"}), 400
    response = groq_client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "system", "content": "You are a helpful visa and passport assistant. Answer only visa and passport related queries. Respond in plain text only, no markdown, no bold, no headings."}] + messages)
    return jsonify({"response": clean_response(response.choices[0].message.content)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
