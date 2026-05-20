# app.py - ChamaElevate Backend with M-Pesa simulation & WhatsApp integration
from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import datetime
import random

app = Flask(__name__)
CORS(app)

# In-memory data stores
users = []          # {id, name, email, phone, password}
contributions = []  # {id, memberId, date, desc, amount, status}
members = []        # same as users for chama

# Seed demo user
demo_user = {
    "id": 1,
    "name": "Michal Maslak",
    "email": "michal@chama.com",
    "phone": "254712345678",
    "password": "demo123"
}
users.append(demo_user)
members.append(demo_user)
contributions.append({
    "id": 101,
    "memberId": 1,
    "date": "2025-02-10",
    "desc": "Monthly contribution",
    "amount": 5000,
    "status": "Completed"
})
contributions.append({
    "id": 102,
    "memberId": 1,
    "date": "2025-01-15",
    "desc": "January contribution",
    "amount": 3000,
    "status": "Completed"
})


def find_user_by_email(email):
    for u in users:
        if u["email"] == email:
            return u
    return None


def find_user_by_id(uid):
    for u in users:
        if u["id"] == uid:
            return u
    return None


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    
    if not all([name, email, phone, password]):
        return jsonify({"error": "Missing fields"}), 400
    
    if find_user_by_email(email):
        return jsonify({"error": "Email already exists"}), 409
    
    new_id = max([u["id"] for u in users], default=0) + 1
    user = {
        "id": new_id,
        "name": name,
        "email": email,
        "phone": phone,
        "password": password
    }
    users.append(user)
    members.append(user)
    token = str(uuid.uuid4())
    
    return jsonify({
        "success": True, 
        "token": token, 
        "user": {
            "id": user["id"], 
            "name": user["name"], 
            "email": user["email"], 
            "phone": user["phone"]
        }
    })


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    user = find_user_by_email(email)
    if not user or user["password"] != password:
        return jsonify({"error": "Invalid credentials"}), 401
    
    token = str(uuid.uuid4())
    return jsonify({
        "success": True, 
        "token": token, 
        "user": {
            "id": user["id"], 
            "name": user["name"], 
            "email": user["email"], 
            "phone": user["phone"]
        }
    })


@app.route('/api/members', methods=['GET'])
def get_members():
    return jsonify({
        "members": [
            {
                "id": m["id"], 
                "name": m["name"], 
                "email": m["email"], 
                "phone": m["phone"]
            } for m in members
        ]
    })


@app.route('/api/contributions', methods=['GET'])
def get_contributions():
    return jsonify({"contributions": contributions})


@app.route('/api/total-pot', methods=['GET'])
def total_pot():
    total = sum(c["amount"] for c in contributions if c["status"] == "Completed")
    return jsonify({"totalPot": total})


@app.route('/api/mpesa/stk-push', methods=['POST'])
def mpesa_stk_push():
    data = request.json
    phone = data.get('phone')
    amount = data.get('amount')
    member_id = data.get('memberId')
    
    if not phone or not amount:
        return jsonify({"error": "Phone and amount required"}), 400
    
    # Simulate STK success for demo (90% success rate)
    success = random.random() > 0.1
    
    if success:
        new_contrib = {
            "id": max([c["id"] for c in contributions], default=0) + 1,
            "memberId": member_id,
            "date": datetime.date.today().isoformat(),
            "desc": f"M-Pesa contribution of KES {amount}",
            "amount": amount,
            "status": "Completed"
        }
        contributions.append(new_contrib)
        return jsonify({
            "success": True, 
            "message": "STK Push confirmed", 
            "transactionId": f"MPESA{random.randint(1000, 9999)}"
        })
    else:
        return jsonify({
            "success": False, 
            "error": "Transaction failed: insufficient funds"
        }), 400


@app.route('/api/whatsapp/send', methods=['POST'])
def send_whatsapp():
    data = request.json
    phone = data.get('phone')
    message = data.get('message')
    
    # Log the WhatsApp message (simulation)
    print(f"\n[WHATSAPP SIMULATION]")
    print(f"To: {phone}")
    print(f"Message: {message}")
    print("-" * 50)
    
    # In production, integrate with:
    # - Twilio WhatsApp API
    # - WhatsApp Business API
    # - OR use wa.me link (handled by frontend)
    
    return jsonify({
        "success": True, 
        "simulated": True, 
        "note": "WhatsApp notification logged. Frontend can also use wa.me link."
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "message": "ChamaElevate Python backend is running!",
        "timestamp": datetime.datetime.now().isoformat()
    })


if __name__ == '__main__':
    print("=" * 50)
    print("🚀 ChamaElevate Backend Server Starting...")
    print("📍 API URL: http://127.0.0.1:5000")
    print("📡 Health Check: http://127.0.0.1:5000/api/health")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)