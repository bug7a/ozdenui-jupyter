# OzdenUI for Jupyter — El Kitabı

Bir defter hücresinin çıktısında, düz Python ile bir uygulama kurun: nesneler, gruplar ve hazır bileşenler. JupyterLab,
Notebook 7, VS Code ve Colab için yapıldı (JupyterLab ve Notebook 7'de denendi). Yalnız Python: JavaScript yok, HTML yok. Bir tıklama Python fonksiyonunuzu
çalıştırır; sonraki bir hücre de uygulamayı okuyup değiştirebilir. Bu kitap, Python bilen ama hiç web sayfası yazmamış
kişiler için, konuyu adım adım anlatır.

*English: [OzdenUI for Jupyter — The Handbook](../README.md)*

```python
from ozdenui_jupyter import App, Label, SmartButton, VGroup

def start(page):
    with VGroup(gap=12):
        hello = Label(text="Python'dan merhaba", font_size=24, bold=True)
        SmartButton(text="Tıklayın", tone="cyan", on_click=lambda: hello.set(text="Bir tıklamadan merhaba"))

App(start, title="Merhaba", size=("100%", 200))
```

## Bölümler

| | Bölüm | Öğrendikleriniz |
|---|---|---|
| 1 | [İlk uygulama](01-first-app.md) | kurulum, `App`, `start(page)`, hücre ve uygulaması, sayfa ile kodunuz nasıl konuşur |
| 2 | [Nesneler](02-objects.md) | `Box`, `Label`, `Button`, `Input`, `Icon`; verdiğiniz ve okuduğunuz değerler; silmek |
| 3 | [Yerleşim](03-layout.md) | `VGroup`, `HGroup`, `GridGroup`, `fill=True`, `ScrollArea`, uygulamanın yüksekliği, kendi yeri olan nesne |
| 4 | [Olaylar, zaman ve hücreler](04-events-time-and-cells.md) | tıklamalar ve tuşlar, zamanlayıcılar, arka planda bir iş, uygulamanın altındaki satırlar, uygulamayı okuyan ve değiştiren sonraki bir hücre |
| 5 | [Bileşenler](05-components.md) | hazır parçalar: düğmeler, alanlar, seçimler, listeler, tablolar, sekmeler, çubuklar |
| 6 | [Diyaloglar, mesajlar ve dosyalar](06-dialogs-and-files.md) | `Dialog.confirm()`, `Toast`, balonlar, iki bilgisayarın dosyaları: `FilePicker`, dosya pencereleri, `download()` |
| 7 | [Görünüm](07-looks.md) | `theme="auto"`, koyu defterler, sizin renginizde minimal görünüm, tek bir bileşenin renkleri |
| 8 | [Veri ve resimler](08-data-and-pictures.md) | pandas tabloları, grafikler, matplotlib çizimleri, kayıtlar, Markdown, JSON, kod |
| 9 | [Kendi bileşeniniz](09-your-own-component.md) | nesnelerden yapılmış kendi sınıfınız, bir modül olarak paylaşmak |
| 10 | [Daha ileri](10-going-further.md) | Python'dan basic.js, hız, iş parçacıkları, sınırlar, hata bulmak, bir uygulamanın resmi |

1'den 4'e kadar sırayla okuyun: bütün fikir onlarda. Sonra gereken bölümleri seçin.

## Nasıl okunur

- `from ozdenui_jupyter import` ile başlayıp bir `App(...)` satırıyla biten her program bütün bir hücredir: bir hücreye
  yapıştırıp çalıştırın. Paketin denetimleri bunların hepsini çalıştırır, bu yüzden doğru kalırlar.
- O satırla başlamayan bir parça bir kesittir: bir programın birkaç satırı ya da üstündeki hücrenin uygulamasıyla
  çalışan sonraki bir hücre.
- Paketin örnek defterleri (kaynağındaki `examples/` klasörü) daha uzundur: bir yapılacaklar listesi, bir form, bir
  hesap makinesi, bir pandas DataFrame'inin tablosu, canlı grafikler, bir sohbet, bir oyun, bir çizim programı.
  Bölümler onları yeri geldikçe anar.
- Sınıflar, masaüstü pencereleri yapan [OzdenUI for Python](https://bug7a.github.io/ozdenui-python/)'un sınıflarıdır:
  bir pencere programı, yalnız `import` satırı değişince bir hücrede çalışır.
- `kod` biçimindeki bir ad, Python'daki bir addır. Uygulamanın sayfası küçük bir JavaScript kütüphanesi olan
  [basic.js](https://bug7a.github.io/basic.js/) ile yapılır. Hiç JavaScript yazmanız gerekmez; 10. bölüm yine de ona
  nasıl ulaşacağınızı gösterir.
- Paketin adları (sınıflar, parametreler, metotlar) ve uygulamanın altına yazdığı mesajlar İngilizcedir. Örneklerde
  uygulamada görünen metinler Türkçedir.

## Bir dakikada

- Bir hücrenin son satırındaki `App(start)`, uygulamayı hücrenin altında gösterir. `start(page)` nesnelerini yapar;
  `page` uygulamanın zeminidir.
- Bir nesne yazıldığı yerde yapılır: bir `with` bloğunun içindeyse o kutuya ya da gruba girer.
- Bir grup nesnelerini yerleştirir: `VGroup` alt alta, `HGroup` yan yana.
- Bir değer, nesne yapılırken bir argümandır (`font_size=20`), sonra bir öznitelik (`label.text = "Merhaba"`).
- Bir olay bir fonksiyondur: `on_click=save`. Hiçbir şey almayabilir, nesneyi ya da nesneyle olayı alabilir.
- Bileşenler durumlarını Python'da tutar: `box.checked`, `select.value`, `table.rows`. Sonraki bir hücre bunları okur;
  sonraki bir hücre uygulamayı değiştirebilir de: `bar.value = 70`.
- Uygulamanın kodu (`start()`, olaylar, zamanlayıcılar) uygulamanın bir iş parçacığında, sırayla, her seferinde tek bir
  fonksiyon olarak çalışır. Bir hücre çalışırken uygulamanın tıklamaları onu bekler.
- Hücreyi yeniden çalıştırmak, eski uygulamasını kapatır ve yenisini başlatır.
