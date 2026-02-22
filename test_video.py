import cv2
import numpy as np
import datetime

# --- SENİN İŞLEM FONKSİYONLARIN ---
def tarih_duzelt(frame):
    # (Senin kodların buraya gelecek, şimdilik temsili yazıyorum)
    cv2.putText(frame, "ISLENMIS", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    return frame

# --- ANA PROGRAM ---
video_path = "mermi.mp4"

# !!! ÇÖZÜM BURADA: İKİ AYRI CAPTURE AÇIYORUZ !!!
cap_giris = cv2.VideoCapture(video_path)  # SOL EKRAN İÇİN (Hızlı akacak)
cap_cikis = cv2.VideoCapture(video_path)  # SAĞ EKRAN İÇİN (Yavaş akacak)

# Video FPS değerini al
fps = cap_giris.get(cv2.CAP_PROP_FPS) 
normal_bekleme = int(1000 / fps) # Örn: 30 FPS ise 33ms

# AĞIR ÇEKİM AYARI
AGIR_CEKIM_MODU = True
YAVASLATMA_ORANI = 2 # 2 kat yavaş (Sağ taraf için)

sayac = 0 # Döngü sayacı

print("Video Başladı. Sol: Normal Hız | Sağ: Ağır Çekim")

while True:
    # 1. SOL TARAFI OKU (Her döngüde okunur -> Normal Hız)
    ret_giris, frame_giris = cap_giris.read()
    
    # 2. SAĞ TARAFI OKU (Sadece belli aralıklarla okunur -> Yavaş Hız)
    # Eğer Ağır Çekim ise: Döngü sayacı orana bölünüyor mu diye bak.
    # Örneğin oran 2 ise: 0. turda oku, 1. turda okuma (beklet), 2. turda oku...
    frame_cikis_gosterilecek = None
    
    if AGIR_CEKIM_MODU:
        if sayac % YAVASLATMA_ORANI == 0:
            ret_cikis, frame_cikis = cap_cikis.read()
            if ret_cikis:
                # İşlemleri burada yapıyoruz
                frame_cikis = tarih_duzelt(frame_cikis) 
                frame_cikis_gosterilecek = frame_cikis
    else:
        # Ağır çekim değilse her turda oku
        ret_cikis, frame_cikis = cap_cikis.read()
        if ret_cikis:
            frame_cikis = tarih_duzelt(frame_cikis)
            frame_cikis_gosterilecek = frame_cikis

    # --- VİDEO BİTİŞ KONTROLLERİ ---
    # Sol video biterse başa sar (veya durdur)
    if not ret_giris:
        cap_giris.set(cv2.CAP_PROP_POS_FRAMES, 0)
        _, frame_giris = cap_giris.read()

    # Sağ video biterse başa sar
    if AGIR_CEKIM_MODU and sayac % YAVASLATMA_ORANI == 0 and not ret_cikis:
         cap_cikis.set(cv2.CAP_PROP_POS_FRAMES, 0)
         _, frame_cikis_gosterilecek = cap_cikis.read()
         frame_cikis_gosterilecek = tarih_duzelt(frame_cikis_gosterilecek)

    # --- GÖSTERİM (PENCERELER) ---
    
    # SOL PANEL: Mermi.mp4 (Orjinal Hız)
    if frame_giris is not None:
        cv2.imshow("Giris Videosu (ORJINAL - HIZLI)", frame_giris)

    # SAĞ PANEL: İşlenmiş (Yavaş)
    # Not: Ağır çekim modunda her turda yeni kare gelmez, 
    # bu yüzden sadece yeni kare geldiğinde pencereyi güncelliyoruz 
    # veya eski kare ekranda kalmaya devam ediyor (bu da yavaşlık etkisi yaratır).
    if frame_cikis_gosterilecek is not None:
        cv2.imshow("Cikis Videosu (ISLENMIS - YAVAS)", frame_cikis_gosterilecek)

    sayac += 1
    
    # Döngü hızı her zaman NORMAL hızda döner (Sol videoya yetişmek için)
    if cv2.waitKey(normal_bekleme) & 0xFF == ord('q'):
        break

cap_giris.release()
cap_cikis.release()
cv2.destroyAllWindows()