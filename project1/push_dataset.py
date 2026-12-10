import os
from dotenv import load_dotenv
from huggingface_hub import HfApi

load_dotenv()
api = HfApi(token=os.environ["HF_TOKEN"])
user = api.whoami()["name"]
REPO = f"{user}/glownest-tickets"
VERSION = os.environ["VERSION"]                  # jaise v0.2
MSG = os.environ["MSG"]                          # is version mein kya badla

api.create_repo(REPO, repo_type="dataset", private=True, exist_ok=True)

# Ek hi commit mein: data + code + card
api.upload_folder(
    repo_id=REPO, repo_type="dataset",
    folder_path="project1", path_in_repo="",
    allow_patterns=["data/*", "README.md"],     # sirf data folder + card
    ignore_patterns=["*.csv"],                  # bitext_full.csv, audit_sheet.csv nahi
    commit_message=f"{VERSION}: {MSG}",
)

api.create_tag(REPO, repo_type="dataset", tag=VERSION, tag_message=MSG)
print(f"✅ https://huggingface.co/datasets/{REPO}/tree/{VERSION}")