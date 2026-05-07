# Design System Specification: The Digital Atelier

## 1. Overview & Creative North Star
**Creative North Star: "The Curated Kinetic"**
This design system moves away from the "grid-of-boxes" typical of e-commerce and adopts the persona of a high-end streetwear editorial. It is built on the philosophy that sneakers are art pieces, and the UI should act as the gallery. By leveraging intentional asymmetry, expansive whitespace, and "The Layering Principle," we create a premium experience that feels breathable yet authoritative. 

We break the "template" look by using exaggerated typographic scales and overlapping elements (e.g., a sneaker PNG bleeding out of its container) to create a sense of motion and depth that flat, standard layouts cannot replicate.

---

## 2. Colors & Atmospheric Depth
The palette is rooted in a "High-Contrast Neutral" base, allowing the **Vibrant Blue (`primary`)** to act as a precision tool for conversion.

### The "No-Line" Rule
**Explicit Instruction:** Designers are prohibited from using 1px solid borders for sectioning or containment. Boundaries must be defined through background color shifts.
*   *Example:* A product grid using `surface-container-low` should sit directly on a `background` (`#f5f6f7`) page. The change in hex code is the divider.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers—stacked sheets of fine paper or frosted glass.
*   **Base Layer:** `surface` (#f5f6f7) for the main canvas.
*   **Secondary Layer:** `surface-container-low` (#eff1f2) for large content blocks.
*   **Floating/Active Layer:** `surface-container-lowest` (#ffffff) for cards and high-priority modals.

### The "Glass & Gradient" Rule
To elevate the "ControlZapas" brand above generic management apps, use **Glassmorphism** for navigation bars and floating filters.
*   **Token:** Use `surface` at 70% opacity with a `20px` backdrop-blur.
*   **Signature Texture:** Use a subtle linear gradient from `primary` (#0049e6) to `primary-container` (#829bff) on primary CTAs to add a "spectral" glow that feels high-tech and premium.

---

## 3. Typography: The Editorial Voice
We use **Inter** not just for legibility, but as a branding element. The contrast between `display-lg` and `label-sm` creates the "Editorial" feel.

*   **Display (lg/md):** Reserved for hero product names and "Drop" titles. Use `on-surface` (#2c2f30) with a `-0.02em` letter-spacing for a tighter, more aggressive high-fashion look.
*   **Headlines (lg/md):** Used for category headers. Always paired with generous top-padding (`spacing-16`) to let the type breathe.
*   **Body (lg/md):** The workhorse for descriptions. Set `body-md` to a line-height of `1.6` to ensure the "Premium" feel remains in the details.
*   **Labels (md/sm):** Used for technical specs (SKU, Size, Price). Often transformed to UPPERCASE to mimic luxury receipt aesthetics.

---

## 4. Elevation & Depth
Depth is achieved through **Tonal Layering** rather than structural lines.

*   **The Layering Principle:** Place a `surface-container-lowest` card on a `surface-container-low` section. This creates a soft, natural "lift" without the "muddy" look of heavy shadows.
*   **Ambient Shadows:** If a floating effect is required (e.g., a "Buy" button or a floating cart), use an extra-diffused shadow:
    *   `box-shadow: 0 20px 40px rgba(12, 15, 16, 0.06);` 
    *   Shadows must use a tinted version of `inverse-surface` (#0c0f10) at extremely low opacity.
*   **The "Ghost Border" Fallback:** If a border is required for accessibility (e.g., input fields), use `outline-variant` (#abadae) at **15% opacity**. Never use 100% opaque borders.

---

## 5. Components & Interface Elements

### Buttons
*   **Primary:** Gradient of `primary` to `primary-dim`. Roundedness: `xl` (1.5rem). High-gloss finish.
*   **Secondary:** `surface-container-highest` background with `on-surface` text. No border.
*   **Tertiary:** Text-only in `primary` with an underline that only appears on hover.

### Cards (Sneaker Showcase)
*   **Requirement:** Forbid divider lines.
*   **Structure:** Use `surface-container-lowest` (#ffffff). The sneaker image should have a `spacing-4` margin from the card edge. Use `title-md` for the sneaker name and `label-md` for the price, placed in the bottom right for an asymmetrical, "gallery-tag" look.

### Input Fields
*   **Style:** `surface-container-low` background. Roundedness: `md`. 
*   **Focus State:** Shift background to `surface-container-lowest` and apply a 1px "Ghost Border" using `primary`.

### Navigation (The Floating Dock)
Instead of a fixed top-bar, use a "Floating Dock" at the bottom of the screen or a centered top-bar with `xl` (1.5rem) rounded corners, utilizing the Glassmorphism rule.

---

## 6. Do's and Don'ts

### Do:
*   **Do** use asymmetrical layouts. Place text on the left and imagery bleeding off the right edge of the screen.
*   **Do** use `spacing-12` and `spacing-16` for section breathing room. Luxury is defined by the space you *don't* use.
*   **Do** use the `primary-fixed` token for "New Drop" or "Limited Edition" chips to create a visual "pop."

### Don't:
*   **Don't** use 1px black borders. It cheapens the experience and feels like a wireframe.
*   **Don't** use standard "Drop Shadows." If the element doesn't feel like it's floating on air, the shadow is too dark.
*   **Don't** use "Alert Red" for everything. Use `error` (#b41340) sparingly; for premium apps, errors should feel like a "Correction" rather than an "Alarm."

---

## 7. Signature Interaction: The "Kinetic Lift"
When a user hovers over a product card, the card should not just get a shadow. It should scale slightly (1.02x) and the background should shift from `surface-container-low` to `surface-container-lowest`. This subtle shift in *tonality* is more sophisticated than a standard hover state.