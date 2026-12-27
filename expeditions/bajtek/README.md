# Expedition · Reassemble a magazine issue

English · [Polski](README.pl.md) · [Run the factory](../../factory/README.md) · [Settings](expedition.json)

**Goal.** A reader can find a passage, follow an article across pages and compare the result with the scan. Use a PDF you can process locally. The two-page classroom example is generated on your Mac. No magazine content ships with this expedition.

## Party and handoffs

1. [Twoflower](../../roles/twoflower/ROLE.md) reads the pages. Hand off a complete reading plan and any uncertain line IDs.
2. [Vetinari](../../roles/vetinari/ROLE.md) reads the assembled article for meaning. Pass the edited text and questions to the verifier.
3. [Carrot](../../roles/carrot/ROLE.md) checks figures, omissions, captions and code. Return missing material to its source.
4. [Zgredek](../../roles/zgredek/ROLE.md) binds the findings to the current text and identifies the next decision.
5. [The human editor](../../roles/editor/ROLE.md) reviews the evidence and accepts a specific version or sends it back.

## Equipment and rules

The [configuration](expedition.json) assigns jobs, local sockets and recipients. Change settings before starting. Apple Vision provides OCR. Optional tools are Bielik 11B for editing and tags, Qwen3-VL for a crop and Bielik OCR Vision for another reading. The last adapter uses a local Ollama server. SQLite indexes the output. SWI-Prolog checks the reading path.

The handoff flags confidence below 0.85, shortening above 15%, digit changes and [?]. The original low-level reports use their own fixed 0.85 and 15% defaults. Captions and code are protected. Never choose a reading by majority vote. Resolve disputed marks against the scan. Keep ads out. Record tag evidence outside the transcript. Only a human can decide that the article is ready.

**On return.** In the demo, look up `square` in the exported index. Expect `lesson` and the page sequence 1 → 2. A missing line, altered protected text or stale approval must block export. For another issue, start from [step 5](../../README.md) in a fresh copy. The private archive, its web panel, personal role histories and deployment are outside this edition.
