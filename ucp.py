from abc import ABC, abstractmethod
from datetime import date
import getpass

# 1. abstract class pengguna & turunannya

class Pengguna(ABC):
    def __init__(self, id_pengguna: str, nama: str, password: str):
        self.__id_pengguna = id_pengguna
        self.__nama = nama
        self.__password = password

    def get_id_pengguna(self) -> str:
        return self.__id_pengguna

    def get_nama(self) -> str:
        return self.__nama

    def set_password(self, password_baru: str) -> None:
        if len(password_baru) >= 6:
            self.__password = password_baru
        else:
            raise ValueError("Password minimal harus terdiri dari 6 karakter.")

    def login(self, id_input: str, pw_input: str) -> bool:
        return self.__id_pengguna == id_input and self.__password == pw_input

    @abstractmethod
    def tampilkan_menu(self) -> None:
        pass


class Admin(Pengguna):
    def __init__(self, id_pengguna: str, nama: str, password: str, jabatan: str):
        super().__init__(id_pengguna, nama, password)
        self.__jabatan = jabatan

    def get_jabatan(self) -> str:
        return self.__jabatan

    def kelola_pengguna(self, daftar_pengguna: list) -> None:
        while True:
            print("\n=== KELOLA DATA PENGGUNA ===")
            print("1. Lihat Daftar Pengguna")
            print("2. Hapus Akun Mahasiswa")
            print("3. Reset Password Pengguna")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()

            if pilih == "1":
                print("\n--- DAFTAR PENGGUNA SISTEM ---")
                for i, user in enumerate(daftar_pengguna, start=1):
                    peran = "Admin" if isinstance(user, Admin) else "Mahasiswa"
                    print(f"{i}. [{peran}] ID: {user.get_id_pengguna()} | Nama: {user.get_nama()}")

            elif pilih == "2":
                id_hapus = input("Masukkan ID Mahasiswa yang akan dihapus: ").strip()
                target = next((u for u in daftar_pengguna if u.get_id_pengguna() == id_hapus), None)

                if target is None:
                    print("ID pengguna tidak ditemukan.")
                elif isinstance(target, Admin):
                    print("Akun Admin tidak dapat dihapus.")
                else:
                    daftar_pengguna.remove(target)
                    print(f"Akun mahasiswa '{target.get_nama()}' ({id_hapus}) berhasil dihapus.")

            elif pilih == "3":
                id_reset = input("Masukkan ID Pengguna untuk reset password: ").strip()
                target = next((u for u in daftar_pengguna if u.get_id_pengguna() == id_reset), None)

                if target is None:
                    print("ID pengguna tidak ditemukan.")
                else:
                    pw_baru = getpass.getpass("Masukkan Password Baru (min. 6 karakter): ")
                    try:
                        target.set_password(pw_baru)
                        print(f"Password untuk '{target.get_nama()}' berhasil direset!")
                    except ValueError as e:
                        print(f"Gagal: {e}")

            elif pilih == "0":
                break
            else:
                print("Pilihan tidak valid.")

    def lihat_transaksi(self, daftar_pengguna: list) -> None:
        print("\n=== SELURUH TRANSAKSI MAHASISWA ===")
        ada_data = False
        for user in daftar_pengguna:
            if isinstance(user, Mahasiswa):
                print(f"\nMahasiswa: {user.get_nama()} ({user.get_nim()})")
                if not user.get_daftar_transaksi():
                    print("  Belum ada transaksi.")
                else:
                    ada_data = True
                    for t in user.get_daftar_transaksi():
                        print("  ", end="")
                        t.tampilkan_detail()
        if not ada_data:
            print("\nBelum ada data transaksi tercatat di sistem.")

    def tampilkan_menu(self) -> None:
        print(f"\n=== MENU ADMIN ({self.get_nama()} - {self.__jabatan}) ===")
        print("1. Kelola / Lihat Data Pengguna")
        print("2. Lihat Seluruh Data Transaksi")
        print("0. Logout")


class Mahasiswa(Pengguna):
    def __init__(self, id_pengguna: str, nama: str, password: str, nim: str):
        super().__init__(id_pengguna, nama, password)
        self.__nim = nim
        self.__daftar_transaksi = []

    def get_nim(self) -> str:
        return self.__nim

    def get_daftar_transaksi(self) -> list:
        return self.__daftar_transaksi

    def tambah_pemasukan(self, id_t: str, nominal: float, tanggal: date, keterangan: str, sumber: str, notif: bool = True) -> None:
        pemasukan = Pemasukan(id_t, nominal, tanggal, keterangan, sumber)
        self.__daftar_transaksi.append(pemasukan)
        if notif:
            print("Pemasukan berhasil dicatat!")

    def tambah_pengeluaran(self, id_t: str, nominal: float, tanggal: date, keterangan: str, kategori: str, notif: bool = True) -> None:
        pengeluaran = Pengeluaran(id_t, nominal, tanggal, keterangan, kategori)
        self.__daftar_transaksi.append(pengeluaran)
        if notif:
            print("Pengeluaran berhasil dicatat!")

    # Simulasi overloading dengan default parameter
    def ubah_transaksi(self, id_transaksi: str, nominal_baru: float = None, keterangan_baru: str = None) -> bool:
        for transaksi in self.__daftar_transaksi:
            if transaksi.get_id_transaksi() == id_transaksi:
                if nominal_baru is not None:
                    transaksi.set_nominal(nominal_baru)
                if keterangan_baru is not None:
                    transaksi.set_keterangan(keterangan_baru)
                return True
        return False

    def hapus_transaksi(self, id_transaksi: str) -> bool:
        for transaksi in self.__daftar_transaksi:
            if transaksi.get_id_transaksi() == id_transaksi:
                self.__daftar_transaksi.remove(transaksi)
                return True
        return False

    def hitung_saldo(self) -> float:
        total_masuk = sum(t.get_nominal() for t in self.__daftar_transaksi if isinstance(t, Pemasukan))
        total_keluar = sum(t.get_nominal() for t in self.__daftar_transaksi if isinstance(t, Pengeluaran))
        return total_masuk - total_keluar

    def tampilkan_riwayat(self) -> None:
        print("\n=== RIWAYAT TRANSAKSI ===")
        if not self.__daftar_transaksi:
            print("Belum ada riwayat transaksi.")
            return
        for t in self.__daftar_transaksi:
            t.tampilkan_detail()
        print(f"Sisa Saldo Saat Ini: Rp{self.hitung_saldo():,.0f}")

    def tampilkan_laporan(self, periode: str) -> None:
        laporan = Laporan(periode, self.__daftar_transaksi)
        laporan.tampilkan_laporan()

    def tampilkan_menu(self) -> None:
        print(f"\n=== MENU MAHASISWA KOST ({self.get_nama()}) ===")
        print("1. Catat Pemasukan")
        print("2. Catat Pengeluaran")
        print("3. Ubah Transaksi")
        print("4. Hapus Transaksi")
        print("5. Lihat Riwayat & Sisa Saldo")
        print("6. Lihat Laporan Keuangan Bulanan")
        print("0. Logout")

# 2. abstract class transaksi & turunannya

class Transaksi(ABC):
    def __init__(self, id_transaksi: str, nominal: float, tanggal: date, keterangan: str):
        self.__id_transaksi = id_transaksi
        self.__nominal = 0.0
        self.set_nominal(nominal)
        self.__tanggal = tanggal
        self.__keterangan = keterangan

    def get_id_transaksi(self) -> str:
        return self.__id_transaksi

    def get_nominal(self) -> float:
        return self.__nominal

    def set_nominal(self, nominal: float) -> None:
        if nominal > 0:
            self.__nominal = nominal
        else:
            raise ValueError("Nominal transaksi harus lebih dari 0.")

    def get_tanggal(self) -> date:
        return self.__tanggal

    def get_keterangan(self) -> str:
        return self.__keterangan

    def set_keterangan(self, keterangan: str) -> None:
        self.__keterangan = keterangan

    @abstractmethod
    def tampilkan_detail(self) -> None:
        pass


class Pemasukan(Transaksi):
    def __init__(self, id_transaksi: str, nominal: float, tanggal: date, keterangan: str, sumber_pemasukan: str):
        super().__init__(id_transaksi, nominal, tanggal, keterangan)
        self.__sumber_pemasukan = sumber_pemasukan

    def get_sumber_pemasukan(self) -> str:
        return self.__sumber_pemasukan

    def tampilkan_detail(self) -> None:
        print(f"[+] {self.get_tanggal()} | {self.get_id_transaksi()} | "
              f"Rp{self.get_nominal():,.0f} | Sumber: {self.__sumber_pemasukan} | {self.get_keterangan()}")


class Pengeluaran(Transaksi):
    def __init__(self, id_transaksi: str, nominal: float, tanggal: date, keterangan: str, kategori: str):
        super().__init__(id_transaksi, nominal, tanggal, keterangan)
        self.__kategori = kategori

    def get_kategori(self) -> str:
        return self.__kategori

    def tampilkan_detail(self) -> None:
        print(f"[-] {self.get_tanggal()} | {self.get_id_transaksi()} | "
              f"Rp{self.get_nominal():,.0f} | Kategori: {self.__kategori} | {self.get_keterangan()}")

# 3. class laporan

class Laporan:
    def __init__(self, periode: str, daftar_transaksi: list):
        self.__periode = periode
        self.__daftar_transaksi = daftar_transaksi
        self.__total_pemasukan = 0.0
        self.__total_pengeluaran = 0.0
        self.__saldo_akhir = 0.0

    def hitung_total_pemasukan(self) -> float:
        self.__total_pemasukan = sum(
            t.get_nominal() for t in self.__daftar_transaksi if isinstance(t, Pemasukan)
        )
        return self.__total_pemasukan

    def hitung_total_pengeluaran(self) -> float:
        self.__total_pengeluaran = sum(
            t.get_nominal() for t in self.__daftar_transaksi if isinstance(t, Pengeluaran)
        )
        return self.__total_pengeluaran

    def hitung_saldo(self) -> float:
        self.__saldo_akhir = self.hitung_total_pemasukan() - self.hitung_total_pengeluaran()
        return self.__saldo_akhir

    def tampilkan_laporan(self) -> None:
        saldo = self.hitung_saldo()
        print(f"\n=== LAPORAN KEUANGAN BULANAN ({self.__periode}) ===")
        print(f"Total Pemasukan   : Rp{self.__total_pemasukan:,.0f}")
        print(f"Total Pengeluaran : Rp{self.__total_pengeluaran:,.0f}")
        print(f"Sisa Saldo        : Rp{saldo:,.0f}")

        # Pengelompokan pengeluaran berdasarkan kategori (KF-08)
        per_kategori = {}
        for t in self.__daftar_transaksi:
            if isinstance(t, Pengeluaran):
                kat = t.get_kategori()
                per_kategori[kat] = per_kategori.get(kat, 0.0) + t.get_nominal()

        if per_kategori:
            print("\nRincian Pengeluaran per Kategori:")
            for kat, jumlah in per_kategori.items():
                print(f"  - {kat:<15}: Rp{jumlah:,.0f}")

# 4. program utama

def main():
    # Data awal (tanpa database, disimpan di memori)
    admin = Admin("A01", "Pengelola Kost", "admin123", "Super Admin")
    mhs = Mahasiswa("M01", "Hanif", "hanif123", "20250140101")
    daftar_pengguna = [admin, mhs]

    # Contoh transaksi awal agar laporan langsung ada isinya (tanpa notif)
    mhs.tambah_pemasukan("IN01", 1500000, date.today(), "Uang saku bulanan", "Kiriman Orang Tua", notif=False)
    mhs.tambah_pengeluaran("OUT01", 600000, date.today(), "Bayar sewa kamar", "Kost", notif=False)
    mhs.tambah_pengeluaran("OUT02", 25000, date.today(), "Makan siang warmindo", "Makan", notif=False)

    counter_mhs = 2  # Karena M01 sudah dipakai data awal Hanif
    counter_in = 2
    counter_out = 3

    while True:
        print("\n" + "=" * 44)
        print("  APLIKASI PENGELOLAAN UANG MAHASISWA KOST")
        print("=" * 44)
        print("1. Login")
        print("2. Daftar Akun Baru (Mahasiswa)")
        print("0. Keluar Aplikasi")
        pilihan_awal = input("Pilih menu: ").strip()

        if pilihan_awal == "0":
            print("Terima kasih telah menggunakan aplikasi!")
            break

        elif pilihan_awal == "2":
            print("\n=== REGISTRASI AKUN MAHASISWA ===")
            nama = input("Masukkan Nama Lengkap : ").strip()
            nim = input("Masukkan NIM          : ").strip()
            pw = getpass.getpass("Buat Password (min. 6 karakter): ")

            if not nama or not nim:
                print("Nama dan NIM tidak boleh kosong.")
                continue
            if len(pw) < 6:
                print("Gagal: Password minimal harus terdiri dari 6 karakter.")
                continue

            id_baru = f"M{counter_mhs:02d}"
            counter_mhs += 1
            mhs_baru = Mahasiswa(id_baru, nama, pw, nim)
            daftar_pengguna.append(mhs_baru)
            print(f"Registrasi berhasil! ID Pengguna Anda adalah: {id_baru} (simpan untuk login).")
            continue

        elif pilihan_awal != "1":
            print("Pilihan tidak valid.")
            continue

        id_input = input("Masukkan ID Pengguna : ").strip()
        pw_input = getpass.getpass("Masukkan Password    : ")  # KNF-01: password tersembunyi

        user_aktif = None
        for user in daftar_pengguna:
            if user.login(id_input, pw_input):
                user_aktif = user
                break

        if user_aktif is None:
            print("Login gagal! ID atau Password salah.")
            continue

        # Loop menu sesuai peran (Polymorphism)
        while True:
            user_aktif.tampilkan_menu()
            pilih = input("Pilih menu: ").strip()

            if isinstance(user_aktif, Admin):
                if pilih == "1":
                    user_aktif.kelola_pengguna(daftar_pengguna)
                elif pilih == "2":
                    user_aktif.lihat_transaksi(daftar_pengguna)
                elif pilih == "0":
                    print("Logout berhasil.")
                    break
                else:
                    print("Pilihan tidak valid.")

            elif isinstance(user_aktif, Mahasiswa):
                try:
                    if pilih == "1":
                        nominal = float(input("Nominal pemasukan (Rp) : "))
                        sumber = input("Sumber (mis. Orang Tua/Beasiswa): ").strip()
                        ket = input("Keterangan             : ").strip()
                        user_aktif.tambah_pemasukan(f"IN{counter_in:02d}", nominal, date.today(), ket, sumber)
                        counter_in += 1

                    elif pilih == "2":
                        nominal = float(input("Nominal pengeluaran (Rp): "))
                        kategori = input("Kategori (Makan/Kost/Kuota/Lainnya): ").strip()
                        ket = input("Keterangan              : ").strip()
                        user_aktif.tambah_pengeluaran(f"OUT{counter_out:02d}", nominal, date.today(), ket, kategori)
                        counter_out += 1

                    elif pilih == "3":
                        user_aktif.tampilkan_riwayat()
                        id_t = input("Masukkan ID transaksi yang diubah: ").strip()
                        nom_str = input("Nominal baru (kosongkan jika tetap): ").strip()
                        ket_str = input("Keterangan baru (kosongkan jika tetap): ").strip()

                        nom_baru = float(nom_str) if nom_str else None
                        ket_baru = ket_str if ket_str else None

                        if user_aktif.ubah_transaksi(id_t, nom_baru, ket_baru):
                            print("Transaksi berhasil diubah!")
                        else:
                            print("ID transaksi tidak ditemukan.")

                    elif pilih == "4":
                        user_aktif.tampilkan_riwayat()
                        id_t = input("Masukkan ID transaksi yang dihapus: ").strip()
                        if user_aktif.hapus_transaksi(id_t):
                            print("Transaksi berhasil dihapus!")
                        else:
                            print("ID transaksi tidak ditemukan.")

                    elif pilih == "5":
                        user_aktif.tampilkan_riwayat()

                    elif pilih == "6":
                        periode = date.today().strftime("%B %Y")
                        user_aktif.tampilkan_laporan(periode)

                    elif pilih == "0":
                        print("Logout berhasil.")
                        break
                    else:
                        print("Pilihan tidak valid.")
                except ValueError as e:
                    print(f"Input tidak valid: {e}")


if __name__ == "__main__":
    main()