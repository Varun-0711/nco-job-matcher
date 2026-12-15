"""Run from the repository root with python evaluate_search.py."""
import csv
import json
import time
from pathlib import Path

from models.search_index import build_matcher


def evaluate():
    with Path("data/realistic_jobs.csv").open(encoding="utf-8-sig") as f:
        cases = list(csv.DictReader(f))
    queries = [case["query"] for case in cases]
    training = json.loads(Path("training_data.json").read_text(encoding="utf-8"))
    seen = {item["query"].strip().casefold() for item in training}
    with open("data/conversation_train.csv", encoding="utf8") as f:
        seen.update(row["query"].strip().casefold().rstrip(".") for row in csv.DictReader(f))
    assert not any(q.strip().casefold().rstrip(".") in seen for q in queries), "Training overlap"
    matcher = build_matcher()
    codes = {job["nco_code"] for job in matcher.job_data}
    assert all(case["correct_nco_code"] in codes for case in cases)
    with open("data/realistic_results.csv", encoding="utf8") as f:
        previous = list(csv.DictReader(f))
    assert [(x["query"], x["correct_nco_code"]) for x in previous] == [
        (x["query"], x["correct_nco_code"]) for x in cases]
    candidates = matcher.search_batch(queries, top_k=20, rerank=False)
    start = time.perf_counter()
    final = matcher.rerank(queries, candidates)
    print("Rerank seconds per query (batch)", (time.perf_counter() - start) / len(queries))
    methods = {
        "previous": [[{"nco_code": code} for code in row["hybrid_codes"].split()] for row in previous],
        "conversation": [jobs[:5] for jobs in candidates],
        "reranked": final,
    }
    for name, results in methods.items():
        for case, matches in zip(cases, results):
            predictions = [job["nco_code"] for job in matches]
            gold = case["correct_nco_code"]
            case[name + "_codes"] = " ".join(predictions)
            case[name + "_rank"] = predictions.index(gold) + 1 if gold in predictions else 0
        for k in (1, 5):
            hits = sum(0 < c[name + "_rank"] <= k for c in cases)
            print(f"{name} top {k} = {hits}/{len(cases)} ({hits/len(cases):.1%})")
    with open("data/conversation_results.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cases[0])
        writer.writeheader()
        writer.writerows(cases)


if __name__ == "__main__":
    evaluate()
