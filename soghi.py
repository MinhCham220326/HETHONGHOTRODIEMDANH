# -*- coding: utf-8 -*-
from flask import (Blueprint, render_template, session, redirect, 
                   url_for, request, flash, send_file, jsonify)
from db.conn import get_connection
import traceback
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from io import BytesIO

soghi_bp = Blueprint('soghi', __name__)

# --- CÁC HÀM LẤY DỮ LIỆU (Tách ra để tái sử dụng) ---
def get_soghi_data(id_gv_mh_lh):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # --- 1. Lấy thông tin chung ---
        sql_header = """
            SELECT 
                gml.HOCKY, gml.NAMHOC, lh.TENLOPHOC, mh.TENMH, mh.TONGSOTIET,
                gv.HOTENGV, gv.SDT, gv.EMAIL
            FROM GV_MH_LH gml
            JOIN MON_HOC mh ON gml.MAMH = mh.MAMH
            JOIN LOP_HOC lh ON gml.MALOPHOC = lh.MALOPHOC
            JOIN GIANG_VIEN gv ON gml.MAGV = gv.MAGV
            WHERE gml.ID_GV_MH_LH = %s
        """
        cursor.execute(sql_header, (id_gv_mh_lh,))
        info = cursor.fetchone()
        if not info:
            return None, None, []

        # --- 2. Lấy tổng số sinh viên thực tế ---
        cursor.execute("""
            SELECT COUNT(DISTINCT MASV) AS total_students 
            FROM SV_DANGKY_HOCPHAN 
            WHERE ID_GV_MH_LH = %s
        """, (id_gv_mh_lh,))
        total_students = cursor.fetchone()['total_students']

        header_data = {
            'semester': info['HOCKY'],
            'academic_year': info['NAMHOC'],
            'class_name': info['TENLOPHOC'],
            'course_name': info['TENMH'],
            'total_students': total_students,
            'total_hours': info['TONGSOTIET']
        }

        giang_vien_data = {
            'gv1_name': info['HOTENGV'],
            'gv1_phone': info['SDT'],
            'gv1_email': info['EMAIL']
        }

        # --- 3. Lấy danh sách các buổi điểm danh ---
        sql_sessions = """
            SELECT 
                dd.MADIEMDANH, 
                DATE_FORMAT(dd.NGAYDIEMDANH, '%Y-%m-%d') AS ngay,
                ph.TENPHONGHOC AS room,
                TIME_FORMAT(ch.GIOBD, '%H:%i') AS gio_bd,
                TIME_FORMAT(ch.GIOKT, '%H:%i') AS gio_kt
            FROM DIEM_DANH dd
            JOIN PHONG_HOC ph ON dd.MAPHONGHOC = ph.MAPHONGHOC
            JOIN CA_HOC ch ON dd.MACAHOC = ch.MACAHOC
            WHERE dd.ID_GV_MH_LH = %s
            ORDER BY dd.NGAYDIEMDANH ASC
        """
        cursor.execute(sql_sessions, (id_gv_mh_lh,))
        sessions = cursor.fetchall()

        buoi_list = []
        for session_item in sessions:
            madiemdanh = session_item['MADIEMDANH']

            # --- 4. Đếm chính xác số SV có mặt và vắng (loại trùng MASV) ---
            cursor.execute("""
                SELECT 
                    MASV,
                    MAX(CASE WHEN TRANGTHAI = 'Có mặt' THEN 1 ELSE 0 END) AS CO_MAT,
                    MAX(CASE WHEN TRANGTHAI IN ('Vắng', 'Vắng mặt') THEN 1 ELSE 0 END) AS VANG
                FROM CHITIET_DIEMDANH
                WHERE MADIEMDANH = %s
                GROUP BY MASV
            """, (madiemdanh,))
            rows = cursor.fetchall()

            present_count = sum(1 for r in rows if r['CO_MAT'] == 1)
            absent_count = sum(1 for r in rows if r['CO_MAT'] == 0 and r['VANG'] == 1)

            # --- 5. Lấy danh sách sinh viên vắng ---
            cursor.execute("""
                SELECT DISTINCT sv.HOTENSV 
                FROM CHITIET_DIEMDANH cdd 
                JOIN SINH_VIEN sv ON cdd.MASV = sv.MASV
                WHERE cdd.MADIEMDANH = %s 
                  AND (cdd.TRANGTHAI = 'Vắng' OR cdd.TRANGTHAI = 'Vắng mặt')
            """, (madiemdanh,))
            absent_students = [row['HOTENSV'] for row in cursor.fetchall()]

            # --- 6. Chuỗi tiết học ---
            tiet_hoc_str = f"{session_item['gio_bd']} - {session_item['gio_kt']}"

            # --- 7. Ghi vào danh sách buổi ---
            buoi_list.append({
                'ngay': session_item['ngay'],
                'room': session_item['room'],
                'present': present_count,
                'absent': absent_count,
                'absent_list': ', '.join(absent_students),
                'tiet_hoc': tiet_hoc_str,
                'content': '',
                'feedback': '',
                'device_status': 'Tốt'
            })

        return header_data, giang_vien_data, buoi_list

    except Exception as e:
        print(f"Lỗi trong get_soghi_data: {str(e)}\n{traceback.format_exc()}")
        return None, None, []
    finally:
        cursor.close()
        conn.close()

# --- CÁC ROUTE (Không thay đổi) ---

@soghi_bp.route('/so-ghi')
def show_soghi_page():
    if 'MAGV' not in session: return redirect(url_for('index'))
    id_gv_mh_lh = request.args.get('id_gv_mh_lh', type=int)
    if not id_gv_mh_lh:
        flash('Không tìm thấy thông tin lớp học phần.', 'error')
        return redirect(url_for('diemdanh.diemdanh'))

    header_data, giang_vien_data, buoi_list = get_soghi_data(id_gv_mh_lh)
    if not header_data:
        flash('Mã lớp học phần không hợp lệ hoặc không tồn tại.', 'error')
        return redirect(url_for('diemdanh.diemdanh'))

    return render_template('soghi.html', header=header_data, giang_vien=giang_vien_data, buoi_list=buoi_list, malopmh=id_gv_mh_lh)

# --- HÀM XUẤT EXCEL (Cập nhật để lấy dữ liệu từ người dùng nhập) ---
@soghi_bp.route('/export-excel', methods=['POST']) # ✅ THAY ĐỔI 3: Chuyển sang method POST
def export_excel():
    if 'MAGV' not in session: return redirect(url_for('index'))

    # ✅ THAY ĐỔI 4: Lấy dữ liệu người dùng nhập từ form gửi lên
    data = request.get_json()
    id_gv_mh_lh = data.get('malopmh')
    records = data.get('records', [])

    header, giang_vien, _ = get_soghi_data(id_gv_mh_lh)
    if not header:
        return jsonify({'success': False, 'message': 'Không tìm thấy dữ liệu lớp học phần.'}), 404

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal='center', vertical='center')

    # ... (Phần code tạo Header và Title trong Excel giữ nguyên) ...
    sheet.merge_cells('A1:D1'); sheet['A1'] = "BỘ GIÁO DỤC VÀ ĐÀO TẠO"; sheet['A1'].font = bold_font
    sheet.merge_cells('A2:D2'); sheet['A2'] = "TRƯỜNG ĐẠI HỌC NAM CẦN THƠ"
    sheet.merge_cells('G1:K1'); sheet['G1'] = "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"; sheet['G1'].font = bold_font
    sheet.merge_cells('G2:K2'); sheet['G2'] = "Độc lập – Tự do – Hạnh phúc"
    for row in sheet['A1':'K2']:
        for cell in row: cell.alignment = center_align
    sheet.merge_cells('A4:K4'); sheet['A4'] = "SỔ GHI GIỜ LÊN LỚP"; sheet['A4'].font = Font(bold=True, size=16); sheet['A4'].alignment = center_align
    sheet.merge_cells('A5:K5'); sheet['A5'] = f"Học kỳ: {header['semester']} | Năm học: {header['academic_year']} | Lớp: {header['class_name']} | Học phần: {header['course_name']}"; sheet['A5'].alignment = center_align
    sheet['A7'] = "Lớp:"; sheet['B7'] = header['class_name']
    sheet['E7'] = "Tổng số SV/HV:"; sheet['F7'] = header['total_students']
    sheet['A8'] = "Tên học phần:"; sheet['B8'] = header['course_name']
    sheet['E8'] = "Số tiết LT:"; sheet['F8'] = header['total_hours']
    sheet['H8'] = "Số tiết TH:"; sheet['I8'] = 0
    sheet['A9'] = "Họ tên GV1:"; sheet['B9'] = giang_vien['gv1_name']
    sheet['E9'] = "Số ĐT GV1:"; sheet['F9'] = giang_vien['gv1_phone']
    sheet['H9'] = "Email GV1:"; sheet['I9'] = giang_vien['gv1_email']


    table_headers = ["Buổi thứ (1)", "Ngày/tháng (2)", "Tiết học (3)", "Phòng học (4)", "Tên bài giảng và nội dung (5)", 
                     "SV Có (6)", "SV Vắng (7)", "Danh sách SV vắng (8)", "Phản ảnh của GV (9)", "Thiết bị (12)"]
    sheet.append(table_headers)
    for cell in sheet[11]:
        cell.font = Font(bold=True, size=9)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    
    # ✅ THAY ĐỔI 5: Ghi dữ liệu từ `records` (do người dùng nhập) vào Excel
    for record in records:
        row_data = [
            record['buoi_thu'], record['ngay_thang_nam'], record['thu_tu_tiet_hoc'], record['ten_phong_hoc'],
            record['ten_bai_giang_noi_dung'], record['sv_co'], record['sv_vang'],
            record['danh_sach_sv_vang'], record['phan_anh_gv'], record['tinh_trang_thiet_bi']
        ]
        sheet.append(row_data)

    widths = {'A': 8, 'B': 12, 'C': 15, 'D': 12, 'E': 40, 'F': 8, 'G': 8, 'H': 30, 'I': 30, 'J': 15}
    for col, width in widths.items():
        sheet.column_dimensions[col].width = width

    mem_file = BytesIO()
    workbook.save(mem_file)
    mem_file.seek(0)

    return send_file(mem_file, as_attachment=True, download_name=f"SoGhiGio_{header['class_name']}.xlsx",
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') 