---
name: stakeholder-asks-and-reviews
description: Run review cycles with subject-matter experts, other teams, and approvers. Covers focused review decks, one consolidated asks issue, pasteable outbound asks, and turning their reference docs into an evidence trail. Use when work depends on people outside the team.
---

# Stakeholder asks and reviews

In big organizations, shipping waits on answers from experts, partner teams, legal, comms, and
approvers. They work in email, meetings, and attachments, not in your tracker. The job is to
make every ask easy to answer and every answer land in one place.

## When to use
- You need decisions or facts from experts or another team.
- A review meeting is coming up, or just happened.
- The owner says "compile asks I can copy and paste".

## Steps
1. **One consolidated asks issue.** Use one issue with group headers (one per expert area or
   team) and one checkbox per question. A checked box means the answer is in hand. Fold any
   per-topic ask issues into it and close them as duplicates with a pointer. Carry useful context
   over first (file paths, ASSUMPTION markers in code).
2. **Before a meeting:** make a focused deck per group, four slides or fewer with a sharp asks
   table (see the html-slide-decks skill). Every frame is the real product, shown in the order
   the user meets it. Quote exact copy from the source strings, never a paraphrase. Put one ask
   box on each slide. The last slides are what's in and not in this release, then the decisions
   needed.
3. **After a meeting:** open a feedback issue where *everything* is a checkbox: feedback themes
   with sub-items, action items with owners, and acceptance criteria. Make the title the decision
   headline ("v1 = read-only, v2 = actions").
4. **Outbound asks to other teams must be pasteable on their own:**
   - Start with a one-line intro so it can be forwarded as is.
   - No repo links or internal jargon. Use tables for concrete items and link specs. Flag
     optional items as optional.
   - Split by audience. Engineers get numbered technical or contract questions grouped by service.
     Experts get behavior questions ("send a screenshot of how the current site does it").
   - Every item maps 1:1 to an unchecked box in the asks issue.
   - Post it on the issue as well as in chat.
5. **Their reference docs become evidence.** When an expert attaches a walkthrough document:
   ```bash
   gh api -H "Accept: application/octet-stream" <attachment-url> > ref.docx   # private repos need auth
   unzip -q ref.docx "word/media/*" -d ref/
   ```
   Transcribe each image (vision), commit them under `docs/<topic>/refs/`, and write a three-way
   map: spec section ↔ expert screenshot ↔ your screen. For per-state confirmation, use one issue
   with a checkbox per state and one targeted question each. Also make a PDF with one state per
   page (their reference on the left, yours on the right), because experts work from email
   attachments.
6. **Drafting emails for the owner.** Thank them for the last round, say what's needed per item
   (approve or replace, plus reviewer and date), link the table, spell out the one or two
   judgment calls, give a deadline that isn't the release date, and offer a spreadsheet. Then
   ask whether the owner sends it from their mailbox or forwards it.

## Pitfalls
- Duplicate ask issues. Owners hate them. Consolidate and close.
- Asks that need the reader to open the repo. They won't.
- Paraphrasing UI copy in a review deck. Experts review words, so show the real ones.
- Losing answers in chat. Every answer checks off a box in the issue the same day.

## Verify
- Every open question has exactly one unchecked box, in one issue.
- Every outbound message makes sense with no other context.
