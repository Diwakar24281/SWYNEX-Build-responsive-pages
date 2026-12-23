# Task 01: Responsive service pages

Static, accessible service pages generated from synthetic practice data.

## Setup and run
Needs Python 3.8+. From this folder:

    python build.py                      # creates site/
    pip install playwright==1.63.0       # only for validation
    playwright install chromium
    python validate.py                   # creates evidence/ and validation-results.csv

Open `site/index.html` in a browser.

## Workflow (original to output)
`input/practice-data.csv` (unchanged copy) -> `build.py` validates every row -> `site/` (list page plus one page per service).
No values are edited, filled in or removed. Text is HTML-escaped.

## Inputs
24 records, 5 fields: service_id (text ID), name, duration_min (minutes), price (unit not given), available_slot (time).
`mock-input.json` holds the same 24 records and is kept for reference; the build uses the CSV.
The extra rows in T02 and T03 are synthetic test inputs, saved in `evidence/`.

## Assumptions and constraints
- service_id matches SERVICE-0000 format and is unique.
- name is not blank. Repeated names (Sample A, B, C) are separate services, told apart by ID.
- duration_min is a positive whole number; price is a non-negative number.
- available_slot is 24-hour HH:MM. Time zone and date are not given.
- One invalid row stops the whole build.

## Accessibility
Semantic headings and lists, page language, skip link, visible focus, light and dark colours.

## Limitations
- No booking, search or filtering.
- No screen reader or formal WCAG audit was done.
- Browser checks use Chromium only.
- A failed build leaves any earlier `site/` in place; old detail pages are not deleted when rows are removed.
