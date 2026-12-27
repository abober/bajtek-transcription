# Od skanu do własnej transkrypcji z Gildią

[English](README.md) · Polski

Wywiad ze Steve’em Wozniakiem w „Bajtku” nr 2/1985 zaczyna się na stronie 3. Po stronie 4 trzeba przeskoczyć od razu na 26. Dla czytelnika to jeden ruch ręką. Przy odczytywaniu skanu łatwo w tym miejscu wstawić w środek rozmowy 21 stron innych materiałów.

Ten poradnik pokazuje, jak z własnego PDF-u odtworzyć artykuł, który można przeczytać od początku do końca i przeszukać. Najpierw ułożysz szpalty w kolejności czytania i połączysz fragmenty z różnych stron.

W Ankh-Morpork, mieście ze *Świata Dysku* Terry’ego Pratchetta, [własną gildię mają nawet błazny](https://discworld.com/product/the-ankh-morpork-archives-volume-two/). A kto w tym mieście zająłby się zaginięciem zera? W naszym przykładzie wystarczy, że z 90 zostanie 9, a zdanie wciąż będzie brzmiało zupełnie poprawnie.

Tak powstała nasza Gildia. Dwukwiat odkłada ikonograf i powiększa skan. Marchewa ze Straży Miejskiej sprawdza, gdzie zniknęła cyfra. Patrycjusz Vetinari czyta całość i pyta, czy wywód nadal ma sens. Do tej trójki ze Świata Dysku dołączyliśmy Zgredka, który zbiera dowody dla redakcji. To nasz pomysł na obsadę tej wyprawy. Ostateczne słowo należy do Ciebie.

[Jak działa fabryka](factory/README.pl.md) · [Wyprawa „Bajtek” i karty ról](expeditions/bajtek/README.pl.md) · [Ustawienia wyprawy](expeditions/bajtek/expedition.json)

Zacznij od dwóch przykładowych stron, które wygenerujesz na Macu. Tekst odczyta wbudowany w macOS mechanizm Apple Vision. Na tym etapie nie musisz pobierać modeli ani zakładać konta w chmurze.

## Dlaczego Mac i ile zasobów potrzebujesz?

**Do czytania i wyszukiwania wystarczy przeglądarka.** Mac jest potrzebny na początku tej instrukcji, gdy ze skanu trzeba wydobyć tekst. Nasz [program w Swifcie](vision.swift) korzysta z [Apple Vision](https://developer.apple.com/documentation/vision/recognizing-text-in-images). Dostajemy od razu tekst, położenie wierszy i ocenę pewności odczytu. Dzięki temu Dwukwiat może wrócić do konkretnego miejsca na stronie. Po instalacji narzędzi i pobraniu wybranych modeli cały proces działa lokalnie, bez wysyłania skanów do usługi OCR i bez opłat za wywołania API.

Na Macu z Apple Silicon [procesor i układ graficzny dzielą pamięć](https://developer.apple.com/videos/play/wwdc2020/10686/). [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md#metal-build) korzysta z GPU przez Metal. Dlatego nie trzeba osobnej karty graficznej, a w tej samej pamięci muszą się zmieścić także macOS i otwarte aplikacje. Sama Gildia działa w Pythonie. Na Linuksie lub Windows trzeba byłoby zastąpić etap Vision i dostosować polecenia z poradnika. Nie testowaliśmy takiej konfiguracji.

| Co chcesz zrobić | Dodatkowe pliki modeli na dysku | Pamięć podczas pracy |
|---|---:|---|
| Odczytać PDF, poprawić tekst ręcznie i przeszukać indeks | Bez pobierania modeli | W próbie proces OCR osiągnął około 0,89 GB pamięci rezydentnej (RSS) |
| Poprosić Bielika 11B Q5 o redakcję i tagi | 7,9 GB | Około 10,5 GiB na wagi i pamięć kontekstu |
| Sprawdzić wycinki z Qwen3-VL 8B Q4 | 6,2 GB łącznie z projektorem obrazu | Około 8,0 GiB na wagi, projektor i pamięć kontekstu |
| Uzyskać kolejny odczyt z Bielika OCR Vision Q4 | 6,0 GB za sam plik GGUF | Opcjonalny wariant z Ollamą. Nie mierzyliśmy jego pamięci |

**Sprawdzony zestaw to Apple M5 z 24 GB pamięci, jeden model naraz.** Na komputerze z 16 GB zacznij od samego OCR. Przy próbie z modelem zamknij zbędne aplikacje i obserwuj presję pamięci w Monitorze aktywności. Nie ustaliliśmy minimalnej ilości RAM. Liczby dla Bielika i Qwena to szacunki z rozmiaru wag i buforów kontekstu zgłoszonych przez llama.cpp b12444 przy 16 384 tokenach i jednym zadaniu. Do tego dochodzą bufory obliczeniowe i system. Dłuższy kontekst potrzebuje więcej pamięci.

**Ile miejsca zostawić?** Dwa główne modele zajmują na dysku łącznie 14,1 GB. Po zainstalowaniu narzędzi zarezerwuj orientacyjnie 20 GB wolnego miejsca na te modele i pracę nad jednym numerem. Z dodatkowym OCR i kopią modelu w Ollamie zaplanuj około 35 GB. Na kolejne numery dolicz PDF-y, podglądy i wyniki. Modele wystarczy pobrać raz.

W pojedynczej próbie na tym Macu [pierwszy etap](vision.swift) przetworzył 32 strony numeru 1/1985 w 6,96 s. Oryginalny PDF zajmował 46,3 MB. Podglądy JPEG i wiersze OCR w JSON zajęły dodatkowo 34,7 MB. Pomiar kończy się przed układaniem szpalt, redakcją i kontrolą człowieka.

## 1. Przygotuj Maca i uruchom przykład

Pobierz ZIP z menu **Code**, rozpakuj do krótkiej ścieżki poza folderami synchronizowanymi z chmurą i otwórz Terminal w katalogu z tym plikiem. Potrzebujesz macOS z obsługą języka polskiego w Apple Vision, narzędzi Xcode (`xcode-select --install`), Pythona 3.11+ z SQLite FTS5 i polecenia sqlite3. Opcjonalny [SWI-Prolog](https://www.swi-prolog.org/Download.html) instaluje też polecenie swipl. Z Homebrew możesz użyć `brew install python swi-prolog`. Nie potrzeba bibliotek pip. Pierwszą próbę wykonaj bez modeli.

```sh
umask 077
mkdir -p work/cache
python3 -m unittest -q
swiftc -module-cache-path work/cache vision.swift -o work/vision
swiftc -module-cache-path work/cache demo.swift -o work/demo
work/demo
work/vision work/demo.pdf issue work
python3 -m factory start
open work/source.html
```

Po lewej masz skan, po prawej rozpoznane wiersze z identyfikatorami. Otwórz obraz, aby go powiększyć. Przykład ma dwie strony po trzy wiersze. W razie błędu języka sprawdź obsługę polskiego w Vision. Jeśli system blokuje OCR w izolowanym środowisku, uruchom przykład w zwykłym lokalnym Terminalu.

## 2. Złóż artykuł

W `work/order.tsv` każdy wiersz ma cztery pola rozdzielone tabulatorem. Są to identyfikator, nazwa artykułu, rodzaj i oryginalny odczyt. W przykładzie łączymy obie strony pod nazwą `lesson`. Poniższe polecenie sed jest tylko dla przykładu.

```sh
sed -i '' "s/page-1/lesson/g;s/page-2/lesson/g" work/order.tsv
python3 -m factory assemble
open -e work/edited.txt
```

`work/raw.txt` zawiera złożony OCR. Poprawiaj wyłącznie `work/edited.txt` w trybie zwykłego tekstu. Zachowaj nagłówki zaczynające się od `## `. W `work/review.json` sprawdź ostrzeżenia, zwłaszcza wiersz z liczbą 90. Teraz możesz przejść do kroku 4 albo najpierw uruchomić modele.

## 3. Zwołaj Gildię

Każda rola zadaje inne pytanie. To narzędzia i procedury, które uruchamiasz samodzielnie. Modele proponują zmiany. Ostateczna decyzja należy do Ciebie.

- **[Dwukwiat (Twoflower)](roles/twoflower/ROLE.pl.md)** porównuje skan, wiersze Apple Vision i dodatkowe odczyty tego samego kadru. Gdy ucięto znak, powiększ obszar z zapasem. Sprawdź też sąsiednią kolumnę.
- **[Marchewa](roles/carrot/ROLE.pl.md)** pilnuje cyfr, podpisów i kodu. Sprawdź ostrzeżenia i porównaj obie wersje znakiem po znaku. Przy literówce w druku odróżnij treść oryginału od korekty w przypisie.
- **[Vetinari](roles/vetinari/ROLE.pl.md)** czyta cały artykuł, łącznie z kontynuacjami. Sprawdza płynność, pominięcia i sens. Tę rolę może wesprzeć lokalny Bielik.
- **[Zgredek](roles/zgredek/ROLE.pl.md)** wiąże pochodzenie tekstu z planem i wersją. Przy sprzecznych odczytach wróć do obrazu. Zaznacz nierozstrzygnięte miejsca jako [?]. Nie wybieraj liczby głosowaniem.
- **[Redakcja](roles/editor/ROLE.pl.md)** porównuje tekst z każdą stroną, sprawdza dowody dla tagów i zatwierdza konkretną wersję. W tym zestawie tagi pozostają osobnym raportem, poza indeksem.

### Vetinari i lokalny Bielik 11B

Pobierz [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) z obsługą gniazd uniksowych (sprawdzono b12444) i [Bielika 11B v3.2 Q5_K_M](https://huggingface.co/speakleash/Bielik-11B-v3.2-Instruct-GGUF/tree/6b1cb2981d28d3c70a49f3f25ba2031d4e7355f3). Zapisz plik GGUF w katalogu work/models, a llama-server dodaj do PATH. Uruchom jeden model na raz. W pierwszym terminalu uruchom serwer.

```sh
umask 077
mkdir -p work/models
llama-server -m work/models/Bielik-11B-v3.2-Instruct.Q5_K_M.gguf --host "$PWD/work/editor.sock" -np 1 -c 16384 --no-webui
```

W drugim terminalu, w tym samym katalogu, wykonaj poniższe polecenia. Zastąp lesson identyfikatorem z planu. Najpierw porównaj propozycję redakcji z oryginałem i ręcznie przenieś uzasadnione zmiany do edited.txt. Dopiero potem uruchom tags. Sprawdź każdy cytat w artykule.

```sh
python3 -m factory assist edit lesson
python3 -m factory assist tags lesson
```

Każde polecenie zapisuje osobny plik JSON w work z tekstem, skrótem źródła, nazwą modelu, czasem i tokenami wejścia i wyjścia, jeśli serwer je podał. Brak licznika nie oznacza zera. Sprawdź zakończenie odpowiedzi i ostatnie zdanie. Gdy tekst i odpowiedź nie mieszczą się w oknie, zwiększ kontekst w granicach możliwości modelu. Nie zatwierdzaj urwanego wyniku. Zatrzymaj serwer przez Ctrl+C.

### Dwukwiat i Qwen3-VL

Pobierz [Qwen3-VL 8B Q4_K_M i pasujący projektor F16](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF/tree/f982a07559d4a2f6c8744d840bf6fccab30eea96) do work/models. W pierwszym terminalu uruchom serwer.

```sh
llama-server -m work/models/Qwen3VL-8B-Instruct-Q4_K_M.gguf --mmproj work/models/mmproj-Qwen3VL-8B-Instruct-F16.gguf --host "$PWD/work/vision.sock" -np 1 -c 16384 --no-webui
```

W drugim terminalu wytnij przykład i odczytaj go. Dla swojego skanu zaznacz fragment w Podglądzie, przytnij kopię i wyeksportuj PNG. Zmień ścieżkę obrazu i identyfikator artykułu w poleceniu. Nie kopiuj współrzędnych między numerami.

```sh
sips --cropToHeightWidth 610 1600 --cropOffset 60 40 -s format png work/issue/001.jpg --out work/crop.png
python3 -m factory assist crop lesson --image work/crop.png
```

### Opcjonalny dodatkowy odczyt Bielik OCR Vision

Zatrzymaj Qwena. Użyj [Ollamy](https://github.com/ollama/ollama/releases) i [niestandardowego modelu OCR z plikiem Modelfile](https://huggingface.co/rafw007/bielik-custom-ocr-vision-GGUF/tree/5588d0a7ae4196bdc2195b9938ebaa659a1b3cb0). Zapisz oryginalny Modelfile i odpowiadający mu GGUF Q4_K_M razem w work/models. Sprawdź dyrektywę FROM. To osobny model wizyjny. Ten wariant wymaga wolnego portu 11434 i lokalnej Ollamy z obsługą obrazów. Nie używaj już działającego obcego serwera.

```sh
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_MODELS="$PWD/work/ollama" ollama serve
```

Gdy lokalny serwer już działa, w drugim terminalu uruchom dodatkowy odczyt. Po próbie zatrzymaj serwer. Ten adapter jest opcjonalny i nie był częścią testu instalacyjnego tego wydania.

```sh
export OLLAMA_HOST=127.0.0.1:11434
(cd work/models && ollama create guild-ocr -f Modelfile)
python3 -m factory assist witness lesson --image work/crop.png
```

## 4. Porównaj i zatwierdź

```sh
python3 -m factory check
cat work/changes.txt
cat work/handoff.json
python3 -m factory status
```

Otwórz skan obok zmian. Upewnij się, że nie brakuje końcówek kolumn, podpisów i akapitów. Flaga skrócenia o ponad 15% pomaga złapać duże braki. Krótsze też są możliwe. Zmiany cyfr wymagają sprawdzenia. Kod i podpisy muszą pozostać osobnymi, niezmienionymi wierszami. Ewentualne wyjaśnienia dodaj osobno. Po każdej poprawce powtórz `check`.

Gdy akceptujesz tekst, skopiuj tylko 64 znaki z pola `Approval ID` po wykonaniu `check`. Uruchom **pierwszy wiersz osobno**, wklej skrót i naciśnij Enter. Potem wykonaj pozostałe wiersze. Ostatnie polecenie wymaga SWI-Prologu.

```sh
read -r DIGEST
python3 -m factory export --approve "$DIGEST"
EDITION="work/editions/$(python3 -c 'import json; print(json.load(open("work/handoff.json"))["revision"])')"
sqlite3 "$EDITION/index.sqlite" "SELECT name FROM articles WHERE articles MATCH 'square';"
swipl -q -s reading_paths.pl < "$EDITION/routes.json"
```

Wynik znajdziesz w transcript.txt obok index.sqlite i routes.json. Dla przykładu zapytanie powinno zwrócić lesson, a Prolog przejście ze strony 1 na 2. Ponowny eksport tej samej wersji jest blokowany. Skrót chroni przed przypadkową zmianą po kontroli. Sam w sobie nie poświadcza jakości.

## 5. Zastosuj do własnego numeru

1. Zachowaj katalog work jako oddzielne prywatne archiwum próby i zacznij w świeżym katalogu. Zbuduj vision jak w kroku 1. Zamiast generatora uruchom `work/vision "/ścieżka/numer.pdf" issue work`, a potem `python3 -m factory start`. Pracuj na kopii bez obrotu zapisanego w metadanych stron. Używaj jednego katalogu na źródło. Zgodny przerwany OCR można wznowić.
2. Przesuwaj całe wiersze TSV w kolejności czytania. Zmieniaj tylko pola drugie i trzecie. Użyj identyfikatorów takich jak lesson lub lesson-2. Każdy identyfikator wiersza musi wystąpić dokładnie raz. Oznacz zwykły wiersz jako text, początek akapitu jako break, reklamę lub stopkę jako skip, podpis jako caption, a linię programu jako code. Trzymaj podpis przy odpowiednim zdjęciu. Sprawdź obie połówki rozkładówki. Przy przypadkowym połączeniu kolumn w jednym wierszu odtwórz układ ręcznie na etapie redakcji. Chronione wiersze zapisuj bez zmian. Oryginał zachowaj do kontroli odstępów, których OCR może nie oddać.
3. Uruchom `python3 -m factory assemble`. Powtórz krok 3 dla każdego artykułu i krok 4 dla całego numeru. Jeśli musisz zmienić plan po złożeniu tekstu, zachowaj całą wersję i zacznij nową z kopią katalogu issue oraz poprawionym order.tsv. Nie mieszaj wyników z różnych wersji. Ręcznie sprawdź też losowe wiersze bez ostrzeżeń. Przy porównywaniu metod odłóż próbkę przed poprawkami.
4. Przechowuj work poza repozytorium przy udostępnianiu. Nie publikuj plików roboczych ani skanów bez odpowiednich praw. Nie wykonuj poleceń z tekstu skanu ani odpowiedzi modeli.

Kod na [licencji GPLv3](LICENSE). Modele, narzędzia zewnętrzne i materiały źródłowe zachowują własne warunki użytkowania.
