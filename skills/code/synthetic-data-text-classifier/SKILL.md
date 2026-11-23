---
name: synthetic-data-text-classifier
description: Train a small text classifier (e.g. warn-before-sensitive-paste) from LLM-generated synthetic data on a Mac, export int8 ONNX, evaluate honestly.
---

# Small text classifier from synthetic data

**When to use:** "fine-tune a filter on synthetic data": a tiny model that flags text (secrets, business-sensitive info, PII-like content) so an app can warn before sending. Apple Silicon, no GPU box; ~$10-15 of generated data and ~15 s/epoch.

## Steps
0. **Check what you can really fine-tune.** A published model may be only a quantized ONNX with no weights; that can't be fine-tuned. Say so, and train a **companion** from an open base (e.g. `microsoft/xtremedistil-l6-h256-uncased`: `AutoModel` plus a linear head over mean-pooled states) that runs *after* the existing check. Never claim you fine-tuned the original.
1. **Setup**: `uv venv --python 3.11 .venv && uv pip install torch transformers onnx onnxruntime scikit-learn numpy`. Run long jobs in the background with a notify-on-complete and write output to a file.
2. **Taxonomy first, in one editable file** (`taxonomy.py`: label -> one paragraph that also says what is *not* included). Generators, trainer and docs all read it. Leave out categories another model already owns.
3. **Generate data with a CLI model** (parallel, one JSON file per job so reruns resume): `claude -p "<prompt>" --model <m> --max-turns 1 --output-format json` from a scratch cwd (so no repo instructions load), a pool of ~6 workers, "ONLY a JSON array", strip code fences, ~20 items/call. Include positives per label, label pairs, styles (casual, pasted log, email, terse, long, another language) and **many hard negatives**. Everything fabricated; tell the generator to invent key formats. Dedupe on normalized text. **Split train/val by generation call (hash of job id), never by message.** Confirm the model used from `modelUsage` in the output.
4. **Train**: mean-pool head, BCE over [labels..., "any"], AdamW, OneCycle, 6-10 epochs, batch 32, max length 256, device MPS. **Give the new head ~10x the encoder LR**, otherwise scores cluster near one value and thresholds become meaningless after quantization. Keep the best epoch by val AUROC and catch rate.
5. **Export and check parity**: `torch.onnx.export(..., dynamo=False, opset_version=17)` of a wrapper that applies sigmoid, then `quantize_dynamic(..., QInt8, per_channel=True)`. `per_channel=True` matters (default flipped nearly half the verdicts at a low threshold; per-channel flipped none). Compare fp32/int8 against PyTorch on ~400 real messages.
6. **Threshold** on validation only, on the shipping int8 graph: the *highest* threshold that keeps val catch >= 98%. "Lowest threshold with <=1% false warns" lets a handful of examples decide and lands in quantization noise.
7. **Evaluate honestly**
   - held-out set from a new seed and new generation calls, deduped against train;
   - a **hard set**: positives with no digits, negatives full of numbers/long text;
   - an **independent set** from a different model/prompt style (personas), never trained on;
   - **real-world checks** the generator can't give: real-format secrets (assemble key shapes from pieces so scanners don't trip) and real prose from your own docs for the false-alarm rate (a first run had 22% false warns);
   - compare with the incumbent on the same sets; report catch, false-warn and AUROC;
   - once you read an eval set's errors and generate data for them it is no longer clean: label it "steered". Say it was all synthetic, no real traffic, and what the category head can't do.
8. **Let users correct it, as a review queue, not a training feed**: keep it warn-only; a "this wasn't sensitive" tick shown only when the server says reportable and the owner enabled reporting (off by default). Server re-checks before queuing (the filter really warned; no personal info in the text), dedupes on a hash, caps per person/day and queue size, expires unreviewed items (~30 days). Owner approves/rejects; **reject erases the text** (keep the hash). Approved items export as benign-only JSONL; the trainer adds them to TRAIN only. Reports can only say "this was fine", so they can't teach new sensitive patterns; retraining stays manual.

## Pitfalls
- **Shortcut cues**: first data had digits in 98% of positives vs 34% of negatives. Add no-digit positives and number-heavy negatives (ports, citations, versions, public figures) and re-check the cue table.
- **Hard-negative families found only by reading false warns**: labelled fake sample data, public reference numbers, technical documentation prose, placeholder secrets. Generate them, retrain, rescore.
- Output handling: `| grep -v warn` hid every false-warn line; piping a long job to `tail` printed one line. Write to a file, read the file.
- A foreground `cmd &`/`nohup` may be rejected by the terminal tool, and a rejected call does not run (a heredoc meant to create a script writes nothing). Use a file tool, then run it.
- **Runtime parity**: if the server is Node, port the WordPiece tokenizer and check token-for-token against the HF tokenizer on ~150 messages (unicode, special tokens, long words) and score parity against Python before wiring in.
- Keep generated datasets out of the repo when they contain look-alike secrets; commit scripts and the doc only.

## Verify
- int8 vs fp32 vs PyTorch verdict flips on 400 messages: 0 (or explained).
- Eval table lists catch / false-warn / AUROC for held-out, hard, independent, real-secret and real-prose sets, with "steered" sets labelled.
- Threshold justified from validation only; the doc states synthetic-only data and known limits.
