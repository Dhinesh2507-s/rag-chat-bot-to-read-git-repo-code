import os

ALLOWED_EXT = [".py", ".js", ".ts", ".md", ".json"]

def read_repo_files(repo_path):
    data = []

    for root, _, files in os.walk(repo_path):
        for file in files:
            if any(file.endswith(ext) for ext in ALLOWED_EXT):
                full_path = os.path.join(root, file)

                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    data.append({
                        "file": full_path,
                        "content": content
                    })
                except:
                    continue

    return data