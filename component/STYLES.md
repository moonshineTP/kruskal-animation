UI_STYLE_GUIDE.md
Kruskal Animation App
Pygame UI / UX Conventions

==================================================

1. Visual Philosophy

Primary goals:
- Algorithm clarity
- Visual stability
- Immediate state recognition

Secondary goals:
- Soft, modern appearance
- Warm color palette
- Clear separation of components

The UI must feel calm, readable, and structured.
Avoid visual noise, flashing, or excessive animation.

==================================================

2. Color Theme

Base palette: pink–orange gradient with neutral anchors.

Background gradient:
- Top: soft warm pink   RGB(255, 210, 225)
- Bottom: light peach   RGB(255, 235, 210)

Panel background:
- Slightly darker peach RGB(255, 220, 200)

Primary accent (active edges, selected buttons):
- Coral orange          RGB(255, 135, 95)

Secondary accent (hover, secondary highlights):
- Rose pink            RGB(245, 155, 185)

Inactive / neutral:
- Warm gray             RGB(170, 160, 160)

Text:
- Near-black brown      RGB(60, 40, 40)

==================================================

3. Borders and Separation

All major components must have visible boundaries.

Borders:
- 2 px solid
- Color: muted brown RGB(120, 90, 90)
- Slight rounded corners (radius 6–10 px)

Separation strategy:
- Never rely on color alone
- Always use spacing + border

==================================================

4. Layout Structure

Top panel:
- Fixed height
- Horizontal layout
- Contains all controls

Main area:
- Left or center: Graph visualization
- Right or bottom: DSU visualization

Margins:
- Minimum 12 px between components
- Minimum 20 px window padding

Scaling:
- Layout defined in relative units
- All components scale proportionally

==================================================

5. Typography

Font:
- Sans-serif
- Monospaced variant for arrays and indices

Sizes:
- Panel labels: 14–16 px
- Buttons: 16–18 px
- Graph labels: 14 px
- DSU array text: 13–14 px

Rules:
- No decorative fonts
- Avoid italics
- Use bold only for emphasis

==================================================

6. Buttons and Controls

Button style:
- Filled rounded rectangle
- Clear border
- Soft gradient fill (top lighter)

States:
- Normal: peach background
- Hover: slightly brighter
- Active: coral orange
- Disabled: desaturated gray

Buttons must not animate position.
Only color and border thickness may change.

==================================================

7. Graph Visualization Style

Vertices:
- Circular nodes
- Radius proportional to graph size
- Fill: light pink
- Border: dark brown

Edges:
- Default: thin warm gray
- Hover: rose pink + thicker
- Under consideration: orange glow
- Accepted: solid coral orange
- Rejected: muted gray, dashed if possible

No animated movement of vertices.
Only color and thickness change.

==================================================

8. DSU Visualization Style

Forest view:
- Root at top
- Children evenly spaced
- Vertical spacing increases with depth

Node style:
- Same as graph vertices
- Root nodes slightly larger

Edges:
- Thin, neutral color
- Highlight union operation briefly

Array view:
- Rectangular cells
- Clear grid lines
- Parent pointers visually obvious

==================================================

9. Animation Conventions

Animation must serve explanation.

Allowed:
- Color transitions (100–300 ms)
- Thickness transitions
- Subtle glow on active elements

Avoid:
- Bouncing
- Scaling pulses
- Continuous motion

Each iteration has a clear start and end visual state.

==================================================

10. Hover and Feedback

Hover effects:
- Highlight edge or node
- Show tooltip with metadata
- Do not block interaction

Tooltips:
- Light background
- Dark border
- Small, readable font

Hover must never change algorithm state.

==================================================

11. Accessibility Considerations

- Avoid relying solely on color
- Use thickness, borders, and labels
- Ensure sufficient contrast

Pink–orange palette must remain readable
under low brightness.

==================================================

12. Pygame Implementation Notes

- Precompute gradients as surfaces
- Cache rendered text
- Avoid per-frame font rendering
- Use layered surfaces for components

==================================================

Summary

Warm gradient background
Clear borders everywhere
Stable layout
Color communicates algorithm state
Animation is minimal and explanatory

The UI should quietly support learning,
not compete for attention.
