# Visual direction (inspired by Attio, not a copy)
- White background, near-black text (#1F2024), gray secondary text (#8A8F98)
- One soft accent: pale periwinkle (#DDE3FF), used sparingly
- Primary button near-black with white text; secondary is white with a thin border
- 1px light gray borders (#E6E7EA) instead of heavy shadows
- Corner radius 8-10px
- Inter font; large, tight, semibold headings
- Dense, clean tables with small icons, plus generous space between sections
- Do not use Attio's logo, text, illustrations or exact layouts

## Navigation bar
Reference: Attio's website navigation (style only, no Attio logo or text). Reference screenshots are not kept in this repo.
- Full-width white bar at the top of the page, not a rounded card
- Height 64px, 1px bottom border (#E6E7EA), no shadow; stays on top when scrolling
- Left: app name in semibold near-black, then the links after a 48px gap
- Links: Inter 15px, medium weight (500), near-black (#1F2024), no underline
- 4px gap between links; each has 8px 12px padding and 8px corner radius
- Hover: light gray background (#F4F5F6)
- Current page: same gray background, semibold, with aria-current="page"
- Keyboard focus: visible 2px outline
- Right side: empty unless the app has a real action. If so, one
  near-black button with white text, 8px radius
- Below 1024px: app name on the left, menu button on the right that opens
  the links in a vertical list
- Never use blue for nav links