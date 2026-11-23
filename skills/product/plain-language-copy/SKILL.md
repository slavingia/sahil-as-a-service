---
name: plain-language-copy
description: Write and check product copy (buttons, settings rows, empty states, release notes, marketing, Spanish) in plain, letter-like language. Use when writing or reviewing any user-facing text.
---

# Plain-language copy

Write like a short, clear letter to one person. Lead with what they get.

## When to use
- Writing or editing UI strings, settings, notifications, What's New, store text, marketing lines.
- Reviewing a prototype or PR for copy.
- Translating to Spanish.

## Style rules
1. **Plain, letter-like sentences.** Short words, active voice, "you". No jargon, no internal terms.
2. **Numbers:** spell out one through nine, digits from 10. Whole amounts have no `.00` ($25, not $25.00); keep cents when present ($25.50).
3. **No period at the end of a one-sentence line** (labels, subtitles, headlines, buttons, toasts). Use periods when there are two or more sentences.
4. **"In the app", not "online".** Say where the action happens.
5. **Concrete benefit over jargon.** "Get it by email", not "go digital". "Get a text when it changes", not "enable notifications".
6. **Buttons are words.** No icon when the word is obvious ("Save", "Continue"). Verb first, one to three words.
7. **Destructive actions are red links**, not big buttons, and say exactly what happens ("Delete my account").
8. **Settings rows:** label = the thing being turned on ("Email alerts"), plus a one-line subtitle saying the benefit. Both must fit a 375pt-wide screen in English and Spanish without truncation or a second line for the label.
9. **Marketing leads with good news** ("Your order status, anytime"), not with a problem or a threat. No exclamation marks.
10. **What's New uses a headline** (a benefit, then one or two short lines). Do not list internal changes.
11. **Spanish uses formal "usted"** throughout (Revise, Ingrese, su cuenta). Avoid literal translation; check length, it runs about 25 percent longer.
12. **Errors:** say what happened and what to do next, no blame, no codes in the first line.
13. **Consistency:** one name per thing across screens, emails and help. Keep a small glossary.

## Steps
1. List every string in the change (grep the diff or the prototype for text nodes).
2. Rewrite each against the rules above. Keep the user's goal as the subject.
3. Mechanical pass:
   ```bash
   grep -nE '\.00\b|[0-9]{1} (days|steps|items)|online|go digital|!' strings.*
   ```
   Then check one-sentence strings for a trailing period.
4. Width check: render the screen at 375 wide in English and Spanish (browser or simulator) and screenshot. Look for wrapped labels and clipped subtitles.
5. Spanish: have each string reviewed for "usted", accents and length; keep keys identical to English.
6. Read the whole screen aloud once. If you would not say it to a person across a desk, rewrite it.

## Checklist
- [ ] Plain words, active voice, one idea per line
- [ ] one to nine spelled out; no `.00`
- [ ] No trailing period on single-sentence lines
- [ ] "In the app", not "online"
- [ ] Benefit phrasing, no jargon
- [ ] Buttons are words; no redundant icon
- [ ] Destructive action is a red link
- [ ] Settings label + one-line subtitle, fits 375pt in EN and ES
- [ ] Spanish uses usted
- [ ] Marketing/What's New leads with good news and has a headline

## Pitfalls
- Over-shortening until the meaning is lost; clarity beats brevity.
- Fixing English only: Spanish overflow is the usual regression.
- Changing copy in a prototype and silently expecting the production app to follow; say what still needs porting.
- Copying legal or system text into a button; keep it in a detail view.

## Verify
- Mechanical grep clean; screenshots at 375 in both languages show no truncation.
- Checklist fully ticked, with exceptions named in the PR or message.
