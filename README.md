# 👁️ VisionMaster: Python & OpenCV Görüntü İşleme Platformu

Bu proje, **Python** ve **OpenCV** kütüphaneleri kullanılarak geliştirilmiş, kapsamlı bir görüntü ve video işleme masaüstü uygulamasıdır. **PyQt5** tabanlı kullanıcı dostu arayüzü sayesinde, karmaşık görüntü işleme algoritmalarını tek bir tıkla hem fotoğraflar hem de videolar üzerinde deneyimlemenize olanak tanır.

---

## 🚀 Öne Çıkan Özellikler

### 📸 Resim İşleme Modülü
* **Yüz Çerçeveleme:** Fotoğraftaki yüzleri otomatik tespit eder ve yeşil dikdörtgen içine alır.
* **Yüz Blurlama:** Gizlilik için tespit edilen yüzleri Gaussian Blur ile anında bulanıklaştırır.
* **Piksel Düzeltme:** Gürültülü resimleri Median ve Bilateral filtreler kullanarak temizler.
* **Dinamik Renk Ayarı:** RGB kanalları (Kırmızı, Yeşil, Mavi) üzerinde %0-200 arası hassas yoğunluk ayarı yapmanızı sağlar.

### 🎥 Video İşleme Modülü
* **Gerçek Zamanlı Yüz Takibi:** Videodaki hareketli yüzleri anlık olarak çerçeveler veya blur uygular.
* **Ağır Çekim (Slow Motion):** Videoları 4 kat yavaşlatarak detaylı analiz imkanı sunar.
* **Tersten Oynatma:** Videoyu kare kare RAM'e yükleyerek sondan başa doğru oynatır.
* **Sahne Geçişi Yakalama:** Kareler arasındaki farkları analiz ederek ani sahne değişimlerinde görsel uyarı verir.
* **Gezici Yazı (DVD Screensaver):** Video üzerinde seken, kenarlara çarptıkça renk değiştiren dinamik metinler ekler.
* **Subliminal Mesaj / 25. Kare:** Belirli aralıklarla (örneğin her 25. karede) gizli mesajlar yerleştirir.
* **Bölgesel Oynatma (ROI):** Mouse ile seçilen özel bir bölgeye odaklanır, geri kalan alanları karartır.

---

## 🛠️ Teknik Detaylar & Yapı

Proje, sürdürülebilirlik için modüler bir mimariyle geliştirilmiştir:

* `main.py`: **PyQt5** arayüz yönetimi, event döngüleri ve timer kontrollerini barındıran ana dosya.
* `video_modulu.py`: Videolara uygulanan tüm matematiksel ve görsel fonksiyonların (Face Detection, ROI, DVD Text vb.) bulunduğu motor.
* `resim_modulu.py`: Resimler için geliştirilen filtreleme ve renk manipülasyon fonksiyonları.
* `tasarim.ui`: Qt Designer ile hazırlanan modern kullanıcı arayüzü dosyası.

### 📦 Kullanılan Teknolojiler
* **Python 3.x**
* **OpenCV:** Görüntü işleme ve bilgisayarlı görü algoritmaları.
* **PyQt5:** Grafiksel kullanıcı arayüzü (GUI) geliştirme.
* **NumPy:** Matris operasyonları ve hızlı veri işleme.

---
