import os
import subprocess

def clone_repo(repo_url):
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    path = f"repos/{repo_name}"

    if not os.path.exists("repos"):
        os.makedirs("repos")

    if not os.path.exists(path):
        subprocess.run(["git", "clone", repo_url, path])

    return path