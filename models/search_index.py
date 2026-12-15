"""Build the local search index from the selected encoder and occupation data."""
import hashlib
from pathlib import Path

import pandas as pd

from models.semantic_model import NCOSemanticMatcher

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models/conversation_minilm"
CATALOG = ROOT / "data/nco_codes.csv"


def build_matcher():
    import torch
    from sentence_transformers import CrossEncoder
    torch.set_num_threads(min(torch.get_num_threads(), 6))
    digest = hashlib.sha256(b"title-space-description-v1")
    for path in [CATALOG, *sorted(MODEL.rglob("*"))]:
        if path.is_file():
            digest.update(str(path.relative_to(ROOT)).encode())
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
    cache = ROOT / "models/hybrid_cache" / digest.hexdigest()
    matcher = NCOSemanticMatcher(str(MODEL))
    matcher.load_model()
    if matcher.model is None:
        raise RuntimeError("Could not load the fine-tuned NCO model")
    if not matcher.load_index(str(cache)):
        jobs = {}
        for row in pd.read_csv(CATALOG).itertuples():
            code = str(row.nco_code)
            jobs[code] = dict(job_title=str(row.nco_title), description=str(row.nco_description))
        matcher.prepare_data(jobs)
        matcher.create_embeddings()
        if matcher.embeddings is None or matcher.index is None:
            raise RuntimeError("Failed to encode job catalog")
        matcher.save_index(str(cache))
    matcher.prepare_keywords()
    matcher.reranker = CrossEncoder(str(ROOT / "models/ms-marco-reranker"),
                                    max_length=160, local_files_only=True)
    return matcher
