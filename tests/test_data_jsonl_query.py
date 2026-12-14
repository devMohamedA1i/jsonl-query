import json

from data_jsonl_query import aggregate, stream_query
from data_jsonl_query.cli import main

LINES = [
    json.dumps({"name": "ada", "age": 36, "city": "oslo", "amount": 10}),
    json.dumps({"name": "bo", "age": 17, "city": "oslo", "amount": 99}),
    json.dumps({"name": "cy", "age": 41, "city": "bergen", "amount": 30}),
]


def test_filter_and_project():
    rows = list(stream_query(LINES, clauses=["age>=18"], select=["name", "city"]))
    assert rows == [{"name": "ada", "city": "oslo"}, {"name": "cy", "city": "bergen"}]


def test_aggregate_groups():
    rows = stream_query(LINES, clauses=["age>=18"])
    groups = aggregate(rows, "city", ["count", "sum:amount", "avg:amount"])
    assert groups["oslo"]["sum_amount"] == 10
    assert groups["bergen"]["avg_amount"] == 30.0


def test_cli(tmp_path, capsys):
    data = tmp_path / "d.jsonl"
    data.write_text("\n".join(LINES))
    assert main([str(data), "--where", "age>=18", "--group-by", "city", "--agg", "sum:amount"]) == 0
    assert '"oslo"' in capsys.readouterr().out
