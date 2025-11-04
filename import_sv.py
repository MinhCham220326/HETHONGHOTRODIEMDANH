from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from db.conn import get_connection
import pandas as pd
import io
import zipfile
import xml.etree.ElementTree as ET
import unicodedata
import re
import html

# openpyxl để đọc .xlsx theo ô (robust)
try:
    from openpyxl import load_workbook
except Exception:
    load_workbook = None

import_bp = Blueprint('import_sv', __name__)

# ---------------- helpers ----------------
def normalize_text(s):
    if s is None:
        return ''
    s = str(s)
    s = s.strip().lower()
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r'[^0-9a-z\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def pad_rows(rows):
    max_len = max((len(r) for r in rows), default=0)
    return [r + [''] * (max_len - len(r)) for r in rows]

# ---------------- Read with openpyxl (best) ----------------
def read_with_openpyxl_bytes(file_bytes, max_rows_preview=200):
    if load_workbook is None:
        raise RuntimeError("openpyxl không được cài. Cài bằng pip install openpyxl")

    from io import BytesIO
    wb = load_workbook(BytesIO(file_bytes), data_only=True, read_only=True)
    sheets = []
    for ws in wb.worksheets:
        rows = []
        i = 0
        for row in ws.iter_rows(values_only=True):
            rows.append([cell for cell in row])
            i += 1
            if i >= max_rows_preview:
                break
        sheets.append(rows)
    return sheets

# ---------------- Fallback parse XML in ZIP ----------------
def safe_read_all_sheets_xlsx_bytes(file_bytes, max_rows_preview=200):
    dfs = []
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as z:
            sheet_files = sorted([f for f in z.namelist() if f.startswith('xl/worksheets/sheet')])
            if not sheet_files:
                raise Exception("Không tìm thấy sheet trong .xlsx")
            shared_strings = []
            if 'xl/sharedStrings.xml' in z.namelist():
                shared_xml = z.read('xl/sharedStrings.xml')
                sroot = ET.fromstring(shared_xml)
                for si in sroot.findall('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                    text = ''.join([t.text or '' for t in si.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')])
                    shared_strings.append(text)
            ns = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            for sheet_f in sheet_files:
                sheet_xml = z.read(sheet_f)
                root = ET.fromstring(sheet_xml)
                rows = []
                for i, row in enumerate(root.findall('.//main:row', ns)):
                    values = []
                    for c in row.findall('main:c', ns):
                        t = c.attrib.get('t')
                        v = c.find('main:v', ns)
                        if v is None or v.text is None:
                            values.append('')
                        elif t == 's':
                            try:
                                idx = int(v.text)
                                values.append(shared_strings[idx] if idx < len(shared_strings) else '')
                            except Exception:
                                values.append('')
                        else:
                            values.append(v.text)
                    rows.append(values)
                    if i+1 >= max_rows_preview:
                        break
                dfs.append(rows)
        return dfs
    except Exception as e:
        raise

# ---------------- Header detection ----------------
def detect_header_from_rows(rows, max_scan=40):
    synonyms = {
        'MASV': ['ma sinh vien', 'ma sv', 'mssv', 'masv', 'msv', 'mã sinh viên', 'mã sv'],
        'HODEM': ['ho dem', 'ho', 'họ', 'họ đệm', 'hodem'],
        'TEN': ['ten', 'tên', 'hoten', 'họ tên', 'ho ten'],
        'HOVATEN': ['ho va ten', 'họ và tên', 'hoten'],
        'NGAYSINH': ['ngay sinh', 'ngày sinh', 'ngaysinh', 'dob', 'birthdate'],
        'GIOITINH': ['gioi tinh', 'giới tính', 'sex', 'gender']
    }
    norm_syn = {k: {normalize_text(x) for x in vals} for k, vals in synonyms.items()}

    candidates_log = []
    limit = min(max_scan, len(rows))
    for i in range(limit):
        row = rows[i]
        raw_row = [("" if v is None else v) for v in row]
        norm_cells = [normalize_text(str(c)) for c in raw_row]
        matched_keys = set()
        col_map = {}
        for idx, nc in enumerate(norm_cells):
            if not nc:
                continue
            for logical, synset in norm_syn.items():
                for s in synset:
                    if nc == s or s in nc or nc in s:
                        matched_keys.add(logical)
                        if logical not in col_map:
                            col_map[logical] = (idx, raw_row[idx])
        candidates_log.append((i, raw_row, norm_cells, sorted(list(matched_keys))))
        has_masv = 'MASV' in col_map
        has_name_pair = ('HODEM' in col_map and 'TEN' in col_map)
        has_hovaten = 'HOVATEN' in col_map or 'TEN' in col_map
        if has_masv and (has_name_pair or has_hovaten):
            final_map = {k: (int(v[0]), str(v[1]).strip()) for k, v in col_map.items()}
            return i, final_map, candidates_log
    return None, {}, candidates_log

# ---------------- Main Route ----------------
@import_bp.route('/import-sinh-vien', methods=['GET', 'POST'])
def import_sinh_vien():
    if 'MAGV' not in session:
        return redirect(url_for('index'))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        file = request.files.get('file')
        id_gv_mh_lh = request.form.get('id_gv_mh_lh')

        if not file or file.filename == '':
            flash('Vui lòng chọn file để import!', 'warning')
            cursor.close(); conn.close()
            return redirect(request.url)

        if not id_gv_mh_lh:
            flash('Vui lòng chọn lớp học phần để import sinh viên!', 'warning')
            cursor.close(); conn.close()
            return redirect(request.url)

        cursor.execute("SELECT MALOPHOC FROM GV_MH_LH WHERE ID_GV_MH_LH = %s", (id_gv_mh_lh,))
        row = cursor.fetchone()
        if not row:
            flash('Lớp học phần không hợp lệ!', 'danger')
            cursor.close(); conn.close()
            return redirect(request.url)

        ma_lop_hoc = row['MALOPHOC']

        try:
            file_bytes = file.read()
            sheets_rows = None

            try:
                from io import BytesIO
                wb = load_workbook(BytesIO(file_bytes), data_only=True, read_only=True)
                sheets_rows = []
                for ws in wb.worksheets:
                    rows = []
                    for i, roww in enumerate(ws.iter_rows(values_only=True)):
                        rows.append([cell for cell in roww])
                        if i >= 200:
                            break
                    sheets_rows.append(rows)
            except Exception as e:
                sheets_rows = None

            if sheets_rows is None:
                try:
                    sheets_rows = safe_read_all_sheets_xlsx_bytes(file_bytes)
                except Exception as e:
                    sheets_rows = None

            if not sheets_rows:
                flash('Không thể đọc file. Hãy lưu lại file bằng Excel -> Save As -> Excel Workbook (.xlsx)', 'danger')
                cursor.close(); conn.close()
                return redirect(request.url)

            header_found = False
            chosen_rows = None
            chosen_header_index = None
            for sheet_idx, rows in enumerate(sheets_rows):
                header_index, col_map, _ = detect_header_from_rows(rows, max_scan=40)
                if header_index is not None:
                    header_found = True
                    chosen_rows = rows
                    chosen_header_index = header_index
                    break

            if not header_found:
                flash("Không tìm thấy dòng tiêu đề hợp lệ (cần có 'Mã sinh viên', 'Họ', 'Tên' hoặc 'Họ tên').", "danger")
                cursor.close(); conn.close()
                return redirect(request.url)

            header_row = chosen_rows[chosen_header_index]
            data_rows = chosen_rows[chosen_header_index + 1:]
            max_len = max(len(header_row), max((len(r) for r in data_rows), default=0))
            header_row = ["" if c is None else str(c) for c in header_row] + [''] * (max_len - len(header_row))
            data_padded = [[("" if c is None else str(c)) for c in r] + [''] * (max_len - len(r)) for r in data_rows]
            df = pd.DataFrame(data_padded, columns=header_row)

            df.columns = [c.strip() for c in df.columns]
            for c in list(df.columns):
                nc = normalize_text(c)
                if any(x in nc for x in ['ma sinh vien', 'mssv', 'masv']):
                    df.rename(columns={c: 'Mã sinh viên'}, inplace=True)
                elif 'ho va ten' in nc or 'ho ten' in nc or 'hoten' in nc:
                    df.rename(columns={c: 'Họ và tên'}, inplace=True)
                elif 'ho dem' in nc or nc == 'ho':
                    df.rename(columns={c: 'Họ đệm'}, inplace=True)
                elif nc == 'ten':
                    df.rename(columns={c: 'Tên'}, inplace=True)
                elif 'ngay sinh' in nc or 'dob' in nc:
                    df.rename(columns={c: 'Ngày sinh'}, inplace=True)
                elif 'gioi tinh' in nc or 'gender' in nc:
                    df.rename(columns={c: 'Giới tính'}, inplace=True)

            if 'Họ và tên' in df.columns and ('Họ đệm' not in df.columns or 'Tên' not in df.columns):
                def split_name(full):
                    parts = str(full).strip().split()
                    return (' '.join(parts[:-1]), parts[-1]) if len(parts) > 1 else ('', full)
                df[['Họ đệm', 'Tên']] = df['Họ và tên'].apply(lambda x: pd.Series(split_name(x)))

            for c in ['Mã sinh viên', 'Họ đệm', 'Tên']:
                if c not in df.columns:
                    flash(f"Thiếu cột bắt buộc: {c}. Vui lòng kiểm tra file!", 'danger')
                    cursor.close(); conn.close()
                    return redirect(request.url)

            df['HOTENSV'] = df['Họ đệm'].astype(str).str.strip() + ' ' + df['Tên'].astype(str).str.strip()
            df.rename(columns={'Mã sinh viên': 'MASV'}, inplace=True)

            has_ngay_sinh = 'Ngày sinh' in df.columns
            has_gioi_tinh = 'Giới tính' in df.columns

            count = 0
            insert_cursor = conn.cursor()
            for _, roww in df.iterrows():
                if not str(roww['MASV']).strip():
                    continue

                ngay_sinh = None
                if has_ngay_sinh:
                    val = roww.get('Ngày sinh')
                    if val and str(val).strip():
                        try:
                            ngay_sinh_dt = pd.to_datetime(str(val), errors='coerce', dayfirst=True)
                            if pd.notna(ngay_sinh_dt):
                                ngay_sinh = ngay_sinh_dt.strftime('%Y-%m-%d')
                        except Exception:
                            ngay_sinh = None

                gioi_tinh = str(roww.get('Giới tính')).strip() if has_gioi_tinh else None

                # ❌ Không update MALOPHOC khi sinh viên đã tồn tại
                sql = """
                    INSERT INTO SINH_VIEN (MASV, HOTENSV, NGAYSINH, GIOITINH, MALOPHOC)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        HOTENSV=VALUES(HOTENSV),
                        NGAYSINH=VALUES(NGAYSINH),
                        GIOITINH=VALUES(GIOITINH)
                """
                insert_cursor.execute(sql, (roww['MASV'], roww['HOTENSV'], ngay_sinh, gioi_tinh, ma_lop_hoc))

                # ✅ Ghi vào bảng đăng ký học phần
                sql_enroll = "INSERT IGNORE INTO SV_DANGKY_HOCPHAN (MASV, ID_GV_MH_LH) VALUES (%s, %s)"
                insert_cursor.execute(sql_enroll, (roww['MASV'], id_gv_mh_lh))

                count += 1

            conn.commit()
            insert_cursor.close()
            flash(f'Import thành công {count} sinh viên vào lớp học phần!', 'success')

        except Exception as e:
            flash(f'Lỗi khi xử lý file: {e}', 'danger')
            cursor.close(); conn.close()
            return redirect(request.url)

    # ✅ Lấy danh sách lớp học phần của giảng viên đăng nhập
    magv = session.get('MAGV')
    cursor.execute("""
        SELECT GML.ID_GV_MH_LH, L.TENLOPHOC, M.TENMH
        FROM GV_MH_LH AS GML
        JOIN LOP_HOC AS L ON GML.MALOPHOC = L.MALOPHOC
        JOIN MON_HOC AS M ON GML.MAMH = M.MAMH
        WHERE GML.MAGV = %s
        ORDER BY L.TENLOPHOC, M.TENMH
    """, (magv,))
    lop_hoc_phan_list = cursor.fetchall()
    cursor.close(); conn.close()

    return render_template('import_sv.html', lop_hoc_phan_list=lop_hoc_phan_list)
