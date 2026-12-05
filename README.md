# make.fun entry — 4 December 2026 world news in one image

"WORLD SIGNAL — Global Intelligence Broadsheet": one editorial image
summarising **36 verified world-news stories from 4 December 2026
(UTC)**, across 6 regions (Europe 7, Middle East 7, Asia-Pacific 5,
Americas 12, Africa 2, Global 3).

Lead story: blast at Russia's Sarov nuclear research centre kills
five; officials say no radiation leaked and the IAEA has been briefed.

## How it is built

`python3 main.py` deterministically renders the image with Pillow —
every pixel of text is drawn by code; there is no AI-rendered text.
The only AI-generated asset is `hero.jpg` (one editorial illustration
of the Sarov facility aftermath: no text, no people), composited into
the lead zone. If `hero.jpg` is missing, the program draws a code
fallback scene instead and still completes.

## Run

```
python3 main.py
```

Output: `entry-image.webp` (1024×576, 16:9, < 1 MiB) and `output.png`.

## Verification

`main.py` self-checks on every run: 1024×576 dimensions, file under
1 MiB, exactly 36 stories, all 6 regions present, every headline
within the 54-character limit, every story carrying a valid
CONFIRMED/REPORTED status, and the DATE CHECK box reading
"04 DEC 2026 · UTC". See `build-log.md` for the full verification
record and the source list.
