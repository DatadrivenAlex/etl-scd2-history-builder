# ETL SCD2 History Builder

Turn out-of-order dimension snapshots into validated, non-overlapping SCD Type 2 history.

## Run locally

Python 3.11+, standard library only. No accounts, model downloads, or network calls.

```sh
python lab.py examples/input.json
python -m unittest discover -v
```

The example uses synthetic inputs; see [input](examples/input.json) and [expected output](examples/expected.json).

## How it works

Each observation includes `key`, an ISO date `day`, and `state` (a JSON object, or null for deletion). Sort by key and day, reject conflicting same-day snapshots and close the previous range when state changes. Identical successive snapshots do not create another row. Output ranges use inclusive `from` and exclusive `until`; null `until` is open-ended.

## Scope

Day-level full snapshots, not partial patches or upstream database CDC. The history is built in memory from the provided observations only.
