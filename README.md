# Pen Latency Lab

How close can digital ink get to the tip of a stylus? This Android app and its analysis scripts record 23 attempts to improve handwriting on a budget tablet, the Teclast ArtPad Air, using a Samsung Galaxy Tab S6 Lite as the reference.

On the Teclast, small and fast letters came out pointed and the visible line lagged behind the pen. On the Samsung, the same hand wrote naturally.

## What was measured

Both tablets were filmed at 240 frames per second, running the same test app (version 1.4).

| Median | Samsung | Teclast | Difference |
| --- | ---: | ---: | ---: |
| Pen down to visible change | 41.7 ms | 66.6 ms | about 6 frames |
| Pen up to return | 16.6 ms | 45.7 ms | about 7 frames |
| Taps with a detectable marker | 37 | 36 | |
| Video frames analysed | 2,120 | 2,936 | |

The camera angle and the estimated contact point add uncertainty. The figures belong to version 1.4 and do not describe the final version.

## How a stroke is built

```mermaid
flowchart LR
  A[Stylus] --> B[Android samples]
  B --> C[Calibration and filtering]
  C --> D[Curve23]
  C --> E[Motion20 prediction]
  D --> F[Permanent stroke]
  E --> G[Temporary tip]
  F --> H[Screen]
  G --> H
```

The permanent stroke and the predicted tip are computed separately. The predicted tip disappears when the pen lifts, so a wrong prediction never stays on the page.

## What worked

- **Curve interpolation with corner protection** fixed the pointed loops. It became the default mode.
- **A longer prediction** reduced the visible distance, but bent the letters while writing.
- **60 Hz was kept.** At 90 Hz touch worked, but the stylus stopped writing on this tablet.

## Repository

| Folder | Contents |
| --- | --- |
| `src/` | The final app, version 2.3 |
| `history/` | The main class of earlier versions, from 1.0 to 2.2 |
| `lab/` | Python and Java tools for video analysis, calibration, training and scoring |

Open the project in Android Studio with JDK 17 to build it. The recordings used for training are not included, so some scripts in `lab/` need your own data. The digitizer calibration applies only to the tested tablet. The pages live in memory and are lost when the app closes.

## License

MIT

## Author

Designed by [Cristian Belean](https://cristianbelean.ro) and built with Claude Code and Codex.
