import sys
import os
import cv2
import numpy as np
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox
from PyQt5.uic import loadUi
from PyQt5.QtCore import QTimer, QTime, Qt
from PyQt5.QtGui import QImage, QPixmap

# Çalışma dizini ayarla
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Modülleri import et
try:
    import resim_modulu
    import video_modulu
except ImportError as e:
    print(f"HATA: Modül yüklenemedi: {e}")
    sys.exit(1)

class Arayuz(QMainWindow):
    def __init__(self):
        super(Arayuz, self).__init__()
        
        # UI yükle
        loadUi('tasarim.ui', self)
        
        # Değişkenler
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.video_dongusu)
        
        self.cap = None
        self.islem_modu = ""
        
        # Ters video
        self.ters_video_listesi = []
        self.ters_index = 0
        
        # İşlem değişkenleri
        self.son_islenen_goruntu = None
        self.onceki_kare = None
        self.kare_sayaci = 0
        self.video_fps = 24.0
        
        # Kayıt
        self.video_kayit_aktif = False
        self.video_yazici = None
        self.kayit_dosya_yolu = ""
        self.video_yazici_w = 0
        self.video_yazici_h = 0

        # Saat timer
        self.saat_timer = QTimer(self)
        self.saat_timer.timeout.connect(self.saati_guncelle)
        self.saat_timer.start(1000)

        # Buton bağlantıları
        self.btn_varsayilan.clicked.connect(self.varsayilan_oynat)
        self.btn_baslat.clicked.connect(self.dosya_sec)
        self.btn_renk_uygula.clicked.connect(self.renk_uygula)
        self.btn_sifirla.clicked.connect(self.sifirla)
        self.btn_kaydet.clicked.connect(self.kaydet)
        
        # SpinBox başlangıç değeri (50 = değişiklik yok)
        self.spin_oran.setValue(50)
        
        # Kullanılmayan label'ları gizle
        if hasattr(self, 'label_4'):
            self.label_4.setVisible(False)
        if hasattr(self, 'label_5'):
            self.label_5.setVisible(False)
        if hasattr(self, 'slider_hiz'):
            self.slider_hiz.setVisible(False)
        
        # İlk label text'i temizle
        self.lbl_sonuc.setText("")

    def saati_guncelle(self):
        self.lbl_saat.setText(QTime.currentTime().toString('hh:mm:ss'))

    def log_yaz(self, mesaj):
        self.textBrowser.append(f">> {mesaj}")

    def resim_goster(self, cv_img):
        if cv_img is None:
            return
        
        try:
            rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            qt_img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_img)
            self.lbl_sonuc.setPixmap(pixmap.scaled(
                self.lbl_sonuc.size(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            ))
        except Exception as e:
            print(f"Resim gösterme hatası: {e}")

    def sifirla(self):
        self.lbl_sonuc.clear()
        self.lbl_sonuc.setText("")
        
        if self.video_kayit_aktif:
            self.kaydi_bitir()
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.timer.stop()
        self.ters_video_listesi = []
        self.ters_index = 0
        self.son_islenen_goruntu = None
        self.onceki_kare = None
        self.kare_sayaci = 0
        
        # Orijinal resmi temizle (renk ayarları için)
        if hasattr(self, 'orijinal_resim'):
            delattr(self, 'orijinal_resim')
        
        # Bölgesel oynatma seçimini sıfırla
        video_modulu.bolgesel_sifirla()
        
        # Gezici yazıyı sıfırla
        video_modulu.gezici_yazi_sifirla()
        if hasattr(self, 'gezici_yazi_metni'):
            delattr(self, 'gezici_yazi_metni')
        
        self.log_yaz("✓ Sistem sıfırlandı")

    def video_dongusu(self):
        frame = None
        ret = False

        if "Tersten" in self.islem_modu:
            if self.ters_index < len(self.ters_video_listesi):
                frame = self.ters_video_listesi[self.ters_index]
                self.ters_index += 1
                ret = True
            else:
                self.timer.stop()
                self.log_yaz("✓ Ters oynatma bitti")
                if self.video_kayit_aktif:
                    self.kaydi_bitir()
                return
        
        elif self.cap is not None:
            ret, frame = self.cap.read()
            if not ret:
                self.timer.stop()
                self.log_yaz("✓ Video bitti")
                if self.video_kayit_aktif:
                    self.kaydi_bitir()
                return

        if ret and frame is not None:
            self.kare_sayaci += 1
            islenmis = frame.copy()
            
            try:
                if "Yüz Çerçeveleme" in self.islem_modu:
                    islenmis = video_modulu.yuz_cercevele(islenmis)
                
                elif "Yüz Blurlama" in self.islem_modu:
                    islenmis = video_modulu.yuz_blurla(islenmis)
                
                elif "25.frame" in self.islem_modu or "Subliminal mesaj" in self.islem_modu:
                    islenmis = video_modulu.frame_25_yazi(islenmis, self.kare_sayaci)
                
                elif "Bölgesel Oynat" in self.islem_modu:
                    islenmis = video_modulu.bolgesel_oynat(islenmis)
                
                elif "Gezici Yazı" in self.islem_modu:
                    # Kullanıcının girdiği yazıyı kullan (yoksa varsayılan)
                    yazi = getattr(self, 'gezici_yazi_metni', "OpenCV")
                    islenmis = video_modulu.gezici_yazi(islenmis, yazi)
                
                elif "Sahne Geçişi" in self.islem_modu:
                    if self.onceki_kare is None:
                        self.onceki_kare = frame.copy()
                    gecis, islenmis = video_modulu.sahne_gecisi_yakala(islenmis, self.onceki_kare)
                    self.onceki_kare = frame.copy()
                    if gecis:
                        self.log_yaz(f"⚠ Sahne geçişi! Kare: {self.kare_sayaci}")
            
            except Exception as e:
                self.log_yaz(f"✗ İşleme hatası: {e}")
            
            self.son_islenen_goruntu = islenmis
            self.resim_goster(islenmis)
            
            if self.video_kayit_aktif and self.video_yazici:
                h, w = islenmis.shape[:2]
                if (w, h) == (self.video_yazici_w, self.video_yazici_h):
                    self.video_yazici.write(islenmis)

    def kaydet(self):
        if self.son_islenen_goruntu is None:
            QMessageBox.warning(self, "Uyarı", "Kaydedilecek bir şey yok!")
            return

        if "Resim" in self.islem_modu:
            dosya_yolu, _ = QFileDialog.getSaveFileName(
                self, "Resmi Kaydet", "", "PNG (*.png);;JPEG (*.jpg)"
            )
            if dosya_yolu:
                cv2.imwrite(dosya_yolu, self.son_islenen_goruntu)
                self.log_yaz(f"✓ Resim kaydedildi: {os.path.basename(dosya_yolu)}")
        
        elif "Video" in self.islem_modu or self.cap is not None:
            if not self.video_kayit_aktif:
                self.kaydi_baslat()
            else:
                self.kaydi_bitir()

    def kaydi_baslat(self):
        if self.son_islenen_goruntu is None:
            return
        
        dosya_yolu, _ = QFileDialog.getSaveFileName(
            self, "Video Kaydet", "", "MP4 (*.mp4);;AVI (*.avi)"
        )
        
        if dosya_yolu:
            h, w, _ = self.son_islenen_goruntu.shape
            fps = self.video_fps if self.video_fps > 0 else 24.0
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_yazici = cv2.VideoWriter(dosya_yolu, fourcc, fps, (w, h))
            
            if not self.video_yazici.isOpened():
                QMessageBox.critical(self, "Hata", "Video yazıcı açılamadı!")
                return
            
            self.video_yazici_w = w
            self.video_yazici_h = h
            self.kayit_dosya_yolu = dosya_yolu
            self.video_kayit_aktif = True
            
            self.btn_kaydet.setText("🔴 DURDUR")
            self.btn_kaydet.setStyleSheet("background-color: red; color: white;")
            
            self.log_yaz(f"✓ Kayıt başladı: {fps:.1f} FPS")

    def kaydi_bitir(self):
        if self.video_yazici:
            self.video_yazici.release()
            self.video_yazici = None
        
        self.video_kayit_aktif = False
        self.btn_kaydet.setText("KAYDET")
        self.btn_kaydet.setStyleSheet("background-color: rgb(52, 105, 158);")
        
        if self.kayit_dosya_yolu:
            self.log_yaz(f"✓ Video kaydedildi: {os.path.basename(self.kayit_dosya_yolu)}")
            self.kayit_dosya_yolu = ""

    def varsayilan_oynat(self):
        secilen = self.cb_islemler.currentText()
        self.log_yaz(f"İşlem: {secilen}")
        
        dosya_map = {
            "Video:Ağır Çekim": "mermi.mp4",
            "Video:Yüz Çerçeveleme": "yuz_bulanik_video.mp4",
            "Resim:Yüz Blurlama": "resim_yuz.jpg",
            "Video: Yüz Blurlama": "yuz_bulanik_video.mp4",
            "Video:Yüz Blurlama": "yuz_bulanik_video.mp4",
            "Resim:Yüz Çerçeveleme": "resim_yuz.jpg",
            "Video:Subliminal mesaj ekleme": "video_araba.mp4",
            "Video:25.frame e yazı ekleme": "video_araba.mp4",
            "Video:Bölgesel Oynat": "sahne_gecisyakalama.mp4",
            "Video:Sahne Geçişi Yakalama": "sahne_gecisyakalama.mp4",
            "Video:Gezici Yazı": "video_araba.mp4",
            "Resim:Piksel Düzeltme": "piksel_yakalama.jpg",
            "Video:Tersten Oynat": "video_araba.mp4"
        }
        
        dosya_adi = dosya_map.get(secilen, "")
        
        if not dosya_adi:
            QMessageBox.warning(self, "Uyarı", "Bu işlem için varsayılan dosya yok!")
            return
        
        tam_yol = os.path.join(script_dir, dosya_adi)
        
        if not os.path.exists(tam_yol):
            QMessageBox.critical(self, "Dosya Hatası", 
                f"Dosya bulunamadı!\n\nAranan: {dosya_adi}\nKonum: {tam_yol}")
            self.log_yaz(f"✗ Dosya yok: {dosya_adi}")
            return
        
        self.islem_baslat(tam_yol, secilen)

    def dosya_sec(self):
        secilen = self.cb_islemler.currentText()
        
        if "Resim" in secilen:
            filtre = "Resim (*.jpg *.jpeg *.png *.bmp)"
        else:
            filtre = "Video (*.mp4 *.avi *.mkv *.mov)"
        
        dosya_yolu, _ = QFileDialog.getOpenFileName(self, "Dosya Seç", "", filtre)
        
        if dosya_yolu:
            self.islem_baslat(dosya_yolu, secilen)

    def islem_baslat(self, dosya_yolu, islem_adi):
        self.islem_modu = islem_adi
        self.sifirla()
        
        self.log_yaz(f"Dosya: {os.path.basename(dosya_yolu)}")
        
        if "Resim" in islem_adi:
            try:
                img_array = np.fromfile(dosya_yolu, np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                
                if img is None:
                    raise Exception("Resim okunamadı")
                
                self.log_yaz(f"✓ Resim yüklendi: {img.shape[1]}x{img.shape[0]}")
                
                if "Yüz Çerçeveleme" in islem_adi:
                    sonuc = resim_modulu.yuz_cercevele(img)
                elif "Yüz Blurlama" in islem_adi:
                    sonuc = resim_modulu.yuz_blurla(img)
                elif "Piksel Düzeltme" in islem_adi:
                    sonuc = resim_modulu.piksel_duzelt(img)
                else:
                    sonuc = img.copy()
                
                self.son_islenen_goruntu = sonuc
                self.resim_goster(sonuc)
                self.log_yaz("✓ İşlem tamamlandı")
            
            except Exception as e:
                QMessageBox.critical(self, "Resim Hatası", str(e))
                self.log_yaz(f"✗ Resim hatası: {e}")
                return
        
        elif "Video" in islem_adi or "Tersten" in islem_adi:
            try:
                self.cap = cv2.VideoCapture(dosya_yolu)
                
                if not self.cap.isOpened():
                    raise Exception("Video açılamadı!")
                
                fps = self.cap.get(cv2.CAP_PROP_FPS)
                self.video_fps = fps if fps > 0 else 24.0
                
                genislik = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                yukseklik = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                
                self.log_yaz(f"✓ Video: {genislik}x{yukseklik}, FPS: {fps:.1f}")
                
                self.kare_sayaci = 0
                self.onceki_kare = None
                
                # GEZİCİ YAZI - Kullanıcıdan metin al
                if "Gezici Yazı" in islem_adi:
                    from PyQt5.QtWidgets import QInputDialog
                    yazi, ok = QInputDialog.getText(self, "Gezici Yazı", 
                                                     "Videoda gezinecek yazıyı girin:",
                                                     text="OpenCV")
                    if ok and yazi:
                        self.gezici_yazi_metni = yazi
                        video_modulu.gezici_yazi_sifirla()  # Pozisyonu sıfırla
                        self.log_yaz(f"Gezici yazı: {yazi}")
                    else:
                        self.gezici_yazi_metni = "OpenCV"
                
                # BÖLGESEL OYNAT - İLK KAREDE ROI SEÇTİR
                if "Bölgesel Oynat" in islem_adi:
                    self.log_yaz("Mouse ile bölge seçin...")
                    # İlk kareyi al
                    ret, ilk_kare = self.cap.read()
                    if ret:
                        # ROI seçtir
                        roi = video_modulu.bolgesel_roi_sec(ilk_kare)
                        if roi is None:
                            self.log_yaz("✗ Bölge seçimi iptal edildi")
                            self.cap.release()
                            self.cap = None
                            return
                        else:
                            self.log_yaz("✓ Bölge seçildi, oynatma başlıyor...")
                        
                        # Video'yu başa sar
                        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    else:
                        raise Exception("İlk kare okunamadı!")
                
                # TERSTEN OYNATMA
                if "Tersten" in islem_adi:
                    self.log_yaz("Video RAM'e yükleniyor...")
                    QApplication.processEvents()
                    
                    self.ters_video_listesi = []
                    while True:
                        ret, frame = self.cap.read()
                        if not ret:
                            break
                        self.ters_video_listesi.append(frame)
                    
                    self.cap.release()
                    self.cap = None
                    self.ters_video_listesi.reverse()
                    self.ters_index = 0
                    
                    self.log_yaz(f"✓ {len(self.ters_video_listesi)} kare yüklendi")
                    self.timer.start(int(1000 / self.video_fps))
                
                # AĞIR ÇEKİM
                elif "Ağır Çekim" in islem_adi:
                    yavas_fps = self.video_fps / 4
                    self.timer.start(int(1000 / yavas_fps))
                    self.log_yaz("✓ Ağır çekim (4x yavaş)")
                
                # DİĞER İŞLEMLER
                else:
                    self.timer.start(int(1000 / self.video_fps))
                    self.log_yaz("✓ Oynatma başladı")
            
            except Exception as e:
                QMessageBox.critical(self, "Video Hatası", str(e))
                self.log_yaz(f"✗ Video hatası: {e}")
                if self.cap:
                    self.cap.release()
                    self.cap = None
                return

    def renk_uygula(self):
        # Eğer ekranda resim yoksa, varsayılan resmi yükle
        if self.son_islenen_goruntu is None:
            varsayilan_resim = "resim_manzara.jpg"
            tam_yol = os.path.join(script_dir, varsayilan_resim)
            
            if not os.path.exists(tam_yol):
                QMessageBox.warning(self, "Uyarı", 
                    f"Varsayılan resim bulunamadı!\n\nAranan: {varsayilan_resim}")
                return
            
            try:
                # Resmi yükle
                img_array = np.fromfile(tam_yol, np.uint8)
                img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                
                if img is None:
                    raise Exception("Resim okunamadı")
                
                # Orijinal resmi sakla (renk değişiklikleri için)
                self.orijinal_resim = img.copy()
                self.son_islenen_goruntu = img
                self.islem_modu = "Resim:Renk Ayarı"
                self.resim_goster(img)
                self.log_yaz(f"✓ {varsayilan_resim} yüklendi")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Resim yüklenemedi: {e}")
                return
        
        # Orijinal resim yoksa, şu anki resmi orijinal olarak sakla
        if not hasattr(self, 'orijinal_resim'):
            self.orijinal_resim = self.son_islenen_goruntu.copy()
        
        # HER ZAMAN ORİJİNAL RESİM ÜZERİNDEN ÇALIŞACAĞIZ
        img = self.orijinal_resim.copy()
        
        # Hangi renk seçili
        renk = "kirmizi"
        if self.rb_yesil.isChecked():
            renk = "yesil"
        elif self.rb_mavi.isChecked():
            renk = "mavi"
        
        # Oran değeri (0-100 arası)
        oran = self.spin_oran.value()
        
        try:
            sonuc = resim_modulu.renk_ayarla(img, renk, oran)
            self.son_islenen_goruntu = sonuc
            self.resim_goster(sonuc)
            self.log_yaz(f"✓ Renk: {renk} %{oran}")
        except Exception as e:
            self.log_yaz(f"✗ Renk hatası: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    pencere = Arayuz()
    pencere.show()
    sys.exit(app.exec_())