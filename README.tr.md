# Jarvis Kit

[English](README.md)

Linux masaüstün için kişisel asistan. Konuş ya da yaz, cevabını sesli dinle, ekranını kendi widget'larınla doldur. Yapay zekâ sağlayıcısını sen seçersin.

![Örnek verilerle Jarvis ekranı](docs/screen-tr.png)

## Kurulum

```bash
git clone https://github.com/knnkeys/jarvis-kit
cd jarvis-kit
./install.sh
```

Kurulum İngilizce birkaç soru sorar: asistanın adı, senin adın, cevap dili, sağlayıcı, API anahtarın ve model. Kaydetmeden önce bağlantıyı dener. Her şeyi ev klasörüne kurar, root yetkisi istemez. Ekran isteğe bağlıdır ve yaklaşık 260 MB yer tutar. Türkçe cevap ve Türkçe ekran için dil sorusuna `Turkish` yaz.

Gerekenler: masaüstü olan bir Linux, Python 3.10 ya da yenisi, ses için `pulseaudio-utils`. Debian ve Ubuntu'da: `sudo apt install python3-venv pulseaudio-utils`

## Kullanım

| Komut | Ne yapar |
| --- | --- |
| `jarvis` | Ekranı açar |
| `jarvis chat` | Terminalde yazışır |
| `jarvis "soru"` | Tek soru sorar |
| `jarvis setup` | Sağlayıcıyı, anahtarı, modeli ya da sesi değiştirir |
| `jarvis check` | Ayarları, mikrofonu ve widget'ları dener |
| `jarvis widget DOSYA` | Bir widget'ın önizlemesini gösterir |

Ekranda konuşmak için **Boşluk** tuşuna bas, susturmak için yine bas. Ya da yazıp **Enter**'a bas. **Esc** kapatır.

Bilgisayarında zaten `jarvis` adlı başka bir komut varsa bu, `jarvis-kit` adıyla kurulur.

## Sağlayıcılar

OpenAI, Anthropic (Claude), OpenRouter, Google Gemini, kendi bilgisayarında çalışan Ollama ya da OpenAI sohbet biçimini kullanan başka bir servis. Sağlayıcılar kullanım için ücret alabilir; Ollama ücretsizdir ve bilgisayarında çalışır.

Ses isteğe bağlıdır. Cevaplar için hangi sağlayıcıyı seçersen seç, ses için Google Gemini kullanılır ve bir Gemini anahtarı gerekir.

## Widget'lar

Widget, ekrana yazı basan küçük bir programdır. Şunu `~/.config/jarvis-kit/widgets/merhaba.py` olarak kaydet, ekranda bir kart belirir:

```python
# title: Merhaba
# side: right
# refresh: 60
print("Durum | Her şey yolunda")
```

Üç widget hazır gelir: sistem, yapılacaklar ve hava. Her programlama dili olur. Biçimin tamamı [widget skill'inde](.claude/skills/jarvis-widget/SKILL.md) yazıyor.

## Claude Code için skill'ler

Claude Code kullanıyorsan kurulum bu skill'leri ekleyebilir. Sonra "takvimimdeki sıradaki işi gösteren bir kart ekle" demen yeter.

| Skill | Ne için |
| --- | --- |
| `jarvis-widget` | Ekrana kart eklemek |
| `jarvis-connection` | Jarvis'in mail, takvim ya da notların hakkındaki soruları cevaplaması |
| `jarvis-provider` | Sağlayıcı, model ya da ses değiştirmek, yenisini eklemek |
| `jarvis-theme` | Renkleri, düzeni ve ekran dilini değiştirmek |
| `jarvis-troubleshoot` | Çalışmayan bir şeyin nedenini bulmak |

## Gizlilik

- Anahtarın `~/.config/jarvis-kit/config.json` dosyasında durur, yalnızca senin kullanıcı hesabın okuyabilir.
- Soruların seçtiğin sağlayıcıya gider. Ses açıksa kayıtların ve okunan cevaplar Google'a gider.
- Mikrofon yalnızca sen konuşurken açıktır. Adıyla uyanma özelliği yoktur. `jarvis check` de mikrofonu bir saniye açar.
- Bir widget'ın yazısı, ancak içinde `# share: yes` satırı varsa sağlayıcıya gönderilir.
- Hava widget'ı şehrini open-meteo.com'a gönderir. İstemiyorsan dosyayı sil.
- Widget'lar senin yetkilerinle çalışan programlardır. Yalnızca güvendiklerini ekle.

## Sınırları

- Soruları cevaplar, bilgisayarını yönetmez.
- Ses internette işlendiği için sen susunca konuşmaya birkaç saniye sonra başlar.
- Kapatana kadar son 20 konuşmayı hatırlar.

## Kaldırma

```bash
rm -r ~/.local/share/jarvis-kit ~/.config/jarvis-kit
rm ~/.local/bin/jarvis   # ya da ~/.local/bin/jarvis-kit
```

Bu, ayarlarını ve kendi widget'larını da siler. Eklediysen skill'ler `~/.claude/skills/jarvis-*` klasörlerindedir.

## Testler

`python3 tests/test_kit.py` her şeyi anahtar gerekmeden sahte bir servisle dener.

Claude Code ile birlikte geliştirildi. MIT lisansı.
