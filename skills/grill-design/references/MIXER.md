# The mixer

The **mixer** is the control panel of the mocked app: a collapsible side sheet from which the user changes the design by hand and sees each change at once. The user finds the look, then pastes the mixer's **settings text** as the verdict.

Start from [`mixer.html`](mixer.html). Copy it, keep the blocks marked `ENGINE`, and replace the five blocks marked `FILL`. Its demo inbox shows each mechanism at its smallest size.

## Choose the dimensions

A **dimension** is one axis along which this design can still change and on which the user has taste. The mixer is a set of dimensions, one control each. Which dimensions it has is your decision, made new for each design and each round.

Choose the dimensions that will move this user to a verdict fastest:

- Start from the open questions of the round. Each one gets a control.
- Add the dimensions that carry the feel of this product. A party game lives in motion, colour, and how a result is revealed. A data table lives in density, alignment, and how a long value is cut. Name what the feel of this design depends on, and build controls for that.
- Add each dimension the user names or reacts to ("this feels flat", "we need avatars"). A reaction is a dimension the mixer lacked.
- Add the content that can break a layout: the longest text, the fewest and the most items, each outcome a screen can show. A variant is judged under this content.
- Give the space to the dimensions that matter. A mixer with eight controls the user cares about is better than one with thirty that include those eight.

The mixer is complete for a round when each open question has a control, and each control changes something this user would see and have an opinion on.

## Example sections

Group the dimensions into sections named in the user's words. These sections came from one session and are examples of the range, to borrow from where they fit:

- **Screen** — screens or states, the variants of the current screen by name, the device frame.
- **Test data** — text length, item count, each outcome of a screen.
- **Colour** — whole palettes as one-click swatches, one picker for each colour token, a background pattern.
- **Type** — font lists, text size.
- **Shape** — outline weight, corner roundness, shadow depth, spacing, tilt.
- **Parts** — one control for each part that can swap independently of the variant, so the user can take the header from one variant and the list from a different one.
- **Motion** — entrance, idle motion, speed, replay.

Two sections belong in each mixer, because the verdict flows through them: **Screen**, and **Snapshots and export** (slots to save and compare mixes, a random mix, a reset, and the settings text with Copy and Apply).

## Rules that make it a mixer

- **One settings object.** All state is in `S`. The settings text is `JSON.stringify(S)`, so a pasted text is the full verdict and `Apply` restores it exactly.
- **A dimension of look is a custom property.** Its control writes one custom property or one `data-` attribute on `.screen`, so a slider or colour picker moves smoothly and motion keeps running. Only a setting that changes the markup draws the screen again.
- **A size is a base value times a multiplier** (`calc(.2em * var(--bk))`). One slider then moves each element in proportion.
- **A template is a function of the test data.** All sample content comes from the test data block.
- **The mixer stays outside the design.** Its CSS has its own fixed colours, and the stage becomes narrower when the sheet opens, so the full mock stays in view.
- **The settings text is the durable copy.** Snapshots are in memory and end with the page.
- **`mix({...})` is the handle for the screenshot loop.** Call it from the browser tool to put the mock in a given state, then capture.

## From round to round

- A verdict becomes the new `DEF`. Take the settled choice out of the variant list, and keep its dimensions in the mixer while the user still tunes them.
- Choose the dimensions again each round. Remove a dimension the user has settled or passed over twice; add the ones the new question needs.
- Ask each question of the round with its control named: the section, the control, and the recommended option.

## Page limits that cost a round

- In a published page, a top-level `const top` or `const name` collides with a property of `window` and stops the script. Give each top-level name a specific word.
- The page reads a plain `#screen-2` hash. All other state travels in the settings text.
- `navigator.clipboard` can be refused inside the page frame. The template falls back to a selected textarea; keep that fallback.
