# Screen-reader (VoiceOver / TalkBack) patterns for React Native

## Card-as-button flattening
Making a card selectable (`accessible` + `accessibilityRole` on the Pressable) flattens children into **one** focus stop. Consequences:
- Visual density variants are identical to screen-reader users; choose them on sighted grounds only.
- The work is authoring `accessibilityLabel`: decision-order facts, terse, no repeated boilerplate across sibling cards.
- If row-level inspection is needed, keep the card label short and add a "View details" button that opens a sheet whose rows are individually focusable.
- Choice screens: N whole-card buttons with `accessibilityLabel={`${title}. ${sub}`}`, children with no a11y props. Count the stops before the action; design to that count.
- Test with a regex on the composed label's start: `getByRole('button', { name: /^Title\. Sub-start/ })`.

## State is never silent
A confirm button's `accessibilityHint` states selection ("Plan A selected." / "No plan selected."). Absence of selection is state too. Add every locale's string.

## No sighted-only captions
A caption under a button that sighted users need to understand it is a defect. The **label alone** must name the choice; if a caption stays, also set it as the button's `accessibilityHint`. Long copy → shorter copy, never smaller type.

## Hide decorative / promotional content from the accessibility tree
Keep it visible, remove it from the tree. Need all three props on the outermost container:
```tsx
<View
  accessibilityElementsHidden          // iOS
  importantForAccessibility="no-hide-descendants"  // Android
  aria-hidden                          // web (react-native-web maps only this)
>
```
Proof on web: the element is visible, sits inside `[aria-hidden="true"]`, and a DOM walk that skips `closest('[aria-hidden="true"]')` no longer lists it (`page.accessibility.snapshot()` is gone in current Playwright).
Proof on simulator: dump the real accessibility tree (an automation CLI snapshot, or `idb ui describe-all --udid <udid> --json`); the first entries are the announcement order. Do before/after as two tree snapshots in a two-column table. Confirm the build line proves you're on your bundle.

## Other rules
- Controls before explanatory prose in a group.
- No placeholder-as-label; persistent hint text with `aria-describedby` equivalents.
- Disabled state on web maps to `aria-disabled`, busy is unreliable: assert `aria-disabled` and the label text.
- Touch targets ≥44 pt (switches are exempt: platform-sized).
- Keyboard activation on web: Enter and Space both activate custom buttons.
