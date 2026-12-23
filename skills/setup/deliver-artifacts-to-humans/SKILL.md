---
name: deliver-artifacts-to-humans
description: Get screenshots, videos, PDFs and memos to a person via chat (Telegram/Servant) or email without them silently failing to arrive.
---

# Deliver artifacts to humans

**When to use:** any time you're about to show someone an image, before/after, video, deck or report, or they say "send", "email me this", "didn't send properly", "I can't see it".

How a file leaves a reply depends on what carries the chat:

| Chat | The line that sends a file |
|---|---|
| Telegram through Mote's plugin | `![caption](/abs/path.png)` |
| Servant | `MEDIA: /abs/path.pdf` |

Either way the line stands alone, with an absolute path to a file that exists. Other runtimes have their own form.

## 1. Chat (Telegram and similar)
**One rule: media is its own message.** The reply that carries a file is a single file line and nothing else.
1. Do the work, then end the turn with a **text-only** reply: what changed, checks done, limits.
2. Then one reply per file, each exactly one file line. No words around it and no code fence. One file per reply is the form that works on every carrier.
3. N files: send file 1 bare; if they ping ("?", "next"), send file 2 bare. Put status text after the last file.
4. "Didn't send": re-send the same file as a bare line; if the state changed, re-shoot first. If a bare file line fails twice on Telegram, send it with the plugin: `mote telegram send <chat-id> "<caption>" --file /abs/Name.pdf`. It prints `{"ok": true, "message_id": ...}` on success; then reply with one line of text. `.png`, `.jpg`, `.jpeg` and `.webp` go as photos, everything else as a document.
5. Files under `/tmp` sometimes don't deliver; copy to a stable folder under `~` and send that path.
6. Never send an image you need to apologise for in the same message: re-shoot instead.
7. In Servant: every file in a report becomes its own `MEDIA: /abs/path` line; never list paths as plain text. Documents (PDF, Word, spreadsheets) arrive as attachments the same way. Servant won't send a hidden file, one from a folder that holds credentials, or anything from a restricted agent. Posting through the MCP takes at most 4 attachments per message.

## 2. Build the picture right
- Composite for comparisons (before/after, light/dark) with PIL: resize to a common **height**, paste with a gap, keep width <= ~1500 px, crop to the region that proves the claim. Size caption canvases to the widest element (`ImageDraw.textlength`), or the URL gets cut off.
- Fresh filename per iteration (`wip2.png`) so a stale path can't be re-sent.
- Check before sending: file exists and is >20 KB; you *looked* at it (vision) and it shows what you claim; no dev noise (debug toasts, persona pickers); it matches the *current* branch, not a design you reverted since; orientation is upright (simulator shots can be raw portrait buffers).
- Vision loop trap: if an image read returns only a placeholder twice, change the crop/question or read the source text; never repeat the same call. "I read it" needs a transcript in your notes.
- **Video integrity**: a recorder that writes frames only on change yields a slideshow. Check frame count/fps/gaps (`ffprobe -show_entries frame=pts_time` plus awk for gaps >0.1 s), view first and last frame, sample transitions at 0.05-0.1 s steps. For email, `ffmpeg -c:v libx264 -pix_fmt yuv420p -movflags +faststart` (re-encode to ~6-10 MB with `-crf 24`). Say whether it's raw footage or an edited cut.
- A stale deliverable sent fast is worse than a fresh one in ten minutes: say "building it, ~10 min", rebuild, then send.

## 3. Email (Gmail SMTP with an app password)
Works anywhere with Python 3 and no extra tooling. Use a **dedicated sending mailbox**, not your personal account: an app password grants full mailbox read as well as send. The human creates it and stores it once in the OS keychain (macOS: `security add-generic-password -s gmail-app-password -a <you> -w`), never in a file. The script below reads it straight into memory; never print it. If the read hangs, macOS is probably showing a keychain prompt that the human has to approve.

```python
import smtplib, mimetypes, subprocess
from email.message import EmailMessage
from pathlib import Path

pw = subprocess.check_output(["security","find-generic-password","-s","gmail-app-password","-w"]).decode().strip()
LOGIN = "<your-address>"      # the account that owns the app password
FROM, TO = LOGIN, "<recipient>"  # a send-as alias works as From only if configured in Gmail
files = sorted(Path("/tmp/<job-name>-email").iterdir())
assert len(files) == N          # N = what the person asked for

msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = FROM, TO, "<the artifact, not the request>"
msg.set_content("<plain text: what is attached, why, status>")
for f in files:
    mt, st = (mimetypes.guess_type(f.name)[0] or "application/octet-stream").split("/")
    msg.add_attachment(f.read_bytes(), maintype=mt, subtype=st, filename=f.name)
s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)
s.login(LOGIN, pw); s.send_message(msg); s.quit()
print("SENT", len(files))
```

Rules that prevent the usual mistakes:
- **One staging dir per email job, named for the job.** Copy files in; the mailer reads read-only. `assert len(files) == N` before building; print the count from the loop. Never `sed` an old mailer into a new one: write a fresh script from the template.
- Memos people will forward: plain text first, then `msg.add_alternative(html, subtype="html")`; inline images via CID (`make_msgid`, `<img src="cid:...">`, `add_related`), full-size originals as attachments with ordered, descriptive names (`01-home-light.png`). One side-by-side PNG beats two separate inline images on a phone. Tables for comparisons. Subject names the artifact. **No PR/issue/repo references** in the body; they leave the repo. Stamp status claims ("green on <sha>, <date>") or leave them out, since they go stale.
- Size: base64 adds ~35%; split at ~12 MB raw per message ("part i/N"). Retry each send up to 3 times (connection resets on back-to-back big sends are normal); a transient TLS handshake error is not an auth failure.
- Don't attach `.html`/`.htm` to a corporate address; they are silently dropped. Convert to PDF (Playwright `page.pdf`) or inline the content.
- Transparent PNGs stay RGBA (assert corner alpha 0) and mention that some mail apps show a white/black background; opaque ones `convert("RGB")`.
- **"Didn't receive": prove the send before resending.** IMAP with the same app password: search `[Gmail]/Sent Mail` by subject/date, then look for bounces from mailer-daemon in INBOX. Report "left Gmail at <time>, no bounce".
- Resolve vague references ("send the animation videos") from the issue/thread in play before sending; if a wrong one went out, say "ignore it" plainly.
- Heredocs containing `&` can trip a terminal tool's backgrounding guard; write the script with a file tool and run it.

## Pitfalls
- Asking for both ("send me media" and "email it"): do both channels, one artifact, and in chat reply with exactly one bare file line.
- Screenshots instead of the status someone asked for: "how's it going" wants two sentences.
- User-sent photos/voice often fail to download in Telegram; ask them to resend.

## Verify
- Chat: the next human message reacts to the file (not "didn't send"); for `mote telegram send`, `"ok": true` in its output.
- Email: printed `SENT <count>` matches N; for important sends, the Sent-folder IMAP check shows it.
