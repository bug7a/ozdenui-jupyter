# 10. Daha ileri

## Bir hatayı bulmak

- **Bir hücredeki bir hata** (hücrenin başında yanlış bir ad) her zamanki gibi kendi satırında durur: traceback
  hücrenin altındadır.
- **Uygulamanın bir fonksiyonundaki bir hata** (`start()`, bir olay, bir zamanlayıcı, bir iş) hücre bittikten sonra
  gelir; bu yüzden traceback'i kırmızıyla uygulamanın altındaki satırlara ("Output of the app") gider. Onu sondan
  okuyun: son satırlar hatayı, fonksiyonunuzu ve onun satırını söyler. Çekirdek her hücrenin koduna kendi dosyasını
  verir; bu yüzden satırınızın dosyasının `ipykernel_99726/393649911.py` gibi bir adı vardır, satır numarası da o
  hücredeki satırdır. Uygulama sürer; satırların "Clear" düğmesi onları boşaltır.
- **Sayfanın bir hatası** (sayfanın kullanamadığı bir değer, başarısız olan bir bileşen) da oraya, onu gönderen kod
  satırınızla yazılır:

  ```
  ozdenui: In[3]:24: create o17: <sayfanın söylediği>
  ```

- **Bir bileşenin uyarısı** da aynı yoldan gelir: `ozdenui (page warn): SmartButton: tone not found: cyann`.
- **Bir nesnenin sahip olmadığı bir ad** (bir yazım hatası) kendi satırında bir kez söylenir. Sayfa onu tek kelime
  etmeden saklardı:

  ```
  ozdenui: In[3]:12: Label: "txet" is not a param of Label (did you mean "text"?)
  ```

  camelCase yazılan bir kit adı Python adıyla söylenir, çünkü bir sınıf parametrelerini Python adlarıyla okur:
  `TextField: "titleText" is written "title_text" in Python`. Bir nesnede kendi değeriniz `_` ile başlayan bir ada
  konur: `row._price = 12` Python'da kalır.
- Paketin mesajları İngilizcedir; `In[3]:12` gibi bir hücre ve satır numarası nereye bakacağınızı söyler.
- Bir hücrede `help(TextField)` bir sınıfın parametrelerini, callback'lerini ve metotlarını gösterir. VS Code, siz
  yazarken her sınıfın parametrelerini önerir (paketin editörler için stub dosyaları vardır).
- Hiç verilmemiş bir değeri okumak, `measure()`'ı anan bir hata verir ([2. bölüm](02-objects.md)).
- `App(start, debug=True)` çekirdek ile sayfa arasındaki her mesajı tarayıcının konsoluna yazar (`ozdenui ⇒` ve
  `ozdenui ⇐`): onları okumak için tarayıcının geliştirici araçlarını açın.

## Python'dan basic.js

basic.js'in her şeyine ulaşılabilir; henüz Python adı olmayanlara da:

```python
gauge.call("setValue", 80)                 # sayfadaki nesnenin bir metodunu çağırır; beklemez
text = editor.ask("getSelectedText")       # bir metodu çağırır ve sonucunu döndürür
width = page.app.evaluate(f"{label.js}.elem.offsetWidth")   # herhangi bir JavaScript; label.js nesnenin kendisidir
```

- `call()` fonksiyonun öbür komutlarıyla birlikte gider; bir hücreden de.
- `ask()` ve `evaluate()` sayfayı bekler; bu yüzden yalnız uygulamanın fonksiyonlarında çalışırlar
  ([4. bölüm](04-events-time-and-cells.md)); onları döngülerin dışında tutun. `evaluate()` bir Promise'i de bekler.
- Kendi sınıfı olmayan bir kit bileşeni: `Component("Gauge", value=72)`; dosyası onunla gelir.
- Her bileşenin metotları ve parametreleri kaynağında ve [katalogda](https://bug7a.github.io/js-components/) yazılıdır.
  Python'da bir parametre snake_case yazılır; bir metot adını korur (`setValue`).

## Hız

- **Bir fonksiyonun komutları birlikte gider.** `start()`, kaç nesne yaparsa yapsın, tek bir mesaj gönderir: bir
  döngüde yapılan 500 nesne 500 değil, tek bir mesajdır.
- **Bir bileşen ilk gerektiğinde gelir.** Yeni bir sayfa basic.js'i, stilini ve yazı tiplerini alır; bir bileşenin
  dosyası onun ilk nesnesiyle gelir (bütün bileşenler birlikte yaklaşık 2 MB'tır ve her dosya çekirdeğin bağlantısından
  geçer). Bir sayfanın ilk `SmartTable`'ı sonrakilerden biraz daha uzun sürer.
- Tek bir Mac'te JupyterLab ve çekirdeğiyle ölçüldü: birkaç nesneli bir uygulama "Run All"dan yaklaşık çeyrek saniye
  sonra çizilir; 100000 satır, hücreleri çalıştıktan 1,6 sn sonra bir `SmartTable`'a ulaşır. Uzaktaki bir çekirdek
  (Colab, bir sunucu) her mesaja ağ üstünden bir gidiş dönüş ekler.
- Bir uygulamayı yavaşlatan çoğunlukla sayfaya soru soran bir döngüdür (`measure()`, `ask()`) ya da uygulamanın iş
  parçacığındaki yavaş bir iştir.
- Uygulamanın iş parçacığındaki uzun bir iş, ilerlemesini `page.app.flush()` ile gösterebilir: o ana kadar yapılan
  komutlar sayfaya hemen gider. Uzun bir iş için `run_in_background()` daha iyidir
  ([4. bölüm](04-events-time-and-cells.md)).

## İş parçacıkları, bir kez daha

| | nesneleri değiştirebilir | bir diyaloğu bekleyebilir | sayfaya sorabilir (`measure()`, `ask()`) |
|---|---|---|---|
| `start()`, olaylar, zamanlayıcılar (uygulamanın iş parçacığı) | evet | evet | evet |
| bir `run_in_background()` işi | evet | evet | hayır |
| bir hücre (çekirdeğin ana iş parçacığı) | evet | hayır | hayır |
| sizin kendi iş parçacığınız | `call_soon(fn)` ile | | |

- Bir hücrenin ya da bir işin değiştirdikleri, sırayla ve tıklamaların arasında, uygulamanın iş parçacığına gider.
- `call_soon(fn)` bir fonksiyonu uygulamanın iş parçacığında çalıştırır: bir hücreden, sizin kendi bir iş
  parçacığınızdan.
- Bir hücre çalışırken uygulamanın tıklamaları onu bekler; zamanlayıcılar sürer.

## v0.1'in sınırları

- **Nerede denendi:** JupyterLab 4.5 ve Notebook 7.5 (macOS, Chrome). VS Code ve Colab da onu anywidget ile gösterir,
  ama henüz denenmediler.
- **Bir uygulama kendi çekirdeğinde yaşar.** Kaydedilmiş defterleri gösteren bir görüntüleyici (GitHub, nbviewer)
  yalnız uygulamanın adını taşıyan bir satır gösterir; çekirdek yeniden başladıktan sonra hücreleri yeniden çalıştırın
  ([1. bölüm](01-first-app.md)).
- **Koyu bir defterde bir çekirdeğin ilk uygulaması** (`theme="auto"`) iki kez çizilir: sayfa temayı söyleyince
  `start()` yeniden çalışır ve sonraki bir hücrenin bundan önce yaptığı bir değişiklik gider
  ([4. bölüm](04-events-time-and-cells.md), "Run All").
- **Hemen cevap vermesi gereken bir callback bir Python fonksiyonu olamaz**, çünkü cevap sonra, çekirdekten geçerek
  gelir: bir `SmartButton`'ın `on_before_click`'i, `False` döndüren bir `Tabs` `on_close`'u, bir `TagInput`'un
  `validate`'i ve bir bileşenin içinde nesne kuran fonksiyonlar (`create_item_view`, `create_cell_view`). Bir tablonun
  değerlerini Python'da biçimlendirin; bir `GraphBox`'ın ya da bir `Stepper`'ın sayıları bir biçim metni alır.
- **On beş bileşen sayfadayken temasını değiştirebilir**; öbürleri görünümlerini yapılırken alır ve `set_theme()`
  sayfayı yeniden yapar ([7. bölüm](07-looks.md)).
- **Uygulamanın hücrede kendi yüksekliği vardır** (altındaki tutamak onu değiştirir, `page.app.set_size()` de): daha
  uzun olan bir `ScrollArea`'ya girer.
- **Sayfaya giden değerler** metinler, sayılar, `True` / `False`, `None`, listeler ve sözlüklerdir (numpy dizileri ve
  pandas Series'leri listelere dönüşür). Bir tarihi, bir `NaN`'ı ya da sizin bir nesnenizi önce metin yapın
  ([8. bölüm](08-data-and-pictures.md)).

## Bir yapay zekâ asistanıyla

OzdenUI yeni olduğu için bir yapay zekâ asistanı (Claude Code, Codex, Cursor, Copilot...) onu henüz tanımaz ve bildiği
araç takımlarından (ipywidgets, Streamlit) tahmin yürütür. Tek bir komut, paketin kurallarını projenizin klasörüne
yazar; asistan onları kendiliğinden okur:

```
python -m ozdenui_jupyter agents              # AGENTS.md dosyasına
python -m ozdenui_jupyter agents CLAUDE.md    # Claude Code'un okuduğu dosyaya
python -m ozdenui_jupyter agents --print      # yalnızca yazdırır
```

- Kurallar kısadır: bir uygulama nasıl yapılır, yerleşim, olaylar ve hücreler, bileşenler, iki bilgisayarın dosyaları,
  kaçınılacak hatalar ve her sınıfın parametrelerinin nerede olduğu.
- Var olan bir dosyada satırlarınız kalır: kurallar dosyanın sonuna, iki işaretin arasına yazılır. Paketi
  yükselttikten sonra komutu yeniden çalıştırın: yalnızca o bölüm değişir.

Bir asistan yaptığı uygulamayı göremez. Bir komut daha, Jupyter olmadan, onun resmini alır:

```
python -m ozdenui_jupyter look report.ipynb                         # kod hücrelerini çalıştırır, report.png'yi kaydeder
python -m ozdenui_jupyter look report.ipynb dark.png --theme dark --wait 3 --app 1
```

- Kod hücreleri sırayla çalışır (`!pip` ve `%magic` satırları atlanır); resim, defterin gösterdiği son uygulamanındır
  (`--app 1`: ilkinin), ilk çiziminden 1,5 sn sonra (`--wait`).
- `--theme dark`, kod ne isterse istesin, uygulamayı koyu çizer: her temadan bir resim, yalnız birinde doğru olan bir
  rengi gösterir.
- Bir `.py` programı da çalışır, `App(...).run()` ile bitiyorsa (bir hücre son satırındaki `App`'i gösterir; bir
  program onu istemelidir).
- Google Chrome, Chromium ya da Microsoft Edge ister (`OZDENUI_CHROME`: onun yolu).
- `look` sırasında hiçbir şey cevap vermez: bir `measure()` `None`'dır, bir `Dialog` bekler, hiçbir tıklama gelmez.
  Resim o ana kadar çizileni gösterir; kodunuzun yazdırdığı satırlar da terminale gelir. Sayfanın uyarıları yalnız bir
  defterde gelir.

## Bundan sonra

- Paketin **örnek defterleri** (`examples/`), en küçüğünden başlayarak: `counter`, `greeting`, `calculator`, `todo`,
  `form`, `dialogs`, `files`, `upload`, `long_cell`, `dataframe`, `charts`, `plot_explorer`, `dashboard`, `chat`,
  `documents`, `photos`, `paint`, `game`, `minimal_theme` ve `gallery` (her bileşen). Örneklerin metinleri
  İngilizcedir.
- Bir hücrede **`help(ClassName)`**: bir bileşenin parametreleri, callback'leri ve metotları.
- **[OzdenUI for Python](https://bug7a.github.io/ozdenui-python/)**: aynı sınıflar, masaüstü pencerelerinde. Bu kitabın
  bir programı, `import` satırı `ozdenui` ve son satırı `App(...).run()` olunca bir pencere programı olur.
- **[basic.js](https://bug7a.github.io/basic.js/)** ve **[bileşenler](https://bug7a.github.io/js-components/)**:
  altındaki kütüphane ve her bileşenin canlı bir örneği.

[Başa dön](README.md)
