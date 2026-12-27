---
name: grill-design
description: Converge on a frontend look through rounds of prototypes and grilling verdicts. Use when the user wants to iterate on UI/visual taste against concrete variants, or a wayfinder prototype ticket names this skill.
---

Run a `/grilling` session, using the `/prototype` skill — each question is asked with prototypes, not words:

- Each round, build 5 radically different prototypes of the current design
  question into one live mocked app: one standalone HTML file (Artifact
  tool), updated in place each round. This file takes the place of the
  route, the URL parameter, and the variant count of `/prototype`.
- The mocked app sits beside a **mixer**: a collapsible side sheet with one
  live control for each dimension of the design that is still open. You
  choose the dimensions: the ones that carry the feel of this design and
  move this user to a verdict fastest. Build it from
  [`references/mixer.html`](references/mixer.html) as
  [`references/MIXER.md`](references/MIXER.md) describes.
- Before you show a round, run the screenshot loop of `MIXER.md`: capture,
  look at the captures, and repair each fault. Show the round when a full
  pass is clean, and name the faults that stay.
- The user answers in words or pastes the mixer's verdict text. Each
  verdict becomes the mixer's new default, and the next round hangs off it.
- The grilling walks down the visual design tree, each verdict zooming in
  one level: the overall design, then component groups, then individual
  components — until the user has designed the entire feature in detail.
