import mysql.connector
from mysql.connector import Error

def get_connection():
    """
    Tạo và trả về kết nối đến cơ sở dữ liệu MySQL.
    Trả về None nếu kết nối thất bại.
    """
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',        
            user='root',              
            password='',  
            database='hethongdiemdanh',  
            port=3306,
            autocommit=True  # Tự động commit thay đổi (có thể điều chỉnh nếu cần)
        )
        if connection.is_connected():
            print("Kết nối đến MySQL thành công!")
            return connection
    except Error as e:
        print(f"Lỗi kết nối đến MySQL: {e}")
        return None
    return connection

def close_connection(connection):
    """
    Đóng kết nối đến cơ sở dữ liệu.
    """
    if connection and connection.is_connected():
        connection.close()
        print("Kết nối MySQL đã được đóng.")

# (Tùy chọn) Thêm context manager để quản lý kết nối an toàn hơn
# Ví dụ sử dụng:
"""
with get_connection() as conn:
    cursor = conn.cursor(dictionary=True)
    # Thực hiện các thao tác với cursor
"""

if __name__ == "__main__":
    # Kiểm tra kết nối
    conn = get_connection()
    if conn:
        close_connection(conn)
    else:
        print("Không thể kết nối đến cơ sở dữ liệu.")