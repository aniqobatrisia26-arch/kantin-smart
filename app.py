from flask import Flask, render_template_string, request, redirect
import sqlite3

app = Flask(__name__)

MENU = {
    "Nasi Goreng": 12000,
    "Mie Ayam": 10000,
    "Es Teh": 3000
}

def koneksi_db():
    db = sqlite3.connect("kantin.db")
    db.row_factory = sqlite3.Row
    return db


def buat_database():
    db = koneksi_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS pesanan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            menu TEXT NOT NULL,
            jumlah INTEGER NOT NULL,
            total INTEGER NOT NULL
        )
    """)
    db.commit()
    db.close()


@app.route("/", methods=["GET", "POST"])
def beranda():
    hasil = None

    if request.method == "POST":
        nama = request.form["nama"].strip()
        pilihan = request.form["menu"]
        jumlah = int(request.form["jumlah"])

        if not nama or pilihan not in MENU or not 1 <= jumlah <= 20:
            return "Data pesanan tidak valid."

        total = MENU[pilihan] * jumlah

        db = koneksi_db()
        db.execute(
            "INSERT INTO pesanan (nama, menu, jumlah, total) VALUES (?, ?, ?, ?)",
            (nama, pilihan, jumlah, total)
        )
        db.commit()
        db.close()

        hasil = {
            "nama": nama,
            "menu": pilihan,
            "jumlah": jumlah,
            "total": total
        }

    return render_template_string("""
    <html lang="id">
    <head>
        <title>KANTIN SMART</title>
        <style>
            body {
                font-family: Arial;
                background: #f0f7ff;
                color: #344b65;
                text-align: center;
                padding: 25px;
            }
            .kotak {
                background: white;
                max-width: 430px;
                margin: 30px auto;
                padding: 30px;
                border-radius: 20px;
            }
            input, select, button {
                width: 100%;
                padding: 13px;
                margin: 10px 0;
                box-sizing: border-box;
                border-radius: 10px;
            }
            button {
                background: #69a9e5;
                color: white;
                border: none;
                cursor: pointer;
            }
            a { color: #468bc9; }
            .hasil {
                background: #e3f3ff;
                padding: 15px;
                border-radius: 12px;
            }
        </style>
    </head>
    <body>
        <h1>🍱 KANTIN SMART</h1>
        <p>Pesan makanan dengan mudah!</p>

        <div class="kotak">
            <h2>Form Pemesanan</h2>
            <form method="POST">
                <input name="nama" placeholder="Nama pembeli" required>

                <select name="menu">
                    {% for nama, harga in menu.items() %}
                    <option value="{{ nama }}">
                        {{ nama }} - Rp{{ "{:,.0f}".format(harga) }}
                    </option>
                    {% endfor %}
                </select>

                <input type="number" name="jumlah"
                    placeholder="Jumlah pesanan"
                    min="1" max="20" required>

                <button type="submit">Pesan Sekarang 💙</button>
            </form>

            {% if hasil %}
            <div class="hasil">
                <h3>Pesanan Berhasil!</h3>
                <p>Nama: {{ hasil.nama }}</p>
                <p>Menu: {{ hasil.menu }}</p>
                <p>Jumlah: {{ hasil.jumlah }}</p>
                <h3>Total: Rp{{ "{:,.0f}".format(hasil.total) }}</h3>
            </div>
            {% endif %}

            <p><a href="/admin">Dashboard Admin</a></p>
        </div>
    </body>
    </html>
    """, menu=MENU, hasil=hasil)


@app.route("/admin")
def admin():
    db = koneksi_db()

    daftar = db.execute(
        "SELECT * FROM pesanan ORDER BY id DESC"
    ).fetchall()

    # Menghitung total pendapatan
    pendapatan = db.execute(
        "SELECT SUM(total) AS hasil FROM pesanan"
    ).fetchone()["hasil"] or 0

    # Menghitung jumlah transaksi
    transaksi = db.execute(
        "SELECT COUNT(*) AS hasil FROM pesanan"
    ).fetchone()["hasil"]

    # Mencari menu paling laris
    terlaris = db.execute("""
        SELECT menu, SUM(jumlah) AS jumlah
        FROM pesanan
        GROUP BY menu
        ORDER BY jumlah DESC
        LIMIT 1
    """).fetchone()

    db.close()

    return render_template_string("""
    <html lang="id">
    <head>
        <title>Laporan KANTIN SMART</title>
        <style>
            body {
                font-family: Arial;
                background: #f0f7ff;
                color: #344b65;
                padding: 25px;
            }

            .kartu {
                background: white;
                padding: 20px;
                border-radius: 15px;
                margin: 12px 0;
                box-shadow: 0 3px 10px #dce8f5;
            }

            .angka {
                font-size: 25px;
                color: #398dc5;
                font-weight: bold;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 12px;
                border-bottom: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #dceeff;
            }

            a {
                color: #398dc5;
            }
        </style>
    </head>

    <body>
        <h1>📊 Laporan Penjualan KANTIN SMART</h1>
        <p>Ringkasan penjualan kantin</p>

        <div class="kartu">
            <h3>💰 Total Pendapatan</h3>
            <div class="angka">
                Rp{{ "{:,.0f}".format(pendapatan) }}
            </div>
        </div>

        <div class="kartu">
            <h3>🛍️ Jumlah Transaksi</h3>
            <div class="angka">{{ transaksi }}</div>
        </div>

        <div class="kartu">
            <h3>🍜 Menu Paling Laris</h3>
            {% if terlaris %}
                <div class="angka">{{ terlaris.menu }}</div>
                <p>Terjual {{ terlaris.jumlah }} porsi</p>
            {% else %}
                <p>Belum ada penjualan.</p>
            {% endif %}
        </div>

        <div class="kartu">
            <h3>📋 Riwayat Penjualan</h3>

            <table>
                <tr>
                    <th>Nama</th>
                    <th>Menu</th>
                    <th>Jumlah</th>
                    <th>Total</th>
                </tr>

                {% for p in daftar %}
                <tr>
                    <td>{{ p.nama }}</td>
                    <td>{{ p.menu }}</td>
                    <td>{{ p.jumlah }}</td>
                    <td>Rp{{ "{:,.0f}".format(p.total) }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <p><a href="/admin">← Dashboard Admin</a></p>
        <p><a href="/">← Kembali ke Beranda</a></p>

    </body>
    </html>
    """,
    daftar=daftar,
    pendapatan=pendapatan,
    transaksi=transaksi,
    terlaris=terlaris
    )


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    db = koneksi_db()

    pesanan = db.execute(
        "SELECT * FROM pesanan WHERE id = ?", (id,)
    ).fetchone()

    if pesanan is None:
        db.close()
        return "Pesanan tidak ditemukan."

    if request.method == "POST":
        nama = request.form["nama"].strip()
        pilihan = request.form["menu"]
        jumlah = int(request.form["jumlah"])

        if not nama or pilihan not in MENU or not 1 <= jumlah <= 20:
            db.close()
            return "Data tidak valid."

        total = MENU[pilihan] * jumlah

        db.execute("""
            UPDATE pesanan
            SET nama = ?, menu = ?, jumlah = ?, total = ?
            WHERE id = ?
        """, (nama, pilihan, jumlah, total, id))

        db.commit()
        db.close()
        return redirect("/admin")

    db.close()

    return render_template_string("""
    <html lang="id">
    <head>
        <title>Edit Pesanan</title>
        <style>
            body {
                font-family: Arial;
                background: #f0f7ff;
                text-align: center;
                padding: 30px;
                color: #344b65;
            }
            .kotak {
                background: white;
                max-width: 400px;
                margin: auto;
                padding: 25px;
                border-radius: 18px;
            }
            input, select, button {
                width: 100%;
                padding: 12px;
                margin: 10px 0;
                box-sizing: border-box;
                border-radius: 10px;
            }
            button {
                background: #69a9e5;
                color: white;
                border: none;
            }
        </style>
    </head>
    <body>
        <div class="kotak">
            <h2>✏️ Edit Pesanan</h2>

            <form method="POST">
                <input name="nama" value="{{ p.nama }}" required>

                <select name="menu">
                    {% for nama in menu %}
                    <option value="{{ nama }}"
                    {% if nama == p.menu %}selected{% endif %}>
                        {{ nama }}
                    </option>
                    {% endfor %}
                </select>

                <input type="number" name="jumlah"
                    value="{{ p.jumlah }}" min="1" max="20" required>

                <button type="submit">Simpan Perubahan</button>
            </form>

            <a href="/admin">Kembali ke Dashboard</a>
        </div>
    </body>
    </html>
    """, p=pesanan, menu=MENU)


@app.route("/hapus/<int:id>", methods=["POST"])
def hapus(id):
    db = koneksi_db()
    db.execute("DELETE FROM pesanan WHERE id = ?", (id,))
    db.commit()
    db.close()
    return redirect("/admin")


if __name__ == "__main__":
    buat_database()
    app.run(debug=True)