<a href="https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/"><picture><source media="(prefers-color-scheme: dark)" srcset="images/header-dark.svg"><img src="images/header-light.svg" width="100%" alt="Solar Gap Finder. Separates real plant faults from missing readings."></picture></a>

Analyses daily readings from rooftop solar plants and separates real faults from missing data. The live page shows how the ranking changes when missing readings are counted as zero.

**[Live demo](https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/)** &nbsp; [![Tests](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/solar-gap-finder/actions/workflows/tests.yml/badge.svg)](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/solar-gap-finder/actions/workflows/tests.yml)

<a href="https://mohammed-ghanim-siddiqui.github.io/solar-gap-finder/"><picture><source media="(prefers-color-scheme: dark)" srcset="images/demo-dark.webp"><img src="images/demo.webp" width="100%" alt="A heat map of 75 plants. When gaps are counted as zero, healthy plants move to the top of the list"></picture></a>

## Background

Monitoring portals often miss readings. If a missing day is stored as 0 kWh, a healthy plant with a poor internet connection can look worse than a plant with a failed inverter. In the sample data used here, **7 of the 10 lowest plants would actually be healthy**.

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

- **Nearby plants.** Each plant is compared with others in its region on the same day, which removes the effect of weather.
- **Its own history.** Each plant is also compared with its better days, which removes the effect of roof direction and shading.
- **Missing days.** Gaps are skipped. They do not start, extend or end a run of low days, and they are not filled in.
- **Coverage.** The share of days with readings is shown next to the performance figure.

## Using your own data

Requires Python 3.10 or later, with no other packages. Leave `kwh` empty when a reading is missing.

```csv
plant,region,size_kwp,date,kwh
Roof A,North,100,2026-01-01,412.5
Roof A,North,100,2026-01-02,
```

```bash
python3 -m gapfinder readings.csv
python3 -m unittest                  # 11 tests
```

The tests place four faults in the sample data. All four are found within three days of the correct date, with no false positives.

## Related work

For Birkan I collect readings from 75 rooftop plants across several monitoring portals. Up to August 2026, 11,097 of the 14,030 daily records had been collected automatically, and missing readings are shown as missing. The data in this repository is generated.

## Limitations

- At least four plants per region are needed for the comparison.
- A plant that has been faulty for most of the period may appear normal.
- The tool reports that there is a problem but does not identify the cause.

## Other projects

I am the only engineer on the Birkan Engineering project, for a glass and solar manufacturer. The company's code is private, so I have rebuilt some of the main ideas as small public projects with sample data. They were developed with AI coding agents.

| Project | Description | Demo |
| --- | --- | --- |
| [Glass Cut Planner](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/glass-cut-planner) | Cutting plans for glass orders | [Open](https://mohammed-ghanim-siddiqui.github.io/glass-cut-planner/) |
| [Gate Ledger](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/gate-ledger) | Offline attendance tracking | [Open](https://mohammed-ghanim-siddiqui.github.io/gate-ledger/) |
| [WhatsApp Sender Guard](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/whatsapp-sender-guard) | Prevents duplicate messages | [Open](https://mohammed-ghanim-siddiqui.github.io/whatsapp-sender-guard/) |
| [Order Intake AI](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/order-intake-ai) | Order extraction with source checking | [Open](https://mohammed-ghanim-siddiqui.github.io/order-intake-ai/) |
| [Resume Evidence Match](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/resume-evidence-match) | Resume matching with evidence | [Open](https://mohammed-ghanim-siddiqui.github.io/resume-evidence-match/) |
| [Lead Audit Desk](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/lead-audit-desk) | Follow-up audit for sales leads | [Open](https://mohammed-ghanim-siddiqui.github.io/lead-audit-desk/) |
| [Safe Publish](https://github.com/MOHAMMED-GHANIM-SIDDIQUI/safe-publish) | Website publishing with rollback | [Open](https://mohammed-ghanim-siddiqui.github.io/safe-publish/) |

[Mohammed Ghanim Siddiqui](https://github.com/MOHAMMED-GHANIM-SIDDIQUI) | [Portfolio](https://mohammed-ghanim-siddiqui.github.io/) | [MIT licence](LICENSE)
