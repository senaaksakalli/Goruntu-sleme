import os
import sys
import subprocess
import site

print("Designer aranıyor, lütfen bekle...")

# Olası Designer isimleri
exe_names = ["pyqt5designer.exe", "designer.exe"]

# Aranacak klasörler listesi (Sistem ve Kullanıcı klasörleri)
search_paths = []

# 1. Python'un kendi Scripts klasörü
search_paths.append(os.path.join(os.path.dirname(sys.executable), "Scripts"))
# 2. Kullanıcıya özel yükleme klasörü (AppData/Roaming/...)
search_paths.append(os.path.join(site.getuserbase(), "Scripts"))
# 3. Senin ekran görüntüsündeki Python313 yolu
search_paths.append(r"C:\Users\aksak\AppData\Roaming\Python\Python313\Scripts")
# 4. Local AppData yolu
search_paths.append(r"C:\Users\aksak\AppData\Local\Programs\Python\Python313\Scripts")

found = False

for path in search_paths:
    if os.path.exists(path):
        for exe in exe_names:
            full_path = os.path.join(path, exe)
            if os.path.exists(full_path):
                print(f"BULUNDU! Açılıyor: {full_path}")
                try:
                    subprocess.Popen(full_path)
                    found = True
                    break
                except Exception as e:
                    print(f"Açarken hata oldu: {e}")
    if found: break

if not found:
    print("-" * 30)
    print("HATA: Designer programı bilgisayarında bulunamadı!")
    print("Lütfen terminale şu kodu yazıp tekrar yüklemeyi dene:")
    print("pip install pyqt5designer --user")
    print("-" * 30)