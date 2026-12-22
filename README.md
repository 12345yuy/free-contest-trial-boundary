# free-contest-trial-boundary

A small shell-only guard for a time-boxed, free-only contest trial run by an
agent fleet. It checks every candidate entry against boundaries set up front,
and encodes the reporting rule for the trial period.

Pure functions only. No contest entries are placed, no accounts, no real data.

## Where the idea comes from

A one-week trial of entering forecasting contests with an agent fleet. The
owner set hard boundaries before the first entry: free fields only, no entry
fee, no required social posts, no recruiting other people. Reporting was
also fixed in advance: speak up separately only if money is actually made,
otherwise stay silent until the review date, where one summary decides keep
or drop. This shell turns those boundaries into verdicts so an entry that
crosses a line is blocked mechanically, not by memory.

## Design notes

`evaluate_entry` classifies one entry, rules in order:

1. `entry_fee > 0` -> `blocked_paid_entry`
2. `requires_social_post` -> `blocked_social_post`
3. `requires_recruiting` -> `blocked_recruiting`
4. Date outside `[start_date, review_date]` -> `outside_trial_window`
5. Otherwise -> `allowed_free`

`summarize_trial` aggregates counts and adds two trial-level rules:

- Reporting: `report_now` only when profit is positive, otherwise
  `silent_until_review`.
- Review: before the review date the trial is `in_trial` /
  `keep_running`; on or after it, `decision_due` with `keep_candidate`
  (profit > 0) or `drop_candidate`.

The CLI exits 2 when any entry is blocked, else 0.

## Usage

```bash
python3 src/cli.py trial.json
```

`trial.json` (invented example values only):

```json
{
  "entries": [
    {"name": "example-free-field", "entry_fee": 0,
     "requires_social_post": false, "requires_recruiting": false,
     "date": "2026-01-03"}
  ],
  "trial": {"start_date": "2026-01-01", "review_date": "2026-01-08"},
  "today": "2026-01-03",
  "profit": 0
}
```

## Tests

```bash
python3 -m unittest discover -s test
```

## License

MIT. See `LICENSE`.
