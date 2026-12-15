CREATE DATABASE IF NOT EXISTS db_penitipan_hewan
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE db_penitipan_hewan;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS pembayaran;
DROP TABLE IF EXISTS penitipan;
DROP TABLE IF EXISTS pemesanan;
DROP TABLE IF EXISTS kandang;
DROP TABLE IF EXISTS hewan;
DROP TABLE IF EXISTS pelanggan;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE pelanggan (
    id_pelanggan INT AUTO_INCREMENT PRIMARY KEY,
    nama_pelanggan VARCHAR(100) NOT NULL,
    no_telepon VARCHAR(20) NOT NULL,
    email VARCHAR(100) NULL,
    alamat TEXT NULL
) ENGINE=InnoDB;

CREATE TABLE hewan (
    id_hewan INT AUTO_INCREMENT PRIMARY KEY,
    id_pelanggan INT NOT NULL,
    nama_hewan VARCHAR(100) NOT NULL,
    jenis_hewan VARCHAR(50) NOT NULL,
    ras VARCHAR(100) NULL,
    umur INT NULL,
    jenis_kelamin VARCHAR(20) NULL,
    berat DECIMAL(6,2) NULL,
    kondisi_kesehatan TEXT NULL,
    CONSTRAINT fk_hewan_pelanggan FOREIGN KEY (id_pelanggan)
        REFERENCES pelanggan(id_pelanggan)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE kandang (
    id_kandang INT AUTO_INCREMENT PRIMARY KEY,
    nomor_kandang VARCHAR(30) NOT NULL UNIQUE,
    jenis_kandang VARCHAR(100) NOT NULL,
    kapasitas INT NOT NULL DEFAULT 1,
    lokasi VARCHAR(100) NULL,
    status_kandang VARCHAR(30) NOT NULL DEFAULT 'Tersedia'
) ENGINE=InnoDB;

CREATE TABLE pemesanan (
    id_pemesanan INT AUTO_INCREMENT PRIMARY KEY,
    id_pelanggan INT NOT NULL,
    id_hewan INT NOT NULL,
    tanggal_pemesanan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tanggal_masuk DATE NOT NULL,
    tanggal_keluar DATE NOT NULL,
    status_pemesanan VARCHAR(30) NOT NULL DEFAULT 'Menunggu',
    catatan TEXT NULL,
    CONSTRAINT fk_pemesanan_pelanggan FOREIGN KEY (id_pelanggan)
        REFERENCES pelanggan(id_pelanggan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_pemesanan_hewan FOREIGN KEY (id_hewan)
        REFERENCES hewan(id_hewan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_tanggal_pemesanan CHECK (tanggal_keluar > tanggal_masuk)
) ENGINE=InnoDB;

CREATE TABLE penitipan (
    id_penitipan INT AUTO_INCREMENT PRIMARY KEY,
    id_pemesanan INT NOT NULL UNIQUE,
    id_kandang INT NOT NULL,
    tanggal_masuk DATETIME NOT NULL,
    tanggal_keluar DATETIME NOT NULL,
    biaya_penitipan DECIMAL(12,2) NOT NULL DEFAULT 0,
    status_penitipan VARCHAR(30) NOT NULL DEFAULT 'Aktif',
    catatan TEXT NULL,
    CONSTRAINT fk_penitipan_pemesanan FOREIGN KEY (id_pemesanan)
        REFERENCES pemesanan(id_pemesanan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_penitipan_kandang FOREIGN KEY (id_kandang)
        REFERENCES kandang(id_kandang)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE pembayaran (
    id_pembayaran INT AUTO_INCREMENT PRIMARY KEY,
    id_penitipan INT NOT NULL,
    tanggal_pembayaran DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    jumlah_bayar DECIMAL(12,2) NOT NULL,
    metode_pembayaran VARCHAR(50) NOT NULL,
    jenis_pembayaran VARCHAR(30) NOT NULL,
    status_pembayaran VARCHAR(30) NOT NULL DEFAULT 'Menunggu',
    CONSTRAINT fk_pembayaran_penitipan FOREIGN KEY (id_penitipan)
        REFERENCES penitipan(id_penitipan)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

INSERT INTO pelanggan (nama_pelanggan,no_telepon,email,alamat) VALUES
('Andi Pratama','081234567801','andi@email.com','Yogyakarta'),
('Siti Rahma','081234567802','siti@email.com','Sleman'),
('Budi Santoso','081234567803','budi@email.com','Bantul'),
('Dewi Lestari','081234567804','dewi@email.com','Kota Yogyakarta'),
('Rian Hidayat','081234567805','rian@email.com','Kulon Progo'),
('Maya Safitri','081234567806','maya@email.com','Gunungkidul');

INSERT INTO hewan (id_pelanggan,nama_hewan,jenis_hewan,ras,umur,jenis_kelamin,berat,kondisi_kesehatan) VALUES
(1,'Milo','Kucing','Persia',2,'Jantan',4.20,'Sehat, vaksin lengkap'),
(2,'Luna','Anjing','Golden Retriever',3,'Betina',18.50,'Sehat, aktif'),
(3,'Oreo','Kelinci','Lokal',1,'Jantan',1.80,'Sehat'),
(4,'Coco','Burung','Lovebird',2,'Betina',0.10,'Sehat dan lincah'),
(5,'Simbha','Kucing','Maine Coon',4,'Jantan',6.50,'Sangat aktif'),
(6,'Mocca','Hamster','Syrian',1,'Betina',0.15,'Sehat');

INSERT INTO kandang (nomor_kandang,jenis_kandang,kapasitas,lokasi,status_kandang) VALUES
('K-001','Kandang kucing',2,'Area A - Indoor','Terisi'),
('K-002','Kandang anjing besar',1,'Area B - Outdoor','Tersedia'),
('K-003','Kandang kelinci',2,'Area C - Indoor','Tersedia'),
('K-004','Kandang burung',3,'Area D - Aviary','Tersedia'),
('K-005','Kandang kucing VIP',1,'Area A - VIP Room','Tersedia');

INSERT INTO pemesanan (id_pelanggan,id_hewan,tanggal_masuk,tanggal_keluar,status_pemesanan,catatan) VALUES
(1,1,DATE_ADD(CURDATE(), INTERVAL 1 DAY),DATE_ADD(CURDATE(), INTERVAL 4 DAY),'Dikonfirmasi','Minta area yang tenang dan tidak bising'),
(2,2,DATE_ADD(CURDATE(), INTERVAL 2 DAY),DATE_ADD(CURDATE(), INTERVAL 5 DAY),'Menunggu','Membawa makanan khusus sendiri'),
(3,3,DATE_ADD(CURDATE(), INTERVAL 3 DAY),DATE_ADD(CURDATE(), INTERVAL 6 DAY),'Menunggu','Perlu alas kandang lembut'),
(5,5,DATE_ADD(CURDATE(), INTERVAL 1 DAY),DATE_ADD(CURDATE(), INTERVAL 3 DAY),'Dikonfirmasi','Suka dielus');

INSERT INTO penitipan (id_pemesanan,id_kandang,tanggal_masuk,tanggal_keluar,biaya_penitipan,status_penitipan,catatan) VALUES
(1,1,DATE_ADD(NOW(), INTERVAL 1 DAY),DATE_ADD(NOW(), INTERVAL 4 DAY),150000,'Aktif','Penitipan hewan pertama');

INSERT INTO pembayaran (id_penitipan,tanggal_pembayaran,jumlah_bayar,metode_pembayaran,jenis_pembayaran,status_pembayaran) VALUES
(1,NOW(),75000,'Transfer Bank','DP','Berhasil');


-- ==========================================
-- SMART TRIGGERS UNTUK MENGHUBUNGKAN DATA
-- ==========================================

-- 1. Otomatis mengubah status Kandang menjadi 'Terisi' saat ada Penitipan baru yang Aktif
DELIMITER //
CREATE TRIGGER trg_penitipan_after_insert
AFTER INSERT ON penitipan
FOR EACH ROW
BEGIN
    IF NEW.status_penitipan = 'Aktif' THEN
        UPDATE kandang SET status_kandang = 'Terisi' WHERE id_kandang = NEW.id_kandang;
    END IF;
END //
DELIMITER ;

-- 2. Otomatis mengubah status Kandang kembali 'Tersedia' saat Penitipan Selesai/Dibatalkan
DELIMITER //
CREATE TRIGGER trg_penitipan_after_update
AFTER UPDATE ON penitipan
FOR EACH ROW
BEGIN
    IF NEW.status_penitipan != 'Aktif' AND OLD.status_penitipan = 'Aktif' THEN
        UPDATE kandang SET status_kandang = 'Tersedia' WHERE id_kandang = NEW.id_kandang;
    END IF;
    IF NEW.status_penitipan = 'Aktif' AND OLD.status_penitipan != 'Aktif' THEN
        UPDATE kandang SET status_kandang = 'Terisi' WHERE id_kandang = NEW.id_kandang;
    END IF;
END //
DELIMITER ;

-- 3. Otomatis konfirmasi Pemesanan jika belum dikonfirmasi tapi sudah masuk ke Penitipan
DELIMITER //
CREATE TRIGGER trg_pemesanan_auto_confirm
BEFORE INSERT ON penitipan
FOR EACH ROW
BEGIN
    UPDATE pemesanan SET status_pemesanan = 'Dikonfirmasi' WHERE id_pemesanan = NEW.id_pemesanan AND status_pemesanan = 'Menunggu';
END //
DELIMITER ;
