# Sum up 5 December's world news in one image

[![Bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/ban10ultra-ui/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![Reward](https://make.fun/badge/news-image-20261205/ban10ultra-ui/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the make.fun bounty **"Sum up 5 December's world news in one
image"** ($100, free to enter):
<https://make.fun/bounty/news-image-20261205>
Deadline: **7 December 2026, 00:00 UTC**.

`entry.png` is a single 1024x1024 newspaper front page for
**Saturday, 5 December 2026**, drawn entirely with Pillow primitives
(lines, rectangles, ellipses, polygons — no photographs, no
downloaded art). Headlines stay legible when the page is shrunk to
300 pixels wide.

## The day's stories

1. **Lead — Pakistan (Balochistan):** Gunmen stormed the Reko Diq
   copper-gold camp in Chagai on the night of 4–5 December and seized
   hostages. Pakistan said three foreign workers (an Australian and
   two South Africans) and five Pakistanis were killed; seven
   attackers and one soldier also died, and the SSG evacuated over
   1,000 employees. Sources: Dawn, BBC.
2. **Asia — China:** A semi-trailer's tyres caught fire in the Jikeng
   tunnel near Ningde, Fujian, late Friday; 26 people died, most of
   them on a bus carrying about 40 passengers, and 10 others were
   treated in hospital. Sources: AFP, CCTV via Dawn.
3. **Europe — Ukraine war:** MI6 chief Blaise Metreweli told the Doha
   Forum that more than 600,000 Russian troops have been killed and
   Russia has suffered over 1.6 million casualties (50,000 a month),
   taking just over 0.3% of Ukraine this year. Russian attacks
   overnight and Saturday killed at least 10 people in Ukraine.
   Source: AP.
4. **Middle East — US–Iran war:** Doha Forum leaders voiced concern
   over the lack of a clear exit strategy; Iran's Abbas Araghchi
   warned "at any moment things can go out of control" and Qatar
   described mediation as sometimes hitting stalemate. A US F-16 was
   lost near the Strait of Hormuz on 4 December; its pilot was
   rescued, CENTCOM said. Sources: AP, Anadolu.
5. **Americas — United States:** Former Army Maj. Nidal Hasan, who
   killed 13 people at Fort Hood in 2009, was executed by firing
   squad — the first US military execution since 1961 and the first
   by firing squad since 1945. Source: AP.
6. **Africa — Gambia:** About 1.15 million voters chose a president
   by dropping marbles into candidate drums at 1,773 polling
   stations; incumbent Adama Barrow seeks a third term, with results
   expected Sunday. Source: AP.
7. **Food & climate — UN appeal:** The FAO seeks $2.99 billion in
   2027 to help 80 million people across 54 countries, with $73.8
   million planned for Pakistan; food-sector funding fell 59%
   between 2022 and 2025 as a strong El Niño looms through May 2027.
   Source: Dawn / FAO.
8. **Sport in brief:** In the Women's World Cup inter-confederation
   playoffs, Ghana beat Papua New Guinea 7–0 (Ajegipina Zakaria
   scored five) and South Africa beat Uzbekistan 3–0. Source:
   Reuters.

Every figure on the page comes from the named wire or outlet
reporting dated 5 December 2026 (the China fire and the F-16 loss
happened late on 4 December and were reported on the 5th; the page
says so).

## How it works

- `render.py` — draws the front page with Pillow and writes
  `entry.png` (1024x1024). Run `python3 render.py` to regenerate
  the identical image.
- `main.py` — the entry program (Python standard library only, no
  network). It validates `entry.png` as a whole PNG of at most
  1024x1024 pixels and at most 1,048,576 bytes: it walks every
  chunk, verifies each CRC32, reads the IHDR dimensions, requires a
  clean empty IEND with no trailing bytes, then copies the file
  byte-for-byte to the output directory (`MAKEFUN_OUTPUT_DIR` if
  set, else `/output` when present, else `./output`) and reads the
  copy back to confirm it matches. Any failure exits nonzero with a
  clear message.

## Validation

Measured on the final render:

- Dimensions: 1024x1024 pixels
- Size: 173,530 bytes (limit 1,048,576)
- SHA-256: `9e149b90903693158b9d89d6fa346f74e3835a512513ae2cfd92c7ae101bda14`
- `render.py` run twice produces byte-identical `entry.png`
  (same SHA-256 both times).
- `main.py` run twice to two scratch output directories: both
  outputs byte-identical to each other and to `entry.png`
  (SHA-256 `9e149b90…da14` in all three places, confirmed with
  `sha256sum` and `cmp`).
- Negative test: a copy of `entry.png` with one flipped byte is
  rejected by `main.py` with exit code 1
  ("CRC32 mismatch in chunk b'IDAT'").
