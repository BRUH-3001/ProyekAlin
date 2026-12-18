# Nama: Azrel Sakhi Reswara
# NPM: 140810250098

# A.	Latar Belakang
Proyek yang saya mulai ini terinspirasi dari GeoGebra. Sebagai pembuka, GeoGebra merupakan alat aplikasi matematika yang dapat melakukan hal serbaguna, termasuk menampilkan transformasi matriks. Namun, agar pengguna dapat menampilkan matriks, pengguna harus menyusun objek dan perintahnya sendiri satu per satu (misalnya ApplyMatrix, Determinant, dan Invert). 
Tak hanya itu, berhubung adanya proyek pengaplikasian materi aljabar linier, saya memutuskan untuk membuat sebuah program transformasi linier yang berjalan pada Python. Proyek ini mengambil sebagian kecil kemampuan GeoGebra dan memuat kemampuan menggambar transformasi bidang pada koordinat Kartesius dan menunjukkan determinan, invers, nilai, serta vektor Eigen di dalamnya. Nantinya, pengguna hanya cukup mengisi kolom matriks pada 2 x 2 dan dapat melihat hasilnya pada Kartesius serta kolom dibawah.

# B.	Cara menjalankan program
Untuk menjalankan program, pengguna diharapkan untuk mengunduh Python pada laptop mereka. Pada Windows, pengguna dapat mengunduh langsung dari python.org. Setelah mengunduh python secara utuh, pengguna dapat mengetik di command prompt/terminal mereka “python aljabar_linier.py” dan program dapat berjalan dengan semestinya. Jika python tidak dikenali pada command prompt, pengguna dapat mengubahnya dengan py.

# C.	Arsitektur Program 
Pada program yang saya buat, saya membuat kode Python pada suatu metode OOP, atau Pemrograman Berorientasi Objek, dimana kode saya pisahkan menjadi dua kelas utama. Kelas pertama bertanggung jawab untuk melakukan perhitungan dan menjadi basis rumus pada kode. Sedangkan kelas kedua bertanggung jawab untuk menampilkan program serta mengubah hasil perhitungan kode menjadi tampilan yang dapat dilihat pengguna.
Dengan pemisahan ini, seluruh rumus aljabar linier berada di satu tempat sehingga mudah ditemukan dan dijelaskan, sedangkan tampilan dapat diubah tanpa menyentuh rumus.

# D.	Materi Aljabar Linier yang Digunakan
Didalam proyek ini, saya memakai setidaknya tujuh materi aljabar linier untuk membuat program bekerja. Ada transformasi linier, operasi matriks berupa interpolasi dan transformasi titik, determinan matriks, matriks invertible, invers matriks, nilai dan vektor Eigen. Untuk lengkapnya sebagai berikut:
·	Transformasi Linier
Matriks A dipandang sebagai fungsi T(v) = Av yang memindahkan setiap titik pada bidang. Fungsi transformasi_titik menerapkannya pada satu titik:
def transformasi_titik(self, titik):
        """Perkalian matriks-vektor.  [x'; y'] = [a b; c d] [x; y]"""
        x, y = titik
        return (self.a * x + self.b * y, self.c * x + self.d * y)

·	Operasi Matriks
Ada duua operasi yang dipakai. Pertama, perkalian matriks-vektor pada transformasi_titik di atas. Kedua, pada slider animasi, interpolasi membentuk matriks antara identitas I dan A dengan penjumlahan matriks dan perkalian skalar, yaitu M(t) = I + t(A − I):
def interpolasi(self, t):
        """M(t) = I + t (A - I): t=0 -> identitas, t=1 -> A."""
        return Matrix2D(1 + t * (self.a - 1), t * self.b,
                        t * self.c, 1 + t * (self.d - 1))

·	Determinan Matriks
Determinan matriks berupa det(A) = ad − bc. Nilai mutlaknya adalah faktor perubahan luas, dan tandanya menunjukkan apakah orientasi bidang terbalik:
 def hitung_determinan(self):
        """det(A) = ad - bc.  |det| = faktor perubahan luas."""
        return self.a * self.d - self.b * self.c

·	Invers Matriks
Matriks 2×2 memiliki invers jika dan hanya jika det(A) ≠ 0. Pengecekan ini dilakukan di awal fungsi invers. Namun, jika det ≠ 0, invers dihitung dengan rumus adjoin A⁻¹ = (1/det)·[d −b; −c a]:
 def invers(self):
        """A^-1 = (1/det) [ d -b; -c a ].  None jika det = 0 (tidak invertible)."""
        det = self.hitung_determinan()
        if abs(det) < EPS:
            return None
        return Matrix2D(self.d / det, -self.b / det, -self.c / det, self.a / det)

·	Nilai dan Vektor Eigen
Dari Av = λv diperoleh det(A − λI) = 0, yaitu λ² − tr(A)·λ + det(A) = 0. Jejak (trace) jejak = a + d dipakai pada persamaan ini, lalu akarnya dicari dengan rumus kuadrat. Jika diskriminan negatif, tidak ada nilai eigen real. Untuk mencari Vektor Eigen, Vektor Eigen diperoleh dari sistem persamaan linear homogen (A − λI)v = 0. Dari satu baris [p q] yang tidak nol, persamaan px + qy = 0 dipenuhi oleh v = (q, −p), lalu vektornya dinormalkan. Fungsi eigen menggabungkan kedua hasil dan menangani kasus nilai eigen kembar.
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
