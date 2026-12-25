GITHUB PAGES CYDIA DEPOSU

1. GitHub hesabinda cydia-repo adli Public bir repository olustur.
2. Bu ZIP'i ac. Icindeki dosyalari ve debs klasorunu repository'nin kokune yukle.
   ZIP'in kendisini yukleme.
3. Settings > Pages > Deploy from a branch > main > /(root) > Save.
4. Deploy tamamlaninca https://KULLANICIADI.github.io/cydia-repo/ adresini ac.
5. iPad'de Cydia > Sources > Edit > Add: ayni adresi yaz.

YENI DEB EKLEME
- Yeni dosyayi debs klasorune koy. Eski surumu tutabilir veya kaldirabilirsin.
- Windows'ta Python 3.10 veya sonrasi yukluyse repo klasorunde:
    py build_repo.py
- debs klasorunu ve yeniden olusan Packages, Packages.gz, Packages.bz2, Release
  dosyalarini GitHub'a yukle (mevcut dosyalari guncelle).
- Cydia'da Sources sayfasini yenile.

Depo imzasizdir ve internetten herkese acik olacaktir. VolumeLift deneysel
bir pakettir; iOS 12 disindaki surumler icin tasarlanmamistir.

GUNCELLEME: VolumeLift 0.1.0 beta7
Bu arşivde DEB dosyasının adı eski sürümle aynı tutulmuştur; paket içindeki
Version alanı 0.1.0~beta7 olarak günceldir. CCSupport gereklidir.
