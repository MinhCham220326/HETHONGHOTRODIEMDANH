# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from db.conn import get_connection
import mysql.connector
import traceback

# Tạo Blueprint cho chức năng profile
profile_bp = Blueprint('profile', __name__, template_folder='templates')

@profile_bp.route('/tai-khoan')
def show_profile():
    """
    (GET) Hiển thị trang thông tin tài khoản.
    """
    if 'MAGV' not in session:
        return redirect(url_for('index'))
    
    magv = session.get('MAGV')
    gv_data = None
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Truy vấn thông tin từ bảng GIANG_VIEN 
        cursor.execute("SELECT MAGV, HOTENGV, TRINHDO, CHUYENMON, EMAIL, SDT FROM GIANG_VIEN WHERE MAGV = %s", (magv,))
        gv_data = cursor.fetchone()
    
    except Exception as e:
        print("Lỗi khi lấy thông tin giảng viên:")
        traceback.print_exc()
        flash('Không thể tải thông tin tài khoản.', 'danger')
        
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
        
    if gv_data is None:
        # Nếu không tìm thấy data (dù đã đăng nhập), bắt ra lỗi
        session.clear()
        return redirect(url_for('index'))
        
    return render_template('profile.html', gv=gv_data)

@profile_bp.route('/tai-khoan/cap-nhat-thong-tin', methods=['POST'])
def update_profile():
    """
    (POST) Xử lý cập nhật thông tin cá nhân.
    """
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session.get('MAGV')
    
    # Lấy dữ liệu từ form
    hotengv = request.form.get('hotengv')
    email = request.form.get('email')
    trinhdo = request.form.get('trinhdo')
    chuyenmon = request.form.get('chuyenmon')
    sdt = request.form.get('sdt')

    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Câu lệnh UPDATE cho bảng GIANG_VIEN 
        sql_update = """
            UPDATE GIANG_VIEN 
            SET HOTENGV = %s, EMAIL = %s, TRINHDO = %s, CHUYENMON = %s, SDT = %s
            WHERE MAGV = %s
        """
        cursor.execute(sql_update, (hotengv, email, trinhdo, chuyenmon, sdt, magv))
        conn.commit()
        
        # Cập nhật lại session nếu tên thay đổi
        session['HOTENGV'] = hotengv
        
        flash('Cập nhật thông tin thành công!', 'success')
        
    except mysql.connector.Error as err:
        conn.rollback()
        if err.errno == 1062: # Lỗi 'Duplicate entry' cho email [cite: 2]
            flash('Cập nhật thất bại: Email này đã được sử dụng.', 'danger')
        else:
            flash(f'Lỗi CSDL: {err}', 'danger')
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        flash('Có lỗi xảy ra khi cập nhật.', 'danger')
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return redirect(url_for('profile.show_profile'))

@profile_bp.route('/tai-khoan/doi-mat-khau', methods=['POST'])
def update_password():
    """
    (POST) Xử lý đổi mật khẩu.
    """
    if 'MAGV' not in session:
        return redirect(url_for('index'))
        
    magv = session.get('MAGV')
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')

    if new_password != confirm_password:
        flash('Mật khẩu mới không khớp. Vui lòng nhập lại.', 'danger')
        return redirect(url_for('profile.show_profile'))

    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # 1. Kiểm tra mật khẩu cũ (dựa theo logic file main.py của bạn)
        # Bảng GIANG_VIEN [cite: 2]
        cursor.execute("SELECT MATKHAU FROM GIANG_VIEN WHERE MAGV = %s", (magv,))
        gv = cursor.fetchone()
        
        if not gv or gv['MATKHAU'] != old_password:
            flash('Mật khẩu cũ không chính xác.', 'danger')
            return redirect(url_for('profile.show_profile'))

        # 2. Cập nhật mật khẩu mới
        # Bảng GIANG_VIEN [cite: 2]
        cursor.execute("UPDATE GIANG_VIEN SET MATKHAU = %s WHERE MAGV = %s", (new_password, magv))
        conn.commit()
        
        flash('Đổi mật khẩu thành công!', 'success')
        
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        flash('Có lỗi xảy ra khi đổi mật khẩu.', 'danger')
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
        
    return redirect(url_for('profile.show_profile'))