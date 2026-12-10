import os
from dotenv import load_dotenv
from huggingface_hub import HfApi

load_dotenv()
api = HfApi(token=os.environ["HF_TOKEN"])
REPO = "shiva47kr/glownest-tickets"

# 1. Root ki .py files aur rejected.txt hatao
api.delete_files(
    repo_id=REPO, repo_type="dataset",
    delete_patterns=["*.py", "rejected.txt"],
    commit_message="remove code files, dataset only",
)

# 2. v0.2 tag ko naye (saaf) commit pe le jao
api.delete_tag(REPO, repo_type="dataset", tag="v0.2")
api.create_tag(REPO, repo_type="dataset", tag="v0.2",
               tag_message="bitext split + adverse synthetic (judged) + pq raw")
print("✅ done")