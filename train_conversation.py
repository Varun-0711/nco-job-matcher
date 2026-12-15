"""Fine-tune MiniLM's final transformer layer with synthetic first-person work descriptions."""
import csv
import random
import re
from pathlib import Path

import pandas as pd
import torch
import torch.nn.functional as F
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "models/conversation_minilm"


def make_examples():
    records = {}
    for row in pd.read_csv(ROOT / "data/nco_codes.csv").itertuples():
        records[str(row.nco_code)] = (str(row.nco_title), str(row.nco_description))
    examples = []
    for code, (title, desc) in records.items():
        duties = re.findall(r"\bThey (\w+[^.!?]{15,})", desc)
        if not duties:
            continue
        task = duties[0].split(", and ")[0].split(";")[0].strip()
        if len(task.split()) < 4:
            continue
        prefix = random.choice(["I", "At work I", "Most days I", "For a living I", "In my job I"])
        query = f"{prefix} {task}."
        # Use a different sentence for the target to avoid learning verbatim copying.
        doc = title + ". " + desc.split(". ")[0]
        examples.append((code, query, doc))
    return examples


def train():
    random.seed(42)
    torch.manual_seed(42)
    torch.set_num_threads(min(6, torch.get_num_threads()))
    pairs = make_examples()
    random.shuffle(pairs)
    with open(ROOT / "data/realistic_jobs.csv", encoding="utf-8-sig") as f:
        held = {r["query"].casefold().rstrip(".") for r in csv.DictReader(f)}
    assert not any(q.casefold().rstrip(".") in held for _, q, _ in pairs)
    with open(ROOT / "data/conversation_train.csv", "w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["nco_code", "query", "target"])
        writer.writerows(pairs)
    print("Training pairs", len(pairs), flush=True)
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", local_files_only=True)
    model.requires_grad_(False)
    layer = model[0].auto_model.encoder.layer[-1]
    layer.requires_grad_(True)
    optimizer = torch.optim.AdamW(layer.parameters(), lr=2e-5)
    model.train()
    model.max_seq_length = 48
    for start in range(0, len(pairs)-1, 32):
        batch = pairs[start:start+32]
        _, queries, docs = zip(*batch)
        features = model.tokenize(list(queries) + list(docs))
        features = {k: v.to(model.device) for k, v in features.items()}
        vectors = F.normalize(model(features)["sentence_embedding"], dim=1)
        q, d = vectors.chunk(2)
        loss = F.cross_entropy(20 * q @ d.T, torch.arange(len(batch), device=model.device))
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(layer.parameters(), 1.)
        optimizer.step()
        if start % 320 == 0:
            print(start, loss.item(), flush=True)
    model.max_seq_length = 256
    model.save(str(OUT), create_model_card=False)


if __name__ == "__main__":
    train()
