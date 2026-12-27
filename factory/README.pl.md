# Fabryka transkrypcji

[English](README.md) · Polski · [Instrukcja krok po kroku](../README.pl.md) · [Wyprawa](../expeditions/bajtek/README.pl.md)

Fabryka to powtarzalny sposób opracowania numeru. Wyprawa określa skład drużyny, narzędzia i zasady odbioru. Każda karta mówi, co rola dostaje, co robi, kiedy ma się zatrzymać i komu oddaje wynik. Jedna osoba może przejść przez wszystkie role. Program nie uruchamia zespołu niezależnych agentów.

## Uruchomienie i wznowienie

Pracuj w katalogu głównym własnej kopii. Zacznij od przykładowego PDF-u i OCR z [kroku 1](../README.pl.md). Każdy numer opracuj w osobnym katalogu roboczym.

| Polecenie po `python3 -m factory` | Kto pracuje i co przekazuje |
|---|---|
| `start` | Dwukwiat sprawdza strony OCR, zapisuje źródło i wersje kart w `work/expedition.json` i przygotowuje plan. Ułóż szpalty ręcznie. |
| `assemble` | Dwukwiat sprawdza kompletność wierszy, tworzy szkice artykułów i przekazuje je Vetinariemu. |
| `assist edit lesson` lub `assist tags lesson` | Vetinari może poprosić lokalny model o propozycję dla całego artykułu. Sprawdź ją przed zmianą szkicu. |
| `assist crop lesson --image work/crop.png` lub `assist witness lesson --image work/crop.png` | Dwukwiat prosi o dodatkowy odczyt wycinka. |
| `check` | Marchewa porównuje wersję po redakcji z OCR. Zgredek zapisuje uwagi, kolejność stron i identyfikator do akceptacji w `work/handoff.json`. |
| `export --approve ID` | Człowiek podaje sprawdzony identyfikator. Fabryka ponownie go weryfikuje i eksportuje tekst, indeks, kolejność stron oraz zapis akceptacji. |
| `status` | Pokazuje następną czynność i rolę. Użyj po przerwie. Zmieniony szkic wymaga ponownej kontroli. |

Fabryka czyta angielskie karty ról, w tym instrukcje dla modeli. Polskie karty opisują te same zadania. Opcjonalne wywołania korzystają z lokalnych narzędzi w [models.py](../models.py). Uruchom wybrany serwer zgodnie z instrukcją. Sprawdź nazwę faktycznie użytego modelu w odpowiedzi. Nazwa w ustawieniach opisuje oczekiwany model. Narzędzie nie pobiera go automatycznie. Propozycje zapisuje osobno i nie wprowadza ich do tekstu.

## Sprawdź przekazanie

W roboczej kopii przykładu wykonaj `check`, potem zamień 90 na 9 w `work/edited.txt`. Wykonaj ponownie `status` i `check`. Na liście uwag pojawi się zmiana liczby. Poprzedni identyfikator już nie pozwoli zatwierdzić tej wersji. Przywróć wartość z druku i ponów kontrolę przed zatwierdzeniem. Bez modelu i skanu można uruchomić `python3 -m unittest -q`. Testy wykorzystują sztuczne dane i symulowane odpowiedzi modeli.

Identyfikator wiąże pliki z kontrolą. Nie uwierzytelnia osoby zatwierdzającej. Bezpośrednie polecenia z [guild.py](../guild.py) pozostają dostępne do pierwotnej pracy ręcznej. Nie wymagają przekazania przez fabrykę. Trzymaj te dwa przebiegi w osobnych kopiach.
