from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import datetime
import random
from typing import Dict, List, Any, Optional

app: Flask = Flask(__name__)
CORS(app)

# In-memory data stores
users: List[Dict[str, Any]] = []
contributions: List[Dict[str, Any]] = []
members: List[Dict[str, Any]] = []

# Seed demo user
demo_user: Dict[str, Any] = {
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


def find_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    for u in users:
        if u["email"] == email:
            return u
    return None


def find_user_by_id(uid: int) -> Optional[Dict[str, Any]]:
    for u in users:
        if u["id"] == uid:
            return u
    return None


@app.route('/api/register', methods=['POST'])
def register() -> Any:
    data: Dict[str, Any] = request.json or {}
    name: Optional[str] = data.get('name')
    email: Optional[str] = data.get('email')
    phone: Optional[str] = data.get('phone')
    password: Optional[str] = data.get('password')
    
    if not all([name, email, phone, password]):
        return jsonify({"error": "Missing fields"}), 400
    
    if find_user_by_email(email):
        return jsonify({"error": "Email already exists"}), 409
    
    new_id: int = max([u["id"] for u in users], default=0) + 1
    user: Dict[str, Any] = {
        "id": new_id,
        "name": name,
        "email": email,
        "phone": phone,
        "password": password
    }
    users.append(user)
    members.append(user)
    token: str = str(uuid.uuid4())
    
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
def login() -> Any:
    data: Dict[str, Any] = request.json or {}
    email: Optional[str] = data.get('email')
    password: Optional[str] = data.get('password')
    
    user: Optional[Dict[str, Any]] = find_user_by_email(email)
    if not user or user["password"] != password:
        return jsonify({"error": "Invalid credentials"}), 401
    
    token: str = str(uuid.uuid4())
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
def get_members() -> Any:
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
def get_contributions() -> Any:
    return jsonify({"contributions": contributions})


@app.route('/api/total-pot', methods=['GET'])
def total_pot() -> Any:
    total: int = sum(c["amount"] for c in contributions if c["status"] == "Completed")
    return jsonify({"totalPot": total})


@app.route('/api/mpesa/stk-push', methods=['POST'])
def mpesa_stk_push() -> Any:
    data: Dict[str, Any] = request.json or {}
    phone: Optional[str] = data.get('phone')
    amount: Optional[int] = data.get('amount')
    member_id: Optional[int] = data.get('memberId')
    
    if not phone or not amount:
        return jsonify({"error": "Phone and amount required"}), 400
    
    # Simulate STK success for demo (90% success rate)
    success: bool = random.random() > 0.1
    
    if success:
        new_contrib: Dict[str, Any] = {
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
def send_whatsapp() -> Any:
    data: Dict[str, Any] = request.json or {}
    phone: Optional[str] = data.get('phone')
    message: Optional[str] = data.get('message')
    
    # Log the WhatsApp message (simulation)
    print(f"\n[WHATSAPP SIMULATION]")
    print(f"To: {phone}")
    print(f"Message: {message}")
    print("-" * 50)
    
    return jsonify({
        "success": True,
        "simulated": True,
        "note": "WhatsApp notification logged. Frontend can also use wa.me link."
    })


@app.route('/api/health', methods=['GET'])
def health_check() -> Any:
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