# From a scan to your own transcript with the Guild

English · [Polski](README.pl.md)

The interview with Steve Wozniak in issue 2/1985 of the Polish computer magazine *Bajtek* starts on page 3. At the end of page 4, you flip straight to page 26. When you turn the scan into text, it’s easy to end up with 21 pages of unrelated material in the middle of the conversation.

This guide shows you how to turn your own scanned PDF into an article you can read from start to finish and search. First, you’ll put the columns in reading order and join sections from different pages.

In Ankh-Morpork, a city in Terry Pratchett’s *Discworld*, [even the fools have a guild](https://discworld.com/product/the-ankh-morpork-archives-volume-two/). Who would investigate a missing zero? In our example, 90 can turn into 9 and the sentence will still read perfectly well.

That’s where our Guild comes in. Twoflower puts down his iconograph and zooms in on the scan. Carrot of the City Watch investigates the missing digit. Lord Vetinari, the Patrician, reads the whole piece and asks whether the argument still holds. We added Zgredek to this Discworld trio to gather evidence for the editor. This is our own casting for the expedition. You have the final say.

[How the factory works](factory/README.md) · [Bajtek expedition and role cards](expeditions/bajtek/README.md) · [Expedition settings](expeditions/bajtek/expedition.json)

Start by generating two sample pages on your Mac. The first exercise uses Apple Vision, the text recognition software built into macOS. You can try it without downloading a model or setting up a cloud account.

## Why a Mac, and what resources do you need?

**A browser is enough to read and search.** This guide uses a Mac at the start, when we need to extract text from scans. Our [Swift program](vision.swift) uses [Apple Vision](https://developer.apple.com/documentation/vision/recognizing-text-in-images) to get the text, line positions and recognition confidence together. Twoflower can then go back to the exact spot on the page. Once the tools and any selected models are installed, the entire workflow runs locally without sending scans to an OCR service or paying for API calls.

On Apple silicon, [the CPU and GPU share memory](https://developer.apple.com/videos/play/wwdc2020/10686/). [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md#metal-build) uses the GPU through Metal. You can run the models without a separate graphics card, and the same memory must also accommodate macOS and open apps. The Guild itself runs in Python. On Linux or Windows you would need to replace the Vision step and adapt the commands in this guide. We have not tested that setup.

| What you want to do | Additional model files on disk | Memory during use |
|---|---:|---|
| Read a PDF, edit by hand and search the index | No model downloads | The OCR process peaked at about 0.89 GB of resident memory (RSS) in our trial |
| Ask Bielik 11B Q5 for edits and tags | 7.9 GB | About 10.5 GiB for weights and context cache |
| Check crops with Qwen3-VL 8B Q4 | 6.2 GB including the image projector | About 8.0 GiB for weights, projector and context cache |
| Get another reading from Bielik OCR Vision Q4 | 6.0 GB for the GGUF file alone | Optional Ollama setup. We did not measure its memory use |

**We tested an Apple M5 with 24 GB of memory, one model at a time.** On a 16 GB machine, start with OCR alone. When trying a model, close unused apps and watch memory pressure in Activity Monitor. We have not established a RAM minimum. The Bielik and Qwen estimates use the weight and context cache sizes reported by llama.cpp b12444 with a 16,384-token context and a single job. Compute buffers and the OS need additional memory. Longer contexts need more memory.

**How much disk space should you reserve?** The two main models take up 14.1 GB on disk together. After installing the tools, allow roughly 20 GB of free space for those models and one issue. With the extra OCR model and a copy in Ollama, plan for about 35 GB. Allow more space for each issue’s PDF, previews and results. You only need to download the models once.

In a single trial on this Mac, the [first step](vision.swift) processed 32 pages of issue 1/1985 in 6.96 seconds. The source PDF took up 46.3 MB. JPEG previews and OCR lines in JSON added 34.7 MB. The timer stopped before column ordering, editing and human review.

## 1. Prepare a Mac and try the example

Download the ZIP from **Code**, extract it to a short path outside cloud-synced folders and open Terminal in the directory containing this file. You need macOS with Polish support in Apple Vision, Xcode tools (`xcode-select --install`), Python 3.11+ with SQLite FTS5 and the sqlite3 command. Optional [SWI-Prolog](https://www.swi-prolog.org/Download.html) provides swipl. With Homebrew you can use `brew install python swi-prolog`. No pip packages are needed. Try the first run without models.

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

The scan appears on the left and recognized lines with identifiers on the right. Open the image to zoom in. The example has three lines on each of two pages. For a language error, check Polish support in Vision. If an isolated environment blocks OCR, use a regular local Terminal session.

## 2. Assemble an article

Each row of `work/order.tsv` contains four tab-separated fields. They hold the line ID, article name, type and original reading. For the demo, combine the two pages under the name `lesson`. The sed command below is only for the example.

```sh
sed -i '' "s/page-1/lesson/g;s/page-2/lesson/g" work/order.tsv
python3 -m factory assemble
open -e work/edited.txt
```

`work/raw.txt` contains the assembled OCR. Edit only `work/edited.txt` in plain text mode. Keep the headings starting with `## `. Check the warnings in `work/review.json`, especially the line with 90. You can proceed to step 4 or try the models first.

## 3. Call in the Guild

Each role asks a different question. You run the tools and follow the procedures. The models propose changes. You make the final decision.

- **[Twoflower](roles/twoflower/ROLE.md)** compares the scan, Apple Vision lines and independent readings of the same crop. Leave a margin around clipped characters. Check the neighboring column as well.
- **[Carrot](roles/carrot/ROLE.md)** watches digits, captions and code. Check the alerts and compare both versions character by character. If the original has a misprint, distinguish the printed reading from any correction in a note.
- **[Vetinari](roles/vetinari/ROLE.md)** reads the complete article with its continuations to check flow, omissions and meaning. Local Bielik can assist here.
- **[Zgredek](roles/zgredek/ROLE.md)** binds the source to the layout plan and revision. When readings conflict, return to the image. Mark unresolved passages with [?]. Never choose a number by majority vote.
- **[The editor](roles/editor/ROLE.md)** checks the text against each page, examines tag evidence and approves a specific revision. In this kit tags remain a separate report outside the index.

### Vetinari and local Bielik 11B

Download [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) with Unix socket support (tested with b12444) and [Bielik 11B v3.2 Q5_K_M](https://huggingface.co/speakleash/Bielik-11B-v3.2-Instruct-GGUF/tree/6b1cb2981d28d3c70a49f3f25ba2031d4e7355f3). Place the GGUF file in work/models and add llama-server to PATH. Run one model at a time. Start the server in the first terminal.

```sh
umask 077
mkdir -p work/models
llama-server -m work/models/Bielik-11B-v3.2-Instruct.Q5_K_M.gguf --host "$PWD/work/editor.sock" -np 1 -c 16384 --no-webui
```

In a second terminal in the same directory, run the following commands. Replace lesson with the identifier from the plan. Compare the edit suggestion with the original and manually carry supported changes into edited.txt before running tags. Check each quotation against the article.

```sh
python3 -m factory assist edit lesson
python3 -m factory assist tags lesson
```

Each command saves a separate JSON file under work with text, source digest, model name, time and input and output tokens if reported. Missing counts do not mean zero. Check the finish reason and the last sentence. If the article and response do not fit, increase context within the model’s limits. Never approve a truncated result. Stop the server with Ctrl+C.

### Twoflower and Qwen3-VL

Download [Qwen3-VL 8B Q4_K_M and the matching F16 projector](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF/tree/f982a07559d4a2f6c8744d840bf6fccab30eea96) to work/models. Start the server in the first terminal.

```sh
llama-server -m work/models/Qwen3VL-8B-Instruct-Q4_K_M.gguf --mmproj work/models/mmproj-Qwen3VL-8B-Instruct-F16.gguf --host "$PWD/work/vision.sock" -np 1 -c 16384 --no-webui
```

In the second terminal, crop and read the example. For your own scan, select the area in Preview, crop a copy and export a PNG. Adjust the image path and article ID. Never reuse positions across issues.

```sh
sips --cropToHeightWidth 610 1600 --cropOffset 60 40 -s format png work/issue/001.jpg --out work/crop.png
python3 -m factory assist crop lesson --image work/crop.png
```

### Optional second reading with Bielik OCR Vision

Stop Qwen. Use [Ollama](https://github.com/ollama/ollama/releases) and the [custom OCR model with its Modelfile](https://huggingface.co/rafw007/bielik-custom-ocr-vision-GGUF/tree/5588d0a7ae4196bdc2195b9938ebaa659a1b3cb0). Place the original Modelfile and matching Q4_K_M GGUF together in work/models. Check the FROM directive. This is a separate vision model. The adapter needs a free port 11434 and a local Ollama build supporting images. Do not reuse someone else’s running server.

```sh
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_MODELS="$PWD/work/ollama" ollama serve
```

When the local server is ready, run the additional reading in the second terminal. Stop the server afterwards. This optional adapter was outside the installation test for this release.

```sh
export OLLAMA_HOST=127.0.0.1:11434
(cd work/models && ollama create guild-ocr -f Modelfile)
python3 -m factory assist witness lesson --image work/crop.png
```

## 4. Compare and approve

```sh
python3 -m factory check
cat work/changes.txt
cat work/handoff.json
python3 -m factory status
```

Open the scan beside the changes. Check for lost column endings, captions and paragraphs. A warning for shortening by over 15% helps catch large omissions. Shorter ones can still slip through. Changes to digits require review. Keep code and captions on separate unchanged lines. Add clarifications separately. Run `check` again after any change.

When satisfied, copy only the 64 characters of the `Approval ID` printed by `check`. Run the **first line separately**, paste the digest and press Enter. Then run the remaining lines. The last command requires SWI-Prolog.

```sh
read -r DIGEST
python3 -m factory export --approve "$DIGEST"
EDITION="work/editions/$(python3 -c 'import json; print(json.load(open("work/handoff.json"))["revision"])')"
sqlite3 "$EDITION/index.sqlite" "SELECT name FROM articles WHERE articles MATCH 'square';"
swipl -q -s reading_paths.pl < "$EDITION/routes.json"
```

Find transcript.txt alongside index.sqlite and routes.json. In the demo the search should return lesson and Prolog should show a turn from page 1 to 2. Re-exporting the same revision is blocked. The digest guards against accidental changes after review. It cannot certify quality.

## 5. Try your own issue

1. Keep work as a separate private archive of the demo and start with a fresh directory. Build vision as in step 1. Instead of the generator, run `work/vision "/path/issue.pdf" issue work`, then `python3 -m factory start`. Use a copy without page rotation metadata. Keep one directory per source. You can resume an interrupted OCR run with matching inputs.
2. Move whole TSV rows into reading order. Edit only the second and third fields. Use IDs such as lesson or lesson-2. Every line ID must appear exactly once. Use text for ordinary lines, break for a new paragraph, skip for ads or footers, caption for captions and code for program lines. Keep each caption with the right picture. Check both halves of a spread. When OCR merges two columns into one line, reconstruct the layout manually during editing. Keep protected lines unchanged. Retain the original to check spacing that OCR may lose.
3. Run `python3 -m factory assemble`. Repeat step 3 for each article and step 4 for the entire issue. If the plan changes after review, preserve the entire revision and start a fresh one with a copy of the issue directory and corrected order.tsv. Never mix revisions. Spot-check random lines without warnings. When comparing methods, reserve the sample before correcting the text.
4. Keep work outside any repository you share. Do not publish working files or scans without the appropriate rights. Never run commands from the scan or from model output.

Code under [GPLv3](LICENSE). Models, external software and source materials retain their own terms.
