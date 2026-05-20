from flask import Blueprint, render_template, request, jsonify
import requests
from models import db, SystemConfig, AccountRole
from config import OLD_APP_URL, INTERNAL_SECRET_TOKEN

sys_bp = Blueprint('system', __name__)

@sys_bp.route('/')
def index():
    config = SystemConfig.query.first()
    return render_template('index.html', core_group=config.core_group_name)

@sys_bp.route('/api/get_groups', methods=['GET'])
def get_groups():
    try:
        res = requests.get(f"{OLD_APP_URL}/api/get_bb_sp_groups", timeout=10)
        if res.status_code == 200: return jsonify(res.json())
        return jsonify({"status": "error", "message": "App cũ trả về lỗi HTTP"}), 500
    except Exception as e: return jsonify({"status": "error", "message": str(e)}), 500

@sys_bp.route('/api/get_accounts', methods=['GET'])
def get_accounts():
    group_name = request.args.get('group')
    if not group_name: return jsonify({"status": "error", "message": "Thiếu tên nhóm"}), 400
    try:
        headers = { 'X-Internal-Token': INTERNAL_SECRET_TOKEN }
        res = requests.get(f"{OLD_APP_URL}/api/internal/get_keys?group={group_name}", headers=headers, timeout=10)
        if res.status_code == 200:
            accounts = res.json().get('accounts', [])
            accounts_data = []
            for acc in accounts:
                email = acc.get('email')
                api_key = acc.get('api_key', '')
                masked_api = f"{api_key[:5]}***{api_key[-5:]}" if api_key and len(api_key) >= 10 else ("***" if api_key else "")
                record = AccountRole.query.filter_by(email=email).first()
                accounts_data.append({"email": email, "masked_api": masked_api, "role": record.role if record else 'none'})
            return jsonify({"status": "success", "accounts": accounts_data})
        return jsonify({"status": "error", "message": "App cũ trả về lỗi HTTP"}), 500
    except Exception as e: return jsonify({"status": "error", "message": str(e)}), 500

@sys_bp.route('/api/save_config', methods=['POST'])
def save_config():
    data = request.json
    try:
        config = SystemConfig.query.first()
        config.core_group_name = data.get('core_group')
        for acc in data.get('accounts', []):
            record = AccountRole.query.filter_by(email=acc['email']).first()
            if not record: db.session.add(AccountRole(email=acc['email'], role=acc['role']))
            else: record.role = acc['role']
        db.session.commit()
        return jsonify({"status": "success", "message": "Đã lưu cấu hình thành công!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@sys_bp.route('/api/get_proxy', methods=['GET'])
def get_proxy():
    config = SystemConfig.query.first()
    return jsonify({"status": "success", "proxy": {"ip": config.proxy_ip or "", "port": config.proxy_port or "", "user": config.proxy_user or "", "pass": config.proxy_pass or ""}})

@sys_bp.route('/api/save_proxy', methods=['POST'])
def save_proxy():
    try:
        config = SystemConfig.query.first()
        config.proxy_ip = request.json.get('ip')
        config.proxy_port = request.json.get('port')
        config.proxy_user = request.json.get('user')
        config.proxy_pass = request.json.get('pass')
        db.session.commit()
        return jsonify({"status": "success", "message": "Đã lưu Proxy!"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500