# 05 — Design, User Experience, and Accessibility

## Workflow Order
User research/understanding → Journeys & flows → Information architecture → Wireframes → Visual design → Interactive prototype → Usability testing → Handoff.
Final screens are not designed before flows are approved.

## Mandatory States for Every Screen/Component
**Loading · Empty · Error (recoverable) · Success · Offline · Insufficient permissions · Heavy/long data.**
Documented in `docs/templates/UX_SPEC.md`.

## RTL/LTR and Localization
- Use **Logical Properties** (`margin-inline-start`) instead of left/right, along with proper `dir`/`lang` attributes.
- Mirror only directional icons (arrows, progress), not universal icons (clock, search).
- Test mixed text (Arabic + English + numbers), wrapping, and truncation.
- Format numbers, dates, and currencies via Intl/CLDR, never manually. Support the Hijri calendar when needed.
- Arabic fonts with sufficient weights and comfortable reading size (≥16px for body text).

## Accessibility — WCAG 2.2 AA
| Area | Minimum Requirement |
|---|---|
| Contrast | Normal text ≥ 4.5:1; large text / UI components ≥ 3:1 |
| Keyboard | Every function operable via keyboard, logical focus order, visible unobstructed focus |
| Touch Targets | ≥ 24×24 CSS px minimum (2.5.8), 44×44 preferred |
| Forms | Associated labels, clear error messages explaining the fix, no redundant entry of previously entered data (3.3.7) |
| Dragging | Non-dragging alternative for any drag interaction (2.5.7) |
| Authentication | No mandatory cognitive function tests (3.3.8) — allow password managers and pasting |
| Media | Text alternatives, captions/transcripts for audio and video |
| Semantics | Semantic HTML first; ARIA only when necessary |
| Motion | Respect `prefers-reduced-motion`; no flashing > 3 times/sec |
| Zoom | Usable up to 200% without loss of functionality, and Reflow at 320px |
Testing: automated (axe/Lighthouse) **+ manual** (keyboard, screen reader, zoom). Automated tools catch only part of the issues.

## Performance as Part of UX
Performance budget, optimized images, lazy loading, avoiding Layout Shift. Measure Core Web Vitals (LCP, INP, CLS) from field data when available.

## Content and Tone
Error messages explain **what happened and what the user can do**. No blame. Consistent terminology. Natural, idiomatic copy — not literal translation.

## Avoiding Dark Patterns
No hidden cancellation, no pre-checked consents, no misleading wording, no fake urgency/time pressure.

## Consent and Privacy in the UI
Plain language, equally prominent choices (accept/reject), easy consent withdrawal. See `10-DATA-PRIVACY.md`.
