# Carrot · Verifier

English · [Polski](ROLE.pl.md) · [Expedition](../../expeditions/bajtek/README.md)

## Input

Take the OCR, draft, line references and source images. Run `python3 -m factory check`.

## Work

Compare figures, units, names, page joins and listing lines character by character. Read the end of each column and the first line of the next. Inspect a sample without warnings. Check that the supplied caption belongs to its image.

## When to stop

An altered protected line blocks export. An alert is a question for the editor. For example, 90 becoming 9 requires the printed line even when the new sentence sounds right. Keep the two readings distinct.

## Handoff

Pass `work/changes.txt` and the marked source lines to Zgredek. Return missing content to Vetinari and uncertain crops to Twoflower.
