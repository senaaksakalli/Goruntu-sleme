import cv2
import numpy as np

# ============================================================
#                    YÜZ ÇERÇEVELEME (RESİM)
# ============================================================
def yuz_cercevele(img):
    """Resimdeki yüzleri yeşil dikdörtgen ile çerçevele"""
    try:
        # Haar Cascade yükle
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Gri tonlamaya çevir
        gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Yüzleri tespit et
        yuzler = face_cascade.detectMultiScale(gri, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Sonuç için kopya oluştur
        sonuc = img.copy()
        
        # Her yüzü çerçevele
        for (x, y, w, h) in yuzler:
            # Yeşil dikdörtgen
            cv2.rectangle(sonuc, (x, y), (x+w, y+h), (0, 255, 0), 4)
            
            # "YÜZ" etiketi
            cv2.putText(sonuc, "YUZ", (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Toplam yüz sayısı
        if len(yuzler) > 0:
            cv2.putText(sonuc, f"Toplam Yuz: {len(yuzler)}", (20, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        else:
            cv2.putText(sonuc, "Yuz Bulunamadi!", (20, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        
        return sonuc
    
    except Exception as e:
        print(f"[HATA] Yuz cerceveleme (resim): {e}")
        return img


# ============================================================
#                    YÜZ BLURLAMA (RESİM)
# ============================================================
def yuz_blurla(img):
    """Resimdeki yüzleri bulanıklaştır"""
    try:
        # Haar Cascade yükle
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Gri tonlamaya çevir
        gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Yüzleri tespit et
        yuzler = face_cascade.detectMultiScale(gri, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Sonuç için kopya
        sonuc = img.copy()
        
        # Her yüzü bulanıklaştır
        for (x, y, w, h) in yuzler:
            # Yüz bölgesini al
            yuz_bolgesi = sonuc[y:y+h, x:x+w]
            
            # Güçlü blur uygula
            blur_boyutu = (99, 99)
            yuz_bolgesi = cv2.GaussianBlur(yuz_bolgesi, blur_boyutu, 30)
            
            # Bulanık yüzü geri yerleştir
            sonuc[y:y+h, x:x+w] = yuz_bolgesi
        
        # Bilgi yaz
        if len(yuzler) > 0:
            cv2.putText(sonuc, f"{len(yuzler)} Yuz Bulaniklastirildi", (20, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        else:
            cv2.putText(sonuc, "Yuz Bulunamadi!", (20, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        return sonuc
    
    except Exception as e:
        print(f"[HATA] Yuz blurlama (resim): {e}")
        return img


# ============================================================
#                    PİKSEL DÜZELTME
# ============================================================
def piksel_duzelt(img):
    """Bozuk pikselleri düzelt (median filter ile gürültü temizleme)"""
    try:
        # Orijinal boyutları kaydet
        h, w = img.shape[:2]
        
        # 1. YÖNTEM: Median Blur (Gürültü Temizleme)
        temiz = cv2.medianBlur(img, 5)
        
        # 2. YÖNTEM: Bilateral Filter (Kenarları koruyarak bulanıklaştırma)
        temiz = cv2.bilateralFilter(temiz, 9, 75, 75)
        
        # 3. YÖNTEM: Non-Local Means Denoising (Gelişmiş gürültü temizleme)
        temiz = cv2.fastNlMeansDenoisingColored(temiz, None, 10, 10, 7, 21)
        
       
        h_yari = h // 2
        
        karsilastirma = np.zeros((h, w, 3), dtype=np.uint8)
        karsilastirma[:h_yari, :] = img[:h_yari, :]  
        karsilastirma[h_yari:, :] = temiz[h_yari:, :]  
        
        # Ayırıcı çizgi
        cv2.line(karsilastirma, (0, h_yari), (w, h_yari), (0, 255, 0), 3)
        
        # Etiketler
        cv2.putText(karsilastirma, "ORIJINAL", (20, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv2.putText(karsilastirma, "TEMIZLENMIS", (20, h_yari + 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return karsilastirma
    
    except Exception as e:
        print(f"[HATA] Piksel duzeltme: {e}")
        return img


# ============================================================
#                    RENK AYARLAMA
# ============================================================
def renk_ayarla(img, renk_kanali, oran):
    """
    Belirli renk kanalını ayarla
    
    Parameters:
    - img: Giriş resmi (BGR formatı)
    - renk_kanali: "kirmizi", "yesil", "mavi"
    - oran: Artırma/azaltma oranı (0-100)
           0 = Renk tamamen kapat
           50 = Değişiklik yok (orijinal)
           100 = Renk 2x artır
    """
    try:
        sonuc = img.copy().astype(np.float32)
        
        carpan = oran / 50.0
        
        # BGR formatı: [Mavi, Yeşil, Kırmızı]
        if renk_kanali == "kirmizi":
            sonuc[:, :, 2] = np.clip(sonuc[:, :, 2] * carpan, 0, 255)
        elif renk_kanali == "yesil":
            sonuc[:, :, 1] = np.clip(sonuc[:, :, 1] * carpan, 0, 255)
        elif renk_kanali == "mavi":
            sonuc[:, :, 0] = np.clip(sonuc[:, :, 0] * carpan, 0, 255)
        
        sonuc = sonuc.astype(np.uint8)
        
        # SADECE BİR KEZ - SAĞ ÜST KÖŞEYE BİLGİ YAZ
        h, w = sonuc.shape[:2]
        renk_tr = {"kirmizi": "KIRMIZI", "yesil": "YESIL", "mavi": "MAVI"}
        
        # Arka plan
        cv2.rectangle(sonuc, (w-250, 10), (w-10, 70), (0, 0, 0), -1)
        
        # Renk ismi
        cv2.putText(sonuc, renk_tr[renk_kanali], (w-240, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Değer
        cv2.putText(sonuc, f"Deger: %{oran}", (w-240, 65), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        return sonuc
    
    except Exception as e:
        print(f"[HATA] Renk ayarlama: {e}")
        return img


# ============================================================
#                    TEST FONKSİYONU
# ============================================================
if __name__ == "__main__":
    print("Resim Modülü Test")
    print("Bu modül main.py tarafından kullanılır.")