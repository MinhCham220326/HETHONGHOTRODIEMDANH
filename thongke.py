from flask import (Blueprint, render_template, request, session, 
                   redirect, url_for, send_file, flash, jsonify)
from db.conn import get_connection
import pandas as pd
import io
import mysql.connector # 👈 THÊM IMPORT NÀY

thongke_bp = Blueprint('thongke', __name__)

# ▼▼▼ THAY ĐỔI QUAN TRỌNG ▼▼▼
# ✅ Đã XÓA hàm @thongke_bp.app_context_processor ở đây vì nó đã được chuyển ra main.py
# ▲▲▲ KẾT THÚC THAY ĐỔI ▲▲▲

@thongke_bp.route('/thong-ke')
def thong_ke():
    # ✅ SỬA: Chuyển hướng về trang chủ 'index' nếu chưa đăng nhập
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT L.MALOPHOC, L.TENLOPHOC, M.TENMH, COUNT(DISTINCT SV.MASV) AS so_sv
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        LEFT JOIN SV_DANGKY_HOCPHAN AS DK ON DK.ID_GV_MH_LH = GML.ID_GV_MH_LH
        LEFT JOIN SINH_VIEN AS SV ON SV.MASV = DK.MASV
        WHERE GML.MAGV = %s
        GROUP BY L.MALOPHOC, L.TENLOPHOC, M.TENMH ORDER BY L.TENLOPHOC ASC
    """, (magv,))
    lop_list = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        'thongke.html',
        tong_sv=sum(l['so_sv'] for l in lop_list),
        tong_lop=len(lop_list),
        lop_list=lop_list
    )

@thongke_bp.route('/thong-ke/lop/<ma_lop_hoc>')
def thong_ke_chi_tiet_lop(ma_lop_hoc):
    # ✅ SỬA: Chuyển hướng về trang chủ 'index' nếu chưa đăng nhập
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT GML.ID_GV_MH_LH, L.TENLOPHOC, M.TENMH
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        WHERE GML.MAGV = %s AND GML.MALOPHOC = %s
    """, (magv, ma_lop_hoc))

    # ▼▼▼▼▼ [SỬA LỖI] THAY ĐỔI 2 DÒNG TIẾP THEO ▼▼▼▼▼
    # 1. Đọc TẤT CẢ kết quả từ câu lệnh 1 để dọn sạch bộ đệm
    lop_results = cursor.fetchall() 

    if not lop_results:
    # ▲▲▲▲▲ KẾT THÚC SỬA LỖI ▲▲▲▲▲
        
        cursor.close(); conn.close()
        return render_template('chitietlop.html', students=[],
                               lop_info={'TENLOPHOC': ma_lop_hoc, 'TENMH': 'Không rõ'},
                               message="❌ Giảng viên không được phân công dạy lớp này.")
    
    # 2. Lấy hàng đầu tiên từ danh sách kết quả đã đọc
    lop_info = lop_results[0] 
    
    id_gv_mh_lh = lop_info['ID_GV_MH_LH']
    
    # Bây giờ con trỏ đã sạch và câu lệnh 2 (dòng 66 cũ) sẽ chạy an toàn
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s ORDER BY SUBSTRING_INDEX(SV.HOTENSV, ' ', -1) ASC
    """, (id_gv_mh_lh,))
    students = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('chitietlop.html', lop_info=lop_info, ma_lop_hoc=ma_lop_hoc,
                           students=students, total_students=len(students))
    # ✅ SỬA: Chuyển hướng về trang chủ 'index' nếu chưa đăng nhập
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT GML.ID_GV_MH_LH, L.TENLOPHOC, M.TENMH
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        WHERE GML.MAGV = %s AND GML.MALOPHOC = %s
    """, (magv, ma_lop_hoc))
    lop_info = cursor.fetchone()
    if not lop_info:
        cursor.close(); conn.close()
        return render_template('chitietlop.html', students=[],
                               lop_info={'TENLOPHOC': ma_lop_hoc, 'TENMH': 'Không rõ'},
                               message="❌ Giảng viên không được phân công dạy lớp này.")
    id_gv_mh_lh = lop_info['ID_GV_MH_LH']
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s ORDER BY SUBSTRING_INDEX(SV.HOTENSV, ' ', -1) ASC
    """, (id_gv_mh_lh,))
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('chitietlop.html', lop_info=lop_info, ma_lop_hoc=ma_lop_hoc,
                           students=students, total_students=len(students))

@thongke_bp.route('/thong-ke/lop/<ma_lop_hoc>/export')
def export_lop(ma_lop_hoc):
    # ✅ SỬA: Chuyển hướng về trang chủ 'index' nếu chưa đăng nhập
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT ID_GV_MH_LH FROM GV_MH_LH WHERE MAGV = %s AND MALOPHOC = %s", (magv, ma_lop_hoc))
    row = cursor.fetchone()
    if not row:
        cursor.close(); conn.close()
        return "❌ Bạn không có quyền xuất danh sách lớp này.", 403
    id_gv_mh_lh = row['ID_GV_MH_LH']
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s
    """, (id_gv_mh_lh,))
    sv_list = cursor.fetchall()
    cursor.close()
    conn.close()
    
    df = pd.DataFrame(sv_list)
    df.rename(columns={'MASV': 'Mã Sinh Viên', 'HOTENSV': 'Họ và Tên', 'NGAYSINH': 'Ngày Sinh', 'GIOITINH': 'Giới Tính'}, inplace=True)
    if not df.empty and 'Ngày Sinh' in df.columns:
        df['Ngày Sinh'] = pd.to_datetime(df['Ngày Sinh']).dt.strftime('%d/%m/%Y')
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name=f'Lop_{ma_lop_hoc}')
        worksheet = writer.sheets[f'Lop_{ma_lop_hoc}']
        for i, col in enumerate(df.columns):
            col_width = max(df[col].astype(str).map(len).max(), len(col)) + 2
            worksheet.set_column(i, i, col_width)
    output.seek(0)
    return send_file(output, download_name=f'danh_sach_lop_{ma_lop_hoc}.xlsx', as_attachment=True,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

# ============================================================
# ➕ (MỚI) THÊM LỚP HỌC (LỚP HỌC PHẦN)
# ============================================================

@thongke_bp.route('/thong-ke/them-lop', methods=['GET'])
def them_lop_hoc_form():
    """ (GET) Hiển thị form để thêm lớp học phần mới """
    if 'MAGV' not in session:
        return redirect(url_for('index'))
    
    conn = None
    cursor = None
    danh_sach_mon_hoc = []
    danh_sach_lop = []
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Lấy danh sách Môn học
        cursor.execute("SELECT MAMH, TENMH FROM MON_HOC ORDER BY TENMH")
        danh_sach_mon_hoc = cursor.fetchall()
        
        # Lấy danh sách Lớp học (hành chính)
        cursor.execute("SELECT MALOPHOC, TENLOPHOC FROM LOP_HOC ORDER BY TENLOPHOC")
        danh_sach_lop = cursor.fetchall()
        
    except Exception as e:
        flash(f'Lỗi khi tải dữ liệu cho form: {e}', 'danger')
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
            
    return render_template('them_lop_hoc.html', 
                           danh_sach_mon_hoc=danh_sach_mon_hoc,
                           danh_sach_lop=danh_sach_lop)

@thongke_bp.route('/thong-ke/them-lop', methods=['POST'])
def them_lop_hoc_submit():
    """ (POST) Xử lý việc thêm lớp học phần vào bảng GV_MH_LH """
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    mamh = request.form.get('mamh')
    malophoc = request.form.get('malophoc')
    hocky = request.form.get('hocky')
    namhoc = request.form.get('namhoc')

    if not all([mamh, malophoc, hocky, namhoc]):
        flash('Vui lòng điền đầy đủ thông tin.', 'danger')
        return redirect(url_for('thongke.them_lop_hoc_form'))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        # Thêm bản ghi mới vào bảng GV_MH_LH
        sql = """
            INSERT INTO GV_MH_LH (MAGV, MAMH, MALOPHOC, HOCKY, NAMHOC)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (magv, mamh, malophoc, hocky, namhoc))
        conn.commit()
        flash('Thêm lớp học phần thành công!', 'success')
    except mysql.connector.Error as err:
        conn.rollback()
        # Bắt lỗi trùng lặp nếu Giảng viên đó đã dạy môn đó cho lớp đó trong học kỳ đó
        if err.errno == 1062: 
            flash('Lỗi: Lớp học phần này (GV, Môn, Lớp, Học kỳ) đã tồn tại.', 'danger')
        else:
            flash(f'Lỗi CSDL: {err}', 'danger')
    except Exception as e:
        conn.rollback()
        flash(f'Lỗi không xác định: {e}', 'danger')
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # Quay về trang thống kê
    return redirect(url_for('thongke.thong_ke'))

# ============================================================
# (Các route bên dưới được giữ nguyên)
# ============================================================

@thongke_bp.route('/them-sinh-vien/<int:id_gv_mh_lh>', methods=['POST'])
def them_sinh_vien_vao_lop(id_gv_mh_lh):
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    # Lấy thông tin từ form
    masv = request.form.get('masv')
    hotensv = request.form.get('hotensv')
    ngaysinh = request.form.get('ngaysinh') # Sẽ ở dạng 'YYYY-MM-DD'
    gioitinh = request.form.get('gioitinh')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy mã lớp học hành chính để lưu vào bảng SINH_VIEN
    cursor.execute("SELECT MALOPHOC FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
    lop_info = cursor.fetchone()
    if not lop_info:
        flash('Lớp học phần không tồn tại!', 'danger')
        cursor.close()
        conn.close()
        return redirect(url_for('thongke.thong_ke'))
    
    ma_lop_hoc_hanh_chinh = lop_info['MALOPHOC']
    
    try:
        # Bước 1: Thêm hoặc cập nhật thông tin sinh viên vào bảng SINH_VIEN
        sql_sv = """
            INSERT INTO SINH_VIEN (MASV, HOTENSV, NGAYSINH, GIOITINH, MALOPHOC)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
                HOTENSV=VALUES(HOTENSV), NGAYSINH=VALUES(NGAYSINH),
                GIOITINH=VALUES(GIOITINH)
        """
        cursor.execute(sql_sv, (masv, hotensv, ngaysinh if ngaysinh else None, gioitinh, ma_lop_hoc_hanh_chinh))

        # Bước 2: Ghi danh sinh viên vào lớp học phần này
        sql_enroll = "INSERT IGNORE INTO SV_DANGKY_HOCPHAN (MASV, ID_GV_MH_LH) VALUES (%s, %s)"
        cursor.execute(sql_enroll, (masv, id_gv_mh_lh))

        conn.commit()
        flash(f'Đã thêm/cập nhật sinh viên {hotensv} thành công!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Lỗi khi thêm sinh viên: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', ma_lop_hoc=ma_lop_hoc_hanh_chinh))

#============================================================
# ➖ XÓA SINH VIÊN KHỎI LỚP HỌC PHẦN
#============================================================
@thongke_bp.route('/xoa-sinh-vien/<int:id_gv_mh_lh>/<masv>')
def xoa_sinh_vien_khoi_lop(id_gv_mh_lh, masv):
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy mã lớp học để chuyển hướng về đúng trang
    cursor.execute("SELECT MALOPHOC FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
    lop_info = cursor.fetchone()
    if not lop_info:
        flash('Lớp học phần không tồn tại!', 'danger')
        cursor.close()
        conn.close()
        return redirect(url_for('thongke.thong_ke'))
        
    ma_lop_hoc_hanh_chinh = lop_info['MALOPHOC']

    try:
        # Quan trọng: Chỉ xóa đăng ký học phần, không xóa sinh viên khỏi hệ thống
        sql = "DELETE FROM SV_DANGKY_HOCPHAN WHERE MASV = %s AND ID_GV_MH_LH = %s"
        cursor.execute(sql, (masv, id_gv_mh_lh))
        conn.commit()
        flash(f'Đã xóa sinh viên có mã {masv} khỏi lớp học phần.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Lỗi khi xóa sinh viên: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', ma_lop_hoc=ma_lop_hoc_hanh_chinh))

@thongke_bp.route('/api/get-student-info/<masv>')
def get_student_info(masv):
    if 'MAGV' not in session:
        return jsonify({'success': False, 'message': 'Phiên đăng nhập hết hạn'}), 401

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT MASV, HOTENSV, NGAYSINH, GIOITINH FROM SINH_VIEN WHERE MASV = %s", (masv,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()

    if student:
        # Chuyển đổi datetime object thành chuỗi để gửi qua JSON
        if student.get('NGAYSINH'):
            student['NGAYSINH'] = student['NGAYSINH'].isoformat()
        return jsonify({'success': True, 'student': student})
    else:
        return jsonify({'success': False, 'message': 'Không tìm thấy sinh viên'}), 404

#============================================================
# 💾 CẬP NHẬT THÔNG TIN SINH VIÊN
#============================================================
@thongke_bp.route('/sua-sinh-vien/<int:id_gv_mh_lh>/<masv>', methods=['POST'])
def sua_sinh_vien(id_gv_mh_lh, masv):
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    # Lấy thông tin từ form
    hotensv = request.form.get('hotensv')
    ngaysinh = request.form.get('ngaysinh')
    gioitinh = request.form.get('gioitinh')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy mã lớp học để chuyển hướng về đúng trang
    cursor.execute("SELECT MALOPHOC FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
    lop_info = cursor.fetchone()
    if not lop_info:
        flash('Lớp học phần không tồn tại!', 'danger')
        cursor.close()
        conn.close()
        return redirect(url_for('thongke.thong_ke'))
        
    ma_lop_hoc_hanh_chinh = lop_info['MALOPHOC']

    try:
        sql = """
            UPDATE SINH_VIEN 
            SET HOTENSV = %s, NGAYSINH = %s, GIOITINH = %s 
            WHERE MASV = %s
        """
        cursor.execute(sql, (hotensv, ngaysinh if ngaysinh else None, gioitinh, masv))
        conn.commit()
        flash(f'Cập nhật thông tin sinh viên {hotensv} thành công!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Lỗi khi cập nhật: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', ma_lop_hoc=ma_lop_hoc_hanh_chinh))                                                                                                                                                                                                                                                                                                                                     