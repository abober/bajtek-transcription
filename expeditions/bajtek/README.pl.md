# Wyprawa · Złożyć numer czasopisma

[English](README.md) · Polski · [Uruchom fabrykę](../../factory/README.pl.md) · [Ustawienia](expedition.json)

**Cel.** Czytelnik może wyszukać fragment, prześledzić artykuł przez kolejne strony i porównać wynik ze skanem. Użyj PDF-u, który możesz opracować lokalnie. Dwustronicowy przykład o lekcji powstaje na Macu. Wyprawa nie zawiera treści czasopisma.

## Drużyna i przekazania

1. [Dwukwiat](../../roles/twoflower/ROLE.pl.md) odczytuje strony. Przekazuje kompletny plan lektury i identyfikatory niepewnych wierszy.
2. [Vetinari](../../roles/vetinari/ROLE.pl.md) czyta złożony artykuł pod kątem sensu. Przekazuje wersję po redakcji i pytania do weryfikacji.
3. [Marchewa](../../roles/carrot/ROLE.pl.md) sprawdza liczby, pominięcia, podpisy i kod. Przy brakach wraca do źródła.
4. [Zgredek](../../roles/zgredek/ROLE.pl.md) wiąże uwagi z bieżącym tekstem i wskazuje kolejną decyzję.
5. [Człowiek](../../roles/editor/ROLE.pl.md) ocenia dowody i zatwierdza konkretną wersję albo zwraca ją do poprawy.

## Ekwipunek i zasady

[Konfiguracja](expedition.json) określa zadania, lokalne gniazda i odbiorców. Zmieniaj ustawienia przed startem. Apple Vision wykonuje OCR. Opcjonalnie Bielik 11B proponuje redakcję i tagi, Qwen3-VL odczytuje wycinek, a Bielik OCR Vision dostarcza kolejny odczyt. Ten ostatni wariant korzysta z lokalnej Ollamy. SQLite indeksuje wynik. SWI-Prolog sprawdza kolejność stron.

W przekazaniu zaznaczamy pewność poniżej 0,85, skrócenie o ponad 15%, zmiany cyfr i [?]. Pierwotne raporty narzędzi zachowują własne stałe progi 0,85 i 15%. Podpisy i kod podlegają ochronie. Nie głosuj nad odczytem. Rozstrzygaj wątpliwości na podstawie skanu. Pomijaj reklamy. Uzasadnienia tagów przechowuj poza tekstem. Tylko człowiek decyduje o gotowości artykułu.

**Po powrocie.** W przykładzie wyszukaj `square` w wyeksportowanym indeksie. Oczekuj `lesson` i kolejności stron 1 → 2. Brak wiersza, zmiana chronionego tekstu lub nieaktualna akceptacja muszą zatrzymać eksport. Dla kolejnego numeru zacznij od [kroku 5](../../README.pl.md) w świeżej kopii. Ta wersja nie obejmuje prywatnego archiwum, jego panelu internetowego, osobistych historii ról ani wdrożenia.
