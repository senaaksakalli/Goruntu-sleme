import cv2
import numpy as np
import datetime

# ============================================================
#                    YÜZ TANIMA (CERCEVE)
# ============================================================
def yuz_cercevele(frame):
    """Videodaki yüzleri yeşil dikdörtgen ile çerçevele"""
    try:
        # Haar Cascade yükle
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Gri tonlamaya çevir
        gri = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Yüzleri tespit et
        yuzler = face_cascade.detectMultiScale(gri, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Her yüzü çerçevele
        for (x, y, w, h) in yuzler:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
            cv2.putText(frame, "YUZ", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Yüz sayısını yaz
        if len(yuzler) > 0:
            cv2.putText(frame, f"Yuz Sayisi: {len(yuzler)}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return frame
    
    except Exception as e:
        print(f"[HATA] Yuz cerceveleme: {e}")
        return frame


# ============================================================
#                    YÜZ BLURLAMA
# ============================================================
def yuz_blurla(frame):
    """Videodaki yüzleri bulanıklaştır (blur)"""
    try:
        # Haar Cascade yükle
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Gri tonlamaya çevir
        gri = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Yüzleri tespit et
        yuzler = face_cascade.detectMultiScale(gri, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Her yüzü bulanıklaştır
        for (x, y, w, h) in yuzler:
            # Yüz bölgesini al
            yuz_bolgesi = frame[y:y+h, x:x+w]
            
            # Blur uygula (kernel boyutu tek)
            blur_boyutu = (99, 99)
            yuz_bolgesi = cv2.GaussianBlur(yuz_bolgesi, blur_boyutu, 30)
            
            # Bulanık yüzü geri yerleştir
            frame[y:y+h, x:x+w] = yuz_bolgesi
        
        # Blur sayısını yaz
        if len(yuzler) > 0:
            cv2.putText(frame, f"Bulaniklastirildi: {len(yuzler)} yuz", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return frame
    
    except Exception as e:
        print(f"[HATA] Yuz blurlama: {e}")
        return frame


# ============================================================
#                    25. KAREYE YAZI EKLEME
# ============================================================
def frame_25_yazi(frame, kare_no):
    """25. karede subliminal mesaj göster"""
    try:
        h, w = frame.shape[:2]
        
        # Her 25 karede bir mesaj göster
        if kare_no % 25 == 0:
            cv2.putText(frame, "SUBLIMINAL MESAJ!", (w//2 - 150, h//2), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 0), 3)
            
            # Kırmızı çerçeve
            cv2.rectangle(frame, (10, 10), (w-10, h-10), (0, 0, 255), 5)
        
        # Kare numarasını göster
        cv2.putText(frame, f"Kare: {kare_no}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    except Exception as e:
        print(f"[HATA] Frame 25 yazi: {e}")
        return frame


# ============================================================
#                    BÖLGESEL OYNATMA (MOUSE SEÇİMİ)
# ============================================================
# Global değişkenler
_bolgesel_roi = None
_bolgesel_secim_yapildi = False

def bolgesel_roi_sec(frame):
    """
    Mouse ile kullanıcıya ROI seçtir
    Returns: Seçilen ROI (x1, y1, x2, y2) veya None
    """
    global _bolgesel_roi, _bolgesel_secim_yapildi
    
    # Eğer daha önce seçim yapıldıysa, direkt onu kullan
    if _bolgesel_secim_yapildi and _bolgesel_roi is not None:
        return _bolgesel_roi
    
    # OpenCV penceresi ile ROI seçme
    print("\n[BÖLGESEL OYNAT] Mouse ile bölge seçin:")
    print("  1. Sol tıklayıp sürükleyin")
    print("  2. ENTER/SPACE tuşuna basın")
    print("  3. ESC ile iptal")
    
    # Kopyasını oluştur
    secim_frame = frame.copy()
    
    # ROI seçimi
    roi = cv2.selectROI("Bolge Secin (ENTER = Onayla, ESC = Iptal)", 
                        secim_frame, 
                        fromCenter=False, 
                        showCrosshair=True)
    
    cv2.destroyWindow("Bolge Secin (ENTER = Onayla, ESC = Iptal)")
    
    # ROI formatı: (x, y, w, h)
    if roi[2] > 0 and roi[3] > 0: 
        x, y, w, h = roi
        _bolgesel_roi = (x, y, x+w, y+h)  # (x1, y1, x2, y2) formatına çevir
        _bolgesel_secim_yapildi = True
        print(f"[BAŞARILI] Bölge seçildi: {_bolgesel_roi}")
        return _bolgesel_roi
    else:
        print("[İPTAL] Bölge seçimi iptal edildi")
        return None

def bolgesel_oynat(frame, roi=None):
    """
    Videonun belirli bir bölgesini vurgula
    
    Parameters:
    - frame: Video karesi
    - roi: (x1, y1, x2, y2) formatında ROI koordinatları
           None ise global değişkenden al
    """
    global _bolgesel_roi
    
    try:
        h, w = frame.shape[:2]
        
        # ROI belirlenmemişse, global değişkenden al
        if roi is None:
            roi = _bolgesel_roi
        
        # Hala ROI yoksa, varsayılan merkez bölge kullan
        if roi is None:
            x1, y1 = w//4, h//4
            x2, y2 = 3*w//4, 3*h//4
        else:
            x1, y1, x2, y2 = roi
        
        # Dışarıyı karart
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)
        
        # Gaussian blur ile yumuşat
        mask = cv2.GaussianBlur(mask, (51, 51), 0)
        mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR) / 255.0
        
        # Karartılmış arka plan
        dark_frame = (frame * 0.3).astype(np.uint8)
        
        # Birleştir
        result = (frame * mask + dark_frame * (1 - mask)).astype(np.uint8)
        
        # Çerçeve çiz
        cv2.rectangle(result, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(result, "ODAK BOLGESI", (x1+10, y1+30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return result
    
    except Exception as e:
        print(f"[HATA] Bolgesel oynat: {e}")
        return frame

def bolgesel_sifirla():
    """Bölgesel oynatma seçimini sıfırla"""
    global _bolgesel_roi, _bolgesel_secim_yapildi
    _bolgesel_roi = None
    _bolgesel_secim_yapildi = False
    print("[SİFIRLANDI] Bölgesel oynatma seçimi temizlendi")


# ============================================================
#                    SAHNE GEÇİŞİ YAKALAMA
# ============================================================
def sahne_gecisi_yakala(suanki_kare, onceki_kare):
    """İki kare arasındaki farkı ölçerek sahne geçişini tespit et"""
    try:
        if onceki_kare is None:
            return False, suanki_kare
        
        # Her iki kareyi gri tonlamaya çevir
        suanki_gri = cv2.cvtColor(suanki_kare, cv2.COLOR_BGR2GRAY)
        onceki_gri = cv2.cvtColor(onceki_kare, cv2.COLOR_BGR2GRAY)
        
        # Mutlak farkı hesapla
        fark = cv2.absdiff(suanki_gri, onceki_gri)
        
        # Ortalama farkı hesapla
        ortalama_fark = np.mean(fark)
        
        # Eşik değeri
        esik = 30
        
        # Sahne geçişi var mı?
        sahne_gecisi = ortalama_fark > esik
        
        if sahne_gecisi:
            # Kırmızı uyarı ekle
            cv2.putText(suanki_kare, "!!! SAHNE GECISI !!!", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
            
            # Fark değerini göster
            cv2.putText(suanki_kare, f"Fark: {ortalama_fark:.1f}", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Ekranı yanıp söndür
            overlay = suanki_kare.copy()
            cv2.rectangle(overlay, (0, 0), (suanki_kare.shape[1], suanki_kare.shape[0]), 
                         (0, 0, 255), 20)
            suanki_kare = cv2.addWeighted(suanki_kare, 0.7, overlay, 0.3, 0)
        
        return sahne_gecisi, suanki_kare
    
    except Exception as e:
        print(f"[HATA] Sahne gecisi: {e}")
        return False, suanki_kare


# ============================================================
#                    GEZİCİ YAZI (DVD SCREENSAVER)
# ============================================================
# Global değişkenler
_gezici_x = 100
_gezici_y = 100
_gezici_hiz_x = 2  
_gezici_hiz_y = 2  
_gezici_renk = (0, 255, 255)  # Sarı başlangıç

def gezici_yazi(frame, yazi_metni="GEZICI YAZI"):
    """
    Videoda gezinen yazı - DVD screensaver mantığı
    Kenarlara çarpınca yön değiştirir
    """
    global _gezici_x, _gezici_y, _gezici_hiz_x, _gezici_hiz_y, _gezici_renk
    
    try:
        h, w = frame.shape[:2]
        
       
        font = cv2.FONT_HERSHEY_TRIPLEX  
        font_scale = 2.0 
        thickness = 4    
        (text_w, text_h), _ = cv2.getTextSize(yazi_metni, font, font_scale, thickness)
        
        # Yeni pozisyonu hesapla
        _gezici_x += _gezici_hiz_x
        _gezici_y += _gezici_hiz_y
        
        # Kenarlara çarpma kontrolü - X ekseni
        if _gezici_x <= 0 or _gezici_x + text_w >= w:
            _gezici_hiz_x = -_gezici_hiz_x
            # Parlak renkler 
            _gezici_renk = [
                (0, 255, 255),    # Sarı
                (255, 0, 255),    # Magenta
                (0, 255, 0),      # Yeşil
                (255, 255, 0),    # Cyan
                (255, 128, 0),    # Turuncu
            ][np.random.randint(0, 5)]
        
        # Kenarlara çarpma kontrolü - Y ekseni
        if _gezici_y - text_h <= 0 or _gezici_y >= h:
            _gezici_hiz_y = -_gezici_hiz_y
            # Parlak renkler 
            _gezici_renk = [
                (0, 255, 255),    # Sarı
                (255, 0, 255),    # Magenta
                (0, 255, 0),      # Yeşil
                (255, 255, 0),    # Cyan
                (255, 128, 0),    # Turuncu
            ][np.random.randint(0, 5)]
        
        # Sınırlar içinde tut
        _gezici_x = max(0, min(_gezici_x, w - text_w))
        _gezici_y = max(text_h, min(_gezici_y, h))
        
        # ÇİFT GÖLGE efekti (daha belirgin)
        # 1. Kalın siyah gölge
        cv2.putText(frame, yazi_metni, (int(_gezici_x) + 4, int(_gezici_y) + 4),
                   font, font_scale, (0, 0, 0), thickness + 4, cv2.LINE_AA)
        
        # 2. İnce siyah kenar
        cv2.putText(frame, yazi_metni, (int(_gezici_x) + 2, int(_gezici_y) + 2),
                   font, font_scale, (0, 0, 0), thickness + 2, cv2.LINE_AA)
        
        # 3. Ana yazı (parlak renkli)
        cv2.putText(frame, yazi_metni, (int(_gezici_x), int(_gezici_y)),
                   font, font_scale, _gezici_renk, thickness, cv2.LINE_AA)
        
        # 4. İç beyaz parlama 
        cv2.putText(frame, yazi_metni, (int(_gezici_x), int(_gezici_y)),
                   font, font_scale - 0.1, (255, 255, 255), max(1, thickness - 2), cv2.LINE_AA)
        
        return frame
    
    except Exception as e:
        print(f"[HATA] Gezici yazi: {e}")
        return frame

def gezici_yazi_sifirla():
    """Gezici yazı pozisyonunu sıfırla"""
    global _gezici_x, _gezici_y, _gezici_hiz_x, _gezici_hiz_y, _gezici_renk
    _gezici_x = 100
    _gezici_y = 100
    _gezici_hiz_x = 2
    _gezici_hiz_y = 2
    _gezici_renk = (0, 255, 255)  # Sarı


# ============================================================
#                    TEST FONKSİYONU
# ============================================================
if __name__ == "__main__":
    print("Video Modülü Test")
    print("Bu modül main.py tarafından kullanılır.")