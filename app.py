from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from functools import wraps
from datetime import datetime
from config import Config
from db import get_db, query_all, query_one, execute

app = Flask(__name__)
app.config.from_object(Config)

TABLES = {
    "pelanggan": {
        "title": "Data Pelanggan", "table": "pelanggan", "pk": "id_pelanggan",
        "fields": [
            ("nama_pelanggan", "Nama pelanggan", "text", True),
            ("no_telepon", "Nomor telepon", "text", True),
            ("email", "Email", "email", False),
            ("alamat", "Alamat", "textarea", False),
        ],
        "columns": ["id_pelanggan", "nama_pelanggan", "no_telepon", "email", "alamat"]
    },
    "hewan": {
        "title": "Data Hewan", "table": "hewan", "pk": "id_hewan",
        "fields": [
            ("id_pelanggan", "ID pelanggan", "customer", True),
            ("nama_hewan", "Nama hewan", "text", True),
            ("jenis_hewan", "Jenis hewan", "animal_type", True),
            ("ras", "Ras", "text", False),
            ("umur", "Umur (tahun)", "number", False),
            ("jenis_kelamin", "Jenis kelamin", "gender", False),
            ("berat", "Berat (kg)", "decimal", False),
            ("kondisi_kesehatan", "Kondisi kesehatan", "textarea", False),
        ],
        "columns": ["id_hewan", "id_pelanggan", "nama_hewan", "jenis_hewan", "ras", "umur", "jenis_kelamin", "berat"]
    },
    "pemesanan": {
        "title": "Data Pemesanan", "table": "pemesanan", "pk": "id_pemesanan",
        "fields": [
            ("id_pelanggan", "Pelanggan", "customer", True),
            ("id_hewan", "Hewan", "animal", True),
            ("tanggal_pemesanan", "Tanggal pemesanan", "datetime-local", True),
            ("tanggal_masuk", "Tanggal masuk", "date", True),
            ("tanggal_keluar", "Tanggal keluar", "date", True),
            ("status_pemesanan", "Status pemesanan", "booking_status", True),
            ("catatan", "Catatan", "textarea", False),
        ],
        "columns": ["id_pemesanan", "id_pelanggan", "id_hewan", "tanggal_pemesanan", "tanggal_masuk", "tanggal_keluar", "status_pemesanan"]
    },
    "kandang": {
        "title": "Data Kandang", "table": "kandang", "pk": "id_kandang",
        "fields": [
            ("nomor_kandang", "Nomor kandang", "text", True),
            ("jenis_kandang", "Jenis kandang", "text", True),
            ("kapasitas", "Kapasitas", "number", True),
            ("lokasi", "Lokasi", "text", False),
            ("status_kandang", "Status kandang", "cage_status", True),
        ],
        "columns": ["id_kandang", "nomor_kandang", "jenis_kandang", "kapasitas", "lokasi", "status_kandang"]
    },
    "penitipan": {
        "title": "Data Penitipan", "table": "penitipan", "pk": "id_penitipan",
        "fields": [
            ("id_pemesanan", "Pemesanan", "booking", True),
            ("id_kandang", "Kandang", "cage", True),
            ("tanggal_masuk", "Tanggal dan waktu masuk", "datetime-local", True),
            ("tanggal_keluar", "Tanggal dan waktu keluar", "datetime-local", True),
            ("biaya_penitipan", "Biaya penitipan (Rp)", "decimal", True),
            ("status_penitipan", "Status penitipan", "boarding_status", True),
            ("catatan", "Catatan", "textarea", False),
        ],
        "columns": ["id_penitipan", "id_pemesanan", "id_kandang", "tanggal_masuk", "tanggal_keluar", "biaya_penitipan", "status_penitipan"]
    },
    "pembayaran": {
        "title": "Data Pembayaran", "table": "pembayaran", "pk": "id_pembayaran",
        "fields": [
            ("id_penitipan", "Penitipan", "boarding", True),
            ("tanggal_pembayaran", "Tanggal pembayaran", "datetime-local", True),
            ("jumlah_bayar", "Jumlah bayar (Rp)", "decimal", True),
            ("metode_pembayaran", "Metode pembayaran", "payment_method", True),
            ("jenis_pembayaran", "Jenis pembayaran", "payment_type", True),
            ("status_pembayaran", "Status pembayaran", "payment_status", True),
        ],
        "columns": ["id_pembayaran", "id_penitipan", "tanggal_pembayaran", "jumlah_bayar", "metode_pembayaran", "jenis_pembayaran", "status_pembayaran"]
    }
}

CHOICES = {
    "animal_type": ["Kucing", "Anjing", "Kelinci", "Burung", "Hamster", "Reptil", "Lainnya"],
    "gender": ["Jantan", "Betina", "Tidak diketahui"],
    "booking_status": ["Menunggu", "Dikonfirmasi", "Ditolak", "Selesai"],
    "cage_status": ["Tersedia", "Terisi", "Perawatan"],
    "boarding_status": ["Aktif", "Selesai", "Dibatalkan"],
    "payment_method": ["Tunai", "Transfer Bank", "QRIS", "E-Wallet"],
    "payment_type": ["DP", "Pelunasan", "Tambahan"],
    "payment_status": ["Menunggu", "Berhasil", "Gagal"],
}

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

def get_options(kind):
    if kind == "customer":
        return query_all("SELECT id_pelanggan AS id, nama_pelanggan AS label FROM pelanggan ORDER BY nama_pelanggan")
    if kind == "animal":
        return query_all("""SELECT hewan.id_hewan AS id,
            CONCAT(hewan.nama_hewan, ' — ', COALESCE(hewan.jenis_hewan, 'Hewan')) AS label
            FROM hewan ORDER BY hewan.nama_hewan""")
    if kind == "booking":
        return query_all("""SELECT pemesanan.id_pemesanan AS id,
            CONCAT('Pesanan #', pemesanan.id_pemesanan, ' — ', COALESCE(pelanggan.nama_pelanggan, 'Tanpa Pelanggan'), ' (Status: ', pemesanan.status_pemesanan, ')') AS label
            FROM pemesanan LEFT JOIN pelanggan ON pelanggan.id_pelanggan=pemesanan.id_pelanggan
            ORDER BY pemesanan.id_pemesanan DESC""")
    if kind == "cage":
        return query_all("""SELECT id_kandang AS id,
            CONCAT(nomor_kandang, ' — ', jenis_kandang, ' (Status: ', status_kandang, ')') AS label
            FROM kandang ORDER BY nomor_kandang""")
    if kind == "boarding":
        return query_all("""SELECT id_penitipan AS id,
            CONCAT('Penitipan #', id_penitipan, ' — Status: ', status_penitipan) AS label
            FROM penitipan ORDER BY id_penitipan DESC""")
    return []

def build_fields(config):
    result = []
    for name, label, kind, required in config["fields"]:
        options = CHOICES.get(kind, [])
        if kind in ("customer", "animal", "booking", "cage", "boarding"):
            options = get_options(kind)
        result.append({"name": name, "label": label, "kind": kind,
                       "required": required, "options": options})
    return result

@app.route("/")
def home():
    counts = query_one("""SELECT
        (SELECT COUNT(*) FROM hewan) AS total_hewan,
        (SELECT COUNT(*) FROM pelanggan) AS total_pelanggan,
        (SELECT COUNT(*) FROM kandang WHERE status_kandang='Tersedia') AS kandang_tersedia,
        (SELECT COUNT(*) FROM pemesanan WHERE status_pemesanan='Menunggu') AS pesanan_menunggu""")
    return render_template("home.html", counts=counts)

@app.route("/pesan", methods=["GET", "POST"])
def public_booking():
    if request.method == "POST":
        try:
            nama_pelanggan = request.form["nama_pelanggan"].strip()
            no_telepon = request.form["no_telepon"].strip()
            email = request.form.get("email", "").strip()
            alamat = request.form.get("alamat", "").strip()
            nama_hewan = request.form["nama_hewan"].strip()
            jenis_hewan = request.form["jenis_hewan"].strip()
            date_in = request.form["tanggal_masuk"]
            date_out = request.form["tanggal_keluar"]
            catatan = request.form.get("catatan", "")

            if date_out <= date_in:
                flash("Tanggal keluar harus setelah tanggal masuk.", "danger")
                return render_template("booking_public.html")

            # Check or insert customer
            cust = query_one("SELECT id_pelanggan FROM pelanggan WHERE no_telepon=%s OR nama_pelanggan=%s", (no_telepon, nama_pelanggan))
            if cust:
                customer_id = cust["id_pelanggan"]
                # Update email and alamat if provided
                if email or alamat:
                    execute("UPDATE pelanggan SET email=COALESCE(NULLIF(%s,''), email), alamat=COALESCE(NULLIF(%s,''), alamat) WHERE id_pelanggan=%s", (email, alamat, customer_id))
            else:
                execute("INSERT INTO pelanggan (nama_pelanggan, no_telepon, email, alamat) VALUES (%s, %s, %s, %s)", (nama_pelanggan, no_telepon, email or None, alamat or None))
                cust_new = query_one("SELECT id_pelanggan FROM pelanggan WHERE no_telepon=%s ORDER BY id_pelanggan DESC LIMIT 1", (no_telepon,))
                customer_id = cust_new["id_pelanggan"]

            # Check or insert animal
            anim = query_one("SELECT id_hewan FROM hewan WHERE id_pelanggan=%s AND nama_hewan=%s", (customer_id, nama_hewan))
            if anim:
                animal_id = anim["id_hewan"]
            else:
                execute("INSERT INTO hewan (id_pelanggan, nama_hewan, jenis_hewan) VALUES (%s, %s, %s)", (customer_id, nama_hewan, jenis_hewan))
                anim_new = query_one("SELECT id_hewan FROM hewan WHERE id_pelanggan=%s AND nama_hewan=%s ORDER BY id_hewan DESC LIMIT 1", (customer_id, nama_hewan))
                animal_id = anim_new["id_hewan"]

            execute("""INSERT INTO pemesanan
                (id_pelanggan, id_hewan, tanggal_pemesanan, tanggal_masuk, tanggal_keluar, status_pemesanan, catatan)
                VALUES (%s, %s, NOW(), %s, %s, 'Menunggu', %s)""",
                (customer_id, animal_id, date_in, date_out, catatan))
            flash("Pemesanan berhasil dikirim. Silakan tunggu konfirmasi admin.", "success")
            return redirect(url_for("public_booking"))
        except Exception as error:
            flash("Pemesanan belum berhasil. Periksa kembali data yang dimasukkan.", "danger")
    return render_template("booking_public.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if (request.form.get("username") == Config.ADMIN_USERNAME and
                request.form.get("password") == Config.ADMIN_PASSWORD):
            session["admin_logged_in"] = True
            session["admin_name"] = "Administrator"
            flash("Berhasil masuk ke dashboard.", "success")
            return redirect(url_for("dashboard"))
        flash("Username atau password tidak sesuai.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah keluar.", "info")
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def dashboard():
    stats = query_one("""SELECT
        (SELECT COUNT(*) FROM pelanggan) AS total_pelanggan,
        (SELECT COUNT(*) FROM hewan) AS total_hewan,
        (SELECT COUNT(*) FROM pemesanan) AS total_pemesanan,
        (SELECT COUNT(*) FROM penitipan WHERE status_penitipan='Aktif') AS penitipan_aktif,
        (SELECT COUNT(*) FROM kandang WHERE status_kandang='Tersedia') AS kandang_tersedia,
        (SELECT COALESCE(SUM(jumlah_bayar),0) FROM pembayaran WHERE status_pembayaran='Berhasil') AS total_pendapatan""")
    bookings = query_all("""SELECT pemesanan.id_pemesanan, pelanggan.nama_pelanggan,
        hewan.nama_hewan, pemesanan.tanggal_masuk, pemesanan.tanggal_keluar,
        pemesanan.status_pemesanan
        FROM pemesanan JOIN pelanggan ON pelanggan.id_pelanggan=pemesanan.id_pelanggan
        JOIN hewan ON hewan.id_hewan=pemesanan.id_hewan
        ORDER BY pemesanan.id_pemesanan DESC LIMIT 6""")
    return render_template("dashboard.html", stats=stats, bookings=bookings)

@app.route("/admin/<entity>")
@admin_required
def list_entity(entity):
    if entity not in TABLES: abort(404)
    config = TABLES[entity]
    columns = config["columns"]
    sql = "SELECT " + ", ".join(columns) + " FROM " + config["table"] + " ORDER BY " + config["pk"] + " DESC"
    rows = query_all(sql)
    return render_template("list.html", entity=entity, config=config, rows=rows)

@app.route("/admin/<entity>/tambah", methods=["GET", "POST"])
@app.route("/admin/<entity>/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def form_entity(entity, item_id=None):
    if entity not in TABLES: abort(404)
    config = TABLES[entity]
    is_edit = item_id is not None
    record = None
    if is_edit:
        record = query_one(f"SELECT * FROM {config['table']} WHERE {config['pk']}=%s", (item_id,))
        if not record: abort(404)
    if request.method == "POST":
        values = {}
        for field in config["fields"]:
            name, label, kind, required = field
            value = request.form.get(name, "").strip()
            if required and not value:
                flash(f"{label} wajib diisi.", "danger")
                return render_template("form.html", entity=entity, config=config,
                    fields=build_fields(config), record=request.form, is_edit=is_edit)
            if value == "":
                value = None
            if kind == "number" and value is not None: value = int(value)
            if kind == "decimal" and value is not None: value = float(value)
            values[name] = value
        names = list(values.keys())
        try:
            if is_edit:
                assignments = ", ".join([name + "=%s" for name in names])
                execute(f"UPDATE {config['table']} SET {assignments} WHERE {config['pk']}=%s",
                        tuple(values[n] for n in names) + (item_id,))
                
                # SMART LOGIC: Auto-update related records upon edit
                if entity == "penitipan":
                    if values.get("status_penitipan") in ["Selesai", "Dibatalkan"]:
                        execute("UPDATE kandang SET status_kandang='Tersedia' WHERE id_kandang=%s", (values.get("id_kandang"),))
                    elif values.get("status_penitipan") == "Aktif":
                        execute("UPDATE kandang SET status_kandang='Terisi' WHERE id_kandang=%s", (values.get("id_kandang"),))
                
                flash("Data berhasil diperbarui.", "success")
            else:
                placeholders = ", ".join(["%s"] * len(names))
                execute(f"INSERT INTO {config['table']} ({', '.join(names)}) VALUES ({placeholders})",
                        tuple(values[n] for n in names))
                
                # SMART LOGIC: Auto-update related records
                if entity == "penitipan" and values.get("status_penitipan") == "Aktif":
                    execute("UPDATE kandang SET status_kandang='Terisi' WHERE id_kandang=%s", (values.get("id_kandang"),))
                    execute("UPDATE pemesanan SET status_pemesanan='Dikonfirmasi' WHERE id_pemesanan=%s", (values.get("id_pemesanan"),))
                
                flash("Data berhasil ditambahkan.", "success")
            return redirect(url_for("list_entity", entity=entity))
        except Exception as error:
            flash("Data gagal disimpan. Periksa kembali relasi dan isian yang dipilih.", "danger")
    return render_template("form.html", entity=entity, config=config,
        fields=build_fields(config), record=record or {}, is_edit=is_edit)

@app.route("/admin/<entity>/<int:item_id>/hapus", methods=["POST"])
@admin_required
def delete_entity(entity, item_id):
    if entity not in TABLES: abort(404)
    config = TABLES[entity]
    try:
        execute(f"DELETE FROM {config['table']} WHERE {config['pk']}=%s", (item_id,))
        flash("Data berhasil dihapus.", "success")
    except Exception:
        flash("Data tidak dapat dihapus karena masih digunakan oleh data lain.", "warning")
    return redirect(url_for("list_entity", entity=entity))

@app.route("/admin/pemesanan/<int:item_id>/konfirmasi", methods=["POST"])
@admin_required
def confirm_booking(item_id):
    execute("UPDATE pemesanan SET status_pemesanan='Dikonfirmasi' WHERE id_pemesanan=%s", (item_id,))
    flash("Pemesanan dikonfirmasi. Anda dapat membuat data penitipan.", "success")
    return redirect(url_for("list_entity", entity="pemesanan"))

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(debug=False)
