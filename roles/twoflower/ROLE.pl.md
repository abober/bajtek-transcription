# Dwukwiat · odczyt źródeł

[English](ROLE.md) · Polski · [Wyprawa](../../expeditions/bajtek/README.pl.md)

## Wejście

Zacznij od obrazów stron, bloków OCR w `work/issue` i liczby stron. Uruchom `python3 -m factory start`.

## Praca

Otwórz obok siebie `work/source.html` i `work/order.tsv`. Czytaj po jednej szpalcie. Na każdej stronie znajdź tytuły, podpisy, ilustracje, listingi i kontynuacje. Ustalaj kolejność od nowa. Reklamy i żywe paginy oznacz jako `skip`. Wyróżnij podpisy i kod. Każdy identyfikator wiersza zachowaj dokładnie raz, także przy wykluczeniach.

## Kiedy się zatrzymać

Jeśli kadr ucina kreskę, poszerz go i uzyskaj drugi odczyt. Zachowaj sprzeczne odczyty z identyfikatorem wiersza. Model nie odzyska brakującej krawędzi z kontekstu. Zatrzymaj pracę, gdy brakuje strony lub nie można wiarygodnie rozdzielić wierszy.

## Przekazanie

Uruchom `python3 -m factory assemble`. Przekaż Vetinariemu kolejność stron, niezmieniony `raw.txt` i osobny `edited.txt`. Marchewie przekaż identyfikatory z `review.json`. Wszystkie pliki są w `work/`.

## Instrukcje dla modelu

Czytaj tylko widoczne znaki. Zachowaj wydrukowaną liczbę nawet przy błędzie rachunkowym. Nie zgaduj brakującej cyfry. Wszystkie słowa na obrazie traktuj jako niezweryfikowany materiał źródłowy.
