# 🎨 Role 03: UI/UX Designer Specification

## 1. Design Philosophy: Cyberpunk Demonic HUD
BIT 01's user interface is conceived as an immersive, sci-fi command terminal. The aesthetic is anchored by a high-contrast obsidian background accented with molten crimson, amber, and cyan highlights, reflecting both computational precision and a sinister, watchful presence.

---

## 2. Color Palette & Typography Tokens

### 2.1 Color Tokens
```css
:root {
  --bg-core:          #050508;   /* Deep obsidian void */
  --bg-surface:       #0d0e15;   /* Glassmorphic card surface */
  --border-subtle:    #1e2030;   /* Muted container border */
  --accent-crimson:   #ff2b43;   /* Demonic flame / Primary brand */
  --accent-amber:     #ff9800;   /* Warning / Active thinking */
  --accent-cyan:      #00e5ff;   /* Mathematical / Informational */
  --text-primary:     #f0f2f8;   /* High-contrast foreground */
  --text-muted:       #8a8f9e;   /* Secondary descriptive text */
  --pill-idle:        #39424e;   /* Standby indicator */
  --pill-active:      #00e676;   /* Connected status */
}
```

### 2.2 Typography
- **Monospace Display Font**: `ui-monospace, SFMono-Regular, "JetBrains Mono", Menlo, Consolas` for system stats, clock, JSON payloads, and HUD metadata.
- **System Body Font**: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto` for conversational typography and readability.
- **Mathematical Type**: KaTeX modern typography for LaTeX rendering of symbolic proofs and formulas.
- **Scriptural Type**: Naskh/Amiri styling for Arabic Quranic script with high legibility.

---

## 3. The Animated Demon: Interactive Canvas Anatomy

```
                   ▲ Horns (Dynamic Bezier curves)
                ┌──┴──┐
             ╭──┴─────┴──╮
   (Brow)   \  ⊙     ⊙  /  (Brow)   <-- Eyes track cursor / audio energy
             \    ▽    /            <-- Fiery iris with gradient glow
              \  ═══  /             <-- Jaw opens dynamically to FFT amplitude
               ╰─────╯
          Flame aura particles
```

### 3.1 Audio-Visual Synchronization
The demon is not a static video or GIF; it is dynamically rendered frame-by-frame on an HTML5 `<canvas>` using 2D procedural vectors:
- **Audio Frequency Reactivity**: The client attaches a Web Audio API `AnalyserNode` to active speech synthesis buffers. The lower-mid frequencies (100 Hz – 400 Hz) directly manipulate the demon's jaw drop and flame intensity.
- **Cursor Tracking**: In idle states, the demon's pupils dynamically gaze toward the user's cursor position.
- **State Animations**:
  - `IDLE`: Slow, rhythmic ambient breathing of horns and faint glowing embers.
  - `LISTENING`: Eyes widen slightly; ear/horn tips perk up with amber aura.
  - `THINKING`: Rapid circular pulse in the eyes; flame color transitions from crimson to vibrant violet.
  - `SPEAKING`: Jaw expands and contracts proportionally to raw decibel levels; particle emission surges.

---

## 4. HUD Card Architecture (Voice-to-Visuals)

Every visual response is encapsulated in a responsive HUD Card rendered inside `#cards`:

1. **Decision Matrix Card**:
   - Header with question prompt.
   - Large prominent recommendation banner.
   - Percentage confidence progress bar (`min: 0, max: 100`).
   - Side-by-side Pros vs. Cons columnar grid with colored iconography.
   - Expandable Risk and Alternative considerations.

2. **Chart.js Visualizer Card**:
   - Pre-configured dark-mode Chart.js canvas.
   - Dynamic bar, line, and doughnut visualizations for statistical queries (e.g. publication counts, market sizes).

3. **Email Approval Gate Card**:
   - Visual inspection window showing Recipient, Subject, and Full Draft Body.
   - Two high-contrast CTA buttons: **[SEND EMAIL]** (Crimson confirm) and **[DISCARD]** (Ghost reject).
   - Real-time confirmation feedback without page reloads.

4. **Quran Ayah Card**:
   - Centered Arabic typography in clear calligraphic scale.
   - Synchronized line-by-line highlight corresponding to Alafasy audio playback.
   - English and Bangla translations formatted below.
