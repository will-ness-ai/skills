# The mixer

The **mixer** is the control panel of the mocked app: a collapsible side sheet from which the user changes each thing that is still open in the design, and sees the change at once. The user finds the look by hand, then pastes the mixer's **settings text** as the verdict.

Start from [`mixer.html`](mixer.html). Copy it, keep the blocks marked `ENGINE`, and replace the five blocks marked `FILL`. The demo inbox in it shows each mechanism at its smallest size.

## Sections

Give the mixer these sections. Leave one out only when the design has nothing to put in it.

- **Screen** — the screens or states of the mock, the variants of the current screen by name, and the device frame.
- **Test data** — content that can break a layout: the longest text, the fewest and the most items, each outcome a screen can show (a tie, an empty list, an error). A variant is judged under this data, not under the one tidy sample.
- **Colour** — whole palettes as one-click swatches, then one picker for each colour token.
- **Type** — font lists and a text size slider.
- **Shape** — one slider for each property of the look that has a quantity: outline weight, corner roundness, shadow depth, spacing, tilt.
- **Parts** — one control for each part that can swap independently of the variant, so the user can take the header from one variant and the list from a different one.
- **Motion** — entrance and idle motion, speed, and a replay button.
- **Snapshots and export** — four slots to save and compare mixes, a random mix, a reset, and the settings text with Copy and Apply.

## Rules that make it a mixer

- **One settings object.** All state is in `S`. The settings text is `JSON.stringify(S)`, so a pasted text is the full verdict and `Apply` restores it exactly.
- **Tokens are custom properties.** A control writes its setting to one custom property or one `data-` attribute on `.screen`. Only a setting that changes the markup draws the screen again, so a slider or colour picker moves smoothly and does not restart motion.
- **A size is a base value times a multiplier** (`calc(.2em * var(--bk))`). One slider then moves each element in proportion.
- **A template is a function of the test data.** Write no sample text directly into a variant.
- **The mixer is outside the design.** Its own CSS uses no design token, and the stage becomes narrower when the sheet opens, so the sheet hides nothing.
- **The page keeps nothing between loads.** Snapshots are in memory. The settings text is the durable copy.
- **`mix({...})` is the handle for the screenshot loop.** Call it from the browser tool to put the mock in a given state, then capture.

## From round to round

- A verdict becomes the new `DEF`. Take the settled choice out of the variant list, and keep its tokens in the mixer so the user can still tune them.
- The variants of the round are the answers to the current design question. The mixer grows as the grilling goes down the tree: round one switches whole looks, later rounds add the test data, parts, and tokens of the level in question.
- When the user names something new ("we need avatars"), it becomes a set of five variants in **Parts** in the next round.
- Ask each question of the round with its control named: the section, the control, and the recommended option.

## Page limits that cost a round

- In a published page, a top-level `const top` or `const name` collides with a property of `window` and stops the script. Give each top-level name a specific word.
- The page reads only a plain `#screen-2` hash. Put no settings in the URL.
- `navigator.clipboard` can be refused inside the page frame. The template falls back to a selected textarea; keep that fallback.
