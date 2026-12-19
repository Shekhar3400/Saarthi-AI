"""Fetch and verify the two Windows dependencies."""
from pathlib import Path
import os, hashlib, urllib.request, zipfile, shutil
os.chdir(Path(__file__).resolve().parent)

def fetch(url, name, sha):
    target = Path(name)
    if not target.exists():
        print("Downloading", name)
        urllib.request.urlretrieve(url, name + ".part")
        target = Path(name + ".part")
    digest = hashlib.sha256()
    with target.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != sha:
        raise ValueError("Checksum mismatch: " + str(target))
    if target.name != name:
        target.rename(name)

if __name__ == "__main__":
    fetch("https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf", "model.gguf",
          "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db")
    fetch("https://github.com/ggml-org/llama.cpp/releases/download/b13494/llama-b13494-bin-win-cpu-x64.zip", "llama.zip",
          "60d3182c9ef369847771545e47a28904823e3309ca5c36044f1ab503c00acf9f")
    with zipfile.ZipFile("llama.zip") as archive:
        archive.extractall("runtime")
    print("Ready. Open Start Saarthi.cmd")
