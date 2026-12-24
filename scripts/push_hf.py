"""Copy the dataset to Hugging Face. Needs the HF_TOKEN environment variable."""
import os
import shutil
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

from common import ROOT

REPO = os.environ.get("HF_REPO", "pronoslab/football-predictions")
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    for d in ("data", "docs", "assets", "scripts"):
        shutil.copytree(ROOT / d, out / d, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("LICENSE", "LICENSE-CODE"):
        shutil.copy(ROOT / f, out / f)
    shutil.copy(ROOT / "HUGGINGFACE.md", out / "README.md")
    api = HfApi(token=os.environ["HF_TOKEN"])
    api.create_repo(REPO, repo_type="dataset", exist_ok=True)
    api.upload_folder(repo_id=REPO, repo_type="dataset", folder_path=str(out), commit_message="Data update")
