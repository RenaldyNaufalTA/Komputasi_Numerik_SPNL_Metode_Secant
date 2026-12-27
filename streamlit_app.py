# Memanggil pustaka: ast (memeriksa teks rumus), numpy (matematika),
# pandas (tabel), dan streamlit (tampilan web)
import ast

import numpy as np
import pandas as pd
import streamlit as st

# Daftar fungsi, konstanta, dan operasi yang boleh ditulis pengguna
FUNGSI = {"sin": np.sin, "cos": np.cos, "tan": np.tan, "exp": np.exp,
          "log": np.log, "log10": np.log10, "sqrt": np.sqrt}
KONSTANTA = {"pi": np.pi, "e": np.e}
DIIZINKAN = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name,
             ast.Constant, ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div,
             ast.Pow, ast.USub, ast.UAdd)

# Mengubah teks seperti 'x^2 - 5' menjadi fungsi yang bisa dihitung
def buat_fungsi(teks):
    """Ubah teks menjadi fungsi f(x), hanya operasi matematika yang diizinkan."""
    # Tanda ^ diganti ** (pangkat di Python), lalu teks diurai
    pohon = ast.parse(teks.replace("^", "**"), mode="eval")
    # Periksa setiap bagian rumus; tolak yang tidak ada di daftar (demi keamanan)
    for node in ast.walk(pohon):
        if not isinstance(node, DIIZINKAN):
            raise ValueError("ada penulisan yang tidak didukung")
        if isinstance(node, ast.Name) and node.id not in {"x", *FUNGSI, *KONSTANTA}:
            raise ValueError(f"nama '{node.id}' tidak dikenal")
        if isinstance(node, ast.Constant):
            node.value = float(node.value)
    # Hasilnya fungsi f(x) yang siap dipakai
    kode = compile(pohon, "<f>", "eval")
    return lambda x: eval(kode, {"__builtins__": {}},
                          {**FUNGSI, **KONSTANTA, "x": np.float64(x)})


# Inti metode Secant.
# Mengembalikan: data tiap iterasi, akar, dan pesan kesalahan
def secant(f, x0, x1, tol, maks):
    data = []
    # Ulangi sampai konvergen atau mencapai iterasi maksimum
    for i in range(1, maks + 1):
        f0, f1 = f(x0), f(x1)
        # Cegah pembagian dengan nol
        if f1 == f0:
            return data, None, "f(x0) = f(x1), terjadi pembagian dengan nol."
        # Rumus Secant: titik potong garis secant dengan sumbu x
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        f2 = f(x2)
        # Hentikan jika hasilnya tak hingga atau tidak terdefinisi
        if not np.isfinite([x2, f2]).all():
            return data, None, "Nilai tidak terdefinisi. Coba tebakan awal lain."
        # Error = jarak hampiran baru dengan sebelumnya; simpan untuk tabel
        error = abs(x2 - x1)
        data.append({"Iterasi": i, "x0": x0, "x1": x1, "x2": x2,
                     "f(x2)": f2, "Error": error})
        # Berhenti jika sudah cukup teliti
        if error < tol or f2 == 0:
            return data, x2, None
        # Geser nilai untuk iterasi berikutnya
        x0, x1 = x1, x2
    return data, None, "Belum konvergen sampai iterasi maksimum."

# Judul halaman
st.title("SPNL Metode Secant")
st.write("Mencari akar persamaan non-linear f(x) = 0")

# Kotak input rumus dan angka, disusun dalam dua kolom
teks = st.text_input("f(x)", "x^3 - x - 2")
kiri, kanan = st.columns(2)
x0 = kiri.number_input("Tebakan awal x0", value=1.0, format="%.6f")
x1 = kanan.number_input("Tebakan awal x1", value=2.0, format="%.6f")
tol = kiri.number_input("Toleransi", value=1e-6, min_value=1e-12, format="%.10f")
maks = kanan.number_input("Iterasi maksimum", value=50, min_value=1, max_value=500)

# Bagian di bawah dijalankan saat tombol Hitung ditekan
if st.button("Hitung", type="primary"):
    try:
        # Siapkan fungsi lalu jalankan metode Secant
        f = buat_fungsi(teks)
        with np.errstate(all="ignore"):
            data, akar, pesan = secant(f, x0, x1, tol, int(maks))

            # Tampilkan akar, atau pesan kesalahan jika gagal
            if akar is not None:
                st.success(f"Akar hampiran: x = {akar:.8f} ({len(data)} iterasi)")
            else:
                st.error(pesan)
                      
             # Tampilkan tabel semua iterasi
            if data:
                st.subheader("Tabel iterasi")
                tabel = pd.DataFrame(data).set_index("Iterasi")
                st.dataframe(tabel.style.format("{:.8f}"))

                # Gambar grafik f(x) di sekitar titik-titik yang dilalui
                titik = [x0, x1] + [d["x2"] for d in data]
                xs = np.linspace(min(titik) - 0.5, max(titik) + 0.5, 300)
                st.subheader("Grafik f(x)")
                st.line_chart(pd.DataFrame({"x": xs, "f(x)": [f(v) for v in xs]}),
                              x="x", y="f(x)")
    # Tangkap kesalahan, misalnya rumus salah ketik
    except Exception as err:
        st.error(f"Persamaan tidak dapat dihitung: {err}")
