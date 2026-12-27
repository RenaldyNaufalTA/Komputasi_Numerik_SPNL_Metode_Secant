import ast

import numpy as np
import pandas as pd
import streamlit as st

FUNGSI = {"sin": np.sin, "cos": np.cos, "tan": np.tan, "exp": np.exp,
          "log": np.log, "log10": np.log10, "sqrt": np.sqrt}
KONSTANTA = {"pi": np.pi, "e": np.e}
DIIZINKAN = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name,
             ast.Constant, ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div,
             ast.Pow, ast.USub, ast.UAdd)


def buat_fungsi(teks):
    """Ubah teks menjadi fungsi f(x), hanya operasi matematika yang diizinkan."""
    pohon = ast.parse(teks.replace("^", "**"), mode="eval")
    for node in ast.walk(pohon):
        if not isinstance(node, DIIZINKAN):
            raise ValueError("ada penulisan yang tidak didukung")
        if isinstance(node, ast.Name) and node.id not in {"x", *FUNGSI, *KONSTANTA}:
            raise ValueError(f"nama '{node.id}' tidak dikenal")
        if isinstance(node, ast.Constant):
            node.value = float(node.value)
    kode = compile(pohon, "<f>", "eval")
    return lambda x: eval(kode, {"__builtins__": {}},
                          {**FUNGSI, **KONSTANTA, "x": np.float64(x)})


def secant(f, x0, x1, tol, maks):
    data = []
    for i in range(1, maks + 1):
        f0, f1 = f(x0), f(x1)
        if f1 == f0:
            return data, None, "f(x0) = f(x1), terjadi pembagian dengan nol."
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        f2 = f(x2)
        if not np.isfinite([x2, f2]).all():
            return data, None, "Nilai tidak terdefinisi. Coba tebakan awal lain."
        error = abs(x2 - x1)
        data.append({"Iterasi": i, "x0": x0, "x1": x1, "x2": x2,
                     "f(x2)": f2, "Error": error})
        if error < tol or f2 == 0:
            return data, x2, None
        x0, x1 = x1, x2
    return data, None, "Belum konvergen sampai iterasi maksimum."


st.title("Metode Secant")
st.write("Mencari akar persamaan non-linear f(x) = 0")

teks = st.text_input("f(x)", "x^3 - x - 2")
kiri, kanan = st.columns(2)
x0 = kiri.number_input("Tebakan awal x0", value=1.0, format="%.6f")
x1 = kanan.number_input("Tebakan awal x1", value=2.0, format="%.6f")
tol = kiri.number_input("Toleransi", value=1e-6, min_value=1e-12, format="%.10f")
maks = kanan.number_input("Iterasi maksimum", value=50, min_value=1, max_value=500)

if st.button("Hitung", type="primary"):
    try:
        f = buat_fungsi(teks)
        with np.errstate(all="ignore"):
            data, akar, pesan = secant(f, x0, x1, tol, int(maks))

            if akar is not None:
                st.success(f"Akar hampiran: x = {akar:.8f} ({len(data)} iterasi)")
            else:
                st.error(pesan)

            if data:
                st.subheader("Tabel iterasi")
                tabel = pd.DataFrame(data).set_index("Iterasi")
                st.dataframe(tabel.style.format("{:.8f}"))

                titik = [x0, x1] + [d["x2"] for d in data]
                xs = np.linspace(min(titik) - 0.5, max(titik) + 0.5, 300)
                st.subheader("Grafik f(x)")
                st.line_chart(pd.DataFrame({"x": xs, "f(x)": [f(v) for v in xs]}),
                              x="x", y="f(x)")
    except Exception as err:
        st.error(f"Persamaan tidak dapat dihitung: {err}")
