from flask import (Blueprint, render_template, request, session, 
                   redirect, url_for, send_file, flash, jsonify)
from db.conn import get_connection
import pandas as pd
import io
import mysql.connector # 👈 THÊM IMPORT NÀY

thongke_bp = Blueprint('thongke', __name__)



@thongke_bp.route('/thong-ke')
def thong_ke():
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    # ▼▼▼ SỬA CÂU QUERY NÀY ▼▼▼
    cursor.execute("""
        SELECT 
            GML.ID_GV_MH_LH,  -- ➕ THÊM ID DUY NHẤT
            L.MALOPHOC, 
            L.TENLOPHOC, 
            M.TENMH, 
            COUNT(DISTINCT SV.MASV) AS so_sv
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        LEFT JOIN SV_DANGKY_HOCPHAN AS DK ON DK.ID_GV_MH_LH = GML.ID_GV_MH_LH
        LEFT JOIN SINH_VIEN AS SV ON SV.MASV = DK.MASV
        WHERE GML.MAGV = %s
        GROUP BY 
            GML.ID_GV_MH_LH, -- ➕ THÊM VÀO GROUP BY
            L.MALOPHOC, 
            L.TENLOPHOC, 
            M.TENMH 
        ORDER BY L.TENLOPHOC ASC
    """, (magv,))
    # ▲▲▲ KẾT THÚC SỬA QUERY ▲▲▲
    
    lop_list = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        'thongke.html',
        tong_sv=sum(l['so_sv'] for l in lop_list),
        tong_lop=len(lop_list),
        lop_list=lop_list
    )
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

@thongke_bp.route('/thong-ke/lop/<int:id_gv_mh_lh>')
def thong_ke_chi_tiet_lop(id_gv_mh_lh):
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 🔹 Lấy thông tin lớp học phần chính xác
    cursor.execute("""
        SELECT GML.ID_GV_MH_LH, L.MALOPHOC, L.TENLOPHOC, M.TENMH, GML.HOCKY, GML.NAMHOC
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        WHERE GML.ID_GV_MH_LH = %s AND GML.MAGV = %s
    """, (id_gv_mh_lh, magv))
    lop_info = cursor.fetchone()

    if not lop_info:
        cursor.close(); conn.close()
        flash("❌ Giảng viên không được phân công dạy lớp học phần này.", "danger")
        return redirect(url_for('thongke.thong_ke'))

    # 🔹 Lấy danh sách sinh viên thuộc lớp học phần
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK
        JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s
        ORDER BY SUBSTRING_INDEX(SV.HOTENSV, ' ', -1) ASC
    """, (id_gv_mh_lh,))
    students = cursor.fetchall()

    cursor.close()
    conn.close()

    if not students:
        flash("⚠️ Lớp học phần này chưa có sinh viên nào.", "warning")

    return render_template(
        'chitietlop.html',
        lop_info=lop_info,
        id_gv_mh_lh=id_gv_mh_lh,
        students=students,
        total_students=len(students)
    )

    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 🔹 Lấy thông tin lớp học phần giảng viên dạy
    cursor.execute("""
        SELECT GML.ID_GV_MH_LH, L.TENLOPHOC, M.TENMH
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON L.MALOPHOC = GML.MALOPHOC
        JOIN MON_HOC AS M ON M.MAMH = GML.MAMH
        WHERE GML.MAGV = %s AND GML.MALOPHOC = %s
    """, (magv, ma_lop_hoc))
    
    # ▼▼▼ SỬA LỖI TẠI ĐÂY ▼▼▼
    # 1. Đọc TẤT CẢ kết quả (dù chỉ mong đợi 1) để dọn sạch bộ đệm
    lop_results = cursor.fetchall()

    if not lop_results:
        cursor.close(); conn.close()
        flash("❌ Giảng viên không được phân công dạy lớp này.", "danger")
        return redirect(url_for('thongke.thong_ke'))

    # 2. Lấy thông tin lớp từ hàng đầu tiên trong danh sách kết quả
    lop_info = lop_results[0]
    # ▲▲▲ KẾT THÚC SỬA LỖI ▲▲▲

    id_gv_mh_lh = lop_info['ID_GV_MH_LH']

    # 🔹 Lấy danh sách sinh viên nếu có (Câu lệnh này bây giờ đã an toàn)
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK
        JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s
        ORDER BY SUBSTRING_INDEX(SV.HOTENSV, ' ', -1) ASC
    """, (id_gv_mh_lh,))
    students = cursor.fetchall()

    cursor.close()
    conn.close()

    # ✅ Cho phép hiển thị trang kể cả khi chưa có sinh viên
    if not students:
        flash("⚠️ Lớp này chưa có sinh viên nào được thêm.", "warning")

    return render_template(
        'chitietlop.html',
        lop_info=lop_info,
        ma_lop_hoc=ma_lop_hoc,
        students=students,
        total_students=len(students)
    )
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 🔹 Lấy thông tin lớp học phần giảng viên dạy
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
        flash("❌ Giảng viên không được phân công dạy lớp này.", "danger")
        return redirect(url_for('thongke.thong_ke'))

    id_gv_mh_lh = lop_info['ID_GV_MH_LH']

    # 🔹 Lấy danh sách sinh viên nếu có
    cursor.execute("""
        SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
        FROM SV_DANGKY_HOCPHAN AS DK
        JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
        WHERE DK.ID_GV_MH_LH = %s
        ORDER BY SUBSTRING_INDEX(SV.HOTENSV, ' ', -1) ASC
    """, (id_gv_mh_lh,))
    students = cursor.fetchall()

    cursor.close()
    conn.close()

    # ✅ Cho phép hiển thị trang kể cả khi chưa có sinh viên
    if not students:
        flash("⚠️ Lớp này chưa có sinh viên nào được thêm.", "warning")

    return render_template(
        'chitietlop.html',
        lop_info=lop_info,
        ma_lop_hoc=ma_lop_hoc,
        students=students,
        total_students=len(students)
    )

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

@thongke_bp.route('/thong-ke/lop/<int:id_gv_mh_lh>/export')
def export_lop(id_gv_mh_lh):
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # 🔹 Kiểm tra xem giảng viên có dạy lớp học phần này không
        cursor.execute("""
            SELECT L.TENLOPHOC, M.TENMH
            FROM GV_MH_LH AS GML
            JOIN LOP_HOC AS L ON GML.MALOPHOC = L.MALOPHOC
            JOIN MON_HOC AS M ON GML.MAMH = M.MAMH
            WHERE GML.ID_GV_MH_LH = %s AND GML.MAGV = %s
        """, (id_gv_mh_lh, magv))
        lop_info = cursor.fetchone()

        if not lop_info:
            flash("❌ Bạn không có quyền xuất danh sách lớp này.", "danger")
            return redirect(url_for('thongke.thong_ke'))

        # 🔹 Lấy danh sách sinh viên
        cursor.execute("""
            SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
            FROM SV_DANGKY_HOCPHAN AS DK
            JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
            WHERE DK.ID_GV_MH_LH = %s
        """, (id_gv_mh_lh,))
        sv_list = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    # 🔹 Xuất Excel
    df = pd.DataFrame(sv_list)
    df.rename(columns={
        'MASV': 'Mã Sinh Viên',
        'HOTENSV': 'Họ và Tên',
        'NGAYSINH': 'Ngày Sinh',
        'GIOITINH': 'Giới Tính'
    }, inplace=True)

    if not df.empty and 'Ngày Sinh' in df.columns:
        df['Ngày Sinh'] = pd.to_datetime(df['Ngày Sinh']).dt.strftime('%d/%m/%Y')

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='DanhSach')
        worksheet = writer.sheets['DanhSach']
        for i, col in enumerate(df.columns):
            worksheet.set_column(i, i, max(15, len(col) + 2))
    output.seek(0)

    filename = f"DanhSach_{lop_info['TENLOPHOC']}_{lop_info['TENMH']}.xlsx"
    return send_file(output, download_name=filename, as_attachment=True)

    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # 🔹 Lấy ID lớp học phần
        cursor.execute("SELECT ID_GV_MH_LH FROM GV_MH_LH WHERE MAGV = %s AND MALOPHOC = %s", (magv, ma_lop_hoc))
        rows = cursor.fetchall()   # ✅ Đọc toàn bộ kết quả, tránh lỗi "Unread result"
        if not rows:
            flash('❌ Bạn không có quyền xuất danh sách lớp này.', 'danger')
            return redirect(url_for('thongke.thong_ke'))

        id_gv_mh_lh = rows[0]['ID_GV_MH_LH']

        # 🔹 Lấy danh sách sinh viên
        cursor.execute("""
            SELECT SV.MASV, SV.HOTENSV, SV.NGAYSINH, SV.GIOITINH
            FROM SV_DANGKY_HOCPHAN AS DK 
            JOIN SINH_VIEN AS SV ON DK.MASV = SV.MASV
            WHERE DK.ID_GV_MH_LH = %s
        """, (id_gv_mh_lh,))
        sv_list = cursor.fetchall()

    except Exception as e:
        cursor.close()
        conn.close()
        flash(f'Lỗi khi truy vấn CSDL: {e}', 'danger')
        return redirect(url_for('thongke.thong_ke'))

    cursor.close()
    conn.close()

    # 🔹 Chuyển DataFrame và xuất Excel
    df = pd.DataFrame(sv_list)
    df.rename(columns={
        'MASV': 'Mã Sinh Viên',
        'HOTENSV': 'Họ và Tên',
        'NGAYSINH': 'Ngày Sinh',
        'GIOITINH': 'Giới Tính'
    }, inplace=True)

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

    return send_file(
        output,
        download_name=f'danh_sach_lop_{ma_lop_hoc}.xlsx',
        as_attachment=True,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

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

@thongke_bp.route('/them-lop', methods=['POST'])
def them_lop_hoc_submit():
    from flask import request, redirect, url_for, flash, session
    from db.conn import get_connection
    import mysql.connector

    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    mamh = request.form.get('mamh')
    malophoc = request.form.get('malophoc')  # ✅ tên khớp với HTML
    hocky = request.form.get('hocky')
    namhoc = request.form.get('namhoc')

    conn, cursor = None, None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 🧩 Kiểm tra dữ liệu lớp học phần
        if not all([mamh, malophoc, hocky, namhoc]):
            flash("⚠️ Vui lòng nhập đầy đủ thông tin lớp học phần!", "danger")
            return redirect(url_for('thongke.them_lop_hoc_form'))

        # 🧩 Kiểm tra trùng lớp
        cursor.execute("""
            SELECT 1 FROM GV_MH_LH 
            WHERE MAGV = %s AND MAMH = %s AND MALOPHOC = %s AND HOCKY = %s AND NAMHOC = %s
        """, (magv, mamh, malophoc, hocky, namhoc))
        if cursor.fetchone():
            flash("⚠️ Giảng viên này đã có lớp học phần này trong học kỳ này!", "danger")
            return redirect(url_for('thongke.them_lop_hoc_form'))

        # 🧩 Thêm lớp học phần mới
        cursor.execute("""
            INSERT INTO GV_MH_LH (MAGV, MAMH, MALOPHOC, HOCKY, NAMHOC)
            VALUES (%s, %s, %s, %s, %s)
        """, (magv, mamh, malophoc, hocky, namhoc))

        conn.commit()
        flash("✅ Thêm lớp học phần thành công!", "success")
        return redirect(url_for('thongke.thong_ke'))


    except mysql.connector.Error as err:
        if conn: conn.rollback()
        flash(f"❌ Lỗi CSDL: {err}", "danger")
    except Exception as e:
        if conn: conn.rollback()
        flash(f"❌ Lỗi hệ thống: {e}", "danger")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return redirect(url_for('thongke.them_lop_hoc_form'))

    """
    Xử lý thêm lớp học phần mới (chỉ dùng môn có sẵn).
    Nếu chọn 'Môn khác' thì chuyển hướng sang form thêm môn học.
    """
    from flask import request, redirect, url_for, flash, session
    from db.conn import get_connection
    import mysql.connector

    # 🔒 Kiểm tra đăng nhập
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    mamh = request.form.get('mamh')
    malop = request.form.get('malop')
    hocky = request.form.get('hocky')
    namhoc = request.form.get('namhoc')

    # 🧠 Nếu chọn "Môn khác" thì chuyển đến trang thêm môn học
    if mamh == "khac":
        flash("👉 Vui lòng thêm môn học mới trước khi tạo lớp học phần.", "info")
        return redirect(url_for('thongke.them_mon_form'))

    # 🔎 Kiểm tra dữ liệu hợp lệ
    if not all([mamh, malop, hocky, namhoc]):
        flash("⚠️ Vui lòng nhập đầy đủ thông tin lớp học phần!", "danger")
        return redirect(url_for('thongke.them_lop_hoc_form'))

    conn, cursor = None, None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 🧩 1️⃣ Kiểm tra xem GV - Môn - Lớp này đã tồn tại trong học kỳ đó chưa
        cursor.execute("""
            SELECT 1 FROM GV_MH_LH 
            WHERE MAGV = %s AND MAMH = %s AND MALOPHOC = %s AND HOCKY = %s AND NAMHOC = %s
        """, (magv, mamh, malop, hocky, namhoc))
        if cursor.fetchone():
            flash("⚠️ Giảng viên này đã có lớp học phần này trong học kỳ này!", "danger")
            return redirect(url_for('thongke.them_lop_hoc_form'))

        # 🧩 2️⃣ Thêm lớp học phần mới
        cursor.execute("""
            INSERT INTO GV_MH_LH (MAGV, MAMH, MALOPHOC, HOCKY, NAMHOC)
            VALUES (%s, %s, %s, %s, %s)
        """, (magv, mamh, malop, hocky, namhoc))
        conn.commit()

        flash("✅ Thêm lớp học phần thành công!", "success")
        return redirect(url_for('thongke.thong_ke'))


    except mysql.connector.Error as err:
        if conn: conn.rollback()
        flash(f"❌ Lỗi CSDL: {err}", "danger")
    except Exception as e:
        if conn: conn.rollback()
        flash(f"❌ Lỗi hệ thống: {e}", "danger")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # Quay lại form nếu lỗi
    return redirect(url_for('thongke.them_lop_hoc_form'))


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

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', id_gv_mh_lh=id_gv_mh_lh))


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
        # 🔹 1️⃣ Lấy danh sách tất cả các buổi điểm danh thuộc lớp học phần này
        cursor.execute("SELECT MADIEMDANH FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        danh_sach_diemdanh = cursor.fetchall()

        # 🔹 2️⃣ Xóa toàn bộ chi tiết điểm danh của sinh viên này trong các buổi đó
        for row in danh_sach_diemdanh:
            madiemdanh = row['MADIEMDANH']
            cursor.execute("DELETE FROM CHITIET_DIEMDANH WHERE MASV = %s AND MADIEMDANH = %s", (masv, madiemdanh))

        # 🔹 3️⃣ Xóa sinh viên khỏi bảng đăng ký học phần
        cursor.execute("DELETE FROM SV_DANGKY_HOCPHAN WHERE MASV = %s AND ID_GV_MH_LH = %s", (masv, id_gv_mh_lh))

        conn.commit()
        flash(f'✅ Đã xóa sinh viên {masv} khỏi lớp học phần và toàn bộ dữ liệu điểm danh.', 'success')

    except Exception as e:
        conn.rollback()
        flash(f'❌ Lỗi khi xóa sinh viên: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', id_gv_mh_lh=id_gv_mh_lh))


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

    return redirect(url_for('thongke.thong_ke_chi_tiet_lop', id_gv_mh_lh=id_gv_mh_lh))
   

@thongke_bp.route('/thong-ke/xoa-lop/<int:id_gv_mh_lh>')
def xoa_lop_hoc(id_gv_mh_lh):  # ✅ SỬA: tham số đúng là id_gv_mh_lh, không phải ma_lop_hoc
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # ✅ Xác thực quyền xóa dựa trên ID_GV_MH_LH thay vì MALOPHOC
        cursor.execute("""
            SELECT ID_GV_MH_LH, MALOPHOC 
            FROM GV_MH_LH 
            WHERE ID_GV_MH_LH = %s AND MAGV = %s
        """, (id_gv_mh_lh, magv))
        lop = cursor.fetchone()

        if not lop:
            flash('❌ Bạn không có quyền xóa lớp học này.', 'danger')
            cursor.close()
            conn.close()
            return redirect(url_for('thongke.thong_ke'))

        ma_lop_hoc = lop['MALOPHOC']  # giữ lại để hiển thị flash message

        # 🔹 Xóa dữ liệu liên quan đến lớp học phần này
        cursor.execute("SELECT MADIEMDANH FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        danh_sach_dd = cursor.fetchall()

        # Xóa chi tiết điểm danh
        for row in danh_sach_dd:
            cursor.execute("DELETE FROM CHITIET_DIEMDANH WHERE MADIEMDANH = %s", (row['MADIEMDANH'],))

        # Xóa bảng chính
        cursor.execute("DELETE FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        cursor.execute("DELETE FROM SV_DANGKY_HOCPHAN WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        cursor.execute("DELETE FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))

        conn.commit()
        flash(f'✅ Đã xóa lớp học {ma_lop_hoc} và toàn bộ dữ liệu liên quan.', 'success')

    except Exception as e:
        conn.rollback()
        flash(f'❌ Lỗi khi xóa lớp học: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke'))
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    magv = session['MAGV']
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # 🔹 Lấy danh sách lớp học phần mà giảng viên này dạy lớp đó
        cursor.execute("SELECT ID_GV_MH_LH FROM GV_MH_LH WHERE MAGV = %s AND MALOPHOC = %s", (magv, ma_lop_hoc))
        lop = cursor.fetchone()
        if not lop:
            flash('❌ Bạn không có quyền xóa lớp học này.', 'danger')
            return redirect(url_for('thongke.thong_ke'))

        id_gv_mh_lh = lop['ID_GV_MH_LH']

        # 🔹 Xóa dữ liệu liên quan: CHITIET_DIEMDANH, DIEM_DANH, SV_DANGKY_HOCPHAN
        cursor.execute("SELECT MADIEMDANH FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        danh_sach_dd = cursor.fetchall()
        for row in danh_sach_dd:
            cursor.execute("DELETE FROM CHITIET_DIEMDANH WHERE MADIEMDANH = %s", (row['MADIEMDANH'],))
        cursor.execute("DELETE FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        cursor.execute("DELETE FROM SV_DANGKY_HOCPHAN WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))

        # 🔹 Cuối cùng xóa lớp học phần khỏi GV_MH_LH
        cursor.execute("DELETE FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))

        conn.commit()
        flash(f'✅ Đã xóa lớp học {ma_lop_hoc} và toàn bộ dữ liệu liên quan.', 'success')

    except Exception as e:
        conn.rollback()
        flash(f'❌ Lỗi khi xóa lớp học: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('thongke.thong_ke'))

# ============================================
# 🔹 FORM & XỬ LÝ THÊM MÔN HỌC MỚI
# ============================================

@thongke_bp.route('/them-mon', methods=['GET'])
def them_mon_form():
    """Hiển thị form thêm môn học mới"""
    return render_template('them_mon_hoc.html')


@thongke_bp.route('/them-mon', methods=['POST'])
def them_mon_submit():
    """Xử lý thêm môn học mới vào CSDL"""
    from flask import request, redirect, url_for, flash
    from db.conn import get_connection
    import mysql.connector

    mamh = request.form.get('mamh').strip()
    tenmh = request.form.get('tenmh').strip()
    sotiet = request.form.get('sotiet')

    if not mamh or not tenmh or not sotiet:
        flash("⚠️ Vui lòng nhập đầy đủ thông tin môn học!", "danger")
        return redirect(url_for('thongke.them_mon_form'))

    conn, cursor = None, None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Kiểm tra trùng mã môn
        cursor.execute("SELECT MAMH FROM MON_HOC WHERE MAMH = %s", (mamh,))
        if cursor.fetchone():
            flash(f"❌ Mã môn học '{mamh}' đã tồn tại!", "danger")
            return redirect(url_for('thongke.them_mon_form'))

        # Thêm môn học mới
        cursor.execute("""
            INSERT INTO MON_HOC (MAMH, TENMH, TONGSOTIET)
            VALUES (%s, %s, %s)
        """, (mamh, tenmh, sotiet))
        conn.commit()

        flash(f"✅ Đã thêm môn học mới: {mamh} - {tenmh} ({sotiet} tiết).", "success")
        return redirect(url_for('thongke.them_lop_hoc_form'))

    except mysql.connector.Error as err:
        if conn: conn.rollback()
        flash(f"❌ Lỗi CSDL: {err}", "danger")
    except Exception as e:
        if conn: conn.rollback()
        flash(f"❌ Lỗi hệ thống: {e}", "danger")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return redirect(url_for('thongke.them_mon_form'))
