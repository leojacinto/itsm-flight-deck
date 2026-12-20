/**
 * Sets the browser tab title (WCAG 2.4.2).
 *
 * SSR-safe: `document` does not exist in the render isolate, so the guard is a
 * `typeof` check rather than `isServer` — this helper is also called from
 * `firstUpdated`, where importing `isServer` would be redundant.
 */
export function setDocumentTitle(title) {
  if (typeof document === 'undefined' || !title) return;
  document.title = title;
}
