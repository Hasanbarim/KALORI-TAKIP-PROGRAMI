import matplotlib.pyplot as plt  
import mplcursors  
from datetime import datetime  
import csv  
import os  

HAZIR_YEMEKLER_DOSYASI = "hazir_yemekler.csv"  
VERI_DOSYASI = "gunluk_kalori_verisi.csv"  


def hazir_yemekleri_yukle():
    yemek_sozlugu = {}  
    if os.path.exists(HAZIR_YEMEKLER_DOSYASI):  
        with open(HAZIR_YEMEKLER_DOSYASI, mode='r', encoding='utf-8') as dosya:  
            okuyucu = csv.reader(dosya)  
            for satir in okuyucu:  
                if len(satir) == 2:  
                    yemek, kalori = satir  
                    try:
                        yemek_sozlugu[yemek.lower()] = int(kalori)  
                    except ValueError:
                        continue  
    return yemek_sozlugu  


def hazir_yemek_ekle(yemek, kalori):
    with open(HAZIR_YEMEKLER_DOSYASI, mode='a', newline='', encoding='utf-8') as dosya:  
        yazici = csv.writer(dosya)  
        yazici.writerow([yemek, kalori])  


def yemek_ve_kalori_gir():
    
    hazir_yemekler = hazir_yemekleri_yukle()  

    yemek_girdisi = input("Yemekleri virgülle ayırarak girin (örneğin: salata, pilav, köfte): ").strip().lower()  
    yemek_listesi = yemek_girdisi.split(",")  

    for yemek in yemek_listesi:  
        yemek = yemek.strip()  
        if yemek in hazir_yemekler:  
            kalori = hazir_yemekler[yemek]  
            print(f"'{yemek}' hazır listede bulundu: {kalori} kcal")  
        else:
            kalori_girdisi = input(f"{yemek} için kalori miktarını girin: ")  
            try:
                kalori = int(kalori_girdisi)  
                hazir_yemek_ekle(yemek, kalori)  
                hazir_yemekler[yemek] = kalori  
            except ValueError:
                print("Geçerli bir kalori değeri girin!")  

    try:
        with open(VERI_DOSYASI, mode='a', newline='', encoding='utf-8') as dosya:  
            yazici = csv.writer(dosya)  

            tarih = input("Tarihi girin (YYYY-AA-GG): ")  
            try:
                datetime.strptime(tarih, '%Y-%m-%d')  
            except ValueError:
                print("Geçerli bir tarih formatı girin!")  
                return

            for yemek in yemek_listesi:  
                yemek = yemek.strip()
                if yemek in hazir_yemekler:
                    kalori = hazir_yemekler[yemek]
                    yazici.writerow([tarih, yemek, kalori])  
                    print(f"Tarih: {tarih} | Yemek: {yemek} | Kalori: {kalori}")  
    except Exception as hata:
        print(f"Dosyaya yazarken hata oluştu: {hata}")  


def verileri_oku():
    veri_sozlugu = {}  
    try:
        with open(VERI_DOSYASI, mode='r', encoding='utf-8') as dosya:  
            okuyucu = csv.reader(dosya)
            for satir in okuyucu:
                if len(satir) != 3:
                    continue
                tarih, yemek, kalori = satir
                try:
                    kalori = int(kalori)
                except ValueError:
                    continue
                if tarih in veri_sozlugu:
                    veri_sozlugu[tarih]['toplam'] += kalori
                    veri_sozlugu[tarih]['yemekler'].append(yemek)
                else:
                    veri_sozlugu[tarih] = {'toplam': kalori, 'yemekler': [yemek]}
    except FileNotFoundError:
        print("Veri dosyası bulunamadı.")  
    return veri_sozlugu


def grafik_ciz(veriler, hedef_kalori):
    tarihler = sorted(veriler.keys())  
    kaloriler = [veriler[tarih]['toplam'] for tarih in tarihler]  
    yemekler = [", ".join(veriler[tarih]['yemekler']) for tarih in tarihler]  
    renkler = ['red' if kalori > hedef_kalori else 'blue' for kalori in kaloriler]  

    fig, ax = plt.subplots(figsize=(10, 6))  
    cubuklar = ax.bar(tarihler, kaloriler, color=renkler)  
    ax.axhline(y=hedef_kalori, color='red', linestyle='--', label=f'Hedef Kalori ({hedef_kalori})')  

    en_yuksek = max(kaloriler)  
    en_dusuk = min(kaloriler)  
    ax.scatter(tarihler[kaloriler.index(en_yuksek)], en_yuksek, color='gold', marker='*', s=300, label='En Yüksek Kalori Günü ⭐')
    ax.scatter(tarihler[kaloriler.index(en_dusuk)], en_dusuk, color='green', marker='*', s=300, label='En Az Kalori Günü 🌟')

    ax.set_title('Toplam Kalori Takibi')  
    ax.set_xlabel('Tarih')  
    ax.set_ylabel('Toplam Kalori')  
    ax.grid(True)  
    plt.xticks(rotation=45)  
    ax.legend()  
    plt.tight_layout()  

    cursor = mplcursors.cursor(cubuklar, hover=True)  

    @cursor.connect("add") 
    def bilgi_goster(secim):  
        indeks = secim.index
        secim.annotation.set(text=f"{tarihler[indeks]}\n{kaloriler[indeks]} kcal\n🍽 {yemekler[indeks]}")#

    plt.show()  


def gunluk_toplamlari_kaydet(veriler):
    try:
        with open("gunluk_kalori_toplam.csv", mode="w", newline="", encoding="utf-8") as dosya:
            yazici = csv.writer(dosya) 
            yazici.writerow(["Tarih", "Toplam Kalori", "Yenilen Yemekler"])#
            for tarih in sorted(veriler.keys()):
                toplam = veriler[tarih]['toplam']
                yemekler = ", ".join(veriler[tarih]['yemekler'])
                yazici.writerow([tarih, toplam, yemekler])
    except Exception as hata:
        print(f"Veri kaydedilirken hata oluştu: {hata}")


def ana_fonksiyon():
    yemek_ve_kalori_gir()  
    veriler = verileri_oku()  

    if veriler:  # 
        gunluk_toplamlari_kaydet(veriler)  
        try:
            hedef = int(input("Grafikte göstermek istediğiniz hedef kalori değerini girin: "))  
            grafik_ciz(veriler, hedef)  
        except ValueError:
            print("Geçerli bir sayı girmediniz. Program sonlandırılıyor.")  
    else:
        print("Grafik çizmek için yeterli veri bulunamadı.")  


if __name__ == "__main__":
    

    ana_fonksiyon()  