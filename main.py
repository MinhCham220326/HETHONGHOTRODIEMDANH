# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from diemdanh import diemdanh_bp
from thongke import thongke_bp
from lichday import lichday_bp
from import_sv import import_bp
from soghi import soghi_bp  # ✅ BƯỚC 1: IMPORT BLUEPRINT MỚI
from db.conn import get_connection
from profile import profile_bp
# Khởi tạo ứng dụng Flask
app = Flask(__name__, static_folder='static')
app.secret_key = 'super_secret_key_for_oti6_project'
app.register_blueprint(profile_bp, url_prefix='/profile')

@app.template_filter('split')
def split_filter(value, delimiter=' '):
    return value.split(delimiter)

@app.context_processor
def inject_global_user():
    gv_dang_nhap = None
    if 'MAGV' in session:
        gv_dang_nhap = {
            'MAGV': session.get('MAGV'),
            'HOTENGV': session.get('HOTENGV')
        }
    return dict(gv_dang_nhap=gv_dang_nhap)

# Đăng ký các Blueprints
app.register_blueprint(thongke_bp)
app.register_blueprint(diemdanh_bp, url_prefix='/diemdanh')
app.register_blueprint(lichday_bp, url_prefix='/schedule')
app.register_blueprint(import_bp)
app.register_blueprint(soghi_bp, url_prefix='/soghi') 

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Vui lòng nhập đủ thông tin email và mật khẩu.'})

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM GIANG_VIEN WHERE EMAIL = %s AND MATKHAU = %s", (email, password))
    giang_vien = cursor.fetchone()
    cursor.close()
    conn.close()

    if giang_vien:
        session['MAGV'] = giang_vien['MAGV']
        session['HOTENGV'] = giang_vien['HOTENGV']
        return jsonify({
            'success': True, 
            'hotengv': giang_vien['HOTENGV']
        })
    else:
        return jsonify({'success': False, 'message': 'Email hoặc mật khẩu không đúng.'})

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/check_session')
def check_session():
    if 'MAGV' in session:
        return jsonify({'isLoggedIn': True, 'hotengv': session.get('HOTENGV')})
    return jsonify({'isLoggedIn': False})

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/thong-ke')
def thong_ke_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    return redirect(url_for('thongke.thong_ke'))

@app.route('/lich-day')
def lich_day_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    return redirect(url_for('lichday.show_schedule'))

@app.route('/import-sv')
def import_sv_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    return redirect(url_for('import_sv.import_sinh_vien'))

# ✅ BƯỚC 3: TẠO ROUTE TIỆN ÍCH CHO TRANG SỔ GHI
@app.route('/so-ghi')
def so_ghi_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    return redirect(url_for('soghi.show_soghi_page'))

@app.route('/tai-khoan')
def tai_khoan_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    # Chuyển hướng đến route chính trong blueprint
    return redirect(url_for('profile.show_profile'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)