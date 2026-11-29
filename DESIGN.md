---
name: motorcycleproblems.com
description: A factory workshop manual for every motorcycle. Blueprint blue cover, paper sheets, black ink, amber only for warnings.
colors:
  blueprint-blue: "#1d45a8"
  blueprint-light: "#a9bdf0"
  blueprint-hairline: "rgba(255,255,255,.22)"
  on-blue-text: "#e4eafb"
  on-blue-muted: "#cdd8f6"
  white-line: "#ffffff"
  cool-paper: "#eef0ec"
  paper-alt: "#e3e6e0"
  ink: "#121418"
  ink-soft: "#454a52"
  rule-grey: "#c9cdc6"
  comparison-grey: "#8b9099"
  warning-amber: "#f0b020"
typography:
  display:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(2.4rem, 4.6vw, 5.2rem)"
    fontWeight: 850
    lineHeight: 0.94
    letterSpacing: "-0.02em"
    fontVariation: "\"wdth\" 125"
  headline:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(1.9rem, 3.6vw, 3.4rem)"
    fontWeight: 850
    lineHeight: 0.98
    letterSpacing: "-0.015em"
    fontVariation: "\"wdth\" 118"
  figure:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(22px, 2.2vw, 32px)"
    fontWeight: 850
    lineHeight: 1.05
    letterSpacing: "-0.01em"
    fontFeature: "\"tnum\""
    fontVariation: "\"wdth\" 115"
  title:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(18px, 1.4vw, 21px)"
    fontWeight: 750
    lineHeight: 1.25
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.55
    fontFeature: "\"tnum\""
    fontVariation: "\"wdth\" 100"
  label:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.1em"
    fontVariation: "\"wdth\" 112"
  reference:
    fontFamily: "Red Hat Mono, ui-monospace, monospace"
    fontSize: "14px"
    fontWeight: 500
rounded:
  none: "0"
  disc: "50%"
spacing:
  page-gutter: "clamp(20px, 4vw, 64px)"
  sheet-block: "clamp(64px, 8vw, 120px)"
  section-head-gap: "clamp(32px, 4vw, 56px)"
  thumb-gutter: "44px"
  row: "13px"
components:
  lookup-field:
    backgroundColor: "{colors.white-line}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "20px 18px 20px 54px"
  tag:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "5px 9px 4px"
  tag-recall:
    backgroundColor: "{colors.warning-amber}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "5px 9px 4px"
  tag-own:
    backgroundColor: "{colors.blueprint-blue}"
    textColor: "{colors.white-line}"
    rounded: "{rounded.none}"
    padding: "5px 9px 4px"
  section-number:
    backgroundColor: "{colors.blueprint-blue}"
    textColor: "{colors.white-line}"
    typography: "{typography.headline}"
    rounded: "{rounded.none}"
    size: "1.3em"
  callout-disc:
    backgroundColor: "{colors.white-line}"
    textColor: "{colors.blueprint-blue}"
    rounded: "{rounded.disc}"
    size: "34px"
  callout-disc-on:
    backgroundColor: "{colors.warning-amber}"
    textColor: "{colors.ink}"
    rounded: "{rounded.disc}"
  thumb-tab:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.white-line}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    width: "34px"
  thumb-tab-on:
    backgroundColor: "{colors.warning-amber}"
    textColor: "{colors.ink}"
  data-plate:
    backgroundColor: "{colors.blueprint-blue}"
    textColor: "{colors.white-line}"
    rounded: "{rounded.none}"
    padding: "24px 24px 20px"
---

# Design System: motorcycleproblems.com

## Overview

**Creative North Star: "The Workshop Manual"**

Every page is a sheet from a factory service manual written for one motorcycle: a figure with numbered callouts, a parts key, a spec table, a register of notices, a contents page with dotted leaders. The cover is blueprint blue with white line art; the sheets behind it are cool paper printed in black ink. Nothing is sold, nothing glows. Authority comes from the apparatus of a technical document (figure numbers, hairline rules, sample sizes, source labels), not from decoration.

Density is that of a reference book: tables carry the information, type is wide and heavy at the top of the hierarchy and plain in the body, and every number is tabular. The single bright colour, amber, behaves like a warning sticker in a manual: it marks a recall, the part you are pointing at, keyboard focus, and where you are in the book. The system refuses the SaaS data-site look: no stat tiles, no gradients, no rounded cards, no "get started" buttons.

Motion is mechanical and sparing. The cover figure plots itself once, like a pen drawing over a faint ghost of the finished line art, and is skipped entirely under reduced motion. After that, the only motion is state: parts lighting amber, a tab widening, an arrow nudging forward.

**Key Characteristics:**
- Two grounds: blueprint blue (cover, data plate) with white line; cool paper sheets with black ink.
- Black ink bands frame the book: make strip, thumb index, colophon.
- Archivo at wide widths and heavy weights, uppercase, for display, headings, labels and tabs; Archivo at normal width for reading.
- Red Hat Mono only for record references (recall notice ids).
- Square corners everywhere; circles only for numbered discs and legend dots.
- Structure drawn with rules, never with cards or shadows.
- Amber is a warning and a pointer, never a fill for large areas.

## Colors

A blueprint and printed-paper palette: one saturated blue field, near-neutral papers and inks with a faint green-grey cast, and one warning amber.

### Primary
- **Blueprint Blue** (blueprint-blue): the manual cover. Fills the masthead, the cover section and the data plate; numbered section squares; the model series in charts; the "Owner repair" tag; hover colour for links on paper. On blue, everything is white line or tinted white text.
- **Blueprint Light** (blueprint-light): secondary ink on the blue field. The second line of the two-tone H1, the wordmark's lighter half, figure caption text, dimension lines and axis centrelines in the drawing, the make-strip count.
- **Blueprint Hairline** (blueprint-hairline): 1px rules on the blue field (key rows, plate rows, masthead base).
- **On-Blue Text** (on-blue-text) and **On-Blue Muted** (on-blue-muted): running text and secondary labels on the blue field (lede, key labels; plate terms, suggestion line).
- **White Line** (white-line): the line art itself, callout discs, text on blue and ink, and the lookup field surface.

### Secondary
- **Warning Amber** (warning-amber): recall marks (recall tag, recall-count chip in lookup results, the diamond before every notice reference), the lit part and its key row in Fig. 1, the active thumb tab, focus rings, text selection, hover on the make strip. Text on amber is always ink.

### Neutral
- **Cool Paper** (cool-paper): the page ground for every sheet.
- **Paper Alt** (paper-alt): alternate sheets, so consecutive sections read as separate leaves.
- **Ink** (ink): body text, heavy section rules, table head rules, the make strip, thumb tabs and colophon band.
- **Ink Soft** (ink-soft): secondary text, table head labels, intros, captions.
- **Rule Grey** (rule-grey): 1px table and list row rules on paper.
- **Comparison Grey** (comparison-grey): the comparison group series in charts and its legend dot. The model is always blue; the group is always this grey.

### Named Rules
**The Warning Sticker Rule.** Amber marks a recall, the current pointer (lit part, active tab, focus) or a selection. It never fills a section, a button or a background larger than a tag or a tab.

**The Two Grounds Rule.** A surface is either blue with white line or paper with black ink. Blue is for the cover and for a bike's data plate; everything you read at length sits on paper.

## Typography

**Display Font:** Archivo, variable width 62 to 125 and weight 400 to 900 (with system-ui, sans-serif)
**Body Font:** Archivo at width 100 (same family)
**Label/Mono Font:** Red Hat Mono 500 (with ui-monospace, monospace), record references only

**Character:** One grotesque stretched two ways. Wide and very heavy in capitals, it is the stamped title of a manual; at normal width and weight it is the plain prose of the instructions. The mono face appears only where a document would print an identifier.

### Hierarchy
- **Display** (850, clamp(2.4rem, 4.6vw, 5.2rem), 0.94, width 125, uppercase, balanced wrap): the cover H1 only, set in two tones (white line, then blueprint light).
- **Headline** (850, clamp(1.9rem, 3.6vw, 3.4rem), 0.98, width 118, uppercase): section titles, always led by a numbered blue square.
- **Figure** (850, clamp(22px, 2.2vw, 32px), 1.05, width 115, tabular): headline numbers in spec tables, with a small plain-text qualifier beneath (13px, 400, ink soft). Key values on the cover use the same voice at 20px, 800.
- **Title** (750, clamp(18px, 1.4vw, 21px), 1.25): chart and block headings, sentence case, written as the finding.
- **Body** (400, 17px, 1.55, width 100, 16px under 760px): prose and table cells. Intros cap at 52ch, the lede at 46ch, method items at 60ch.
- **Label** (700 to 800, 11.5 to 13px, 0.06 to 0.14em, width 110 to 118, uppercase): table heads, field labels, figure captions, nav, tags, tab names, make strip.
- **Reference** (Red Hat Mono 500, 14px): recall notice ids, underlined, preceded by an amber diamond.

### Named Rules
**The Wide Caps Rule.** Uppercase appears only with width stretched (110 or more) and weight 600 or more, and only for display, headings, labels and tabs. Sentences are never set in capitals; body text stays at width 100.

**The Tabular Rule.** All numerals are tabular, site-wide. Figures align in columns like a spec table.

**The Mono Means Record Rule.** Red Hat Mono is reserved for identifiers of official records. Measurements and counts are set in Archivo.

## Layout

Full-bleed bands stacked like leaves of a book: blue masthead and cover, a black make strip, then alternating paper and paper-alt sheets, closing on a black colophon. Horizontal padding is one page gutter (clamp(20px, 4vw, 64px)); sheets add vertical padding of clamp(64px, 8vw, 120px).

The cover is a 5/7 split (lookup left, Fig. 1 right), at least the viewport height minus the masthead and make strip. Section heads are a 7/5 grid: numbered title left, intro right, bottom-aligned, under a 4px ink rule. The specimen block is three columns (data plate 3, two charts 4.5 each) with the recall register spanning the chart columns beneath. Contents use CSS columns (3 at 260px minimum) with dotted leaders; the method list is an auto-fit grid of 280px minimum.

On desktop the thumb index is fixed to the right edge, so every sheet reserves a 44px right gutter for it.

Breakpoints: at 1100px the cover and section heads stack to one column and the specimen goes to two columns with the plate full width. At 760px the nav hides, the thumb index becomes a bottom bar, the key and specimen go to one column, tables reflow into stacked rows, and Fig. 1 bleeds to the screen edges with its callout numbers doubled in size.

### Named Rules
**The Thumb Gutter Rule.** No content runs under the thumb index. Desktop sheets keep the 44px right gutter; mobile reserves 48px at the bottom.

## Elevation & Depth

Flat. Depth is expressed by ground changes (blue, paper, paper alt, ink bands) and by rules: a 4px ink rule opens each section, a 2px ink rule closes each table head, 1px rules separate rows. Soft shadows exist only on things that float above the printed page.

### Shadow Vocabulary
- **Field lift** (`box-shadow: 0 18px 40px -18px rgba(0,0,0,.32)`): the white lookup field on the blue cover.
- **Dropdown** (`box-shadow: 0 24px 40px -16px rgba(0,0,0,.3)`): lookup results list.
- **Bottom bar** (`box-shadow: 0 -6px 16px -8px rgba(0,0,0,.3)`): the mobile thumb index.

### Named Rules
**The Flat Paper Rule.** Printed things (sheets, tables, plates, tags, charts) never cast a shadow. Only interactive surfaces that sit over the page (the search field, its dropdown, the fixed mobile bar) get a soft, downward shadow.

## Shapes

Square-cut everywhere: tags, plates, buttons, fields, tabs, section number blocks and the lookup dropdown all have 0 radius. Circles are reserved for numbered discs (Fig. 1 callouts, key numbers, method step numbers) and chart legend dots. The only rotated shape is the small amber diamond (a 9px square at 45 degrees) that marks a recall reference. Borders are 1px hairlines or 1.5px ink outlines on tags and step discs; a dashed outline marks unverified ("Reported") records. Line art uses round caps and joins at a non-scaling 1.6px stroke, with 0.9px detail lines and dash-dot centrelines.

### Named Rules
**The Square Corner Rule.** If it is not a numbered disc or a legend dot, its corners are square.

## Components

### Bike Lookup
Plain and heavy-duty, the one action on the page.
- **Shape:** square white field (0 radius), 520px max width, inline SVG magnifier in blueprint blue at the left.
- **Text:** 19px Archivo 500, ink, blue caret; uppercase label above (12px, 700, 0.12em).
- **Focus:** the whole field takes a 2px amber outline at 3px offset.
- **Results:** white square dropdown, rows split by faint rules; model name 650 with engine size in ink soft; an amber recall-count chip at the right; a second line with the UK inspection count. Hover and keyboard selection tint the row pale blue.
- **Suggestions:** a line of underlined text buttons beneath ("Try ..."), underline in blueprint light turning white on hover.

### Tags (record labels)
Stamped labels that name what kind of record a figure comes from.
- **Style:** label type at 12px, 800, 0.12em, 1.5px ink outline, square, padding 5px 9px 4px.
- **Variants:** Recall (amber fill), Inspection (outline only), Reported (dashed outline: not verified), Owner repair (blueprint blue fill, white text).

### Data Plate
A bike's identity plate, in the cover's blue.
- **Style:** blueprint blue block, square, padding 24px 24px 20px. Model name at clamp(2.2rem, 3vw, 3rem), 900, width 120, uppercase, maker in 500 blueprint light.
- **Rows:** term and value pairs split by blueprint hairlines; values bold, right-aligned, tabular.
- **Link:** uppercase 14px 700 with a blueprint-light underline rule and an inline arrow that nudges 4px right on hover.

### Tables (register and spec)
The main carrier of information.
- **Head:** label type in ink soft over a 2px ink rule.
- **Rows:** 1px rule grey separators, generous vertical padding (13px register, 20px spec). Register rows tint 6% blueprint blue on hover.
- **Spec figures:** right column in the Figure style with a small plain qualifier.
- **Mobile:** heads hide and each row restacks as a grid card bounded only by its rule.

### Navigation
- **Masthead:** blue band, wordmark in width 118 uppercase (light half blueprint light, bold half white), nav links 13px 600 uppercase in on-blue tint, white and underlined on hover. Hidden under 760px.
- **Make strip:** ink band, makes in 14px 750 uppercase width 118, amber on hover; totals in blueprint light at the right.
- **Contents:** make name, dotted leader (2px dotted), model count in 800; make turns blue and underlined on hover.

### Thumb Index (signature)
Edge tabs cut into the side of the book. Fixed to the right edge, vertically centred: ink tabs 34px wide with a white numbered square and the section name set vertically. Hover widens a tab to 40px. The tab for the section in view turns amber with an ink number square. Under 760px it becomes a bottom bar of numbers; only the active tab shows its name and takes a wider share.

### Figure with Callouts (signature)
A technical drawing with a parts key, the core device of the manual.
- **Drawing:** white line art on blueprint blue over a faint 30px grid, with dimension lines, centrelines and a figure caption ("Fig. 1" plus a plain description) above.
- **Callouts:** white discs with blue numbers on leader lines. Hovering or focusing a disc, a part or a key row lights that part and its leader amber, dims every other part to faint white, and lights the matching key row (amber number disc, amber text).
- **Key:** a three-column numbered list under the drawing (one column on mobile), outlined number disc, label, and a heavy tabular value; a plain note beneath states the sample and period.
- **Entrance:** one pen-plot of the line art over a ghost image (about 0.5 to 1s, ease cubic-bezier(.16,1,.3,1)), callouts fade up; none under reduced motion.

### Section Head
A 4px ink rule, then a numbered blueprint-blue square and the section title in Headline type, with a short intro in ink soft opposite.

### Method Steps
Numbered list with outlined 30px ink discs, a bold 18px lead sentence and plain ink-soft explanation, separated by top rules.

## Do's and Don'ts

### Do:
- **Do** set every surface as either blue with white line (cover, data plate) or paper with black ink.
- **Do** label every figure with its record type using the four tags, and print the sample and period beside any rate.
- **Do** number things the way a manual does: figure numbers, numbered callouts tied to a key, numbered sections matching the thumb index.
- **Do** draw structure with rules: 4px ink above a section, 2px ink under table heads, 1px rule grey between rows.
- **Do** chart one model in blueprint blue against its size group in comparison grey, with direct value labels.
- **Do** use the ease cubic-bezier(.16,1,.3,1) at 0.2 to 0.35s for state changes, and keep the one entrance on the figure.
- **Do** draw icons and diagrams as inline SVG line art with round caps, matching the drawing stroke.

### Don't:
- **Don't** use stat tiles, gradients or a marketing hero; the cover is a figure and a lookup.
- **Don't** fill large areas with amber or use it for anything that is not a recall, a pointer, focus or selection.
- **Don't** round corners on fields, tags, plates, tabs or panels.
- **Don't** put shadows on printed elements (sheets, tables, plates, tags, charts).
- **Don't** set Red Hat Mono for prose, numbers or measurements; it is only for record identifiers.
- **Don't** set sentences in uppercase or use uppercase at normal width.
- **Don't** use em dashes in any copy.
