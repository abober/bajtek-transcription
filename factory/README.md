# The transcription factory

English · [Polski](README.pl.md) · [Walkthrough](../README.md) · [Expedition](../expeditions/bajtek/README.md)

A factory is the reusable procedure for an issue. The expedition supplies its team, equipment and acceptance rules. Each role card names the inputs, the work, the stop condition and the recipient. A single operator can take each turn. The program does not launch a team of independent agents.

## Run and resume

Run from the root of your own working copy. Start with the generated PDF and OCR in [step 1](../README.md). Use one workspace per issue.

| Command after `python3 -m factory` | Owner and result |
|---|---|
| `start` | Twoflower checks the OCR pages, records the source and card versions in `work/expedition.json` and prepares the layout plan. Arrange columns manually. |
| `assemble` | Twoflower checks line coverage, creates the article drafts and hands them to Vetinari. |
| `assist edit lesson` or `assist tags lesson` | Vetinari requests an optional local proposal for the entire article. Review it before editing the draft. |
| `assist crop lesson --image work/crop.png` or `assist witness lesson --image work/crop.png` | Twoflower requests a separate reading of a crop. |
| `check` | Carrot compares the revision with the OCR. Zgredek records findings, page routes and the approval ID in `work/handoff.json`. |
| `export --approve ID` | The human editor supplies the reviewed ID. The factory checks it again and exports the transcript, search index, routes and approval record. |
| `status` | Show the next action and responsible role. Run this after a break. A changed draft requires a fresh check. |

The factory reads the English role cards, including their model instructions. The Polish cards explain the same work. The optional model calls reuse the local adapters in [models.py](../models.py). Start the chosen server yourself as described in the walkthrough. Check the actual model name in its response. The expected model in the settings is a label, not a download instruction. The tool records proposals separately and does not apply them.

## Check the handoff

In a disposable copy of the demo, run `check`, then change 90 to 9 in `work/edited.txt`. Run `status` and `check` again. The findings now include a changed number. The previous approval ID no longer authorizes this draft. Restore the printed value and repeat the check before approving. To test without a model or scan, run `python3 -m unittest -q`. The tests use fabricated data and mock model responses.

The ID binds local artifacts to the review. It does not authenticate the reviewer. Direct commands in [guild.py](../guild.py) remain available for the original manual workflow. They do not enforce the factory handoff. Keep the two workflows in separate working copies.
