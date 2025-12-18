from flask import Flask, request, jsonify, session
from flask_cors import CORS
import os
import logging
from backend.database import init_db
from backend.auth import AuthManager
from backend.firewall_tool import FirewallManager
from backend.scanner_tool import SecurityScanner
from backend.password_manager_tool import PasswordManager
from backend.data_leak_tool import DataLeakMonitor
from backend.sandbox_tool import Sandbox

# Configure logging for Flask app
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app) # Enable CORS for all routes, useful for development with Electron
app.secret_key = os.urandom(24) # Secret key for session management

# Initialize database
init_db()

# Initialize tool managers
auth_manager = AuthManager()
firewall_manager = FirewallManager()
security_scanner = SecurityScanner()
password_manager = PasswordManager()
data_leak_monitor = DataLeakMonitor()
sandbox_tool = Sandbox()

# --- Authentication Routes ---
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not all([name, email, username, password]):
        return jsonify({"success": False, "message": "Missing data"}), 400

    if auth_manager.register_user(name, email, username, password):
        return jsonify({"success": True, "message": "Registration successful!"}), 201
    else:
        return jsonify({"success": False, "message": "Registration failed. Username or email might already exist."}), 409

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not all([username, password]):
        return jsonify({"success": False, "message": "Missing username or password"}), 400

    user = auth_manager.login_user(username, password)
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        logger.info(f"User {username} logged in. Session ID: {session['user_id']}")
        return jsonify({"success": True, "message": "Login successful!", "username": user['username']}), 200
    else:
        return jsonify({"success": False, "message": "Invalid username or password"}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return jsonify({"success": True, "message": "Logged out successfully"}), 200

def login_required(f):
    """Decorator to check if user is logged in."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"success": False, "message": "Unauthorized: Login required"}), 401
        return f(*args, **kwargs)
    return decorated_function

# --- Firewall Routes ---
@app.route('/api/firewall/status', methods=['GET'])
@login_required
def get_firewall_status():
    status = firewall_manager.get_status()
    return jsonify({"status": status}), 200

@app.route('/api/firewall/toggle', methods=['POST'])
@login_required
def toggle_firewall():
    new_status = firewall_manager.toggle_status()
    return jsonify({"success": True, "status": new_status}), 200

@app.route('/api/firewall/rules', methods=['GET'])
@login_required
def get_firewall_rules():
    rules = firewall_manager.get_rules()
    return jsonify({"rules": rules}), 200

@app.route('/api/firewall/add_rule', methods=['POST'])
@login_required
def add_firewall_rule():
    data = request.json
    app_name = data.get('appName')
    rule_type = data.get('ruleType') # e.g., "allow", "block"
    action = data.get('action') # This seems redundant with rule_type, check frontend usage

    if not all([app_name, rule_type, action]):
        return jsonify({"success": False, "message": "Missing rule data"}), 400
    
    if firewall_manager.add_rule(app_name, rule_type, action):
        return jsonify({"success": True, "message": "Rule added"}), 201
    else:
        return jsonify({"success": False, "message": "Failed to add rule"}), 500

# --- Security Scanner Routes ---
@app.route('/api/scanner/scan', methods=['POST'])
@login_required
def scan_system():
    data = request.json
    target_url = data.get('url')
    if not target_url:
        return jsonify({"success": False, "message": "Missing target URL"}), 400
    
    results = security_scanner.scan_url(target_url)
    if results.get('status') == 'failed':
        return jsonify({"success": False, "message": results.get('error', 'Scan failed'), "details": results}), 500
    return jsonify({"success": True, "results": results}), 200

# --- Password Manager Routes ---
@app.route('/api/password_manager/add', methods=['POST'])
@login_required
def add_password_entry():
    user_id = session.get('user_id')
    data = request.json
    website = data.get('website')
    username = data.get('username')
    password = data.get('password')

    if not all([website, username, password]):
        return jsonify({"success": False, "message": "Missing password entry data"}), 400
    
    if password_manager.add_password(user_id, website, username, password):
        return jsonify({"success": True, "message": "Password added"}), 201
    else:
        return jsonify({"success": False, "message": "Failed to add password"}), 500

@app.route('/api/password_manager/get', methods=['GET'])
@login_required
def get_password_entries():
    user_id = session.get('user_id')
    passwords = password_manager.get_passwords(user_id)
    # Note: password_hash is returned. Frontend should NOT display this directly.
    # For a real app, you'd decrypt on the client side or only return metadata.
    return jsonify({"success": True, "passwords": passwords}), 200

@app.route('/api/password_manager/delete/<int:password_id>', methods=['DELETE'])
@login_required
def delete_password_entry(password_id):
    user_id = session.get('user_id')
    if password_manager.delete_password(user_id, password_id):
        return jsonify({"success": True, "message": "Password deleted"}), 200
    else:
        return jsonify({"success": False, "message": "Failed to delete password or not authorized"}), 404

# --- Data Leak Alert Routes ---
@app.route('/api/data_leak/check', methods=['POST'])
@login_required
def check_data_leak():
    data = request.json
    email_or_phone = data.get('identity')
    if not email_or_phone:
        return jsonify({"success": False, "message": "Missing identity (email/phone)"}), 400
    
    # For simplicity, only email check is implemented in data_leak_tool.py
    # You'd extend it for phone numbers if needed.
    results = data_leak_monitor.check_email_breach(email_or_phone)
    
    if results.get('status') == 'error':
        return jsonify({"success": False, "message": results.get('message', 'Error checking leak'), "details": results}), 500
    return jsonify({"success": True, "results": results}), 200

# --- Sandbox Routes ---
@app.route('/api/sandbox/execute', methods=['POST'])
@login_required
def execute_sandbox_code():
    data = request.json
    code = data.get('code')
    timeout = data.get('timeout', 5) # Default timeout 5 seconds

    if not code:
        return jsonify({"success": False, "message": "No code provided"}), 400
    
    results = sandbox_tool.execute_python_code(code, timeout)
    
    if results.get('status') == 'error' or results.get('status') == 'timeout':
        return jsonify({"success": False, "message": results.get('error', 'Sandbox execution failed'), "details": results}), 500
    return jsonify({"success": True, "results": results}), 200

# --- General Security/Dashboard Routes (Placeholder for 'Security' tool) ---
@app.route('/api/security/status', methods=['GET'])
@login_required
def get_security_status():
    # This can be expanded to return overall security posture
    # e.g., antivirus status, last scan time, system integrity checks
    return jsonify({
        "success": True,
        "message": "Overall security status",
        "details": {
            "antivirus_status": "Active",
            "last_full_scan": "2023-10-26 10:00:00",
            "system_integrity": "OK",
            "firewall_status": firewall_manager.get_status(),
            "password_count": len(password_manager.get_passwords(session.get('user_id', -1))) # Requires user_id
        }
    }), 200

if __name__ == '__main__':
    # When running with Electron, Flask will be started by main.js
    # For standalone testing, you can run this file directly: python backend/app.py
    app.run(host='127.0.0.1', port=5000, debug=True) # debug=True for development
    logger.info("Flask app started on http://127.0.0.1:5000")

