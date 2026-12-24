"""Fetch only the public retrieval models during an opt-in cloud image build."""

from pathlib import Path
import shutil

from huggingface_hub import HfApi, hf_hub_download
from sentence_transformers import SentenceTransformer, CrossEncoder
from rag.vector_store import MODEL_NAME
from rag.retriever import RERANKER_MODEL_NAME


def main():
    # Download weights and the tokenizer/configuration exactly as runtime uses them.
    # Release each model before loading the next one.
    embedding = SentenceTransformer(MODEL_NAME, device="cpu")
    del embedding
    reranker = CrossEncoder(RERANKER_MODEL_NAME, device="cpu")
    del reranker

    # Preserve upstream model cards and any distributed license/notice files.
    notices = Path("/app/model-notices")
    api = HfApi()
    for model_id in (MODEL_NAME, RERANKER_MODEL_NAME):
        target = notices / model_id.replace("/", "--")
        target.mkdir(parents=True, exist_ok=True)
        for name in api.list_repo_files(model_id, token=False):
            if "/" not in name and (
                name.lower() == "readme.md"
                or name.lower().startswith(("license", "notice", "copyright"))
            ):
                downloaded = hf_hub_download(model_id, filename=name, token=False)
                shutil.copyfile(downloaded, target / name)


if __name__ == "__main__":
    main()
