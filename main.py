import math

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:
    raise SystemExit("Tkinter belum terpasang.\n"
                     "Linux (Debian/Ubuntu): sudo apt install python3-tk")

EPS = 1e-9  # galat floating point


def fmt(x):
    """Format angka: maksimal 3 desimal, tanpa nol berlebih."""
    x = round(x, 3)
    if x == 0:
        x = 0.0
    return f"{x:.3f}".rstrip("0").rstrip(".")


# =====================================================================
# CLASS 1: Matrix2D  -> matriks 2x2  [ a  b ]
#                                    [ c  d ]
# =====================================================================
class Matrix2D:
    def __init__(self, a, b, c, d):
        self.a, self.b, self.c, self.d = a, b, c, d

    # --- Transformasi linier: T(v) = A v ------------------------------
    def transformasi_titik(self, titik):
        """Perkalian matriks-vektor.  [x'; y'] = [a b; c d] [x; y]"""
        x, y = titik
        return (self.a * x + self.b * y, self.c * x + self.d * y)

    # --- Determinan ----------------------------------------------------
    def hitung_determinan(self):
        """det(A) = ad - bc.  |det| = faktor perubahan luas."""
        return self.a * self.d - self.b * self.c

    def jejak(self):
        """Trace = a + d (jumlah diagonal utama)."""
        return self.a + self.d

    # --- Invers --------------------------------------------------------
    def invers(self):
        """A^-1 = (1/det) [ d -b; -c a ].  None jika det = 0 (tidak invertible)."""
        det = self.hitung_determinan()
        if abs(det) < EPS:
            return None
        return Matrix2D(self.d / det, -self.b / det, -self.c / det, self.a / det)

    # --- Nilai eigen & vektor eigen ------------------------------------
    def nilai_eigen(self):
        """Akar dari  lambda^2 - tr(A) lambda + det(A) = 0  (rumus kuadrat).
        None jika diskriminan < 0 (tidak ada eigen real, misalnya rotasi)."""
        tr, det = self.jejak(), self.hitung_determinan()
        diskriminan = tr * tr - 4 * det
        if diskriminan < -EPS:
            return None
        akar = math.sqrt(max(diskriminan, 0))
        return ((tr + akar) / 2, (tr - akar) / 2)

    def vektor_eigen(self, lam):
        """Selesaikan (A - lam I) v = 0.  Ambil satu baris tak-nol [p q] dari
        (A - lam I); persamaan p x + q y = 0 dipenuhi oleh v = (q, -p)."""
        p, q = self.a - lam, self.b          
        if abs(p) + abs(q) < EPS:
            p, q = self.c, self.d - lam      
        if abs(p) + abs(q) < EPS:
            return (1, 0)                    
        v = (q, -p)
        panjang = math.hypot(*v)
        return (v[0] / panjang, v[1] / panjang)

    def eigen(self):
        """Daftar pasangan (lambda, vektor eigen); None jika tidak ada eigen real."""
        nilai = self.nilai_eigen()
        if nilai is None:
            return None
        l1, l2 = nilai
        if abs(l1 - l2) > EPS:                              
            return [(l1, self.vektor_eigen(l1)), (l2, self.vektor_eigen(l2))]
        if abs(self.b) < EPS and abs(self.c) < EPS:         
            return [(l1, (1, 0)), (l1, (0, 1))]
        return [(l1, self.vektor_eigen(l1))]                

    # --- Untuk slider animasi ------------------------------------------
    def interpolasi(self, t):
        """M(t) = I + t (A - I): t=0 -> identitas, t=1 -> A."""
        return Matrix2D(1 + t * (self.a - 1), t * self.b,
                        t * self.c, 1 + t * (self.d - 1))

    # --- Preset: matriks transformasi standar --------------------------
    @classmethod
    def rotasi(cls, derajat):
        t = math.radians(derajat)
        return cls(math.cos(t), -math.sin(t), math.sin(t), math.cos(t))

    @classmethod
    def skala(cls, sx, sy):
        return cls(sx, 0, 0, sy)

    @classmethod
    def shear(cls, k):
        return cls(1, k, 0, 1)


# =====================================================================
# CLASS 2: App -> jendela Tkinter + gambar di Canvas
# =====================================================================
class App(tk.Tk):
    UKURAN = 560  # sisi kanvas (piksel)

    def __init__(self):
        super().__init__()
        self.title("Visualisator Transformasi Linier 2D")
        self.target = Matrix2D(1, 0, 0, 1)   # memasukkan input matriks dari pengguna
        self._buat_tampilan()
        self.terapkan()

    # ---------------- tampilan ----------------
    def _buat_tampilan(self):
        self.kanvas = tk.Canvas(self, width=self.UKURAN, height=self.UKURAN, bg="white")
        self.kanvas.pack(side="right", padx=8, pady=8)

        kiri = tk.Frame(self, padx=10, pady=10)
        kiri.pack(side="left", fill="y")

        tk.Label(kiri, text="Matriks A", font=("Arial", 12, "bold")).pack(anchor="w")
        kotak = tk.Frame(kiri)
        kotak.pack(pady=4)
        self.var = [tk.StringVar(value=v) for v in ("1", "0", "0", "1")]
        for i in range(4):
            tk.Entry(kotak, textvariable=self.var[i], width=7, justify="center").grid(
                row=i // 2, column=i % 2, padx=3, pady=3)
        tk.Button(kiri, text="Terapkan", command=self.terapkan).pack(fill="x")

        tk.Label(kiri, text="Animasi: I -> A").pack(anchor="w", pady=(8, 0))
        self.slider = tk.Scale(kiri, from_=0, to=1, resolution=0.01,
                               orient="horizontal", command=self._geser)
        self.slider.set(1)
        self.slider.pack(fill="x")

        tk.Label(kiri, text="Preset", font=("Arial", 12, "bold")).pack(anchor="w", pady=(8, 0))
        baris = tk.Frame(kiri)
        baris.pack(fill="x")
        tk.Label(baris, text="Sudut:").pack(side="left")
        self.var_sudut = tk.StringVar(value="45")
        tk.Entry(baris, textvariable=self.var_sudut, width=5).pack(side="left", padx=4)
        tk.Button(baris, text="Rotasi", command=self._preset_rotasi).pack(side="left")

        for nama, matriks in [("Skala (2, 0.5)", Matrix2D.skala(2, 0.5)),
                              ("Shear (k = 1)", Matrix2D.shear(1)),
                              ("Refleksi sumbu-x", Matrix2D.skala(1, -1)),
                              ("Refleksi sumbu-y", Matrix2D.skala(-1, 1)),
                              ("Singular (det = 0)", Matrix2D(1, 2, 2, 4)),
                              ("Identitas", Matrix2D(1, 0, 0, 1))]:
            tk.Button(kiri, text=nama, command=lambda m=matriks: self._pakai(m)).pack(fill="x", pady=1)

        tk.Label(kiri, text="Informasi", font=("Arial", 12, "bold")).pack(anchor="w", pady=(8, 0))
        self.info = tk.Label(kiri, justify="left", anchor="w", font=("Courier", 10), wraplength=250)
        self.info.pack(fill="x")

    # ---------------- aksi pengguna ----------------
    def terapkan(self):
        try:
            a, b, c, d = [float(v.get().replace(",", ".")) for v in self.var]
        except ValueError:
            messagebox.showerror("Input salah", "Isi keempat kotak dengan angka.")
            return
        self.target = Matrix2D(a, b, c, d)
        self.slider.set(1)
        self._tampilkan(self.target)

    def _pakai(self, m):
        for var, nilai in zip(self.var, (m.a, m.b, m.c, m.d)):
            var.set(fmt(nilai))
        self.terapkan()

    def _preset_rotasi(self):
        try:
            self._pakai(Matrix2D.rotasi(float(self.var_sudut.get().replace(",", "."))))
        except ValueError:
            messagebox.showerror("Input salah", "Sudut harus berupa angka.")

    def _geser(self, nilai):
        self._tampilkan(self.target.interpolasi(float(nilai)))

    # ---------------- menggambar ----------------
    def _tampilkan(self, m):
        self._gambar(m)
        self.info.config(text=self._teks_info(m))

    def _gambar(self, m):
        k, U = self.kanvas, self.UKURAN
        k.delete("all")
        
        kotak = [(0, 0), (1, 0), (1, 1), (0, 1)]
        hasil = [m.transformasi_titik(t) for t in kotak]
        lim = max(3, 1.4 * max([abs(v) for p in hasil for v in p] + [1]))
        px = U / 2 / lim                                   # piksel per satuan

        def layar(p):                                      # koordinat matematika -> piksel
            return (U / 2 + p[0] * px, U / 2 - p[1] * px)

        def garis(p, q, **opsi):
            k.create_line(*layar(p), *layar(q), **opsi)

        # 1. Grid asli (abu-abu) dan grid hasil transformasi (biru).
        #    Transformasi linier menjaga garis tetap lurus, jadi cukup
        #    transformasikan dua titik ujung tiap garis.
        r = min(30, max(10, int(lim) + 1))
        for n in range(-r, r + 1):
            for awal, akhir in (((n, -r), (n, r)), ((-r, n), (r, n))):
                garis(awal, akhir, fill="#dddddd")
                garis(m.transformasi_titik(awal), m.transformasi_titik(akhir), fill="#7aa7e0")

        # 2. Persegi satuan: hasil (oranye) dan asli (garis putus-putus)
        k.create_polygon([c for t in hasil for c in layar(t)],
                         fill="#ffd9a0", outline="darkorange", width=2)
        k.create_polygon([c for t in kotak for c in layar(t)],
                         fill="", outline="gray", dash=(4, 3), width=2)
        garis((-lim, 0), (lim, 0), fill="black")
        garis((0, -lim), (0, lim), fill="black")

        # 3. Garis arah vektor eigen (ungu putus-putus)
        for lam, v in (m.eigen() or []):
            garis((-lim * v[0], -lim * v[1]), (lim * v[0], lim * v[1]),
                  fill="purple", dash=(6, 4), width=2)
            k.create_text(*layar((0.8 * lim * v[0], 0.8 * lim * v[1])),
                          text=f"lambda = {fmt(lam)}", fill="purple")

        # 4. Vektor basis setelah transformasi: kolom 1 = T(e1), kolom 2 = T(e2)
        for vektor, warna, nama in ((m.transformasi_titik((1, 0)), "red", "T(e1)"),
                                    (m.transformasi_titik((0, 1)), "green", "T(e2)")):
            k.create_line(*layar((0, 0)), *layar(vektor), arrow="last", width=3, fill=warna)
            k.create_text(*layar(vektor), text=" " + nama, anchor="w", fill=warna)

        # 5. Legenda
        for i, (warna, teks) in enumerate([("gray", "-- persegi satuan asli"),
                                           ("darkorange", "[] hasil transformasi"),
                                           ("#7aa7e0", "grid hasil transformasi"),
                                           ("purple", "-- arah vektor eigen")]):
            k.create_text(8, 8 + 16 * i, text=teks, anchor="nw", fill=warna)

    def _teks_info(self, m):
        det = m.hitung_determinan()
        baris = [f"[{fmt(m.a):>6} {fmt(m.b):>6}]",
                 f"[{fmt(m.c):>6} {fmt(m.d):>6}]", "",
                 f"det = {fmt(det)}  (luas x {fmt(abs(det))})"]
        if det < -EPS:
            baris.append("orientasi terbalik")

        inv = m.invers()
        if inv is None:
            baris += ["", "Tidak punya invers (det = 0)"]
        else:
            baris += ["", "Invers:", f"[{fmt(inv.a):>6} {fmt(inv.b):>6}]",
                      f"[{fmt(inv.c):>6} {fmt(inv.d):>6}]"]

        eigen = m.eigen()
        baris.append("")
        if eigen is None:
            baris.append("Tidak ada nilai eigen real")
        else:
            baris += [f"lambda = {fmt(l)}, v = ({fmt(v[0])}, {fmt(v[1])})" for l, v in eigen]
        return "\n".join(baris)


if __name__ == "__main__":
    App().mainloop()
