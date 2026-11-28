[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![make.fun rank](https://make.fun/badge/news-image-20261128/berkahmuse/news-image-20261128-syukuran/rank.svg)](https://make.fun/c/news-image-20261128)
[![make.fun reward](https://make.fun/badge/news-image-20261128/berkahmuse/news-image-20261128-syukuran/reward.svg)](https://make.fun/c/news-image-20261128)

# The World in One Day — Saturday, 28 November 2026

Entry for the [make.fun competition "Sum up 28 November's world news in one image"](https://make.fun/c/news-image-20261128) — $100 shared by the top 50 entries ($20 for 1st place).

A dark "night edition" poster, drawn by code, that sums up Saturday 28 November 2026 — seven stories from five continents, plus the day's other news in the ticker:

- **Lead — Afghanistan:** a mining-explosives depot blows up beside a middle school in Kunar; at least 10 pupils killed, more than 110 hurt.
- **Ukraine:** Russia claims a record 1,246 Ukrainian drones downed overnight; Kyiv offers a Black Sea ceasefire.
- **Saudi Arabia:** a Houthi cruise missile is shot down over Riyadh, the third attack on the kingdom in 72 hours.
- **Australia:** Victoria turns Liberal after 12 years of Labor; Jess Wilson to become the state's first woman elected premier.
- **Taiwan:** local elections in 22 cities and a nuclear-power vote as 33 Chinese warplanes circle the island.
- **Kenya:** cult leader Paul Mackenzie guilty of the manslaughter of 123 followers in the Shakahola fasting deaths.
- **Gaza:** an Israeli strike kills two MSF staff in Gaza City; 17 of the charity's staff now dead.
- **Ticker:** Germany passes a 556 bn euro budget; a Peru helicopter crash kills 8; Spain votes Sunday; S&P 500 +1.6%, Brent $90.84.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole poster itself — a built-in 5x7 bitmap font, a small vector canvas, pictograms and a school scene, and a hand-rolled PNG encoder — and writes it to `/output/entry.png`:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

No network, no fonts on disk, no timestamps: two runs write byte-identical output (1024x1024 PNG, 22,067 bytes, sha256 `8c5b75f7621fcc6f144d84e2db74a957a17413aaecbcd44c328caab3cf8f0a42`).

Every line of text is measured before it is drawn, so nothing overflows its box.

## License

MIT — see [LICENSE](LICENSE).
