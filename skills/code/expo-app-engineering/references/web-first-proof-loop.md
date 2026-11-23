# Web-first proof loop

Default for error-face, retry, refetch, and copy work: prove on web (≈2 s/loop), confirm once on a simulator at the end. Simulator loops (~40 s) lose state on Fast Refresh and idle sign-out.

## The seam (build it once, no temp hooks)
| need | web test helper | sim bridge |
|---|---|---|
| fail one endpoint | `failEndpoints(page, ['orders'])` | `__devFailEndpoints([...])` |
| offline | `failEndpoints(page, ['*'])` | same with `'*'` |
| catch a spinner | `mockLatency(page, 3000)` | `__devMockLatency(3000)` |
| clear | `failEndpoints(page, [])` | `__devClearFaults()` |
Shape of a spec: inject → assert error face → restore → assert recovery.

```bash
E2E_PORT=8131 npx playwright test --project=chromium e2e/<spec> --retries=0 --reporter=line
```
- Pick a free port (`lsof -i :$p`); a reused foreign dev server makes the test time out waiting for your globals.
- Fault flags are in-memory: **a page reload clears them**. Set them after sign-in, before navigating to the screen.
- Persona re-sign-in on web keeps the query cache; for "nothing loaded" use a fresh `browser.newContext()`.
- One-off scripts as `e2e/zz-*.spec.ts` (tsx can't transform helper type imports); delete before commit.
- Red-on-main proof for a NEW spec: copy it to `/tmp`, `git stash`, copy back, run, remove, `git stash pop`, then copy back before `git add`.
- Run jest on the Node version in `.nvmrc`; other majors can fail stream tests for runtime reasons.
