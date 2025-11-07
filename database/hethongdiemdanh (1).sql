-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Máy chủ: 127.0.0.1
-- Thời gian đã tạo: Th10 07, 2025 lúc 08:29 PM
-- Phiên bản máy phục vụ: 10.4.32-MariaDB
-- Phiên bản PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Cơ sở dữ liệu: `hethongdiemdanh`
--

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `ca_hoc`
--

CREATE TABLE `ca_hoc` (
  `MACAHOC` varchar(20) NOT NULL,
  `BUOIHOC` varchar(20) DEFAULT NULL,
  `GIOBD` time DEFAULT NULL,
  `GIOKT` time DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `ca_hoc`
--

INSERT INTO `ca_hoc` (`MACAHOC`, `BUOIHOC`, `GIOBD`, `GIOKT`) VALUES
('CA_CHIEU_1', 'Chiều', '13:00:00', '15:25:00'),
('CA_CHIEU_2', 'Chiều', '15:35:00', '18:00:00'),
('CA_SANG_1', 'Sáng', '07:00:00', '09:25:00'),
('CA_SANG_2', 'Sáng', '09:35:00', '12:00:00'),
('CA_TOI_1', 'Tối', '18:15:00', '20:40:00');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `chitiet_diemdanh`
--

CREATE TABLE `chitiet_diemdanh` (
  `MADIEMDANH` int(11) NOT NULL,
  `MASV` varchar(20) NOT NULL,
  `TRANGTHAI` enum('Có mặt','Vắng') NOT NULL DEFAULT 'Vắng',
  `LYDO` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `chitiet_diemdanh`
--

INSERT INTO `chitiet_diemdanh` (`MADIEMDANH`, `MASV`, `TRANGTHAI`, `LYDO`) VALUES
(1, '220326', 'Vắng', NULL),
(1, '220348', 'Có mặt', NULL),
(1, '220406', 'Có mặt', NULL),
(1, '220728', 'Có mặt', NULL),
(1, '220793', 'Có mặt', NULL),
(1, '220796', 'Có mặt', NULL),
(1, '220829', 'Có mặt', NULL),
(1, '220839', 'Có mặt', NULL),
(1, '220907', 'Có mặt', NULL),
(1, '221344', 'Có mặt', NULL),
(1, '221479', 'Có mặt', NULL),
(1, '221528', 'Có mặt', NULL),
(1, '221598', 'Có mặt', NULL),
(1, '221604', 'Có mặt', NULL),
(1, '221809', 'Có mặt', NULL),
(1, '221819', 'Có mặt', NULL),
(1, '221862', 'Có mặt', NULL),
(1, '222325', 'Có mặt', NULL),
(1, '222327', 'Có mặt', NULL),
(1, '222416', 'Có mặt', NULL),
(1, '222458', 'Có mặt', NULL),
(1, '222462', 'Có mặt', NULL),
(1, '222471', 'Có mặt', NULL),
(1, '222543', 'Có mặt', NULL),
(1, '222579', 'Có mặt', NULL),
(1, '222598', 'Có mặt', NULL),
(1, '222743', 'Có mặt', NULL),
(1, '222760', 'Có mặt', NULL),
(1, '223245', 'Có mặt', NULL),
(1, '223259', 'Có mặt', NULL),
(1, '223298', 'Có mặt', NULL),
(1, '223348', 'Có mặt', NULL),
(1, '223378', 'Có mặt', NULL),
(1, '223412', 'Có mặt', NULL),
(1, '223439', 'Có mặt', NULL),
(1, '223480', 'Có mặt', NULL),
(1, '224136', 'Có mặt', NULL),
(1, '224206', 'Có mặt', NULL),
(1, '224397', 'Có mặt', NULL),
(1, '224609', 'Có mặt', NULL),
(1, '224642', 'Có mặt', NULL),
(1, '225224', 'Có mặt', NULL),
(1, '225359', 'Có mặt', NULL),
(1, '225487', 'Có mặt', NULL),
(1, '225512', 'Có mặt', NULL),
(1, '225855', 'Có mặt', NULL),
(1, '225983', 'Có mặt', NULL),
(1, '226091', 'Có mặt', NULL),
(1, '226211', 'Có mặt', NULL),
(1, '226271', 'Có mặt', NULL),
(1, '226464', 'Có mặt', NULL),
(1, '226512', 'Có mặt', NULL),
(1, '226562', 'Có mặt', NULL),
(1, '226659', 'Có mặt', NULL),
(1, '226674', 'Có mặt', NULL),
(1, '226712', 'Có mặt', NULL),
(2, '220326', 'Có mặt', NULL),
(2, '220348', 'Có mặt', NULL),
(2, '220406', 'Có mặt', NULL),
(2, '220728', 'Có mặt', NULL),
(2, '220793', 'Có mặt', NULL),
(2, '220796', 'Có mặt', NULL),
(2, '220829', 'Có mặt', NULL),
(2, '220839', 'Có mặt', NULL),
(2, '220907', 'Có mặt', NULL),
(2, '221344', 'Có mặt', NULL),
(2, '221479', 'Có mặt', NULL),
(2, '221528', 'Có mặt', NULL),
(2, '221598', 'Có mặt', NULL),
(2, '221604', 'Có mặt', NULL),
(2, '221809', 'Có mặt', NULL),
(2, '221819', 'Có mặt', NULL),
(2, '221862', 'Có mặt', NULL),
(2, '222325', 'Có mặt', NULL),
(2, '222327', 'Có mặt', NULL),
(2, '222416', 'Có mặt', NULL),
(2, '222458', 'Có mặt', NULL),
(2, '222462', 'Có mặt', NULL),
(2, '222471', 'Có mặt', NULL),
(2, '222543', 'Có mặt', NULL),
(2, '222579', 'Có mặt', NULL),
(2, '222598', 'Có mặt', NULL),
(2, '222743', 'Có mặt', NULL),
(2, '222760', 'Có mặt', NULL),
(2, '223245', 'Có mặt', NULL),
(2, '223259', 'Có mặt', NULL),
(2, '223298', 'Có mặt', NULL),
(2, '223348', 'Có mặt', NULL),
(2, '223378', 'Có mặt', NULL),
(2, '223412', 'Có mặt', NULL),
(2, '223439', 'Có mặt', NULL),
(2, '223480', 'Có mặt', NULL),
(2, '224136', 'Có mặt', NULL),
(2, '224206', 'Có mặt', NULL),
(2, '224397', 'Có mặt', NULL),
(2, '224609', 'Có mặt', NULL),
(2, '224642', 'Có mặt', NULL),
(2, '225224', 'Có mặt', NULL),
(2, '225359', 'Có mặt', NULL),
(2, '225487', 'Có mặt', NULL),
(2, '225512', 'Có mặt', NULL),
(2, '225855', 'Có mặt', NULL),
(2, '225983', 'Có mặt', NULL),
(2, '226091', 'Có mặt', NULL),
(2, '226211', 'Có mặt', NULL),
(2, '226271', 'Có mặt', NULL),
(2, '226464', 'Có mặt', NULL),
(2, '226512', 'Có mặt', NULL),
(2, '226562', 'Có mặt', NULL),
(2, '226659', 'Có mặt', NULL),
(2, '226674', 'Có mặt', NULL),
(2, '226712', 'Có mặt', NULL),
(12, '220326', 'Vắng', NULL);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `diem_danh`
--

CREATE TABLE `diem_danh` (
  `MADIEMDANH` int(11) NOT NULL,
  `ID_GV_MH_LH` int(11) NOT NULL,
  `NGAYDIEMDANH` date NOT NULL,
  `MACAHOC` varchar(20) NOT NULL,
  `MAPHONGHOC` varchar(20) NOT NULL,
  `GHICHU` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `diem_danh`
--

INSERT INTO `diem_danh` (`MADIEMDANH`, `ID_GV_MH_LH`, `NGAYDIEMDANH`, `MACAHOC`, `MAPHONGHOC`, `GHICHU`) VALUES
(1, 1, '2024-09-05', 'CA_SANG_1', 'P_A101', 'Buổi học đầu tiên, giới thiệu môn học.'),
(2, 1, '2024-09-12', 'CA_SANG_1', 'P_A101', 'Học chương 1.'),
(12, 6, '2025-11-15', 'CA_SANG_1', 'P_A101', '');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `giang_vien`
--

CREATE TABLE `giang_vien` (
  `MAGV` varchar(20) NOT NULL,
  `HOTENGV` varchar(100) NOT NULL,
  `TRINHDO` varchar(100) DEFAULT NULL,
  `CHUYENMON` varchar(100) DEFAULT NULL,
  `EMAIL` varchar(100) DEFAULT NULL,
  `MATKHAU` varchar(255) DEFAULT NULL,
  `SDT` varchar(15) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `giang_vien`
--

INSERT INTO `giang_vien` (`MAGV`, `HOTENGV`, `TRINHDO`, `CHUYENMON`, `EMAIL`, `MATKHAU`, `SDT`) VALUES
('GV001', 'Nguyễn Văn An', 'Tiến sĩ', 'Công nghệ phần mềm', 'annv@example.com', 'hashed_password_1', '0912345678'),
('GV002', 'Trần Thị Bình', 'Thạc sĩ', 'Hệ thống thông tin', 'binhtt@example.com', 'hashed_password_2', '0987654321'),
('GV003', 'Lê Văn Cường', 'Tiến sĩ', 'Khoa học máy tính', 'cuonglv@example.com', 'hashed_password_3', '0905123456'),
('GV004', 'Phạm Thị Dung', 'Thạc sĩ', 'Mạng máy tính', 'dungpt@example.com', 'hashed_password_4', '0934567890'),
('GV005', 'Hoàng Văn Em', 'Thạc sĩ', 'An toàn thông tin', 'emhv@example.com', 'hashed_password_5', '0978111222');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `gv_mh_lh`
--

CREATE TABLE `gv_mh_lh` (
  `ID_GV_MH_LH` int(11) NOT NULL,
  `MAGV` varchar(20) NOT NULL,
  `MAMH` varchar(20) NOT NULL,
  `MALOPHOC` varchar(20) NOT NULL,
  `HOCKY` varchar(10) DEFAULT NULL,
  `NAMHOC` varchar(10) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `gv_mh_lh`
--

INSERT INTO `gv_mh_lh` (`ID_GV_MH_LH`, `MAGV`, `MAMH`, `MALOPHOC`, `HOCKY`, `NAMHOC`) VALUES
(1, 'GV001', 'MH001', 'D21_CNTT01', 'HK1', '2024-2025'),
(6, 'GV001', 'MH002', 'D21_CNTT01', '1', '2025-2026'),
(7, 'GV001', 'MH004', 'D21_CNTT01', 'HK1', '2025-2026'),
(11, 'GV001', 'MH70', 'D21_CNTT01', 'HK1', '2025-2026'),
(2, 'GV002', 'MH002', 'D21_CNTT01', 'HK1', '2024-2025'),
(3, 'GV003', 'MH003', 'D21_CNTT02', 'HK1', '2024-2025'),
(4, 'GV004', 'MH004', 'D22_HTTT01', 'HK2', '2024-2025');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `lop_hoc`
--

CREATE TABLE `lop_hoc` (
  `MALOPHOC` varchar(20) NOT NULL,
  `TENLOPHOC` varchar(100) NOT NULL,
  `KHOAHOC` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `lop_hoc`
--

INSERT INTO `lop_hoc` (`MALOPHOC`, `TENLOPHOC`, `KHOAHOC`) VALUES
('D21_CNTT01', 'Đại học CNTT K21 - Lớp 1', 'K21'),
('D21_CNTT02', 'Đại học CNTT K21 - Lớp 2', 'K21'),
('D22_ATTT01', 'Đại học ATTT K22 - Lớp 1', 'K22'),
('D22_HTTT01', 'Đại học HTTT K22 - Lớp 1', 'K22'),
('D23_CNTT01', 'Đại học CNTT K23 - Lớp 1', 'K23');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `mon_hoc`
--

CREATE TABLE `mon_hoc` (
  `MAMH` varchar(20) NOT NULL,
  `TENMH` varchar(100) NOT NULL,
  `TONGSOTIET` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `mon_hoc`
--

INSERT INTO `mon_hoc` (`MAMH`, `TENMH`, `TONGSOTIET`) VALUES
('MH001', 'Cơ sở dữ liệu', 45),
('MH002', 'Lập trình hướng đối tượng', 60),
('MH003', 'Cấu trúc dữ liệu và giải thuật', 60),
('MH004', 'Mạng máy tính căn bản', 45),
('MH005', 'Nhập môn trí tuệ nhân tạo', 45),
('MH100', 'Lập trình thiết bị di động', 45),
('MH70', 'Lập trình Python - Thực hành', 30),
('MH99', 'Lập trình Python', 40);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `phong_hoc`
--

CREATE TABLE `phong_hoc` (
  `MAPHONGHOC` varchar(20) NOT NULL,
  `TENPHONGHOC` varchar(50) DEFAULT NULL,
  `DIACHI` varchar(100) DEFAULT NULL,
  `SOCHO` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `phong_hoc`
--

INSERT INTO `phong_hoc` (`MAPHONGHOC`, `TENPHONGHOC`, `DIACHI`, `SOCHO`) VALUES
('P_A101', 'Phòng A101', 'Tòa nhà A', 50),
('P_A102', 'Phòng A102', 'Tòa nhà A', 50),
('P_B205', 'Phòng B205', 'Tòa nhà B', 70),
('P_C301', 'Phòng C301', 'Tòa nhà C', 100),
('P_TM502', 'Phòng thực hành 502', 'Tòa nhà thực hành', 40);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `sinh_vien`
--

CREATE TABLE `sinh_vien` (
  `MASV` varchar(20) NOT NULL,
  `HOTENSV` varchar(100) NOT NULL,
  `NGAYSINH` date DEFAULT NULL,
  `GIOITINH` enum('Nam','Nữ') DEFAULT NULL,
  `MALOPHOC` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `sinh_vien`
--

INSERT INTO `sinh_vien` (`MASV`, `HOTENSV`, `NGAYSINH`, `GIOITINH`, `MALOPHOC`) VALUES
('111111', 'Trần Cần Thơ ', '2004-12-03', 'Nam', 'D21_CNTT01'),
('220326', 'Phan Minh Chấm', '2004-03-13', 'Nam', 'D21_CNTT02'),
('2203422', 'Trần Ngọc Nhã ', '2004-11-13', 'Nam', 'D21_CNTT02'),
('220348', 'Phan Thanh Tú', '2004-06-05', 'Nam', 'D21_CNTT02'),
('2203747', 'Nguyễn Tuấn Khang', '2004-03-10', 'Nam', 'D21_CNTT01'),
('220406', 'Lương Bảo Huy', '2004-03-28', 'Nam', 'D21_CNTT02'),
('220728', 'Nguyễn Thái Nguyên', '2004-04-26', 'Nam', 'D21_CNTT02'),
('220793', 'Đặng Hoàng Phúc', '2004-03-18', 'Nam', 'D21_CNTT02'),
('220796', 'Dương Quan Long', '2004-08-27', 'Nam', 'D21_CNTT02'),
('220829', 'Trừ Minh Vỹ', '2004-02-13', 'Nam', 'D21_CNTT02'),
('220839', 'Thạch Hoàng Dự', '2004-04-09', 'Nam', 'D21_CNTT02'),
('220907', 'Nguyễn Bình Phương Duy', '2004-05-15', 'Nam', 'D21_CNTT02'),
('221344', 'Trịnh Quang Sang', '2004-09-22', 'Nam', 'D21_CNTT02'),
('221479', 'Phan Gia Thịnh', '2004-01-15', 'Nam', 'D21_CNTT02'),
('221528', 'Ô Vĩnh Phúc', '2004-11-15', 'Nam', 'D21_CNTT02'),
('221598', 'Diệp Thị Hạnh Nguyên', '2004-09-29', 'Nữ', 'D21_CNTT02'),
('221604', 'Nguyễn Thanh Vũ', '2004-07-06', 'Nam', 'D21_CNTT02'),
('221809', 'Tống Thanh Thư', '2004-05-19', 'Nữ', 'D21_CNTT02'),
('221819', 'Đỗ Thị Ngọc Trân', '2004-10-07', 'Nữ', 'D21_CNTT02'),
('221862', 'Lê Hoàng Khởi', '2004-01-02', 'Nam', 'D21_CNTT02'),
('222188', 'Nguyễn Hữu Đức', '2004-12-30', 'Nam', 'D21_CNTT02'),
('222325', 'Mai Gia Phương', '2004-07-17', 'Nữ', 'D21_CNTT02'),
('222327', 'Nguyễn Hoàng Trung Nhân', '2004-09-29', 'Nam', 'D21_CNTT02'),
('222416', 'Lê Bình Thuận', '2004-08-19', 'Nam', 'D21_CNTT02'),
('222458', 'Lâm Hiếu Huy', '2004-11-05', 'Nam', 'D21_CNTT02'),
('222462', 'Nguyễn Võ Khánh Huy', '2003-11-17', 'Nam', 'D21_CNTT02'),
('222471', 'Phạm Nhật Huy', '2004-01-19', 'Nam', 'D21_CNTT02'),
('222543', 'Nguyễn Huỳnh Trân', '2004-04-06', 'Nam', 'D21_CNTT02'),
('222579', 'Trần Thanh Tài', '2004-09-30', 'Nam', 'D21_CNTT02'),
('222598', 'Nguyễn Đông Hồ', '2004-11-02', 'Nam', 'D21_CNTT02'),
('222743', 'Trần Chí Thiện', '2003-10-24', 'Nam', 'D21_CNTT02'),
('222760', 'Mã Thị Cẩm Tiên', '2004-10-18', 'Nữ', 'D21_CNTT02'),
('223245', 'Nguyễn Hoàng Phúc', '2004-09-16', 'Nam', 'D21_CNTT02'),
('223259', 'Lâm Đặng Thanh Trà', '2004-03-16', 'Nữ', 'D21_CNTT02'),
('223298', 'Ngô Trường Thịnh', '2004-08-10', 'Nam', 'D21_CNTT02'),
('223348', 'Lê Văn Hậu', '2003-08-25', 'Nam', 'D21_CNTT02'),
('223378', 'Trần Ngọc Vinh', '2004-04-10', 'Nam', 'D21_CNTT02'),
('223412', 'Trần Minh Nghĩa', '2004-12-15', 'Nam', 'D21_CNTT02'),
('223439', 'Lê Anh Huy', '2004-03-12', 'Nam', 'D21_CNTT02'),
('223480', 'Trần Tấn Lộc', '2002-12-24', 'Nam', 'D21_CNTT02'),
('224136', 'Huỳnh Chí Cường', '2004-03-03', 'Nam', 'D21_CNTT02'),
('224206', 'Nguyễn Lâm Vỹ', '2004-03-18', 'Nam', 'D21_CNTT02'),
('224210', 'Chung Thành Đạt', '2003-12-17', 'Nam', 'D21_CNTT02'),
('224397', 'Nguyễn Hoài Phong', '2003-09-15', 'Nam', 'D21_CNTT02'),
('224609', 'Nguyễn Tấn Phát', '2004-11-24', 'Nam', 'D21_CNTT02'),
('224642', 'Nguyễn Quang Linh', '2005-09-24', 'Nam', 'D21_CNTT02'),
('225224', 'Lâm Ngọc Như', '2004-10-12', 'Nữ', 'D21_CNTT02'),
('225359', 'Nguyễn Ngọc Thắm', '2004-01-29', 'Nữ', 'D21_CNTT02'),
('225487', 'Huỳnh Quốc Đạt', '2004-10-16', 'Nam', 'D21_CNTT02'),
('225512', 'Lê Văn Khánh', '2004-02-07', 'Nam', 'D21_CNTT02'),
('225855', 'Văn Tuấn Vĩ', '2004-03-10', 'Nam', 'D21_CNTT02'),
('225983', 'Trần Huỳnh Đăng Khôi', '2004-01-27', 'Nam', 'D21_CNTT02'),
('226091', 'Võ Văn Hiền', '2004-06-01', 'Nam', 'D21_CNTT02'),
('226211', 'Nguyễn Trọng Nghiêm', '2004-03-11', 'Nam', 'D21_CNTT02'),
('226271', 'Võ Thị Phương Tử', '2004-02-25', 'Nữ', 'D21_CNTT02'),
('226464', 'Phạm Huỳnh Bảo Toàn', '2004-09-14', 'Nam', 'D21_CNTT02'),
('226512', 'Cao Minh Kỳ', '2004-10-16', 'Nam', 'D21_CNTT02'),
('226562', 'Nguyễn Thị Yến Oanh', '2004-12-18', 'Nữ', 'D21_CNTT02'),
('226659', 'Nguyễn Khánh Duy', '2004-05-08', 'Nam', 'D21_CNTT02'),
('226674', 'Bùi Minh Chiến', '2004-04-10', 'Nam', 'D21_CNTT02'),
('226712', 'Phạm Phước Thành', '2004-01-01', 'Nam', 'D21_CNTT02'),
('2293747', 'Phan Minh Khang', '2004-06-16', 'Nam', 'D21_CNTT02'),
('Tổng cộng: 58', ' ', NULL, '', 'D21_CNTT02');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `sv_dangky_hocphan`
--

CREATE TABLE `sv_dangky_hocphan` (
  `MASV` varchar(20) NOT NULL,
  `ID_GV_MH_LH` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `sv_dangky_hocphan`
--

INSERT INTO `sv_dangky_hocphan` (`MASV`, `ID_GV_MH_LH`) VALUES
('220326', 1),
('220326', 6),
('220348', 1),
('220406', 1),
('220728', 1),
('220793', 1),
('220796', 1),
('220829', 1),
('220839', 1),
('220907', 1),
('221344', 1),
('221479', 1),
('221528', 1),
('221598', 1),
('221604', 1),
('221809', 1),
('221819', 1),
('221862', 1),
('222325', 1),
('222327', 1),
('222416', 1),
('222458', 1),
('222462', 1),
('222471', 1),
('222543', 1),
('222579', 1),
('222598', 1),
('222743', 1),
('222760', 1),
('223245', 1),
('223259', 1),
('223298', 1),
('223348', 1),
('223378', 1),
('223412', 1),
('223439', 1),
('223480', 1),
('224136', 1),
('224206', 1),
('224397', 1),
('224609', 1),
('224642', 1),
('225224', 1),
('225359', 1),
('225487', 1),
('225512', 1),
('225855', 1),
('225983', 1),
('226091', 1),
('226211', 1),
('226271', 1),
('226464', 1),
('226512', 1),
('226562', 1),
('226659', 1),
('226674', 1),
('226712', 1);

--
-- Chỉ mục cho các bảng đã đổ
--

--
-- Chỉ mục cho bảng `ca_hoc`
--
ALTER TABLE `ca_hoc`
  ADD PRIMARY KEY (`MACAHOC`);

--
-- Chỉ mục cho bảng `chitiet_diemdanh`
--
ALTER TABLE `chitiet_diemdanh`
  ADD PRIMARY KEY (`MADIEMDANH`,`MASV`),
  ADD KEY `FK_CTDIEMDANH_SV` (`MASV`);

--
-- Chỉ mục cho bảng `diem_danh`
--
ALTER TABLE `diem_danh`
  ADD PRIMARY KEY (`MADIEMDANH`),
  ADD UNIQUE KEY `UK_DIEMDANH_SESSION` (`ID_GV_MH_LH`,`NGAYDIEMDANH`,`MACAHOC`),
  ADD KEY `FK_DIEMDANH_CAHOC` (`MACAHOC`),
  ADD KEY `FK_DIEMDANH_PHONGHOC` (`MAPHONGHOC`);

--
-- Chỉ mục cho bảng `giang_vien`
--
ALTER TABLE `giang_vien`
  ADD PRIMARY KEY (`MAGV`),
  ADD UNIQUE KEY `EMAIL` (`EMAIL`);

--
-- Chỉ mục cho bảng `gv_mh_lh`
--
ALTER TABLE `gv_mh_lh`
  ADD PRIMARY KEY (`ID_GV_MH_LH`),
  ADD UNIQUE KEY `UK_GVMHLH` (`MAGV`,`MAMH`,`MALOPHOC`,`HOCKY`,`NAMHOC`),
  ADD KEY `FK_GVMHLH_MH` (`MAMH`),
  ADD KEY `FK_GVMHLH_LH` (`MALOPHOC`);

--
-- Chỉ mục cho bảng `lop_hoc`
--
ALTER TABLE `lop_hoc`
  ADD PRIMARY KEY (`MALOPHOC`);

--
-- Chỉ mục cho bảng `mon_hoc`
--
ALTER TABLE `mon_hoc`
  ADD PRIMARY KEY (`MAMH`);

--
-- Chỉ mục cho bảng `phong_hoc`
--
ALTER TABLE `phong_hoc`
  ADD PRIMARY KEY (`MAPHONGHOC`);

--
-- Chỉ mục cho bảng `sinh_vien`
--
ALTER TABLE `sinh_vien`
  ADD PRIMARY KEY (`MASV`),
  ADD KEY `FK_SINHVIEN_LOPHOC` (`MALOPHOC`);

--
-- Chỉ mục cho bảng `sv_dangky_hocphan`
--
ALTER TABLE `sv_dangky_hocphan`
  ADD PRIMARY KEY (`MASV`,`ID_GV_MH_LH`),
  ADD KEY `FK_SVDANGKY_GVMHLH` (`ID_GV_MH_LH`);

--
-- AUTO_INCREMENT cho các bảng đã đổ
--

--
-- AUTO_INCREMENT cho bảng `diem_danh`
--
ALTER TABLE `diem_danh`
  MODIFY `MADIEMDANH` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT cho bảng `gv_mh_lh`
--
ALTER TABLE `gv_mh_lh`
  MODIFY `ID_GV_MH_LH` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- Các ràng buộc cho các bảng đã đổ
--

--
-- Các ràng buộc cho bảng `chitiet_diemdanh`
--
ALTER TABLE `chitiet_diemdanh`
  ADD CONSTRAINT `FK_CTDIEMDANH_DIEMDANH` FOREIGN KEY (`MADIEMDANH`) REFERENCES `diem_danh` (`MADIEMDANH`),
  ADD CONSTRAINT `FK_CTDIEMDANH_SV` FOREIGN KEY (`MASV`) REFERENCES `sinh_vien` (`MASV`);

--
-- Các ràng buộc cho bảng `diem_danh`
--
ALTER TABLE `diem_danh`
  ADD CONSTRAINT `FK_DIEMDANH_CAHOC` FOREIGN KEY (`MACAHOC`) REFERENCES `ca_hoc` (`MACAHOC`),
  ADD CONSTRAINT `FK_DIEMDANH_GVMHLH` FOREIGN KEY (`ID_GV_MH_LH`) REFERENCES `gv_mh_lh` (`ID_GV_MH_LH`),
  ADD CONSTRAINT `FK_DIEMDANH_PHONGHOC` FOREIGN KEY (`MAPHONGHOC`) REFERENCES `phong_hoc` (`MAPHONGHOC`);

--
-- Các ràng buộc cho bảng `gv_mh_lh`
--
ALTER TABLE `gv_mh_lh`
  ADD CONSTRAINT `FK_GVMHLH_GV` FOREIGN KEY (`MAGV`) REFERENCES `giang_vien` (`MAGV`),
  ADD CONSTRAINT `FK_GVMHLH_LH` FOREIGN KEY (`MALOPHOC`) REFERENCES `lop_hoc` (`MALOPHOC`),
  ADD CONSTRAINT `FK_GVMHLH_MH` FOREIGN KEY (`MAMH`) REFERENCES `mon_hoc` (`MAMH`);

--
-- Các ràng buộc cho bảng `sinh_vien`
--
ALTER TABLE `sinh_vien`
  ADD CONSTRAINT `FK_SINHVIEN_LOPHOC` FOREIGN KEY (`MALOPHOC`) REFERENCES `lop_hoc` (`MALOPHOC`);

--
-- Các ràng buộc cho bảng `sv_dangky_hocphan`
--
ALTER TABLE `sv_dangky_hocphan`
  ADD CONSTRAINT `FK_SVDANGKY_GVMHLH` FOREIGN KEY (`ID_GV_MH_LH`) REFERENCES `gv_mh_lh` (`ID_GV_MH_LH`),
  ADD CONSTRAINT `FK_SVDANGKY_SV` FOREIGN KEY (`MASV`) REFERENCES `sinh_vien` (`MASV`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
