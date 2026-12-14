"""Streaming NDJSON filter/project/aggregate with constant memory."""

from __future__ import annotations

import json
import operator
import re

OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}
CLAUSE_RE = re.compile(r"^\s*([\w.]+)\s*(==|!=|>=|<=|>|<|contains)\s*(.*?)\s*$")


def parse_value(raw):
    raw = str(raw).strip()
    if raw in {"true", "false"}:
        return raw == "true"
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        return raw.strip("\"'")


def parse_clause(text):
    match = CLAUSE_RE.match(str(text))
    if not match:
        raise ValueError(f"invalid clause: {text}")
    field, op, raw = match.groups()
    return field, op, parse_value(raw)


def matches(record, clauses):
    for field, op, expected in clauses:
        actual = record.get(field)
        if op == "contains":
            if str(expected) not in str(actual):
                return False
        elif actual is None:
            return False
        else:
            try:
                if not OPS[op](actual, expected):
                    return False
            except TypeError:
                if not OPS[op](str(actual), str(expected)):
                    return False
    return True


def iter_records(lines):
    for line in lines:
        stripped = line.strip()
        if stripped:
            yield json.loads(stripped)


def stream_query(lines, clauses=(), select=None):
    parsed = [parse_clause(c) if isinstance(c, str) else c for c in clauses or ()]
    for record in iter_records(lines):
        if not matches(record, parsed):
            continue
        if select:
            yield {k: record.get(k) for k in select}
        else:
            yield record


def aggregate(records, group_field, aggregations):
    """aggregations: ['count', 'sum:amount', 'avg:amount', 'min:ts', 'max:ts']"""
    groups = {}
    for record in records or []:
        group = str(record.get(group_field, "")) if group_field else ""
        entry = groups.setdefault(group, {"count": 0})
        entry["count"] += 1
        for spec in aggregations or []:
            if spec == "count":
                continue
            kind, _, field = spec.partition(":")
            value = record.get(field)
            key = f"{kind}_{field}"
            if kind == "sum" and isinstance(value, (int, float)):
                entry[key] = entry.get(key, 0) + value
            elif kind == "avg" and isinstance(value, (int, float)):
                entry[key] = entry.get(key, 0) + value
                entry[f"_n_{field}"] = entry.get(f"_n_{field}", 0) + 1
            elif kind == "min" and isinstance(value, (int, float)):
                entry[key] = value if key not in entry else min(entry[key], value)
            elif kind == "max" and isinstance(value, (int, float)):
                entry[key] = value if key not in entry else max(entry[key], value)
    for entry in groups.values():
        for key in list(entry):
            if key.startswith("_n_"):
                field = key[3:]
                total = entry.pop(f"avg_{field}", 0)
                count = entry.pop(key)
                entry[f"avg_{field}"] = round(total / count, 6) if count else None
    return groups
