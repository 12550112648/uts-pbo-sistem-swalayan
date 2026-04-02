import unittest
# Asumsi file utama Anda bernama swalayan.py
# Jika nama filenya berbeda, ganti 'swalayan' sesuai nama file Anda
from swalayan import Makanan, Minuman, SmartStockManager

class TestSmartSwalayan(unittest.TestCase):

    def setUp(self):
        """Inisialisasi objek sebelum setiap tes dijalankan"""
        self.sistem = SmartStockManager()
        self.roti = Makanan("Sari Roti", 10000, 15000, 50, "Des 2026")
        self.kopi = Minuman("Kopi Kenangan", 8000, 12000, 20, "250 ml")

    def test_inisialisasi_barang(self):
        """Menguji apakah atribut barang tersimpan dengan benar (Enkapsulasi)"""
        self.assertEqual(self.roti.get_nama(), "Sari Roti")
        self.assertEqual(self.roti.get_stok(), 50)
        self.assertEqual(self.kopi.get_harga_jual(), 12000)

    def test_hitung_keuntungan(self):
        """Menguji logika KeuntunganMixin"""
        # Profit per unit: 15.000 - 10.000 = 5.000
        self.assertEqual(self.roti.hitung_keuntungan_per_unit(), 5000)
        # Total potensi profit: 5.000 * 50 stok = 250.000
        self.assertEqual(self.roti.hitung_total_potensi_keuntungan(), 250000)

    def test_update_stok_valid(self):
        """Menguji pengurangan stok yang valid"""
        hasil = self.roti.update_stok(-10)
        self.assertTrue(hasil)
        self.assertEqual(self.roti.get_stok(), 40)

    def test_update_stok_invalid(self):
        """Menguji pencegahan stok minus (Validasi)"""
        # Mencoba mengurangi 60 padahal stok hanya 50
        hasil = self.roti.update_stok(-60)
        self.assertFalse(hasil)
        self.assertEqual(self.roti.get_stok(), 50) # Stok tidak boleh berubah

    def test_proses_transaksi_kasir_sukses(self):
        """Menguji alur transaksi penjualan yang berhasil"""
        # Beli 5 kopi
        hasil = self.sistem.proses_transaksi_kasir(self.kopi, 5, "Jan")
        self.assertTrue(hasil)
        self.assertEqual(self.kopi.get_stok(), 15)

    def test_proses_transaksi_kasir_gagal(self):
        """Menguji alur transaksi jika stok tidak cukup"""
        # Beli 100 kopi padahal stok cuma 20
        hasil = self.sistem.proses_transaksi_kasir(self.kopi, 100, "Feb")
        self.assertFalse(hasil)
        self.assertEqual(self.kopi.get_stok(), 20)

    def test_polimorfisme_info(self):
        """Menguji apakah get_info memberikan output yang berbeda sesuai tipe"""
        self.assertIn("Exp:", self.roti.get_info())
        self.assertIn("250 ml", self.kopi.get_info())

if __name__ == "__main__":
    unittest.main()