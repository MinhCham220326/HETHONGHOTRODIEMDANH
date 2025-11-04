from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from db.conn import get_connection
import traceback

diemdanh_bp = Blueprint('diemdanh', __name__)


# CÁC HÀM HELPER


def _get_filter_options(magv):
    # ... (Hàm này không thay đổi)
    """Lấy danh sách lớp học phần mà giảng viên đang dạy."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT 
                gml.ID_GV_MH_LH, gml.NAMHOC, gml.HOCKY,
                mh.MAMH, lh.TENLOPHOC, mh.TENMH
            FROM GV_MH_LH gml
            JOIN MON_HOC mh ON gml.MAMH = mh.MAMH
            JOIN LOP_HOC lh ON gml.MALOPHOC = lh.MALOPHOC
            WHERE gml.MAGV = %s
            ORDER BY gml.NAMHOC DESC, gml.HOCKY ASC, lh.TENLOPHOC ASC
        """
        cursor.execute(sql, (magv,))
        lop_hoc_phan_data = cursor.fetchall()
        
        danh_sach_nam_hoc = sorted(list(set(lop['NAMHOC'] for lop in lop_hoc_phan_data)), reverse=True)
        danh_sach_hoc_ky = sorted(list(set(lop['HOCKY'] for lop in lop_hoc_phan_data)))
        
        return danh_sach_nam_hoc, danh_sach_hoc_ky, lop_hoc_phan_data
    except Exception as e:
        print(f"Lỗi trong _get_filter_options: {str(e)}\n{traceback.format_exc()}")
        return [], [], []
    finally:
        cursor.close()
        conn.close()

def _get_attendance_data_for_class(id_gv_mh_lh):
    """Lấy toàn bộ dữ liệu cần thiết cho trang điểm danh của một lớp học phần."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1. Lấy thông tin lớp học phần
        cursor.execute("""
            SELECT 
                gml.ID_GV_MH_LH, mh.TENMH, lh.TENLOPHOC, gv.HOTENGV
            FROM GV_MH_LH gml
            JOIN MON_HOC mh ON gml.MAMH = mh.MAMH
            JOIN LOP_HOC lh ON gml.MALOPHOC = lh.MALOPHOC
            JOIN GIANG_VIEN gv ON gml.MAGV = gv.MAGV
            WHERE gml.ID_GV_MH_LH = %s
        """, (id_gv_mh_lh,))
        class_info = cursor.fetchone()
        if not class_info:
            return None, [], [], {}

        # 2. Lấy danh sách sinh viên của lớp
        cursor.execute("""
            SELECT 
                sv.MASV, sv.HOTENSV, 
                DATE_FORMAT(sv.NGAYSINH, '%d/%m/%Y') AS NGAYSINH_FORMATTED, 
                sv.GIOITINH, sv.MALOPHOC
            FROM SV_DANGKY_HOCPHAN sdh
            JOIN SINH_VIEN sv ON sdh.MASV = sv.MASV
            WHERE sdh.ID_GV_MH_LH = %s
            ORDER BY SUBSTRING_INDEX(TRIM(sv.HOTENSV), ' ', -1) ASC
        """, (id_gv_mh_lh,))
        students = cursor.fetchall()
        
        # Tách Họ đệm và Tên
        for sv in students:
            parts = sv['HOTENSV'].rsplit(' ', 1)
            sv['HO_DEM'] = parts[0] if len(parts) > 1 else ''
            sv['TEN'] = parts[1] if len(parts) > 1 else parts[0]

        # 3. Lấy các ngày đã có buổi điểm danh
        cursor.execute("""
            SELECT MADIEMDANH, DATE_FORMAT(NGAYDIEMDANH, '%Y-%m-%d') AS NGAYDIEMDANH
            FROM DIEM_DANH WHERE ID_GV_MH_LH = %s ORDER BY NGAYDIEMDANH ASC
        """, (id_gv_mh_lh,))
        attendance_dates = cursor.fetchall()

        # 4. Lấy chi tiết điểm danh của tất cả sinh viên cho các ngày đó
        attendance_details = {}
        if attendance_dates:
            ma_diemdanh_list = [d['MADIEMDANH'] for d in attendance_dates]
            date_lookup = {d['MADIEMDANH']: d['NGAYDIEMDANH'] for d in attendance_dates}

            in_clause = ', '.join(['%s'] * len(ma_diemdanh_list))
            # ✅ SỬA: Lấy thêm cột LYDO
            query = f"SELECT MADIEMDANH, MASV, TRANGTHAI, LYDO FROM CHITIET_DIEMDANH WHERE MADIEMDANH IN ({in_clause})"
            cursor.execute(query, ma_diemdanh_list)
            details_raw = cursor.fetchall()
            
            for detail in details_raw:
                masv = detail['MASV']
                ngay = date_lookup.get(detail['MADIEMDANH'])
                if not ngay: continue
                
                if masv not in attendance_details:
                    attendance_details[masv] = {}
                
                # ✅ SỬA: Lưu cả trạng thái và lý do
                attendance_details[masv][ngay] = {
                    'trangthai': detail['TRANGTHAI'],
                    'lydo': detail['LYDO'] or '' # Đảm bảo không phải là None
                }

        return class_info, students, [d['NGAYDIEMDANH'] for d in attendance_dates], attendance_details
    except Exception as e:
        print(f"Lỗi trong _get_attendance_data_for_class: {str(e)}\n{traceback.format_exc()}")
        return None, [], [], {}
    finally:
        cursor.close()
        conn.close()


# ROUTE CHÍNH

@diemdanh_bp.route('/diem-danh', methods=['GET'])
def diemdanh():
    # ... (Hàm này không thay đổi)
    """Trang quản lý điểm danh giao diện mới."""
    if 'MAGV' not in session: return redirect(url_for('index'))
    magv = session.get('MAGV')
    gv_dang_nhap = {'MAGV': magv, 'HOTENGV': session.get('HOTENGV', 'Giảng viên')}
    nam_hoc_da_chon = request.args.get('nam_hoc', '')
    hoc_ky_da_chon = request.args.get('hoc_ky', '')
    id_gv_mh_lh_da_chon = request.args.get('id_gv_mh_lh', type=int)
    danh_sach_nam_hoc, danh_sach_hoc_ky, danh_sach_lop_mh_raw = _get_filter_options(magv)
    danh_sach_lop_mh_loc = [
        lop for lop in danh_sach_lop_mh_raw
        if (not nam_hoc_da_chon or lop['NAMHOC'] == nam_hoc_da_chon) and
           (not hoc_ky_da_chon or str(lop['HOCKY']) == str(hoc_ky_da_chon))
    ]
    class_info, students, attendance_dates, attendance_details = None, [], [], {}
    if id_gv_mh_lh_da_chon:
        class_info, students, attendance_dates, attendance_details = _get_attendance_data_for_class(id_gv_mh_lh_da_chon)
    return render_template(
        'diemdanh.html', gv_dang_nhap=gv_dang_nhap, danh_sach_nam_hoc=danh_sach_nam_hoc,
        danh_sach_hoc_ky=danh_sach_hoc_ky, danh_sach_lop_mh=danh_sach_lop_mh_loc,
        nam_hoc_da_chon=nam_hoc_da_chon, hoc_ky_da_chon=hoc_ky_da_chon,
        id_gv_mh_lh_da_chon=id_gv_mh_lh_da_chon, class_info=class_info, students=students,
        attendance_dates=attendance_dates, attendance_details=attendance_details
    )


# CÁC API HỖ TRỢ GIAO DIỆN

@diemdanh_bp.route('/api/add-attendance-date', methods=['POST'])
def api_add_attendance_date():
    # ... (Hàm này không thay đổi)
    if 'MAGV' not in session: return jsonify({"success": False, "message": "Phiên làm việc đã hết hạn."}), 401
    data = request.json
    id_gv_mh_lh = data.get('id_gv_mh_lh')
    new_date = data.get('date')
    if not all([id_gv_mh_lh, new_date]): return jsonify({"success": False, "message": "Dữ liệu không hợp lệ."}), 400
    conn = get_connection()
    cursor = conn.cursor()
    try:
        default_macahoc, default_maphonghoc = 'CA1', 'P101'
        cursor.execute("SELECT 1 FROM DIEM_DANH WHERE ID_GV_MH_LH = %s AND NGAYDIEMDANH = %s", (id_gv_mh_lh, new_date))
        if cursor.fetchone(): return jsonify({"success": False, "message": f"Ngày {new_date} đã tồn tại."})
        cursor.execute(
            "INSERT INTO DIEM_DANH (ID_GV_MH_LH, NGAYDIEMDANH, MACAHOC, MAPHONGHOC) VALUES (%s, %s, %s, %s)",
            (id_gv_mh_lh, new_date, default_macahoc, default_maphonghoc)
        )
        conn.commit()
        return jsonify({"success": True, "message": "Thêm ngày điểm danh thành công."})
    except Exception as e:
        conn.rollback(); print(f"Lỗi API add_attendance_date: {str(e)}"); return jsonify({"success": False, "message": f"Lỗi server: {str(e)}"}), 500
    finally:
        cursor.close(); conn.close()

@diemdanh_bp.route('/api/delete-attendance-date', methods=['POST'])
def api_delete_attendance_date():
    # ... (Hàm này không thay đổi)
    if 'MAGV' not in session: return jsonify({"success": False, "message": "Phiên làm việc đã hết hạn."}), 401
    data = request.json
    id_gv_mh_lh, date_to_delete = data.get('id_gv_mh_lh'), data.get('date')
    if not all([id_gv_mh_lh, date_to_delete]): return jsonify({"success": False, "message": "Dữ liệu không hợp lệ."}), 400
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT MADIEMDANH FROM DIEM_DANH WHERE ID_GV_MH_LH = %s AND NGAYDIEMDANH = %s", (id_gv_mh_lh, date_to_delete))
        result = cursor.fetchone()
        if not result: return jsonify({"success": False, "message": "Không tìm thấy ngày điểm danh để xóa."})
        madiemdanh = result[0]
        cursor.execute("DELETE FROM CHITIET_DIEMDANH WHERE MADIEMDANH = %s", (madiemdanh,))
        cursor.execute("DELETE FROM DIEM_DANH WHERE MADIEMDANH = %s", (madiemdanh,))
        conn.commit()
        return jsonify({"success": True, "message": "Xóa ngày điểm danh thành công."})
    except Exception as e:
        conn.rollback(); print(f"Lỗi API delete_attendance_date: {str(e)}"); return jsonify({"success": False, "message": f"Lỗi server: {str(e)}"}), 500
    finally:
        cursor.close(); conn.close()

@diemdanh_bp.route('/api/save-attendance', methods=['POST'])
def api_save_attendance():
    """API để lưu hàng loạt trạng thái điểm danh."""
    if 'MAGV' not in session:
        return jsonify({"success": False, "message": "Phiên làm việc đã hết hạn."}), 401

    data = request.json
    updates = data.get('updates')
    id_gv_mh_lh = data.get('id_gv_mh_lh')

    if not isinstance(updates, list) or not id_gv_mh_lh:
        return jsonify({"success": False, "message": "Dữ liệu không hợp lệ."}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT MADIEMDANH, DATE_FORMAT(NGAYDIEMDANH, '%Y-%m-%d') as NGAY FROM DIEM_DANH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        date_map = {row['NGAY']: row['MADIEMDANH'] for row in cursor.fetchall()}
        
        values_list = []
        for item in updates:
            masv = item.get('masv')
            date = item.get('date')
            status = item.get('status')
            # ✅ SỬA: Lấy thêm lý do
            lydo = item.get('lydo', None) # Nhận lý do từ frontend
            madiemdanh = date_map.get(date)

            if not all([masv, status, madiemdanh]):
                continue
            
            # ✅ SỬA: Thêm lý do vào danh sách giá trị
            values_list.append((madiemdanh, masv, status, lydo))

        if not values_list:
            return jsonify({"success": True, "message": "Không có thay đổi nào để lưu."})

        # ✅ SỬA: Cập nhật câu SQL để thêm và sửa cả lý do
        sql = """
            INSERT INTO CHITIET_DIEMDANH (MADIEMDANH, MASV, TRANGTHAI, LYDO)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE TRANGTHAI = VALUES(TRANGTHAI), LYDO = VALUES(LYDO)
        """
        cursor.executemany(sql, values_list)
        conn.commit()
        return jsonify({"success": True, "message": f"Đã lưu thành công {len(values_list)} thay đổi."})
    except Exception as e:
        conn.rollback()
        print(f"Lỗi API save_attendance: {str(e)}")
        return jsonify({"success": False, "message": f"Lỗi CSDL khi lưu: {str(e)}"}), 500
    finally:
        cursor.close()
        conn.close()