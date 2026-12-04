# RA Support System

A command-line tool for resident assistants to check noise, resident records,
warnings, and temporary key access.

## Group Members

- Sayhan Rahman (sayhan.rahman@mnsu.edu)
- Marco Jakovich (marco.jakovich@my.southcentral.edu)
- Kento Kunito


## Features

- **Noise warnings:** Enter a sound level in dB and its duration. When the
  configured threshold is triggered, enter the closest room; the warning is
  recorded with the comment `High noise levels`.
- **Resident records:** Look up residents and warning history, or add/update a
  resident.
- **Extended warnings:** Issue a warning to a known resident and save its
  comment for later review.
- **Temporary key access:** Verify the resident's exact name and tech ID against
  the resident file, then record a successful temporary-key grant in
  `AccessLog.txt`.

## Text data files

- `Residents.txt` uses one pipe-delimited row per resident:
  `name|tech_id`. A temporary key can be granted to any listed resident when
  the entered name (including capitalization) and tech ID match.
- `Warnings.txt` uses one row per warning:
  `recipient|warning_type|comment`. Existing warning totals were migrated into
  individual records, so they remain visible in resident history.
- `AccessLog.txt` records successful grants as
  `name|tech_id|timestamp|granted`.

The resident and warning files are read when the application starts. Changes
made through the menu are saved to the corresponding text file.

## Code map

- `main.py` owns the interactive menu and connects each option to its feature.
- `loop.py` checks noise level and duration against the alert thresholds.
- `add_dictionary.py` loads and updates resident records.
- `person_list.py` checks whether a resident is known.
- `check_key_access.py` verifies an exact resident name and tech ID.

## Archive

The `archive` folder contains unused experiments and earlier prototypes that
are no longer part of the running application.

## Run

Start the application from the project folder:

```bash
python main.py
```
