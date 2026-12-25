<a href="https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/"><picture><source media="(prefers-color-scheme: dark)" srcset="images/header-dark.svg"><img src="images/header-light.svg" width="100%" alt="Solar gap finder: a missing reading is not zero"></picture></a>

Tells a rooftop solar plant that made no power from a plant nobody heard from. On the live page, one switch shows how counting missing readings as zero sends a technician to seven healthy roofs.

**[Open the live page](https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/)** &nbsp; [![Tests](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/solar-gap-finder/actions/workflows/tests.yml/badge.svg)](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/solar-gap-finder/actions/workflows/tests.yml)

<a href="https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/"><picture><source media="(prefers-color-scheme: dark)" srcset="images/demo-dark.webp"><img src="images/demo.webp" width="100%" alt="A heat map of 75 plants. Counting gaps as zero pushes healthy plants to the top of the worst list"></picture></a>

## Why it matters

Monitoring portals drop out all the time. If a missing day is saved as 0 kWh, a healthy plant with a bad internet connection looks worse than a plant with a dead inverter.

In the made-up fleet here, **7 of the 10 "worst" plants would be healthy**.

```text
$ python3 -m gapfinder
Send a technician: 4
  P58  Central  performance  68%, readings on  99% of days, low since day 29
  P09  North    performance  69%, readings on  98% of days, low since day 55
  ...
Fix the data feed: 13
  P52  West     performance  96%, readings on  64% of days, longest gap 36 days
  ...
Nothing to do: 58

If gaps counted as zero, 7 of the 10 worst plants would be healthy ones
```

## How it works

```mermaid
flowchart LR
    A[kWh per day, blank if missing] --> B[Divide by plant size]
    B --> C[Compare with neighbours on the same day]
    C --> D[Compare with the plant's own good days]
    D --> E{4 low days in a row?}
    E -- yes --> F[Send a technician]
    E -- no --> G{Long gap or many missing days?}
    G -- yes --> H[Fix the data feed]
    G -- no --> I[Nothing to do]
```

- **Neighbours** cancel out the weather. A cloudy week is not a fault.
- **The plant's own good days** cancel out the roof. Facing the wrong way is not a fault.
- **A gap is skipped.** It never starts, extends or ends a run of low days, and it is never filled in.
- **Coverage is always shown** next to performance, so you can see how sure the answer is.

## Use it on your own data

You need Python 3.10 or later. There is nothing to install. Leave `kwh` empty when a reading is missing.

```csv
plant,region,size_kwp,date,kwh
Roof A,North,100,2026-01-01,412.5
Roof A,North,100,2026-01-02,
```

```bash
python3 -m gapfinder readings.csv
python3 -m unittest                  # 11 tests
```

The tests hide four faults in the fleet. The code finds all four, within three days of the right date, and reports no false ones.

## Where it came from

I collect readings for 75 real rooftop plants from several monitoring portals. Of 14,030 plant-days on record, 11,097 arrived automatically, and every missing one still shows as missing. The data in this repository is made up.

## Limits

- It needs at least four neighbours in a region to compare with.
- A plant that has been faulty for most of the period can start to look normal.
- It says that something is wrong, not what. That is still the technician's job.

## More from this series

I am the only engineer on a glass and solar manufacturer's AI and automation work. Their code is private, so I rebuilt the ideas that mattered most as small public projects, with AI coding agents and made-up data.

| Project | What it shows | Live |
| --- | --- | --- |
| [Glass cut planner](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/glass-cut-planner) | Cut an order with less waste | [Open](https://mohammed-ghanim-siddiqui.github.io/glass-cut-planner/) |
| [Gate ledger](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/gate-ledger) | Attendance on a broken network | [Open](https://mohammed-ghanim-siddiqui.github.io/gate-ledger/) |
| [WhatsApp sender guard](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/whatsapp-sender-guard) | Never message anyone twice | [Open](https://mohammed-ghanim-siddiqui.github.io/whatsapp-sender-guard/) |
| [Order intake AI](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/order-intake-ai) | Every value traced to its source | [Open](https://mohammed-ghanim-siddiqui.github.io/order-intake-ai/) |
| [Resume evidence match](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/resume-evidence-match) | Every score shows its proof | [Open](https://mohammed-ghanim-siddiqui.github.io/resume-evidence-match/) |
| [Lead audit desk](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/lead-audit-desk) | 60,000 leads, checked in seconds | [Open](https://mohammed-ghanim-siddiqui.github.io/lead-audit-desk/) |
| [Safe publish](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/safe-publish) | No half-finished releases | [Open](https://mohammed-ghanim-siddiqui.github.io/safe-publish/) |

[Mohammed Ghanim Siddiqui](https://github.com/MOHAMMED-GHANIM-SIDDIQUI), forward deployed AI engineer. [MIT licence](LICENSE).
