# data-jsonl-query

Streaming filter/project/aggregate CLI for large NDJSON files with constant memory — input is consumed line by line, never loaded whole. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

NDJSON exports outgrow RAM, but most queries touch a few fields. This tool streams records, applies `field op value` clauses, optionally projects fields, and aggregates per group with only group state in memory.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Filter adults and project names:

```bash
data-jsonl-query big.jsonl --where age>=18 --select name,city
```

3. Aggregate spend by city:

```bash
data-jsonl-query big.jsonl --where age>=18 --group-by city --agg sum:amount --agg count
```

## Architecture

Clauses support `==`, `!=`, `>`, `>=`, `<`, `<=`, and `contains` with int/float/bool/string coercion. Aggregations are `count`, `sum:field`, `avg:field`, `min:field`, `max:field`; memory grows with distinct groups, not rows.

## Usage

```python
from data_jsonl_query import stream_query

rows = stream_query(lines, clauses=["age>=18"])
print(list(rows))
```

CLI flags: positional `input` (or `-`), repeated `--where`, `--select`, `--group-by`, repeated `--agg`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
