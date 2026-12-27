# The mixer

The **mixer** is the control panel of the mocked app: a collapsible side sheet from which the user changes the design by hand and sees each change at once. The user finds the look, then pastes the mixer's **verdict text** as the answer.

Start from [`mixer.html`](mixer.html). Copy it, keep the blocks marked `ENGINE`, and replace the five blocks marked `FILL`. Its demo inbox shows each mechanism at its smallest size. The engine supplies the footer that stays in view (snapshots, compare, undo, the note, Copy the verdict), the keys, and the stored mix; you supply the design and its dimensions.

## Choose the dimensions

A **dimension** is one axis along which this design can still change and on which the user has taste. The mixer is a set of dimensions, one control each. Which dimensions it has is your decision, made new for each design and each round.

Choose the dimensions that will move this user to a verdict fastest:

- Start from the open questions of the round. Each one gets a control.
- Add the dimensions that carry the feel of this product. A party game lives in motion, colour, and how a result is revealed. A data table lives in density, alignment, and how a long value is cut. Name what the feel of this design depends on, and build controls for that.
- Add each dimension the user names or reacts to ("this feels flat", "we need avatars"). A reaction is a dimension the mixer lacked.
- Add the content that can break a layout: the longest text, the fewest and the most items, each outcome a screen can show. A variant is judged under this content.
- Give the space to the dimensions that matter. A mixer with eight controls the user cares about is better than one with thirty that include those eight.

Order the sections by the round. The controls of this round's questions come first, in open sections. A dimension of a deeper level (a single component, while the round is about the overall design) goes below them in a closed section, and only when the user has already reacted to it.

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

One control belongs in each mixer: `variants()`, the list of the five prototypes. A design with one screen has no screen control.

## Rules that make it a mixer

- **The page opens on your recommendation.** `DEF` is the mix you recommend, and `ROUND.ask` puts each question of the round, with its recommended option, at the top of the sheet. The user sees the question, your answer, and the controls in one view.
- **One settings object for the design.** Each choice a control makes is in `S`, and each key of `S` has a default in `DEF`. The verdict text is the changes from `DEF` in the labels of the controls, the user's note, and `JSON.stringify(S)`; `Apply the text` restores it exactly and names each setting it ignored.
- **`VIEW` separates what the user looks at from the design.** The screen and the test data are in `VIEW`: snapshots, Reset, Surprise me, and Undo keep them, so two mixes are compared on the same content.
- **State the user makes in the mock stays beside `S`.** Ticked rows or a typed answer live in one object of their own that the templates read. Handle the click with one listener on `#app`, change that object, and call `render()`.
- **A dimension of look is a custom property.** Its control writes one custom property or one `data-` attribute on `.screen`, so a slider or colour picker moves smoothly and motion keeps running. A setting that a script reads when it runs (speed, sound) goes in `READ`. Only a setting that changes the markup draws the screen again, and that redraw keeps the scroll position.
- **A choice that happens in time plays when the user selects it.** Give each such setting an entry in `PLAY`, and scope each entrance to `.screen.enter`, which the engine sets for a new screen, a new variant, or a replay.
- **A control says where it has an effect.** Give a control that works on some screens or variants its `at`. The engine dims it elsewhere and offers the jump.
- **A size is a base value times a multiplier** (`calc(.2em * var(--bk))`). One slider then moves each element in proportion.
- **A template is a function of the test data.** All sample content comes from the test data block.
- **The mixer stays outside the design.** Each selector of the mock starts at `.screen`; the names that start with `mx-` and the ids of the sheet belong to the engine.

## The screenshot loop

`mix` is the handle; call it from the browser tool. `mix.fresh({...})` starts from `DEF`, so no state from the capture before leaks in. Each call returns the names it ignored: an empty list confirms the state you asked for.

One pass captures:

- Each screen with `mix.compare('variants')`: the five variants in one image, under `DEF`.
- Each test-data option, changed one at a time from `DEF`, again with the variants side by side.
- Each screen settled in an earlier round, once, under `DEF`.
- The sheet closed, and the phone frame where the design has one.
- For a choice that happens in time, its end state, after the `PLAY` entry has run.

A fault is content that is cut or overlaps, a control that changes nothing you can see, a dimmed control that does have an effect, or two variants that read as the same design.

## From round to round

- A verdict becomes the new `DEF`, and `ROUND.id` gets a new value so the page opens on it. Give the old file a name with its round number before you change it.
- The variant the user chose stays as the only variant of its screen, and the next five variants are of the part the next question is about. Keep the chosen variant's dimensions in the mixer while the user still tunes them.
- Choose the dimensions again each round. Remove a dimension the user has settled or passed over twice; add the ones the new question needs.
- Ask each question of the round with its control named: the section, the control, and the recommended option.

## Page limits that cost a round

- In a published page, a top-level `const top` or `const name` collides with a property of `window` and stops the script. Give each top-level name a specific word.
- The page reads a plain `#screen-2` hash. All other state travels in the verdict text.
- The page frame can refuse `navigator.clipboard` and `localStorage`. The engine falls back to a selected text box and to a mix held in memory; keep both fallbacks.
