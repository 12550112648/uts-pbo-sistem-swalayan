import pandas as pd
import matplotlib.pyplot as plt
from abc import ABC, abstractmethod

# Konfigurasi Pandas untuk tampilan terminal yang lebih rapi
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.set_option('display.colheader_justify', 'center')

#kelas mixin
class KeuntunganMixin:
    def hitung_keuntungan_per_unit(self):
        return self.get_harga_jual() - self.get_harga_modal()
        
    def hitung_total_potensi_keuntungan(self):
        return self.hitung_keuntungan_per_unit() * self.get_stok()

class VisualisasiGrafikMixin:
    """Mixin khusus untuk membuat grafik matplotlib"""
    def tampilkan_grafik_penjualan(self, log_transaksi):
        if not log_transaksi:
            print("\n[Sistem] Belum ada transaksi untuk dibuat grafik.")
            return

        df = pd.DataFrame(log_transaksi)
        urutan_bulan = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 
                        'Jul', 'Ags', 'Sep', 'Okt', 'Nov', 'Des']
        df['Bulan'] = pd.Categorical(df['Bulan'], categories=urutan_bulan, ordered=True)
        
        penjualan_bulanan = df.groupby('Bulan', observed=False)['Total Bayar'].sum()
        
        plt.figure(figsize=(10, 5))
        penjualan_bulanan.plot(kind='line', marker='o', color='#1976D2', linewidth=2.5, markersize=8, zorder=2)
        
        plt.title('Tren Pendapatan Toko per Bulan (1 Tahun)', fontsize=14, fontweight='bold')
        plt.xlabel('Bulan', fontsize=12)
        plt.ylabel('Total Pendapatan (Rp)', fontsize=12)
        plt.xticks(range(len(urutan_bulan)), urutan_bulan, rotation=0)
        plt.grid(True, linestyle='--', alpha=0.7, zorder=1)
        
        for i, val in enumerate(penjualan_bulanan):
            if val > 0:
                plt.text(i, val + (penjualan_bulanan.max() * 0.03), f"Rp {val:,.0f}", ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        plt.show()

#class abstract
class ItemSwalayan(ABC):
    def __init__(self, nama, harga_modal, harga_jual, stok):
        self._nama = nama                  # Protected
        self.__harga_modal = harga_modal   # Private (Enkapsulasi)
        self.__harga_jual = harga_jual     # Private (Enkapsulasi)
        self.__stok = stok                 # Private (Enkapsulasi)

    #getter
    def get_nama(self): return self._nama
    def get_harga_modal(self): return self.__harga_modal
    def get_harga_jual(self): return self.__harga_jual
    def get_stok(self): return self.__stok

    def update_stok(self, jumlah):
        if self.__stok + jumlah >= 0:
            self.__stok += jumlah
            return True
        else:
            return False

    @abstractmethod
    def hitung_nilai_aset(self): pass
    
    @abstractmethod
    def get_info(self): pass

#inheritance
class Makanan(ItemSwalayan, KeuntunganMixin):
    def __init__(self, nama, harga_modal, harga_jual, stok, exp_date):
        super().__init__(nama, harga_modal, harga_jual, stok)
        self.__exp_date = exp_date 

    def hitung_nilai_aset(self):
        return self.get_harga_jual() * self.get_stok()

    def get_info(self):
        return f"Makanan (Exp: {self.__exp_date})"

class Minuman(ItemSwalayan, KeuntunganMixin):
    def __init__(self, nama, harga_modal, harga_jual, stok, ukuran):
        super().__init__(nama, harga_modal, harga_jual, stok)
        self.__ukuran = ukuran 

    def hitung_nilai_aset(self):
        return self.get_harga_jual() * self.get_stok()

    def get_info(self):
        return f"Minuman ({self.__ukuran})"

#main class
class SmartStockManager(VisualisasiGrafikMixin):
    def __init__(self):
        self.__daftar_barang = []          
        self.__log_transaksi = []          

    def tambah_barang(self, barang):
        self.__daftar_barang.append(barang)
        print(f"[Admin] Barang didaftarkan: {barang.get_nama()}")

    def proses_transaksi_kasir(self, barang, jumlah_beli, bulan):
        """Memproses penjualan dan otomatis mencetak laporan ke terminal"""
        if barang.update_stok(-jumlah_beli):
            total_bayar = barang.get_harga_jual() * jumlah_beli
            keuntungan = barang.hitung_keuntungan_per_unit() * jumlah_beli
            
            self.__log_transaksi.append({
                "Bulan": bulan, "Nama Barang": barang.get_nama(),
                "Jumlah Beli": jumlah_beli, "Total Bayar": total_bayar,
                "Profit Bersih": keuntungan
            })
            
            # PINDAHKAN PRINT KE SINI (Cukup tulis 1 kali untuk selamanya)
            print(f"[Kasir] Pembelian toko : {barang.get_nama()} dibeli {jumlah_beli} unit (Bulan: {bulan})")
            return True
        else:
            print(f"[Sistem] GAGAL: Stok {barang.get_nama()} tidak cukup untuk transaksi!")
            return False

    def ekspor_laporan_excel(self):
        if not self.__daftar_barang:
            print("[Sistem] Data kosong, ekspor dibatalkan.")
            return

        data_untuk_excel = []
        for barang in self.__daftar_barang:
            data_untuk_excel.append({
                "Nama Barang": barang.get_nama(),
                "Kategori/Info": barang.get_info(),
                "Stok Akhir": barang.get_stok(),
                "Harga Modal": barang.get_harga_modal(),
                "Harga Jual": barang.get_harga_jual(),
                "Total Aset (Jual)": barang.hitung_nilai_aset(),
                "Potensi Profit": barang.hitung_total_potensi_keuntungan()
            })

        df = pd.DataFrame(data_untuk_excel)
        nama_file = "Laporan_Stok_SmartStock.xlsx"
        
        # Menggunakan ExcelWriter untuk mengatur format sel
        with pd.ExcelWriter(nama_file, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Laporan Stok')
            
            workbook  = writer.book
            worksheet = writer.sheets['Laporan Stok']
            
            # 1. Format Currency (ribuan) untuk kolom harga dan profit (Kolom D, E, F, G)
            format_rp = '#,##0' 
            for col_num in [4, 5, 6, 7]: 
                for row_num in range(2, len(df) + 2):
                    cell = worksheet.cell(row=row_num, column=col_num)
                    cell.number_format = format_rp

            # 2. Atur Lebar Kolom Otomatis (Auto-fit)
            for col in worksheet.columns:
                max_length = 0
                column = col[0].column_letter # Mendapatkan huruf kolom (A, B, C, dst)
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except: pass
                worksheet.column_dimensions[column].width = max_length + 5

        print(f"Laporan Stock tersedia: '{nama_file}'")

    def tampilkan_laporan_grafik(self):
        if not self.__daftar_barang:
            print("\n[Sistem] Inventaris Kosong.")
            return
        
        print("\n[Sistem] Data tabel laporan akhir tahun telah dialihkan ke file Excel.")
        print("[Sistem] Membuka grafik pendapatan bulanan dalam 1 tahun terakhir")
        self.tampilkan_grafik_penjualan(self.__log_transaksi)



# SKENARIO PENGUJIAN APLIKASI (UNIT TESTING MANUAL)
if __name__ == "__main__":
    print("SMARTSWALAYAN\n")
    sistem = SmartStockManager()

   #DATA AWAL
    print(">> 1. ADMIN: Menginput data barang")
    roti = Makanan("Sari Roti", 10000, 15000, 50, "Des 2026") # Stok awal 50
    kopi = Minuman("Kopi Kenangan", 8000, 12000, 50, "250 ml") # Stok awal 40
    
    sistem.tambah_barang(roti)
    sistem.tambah_barang(kopi)

    #TRANSAKSI TOKO
    print("\n>> 2. KASIR: Memproses transaksi")
    sistem.proses_transaksi_kasir(roti, 1, "Jan")
    sistem.proses_transaksi_kasir(kopi, 5, "Jul")
    sistem.proses_transaksi_kasir(roti, 2, "Feb")
    sistem.proses_transaksi_kasir(kopi, 6, "Des")
    sistem.proses_transaksi_kasir(kopi, 30, "Sep")

    # 3. FITUR SISTEM: Validasi stok otomatis (Cegah stok minus)
    sistem.proses_transaksi_kasir(roti, 100, "Mar")
       
    # 4. PERAN MANAJER: Membuat laporan akhir
    print("\n>> 4. MANAJER: Mencetak Laporan Excel & Grafik")
    sistem.ekspor_laporan_excel()
    sistem.tampilkan_laporan_grafik()