"""Fetch pinned ONNX weights and the GPT-2 decoding vocabulary."""
from pathlib import Path
import hashlib
import shutil
import urllib.request

BASE = 'https://huggingface.co/Xenova/vit-gpt2-image-captioning/resolve/077550ae0729f9af280c9d885ea9b0380fc8e815/'
FILES = {
    'onnx/encoder_model_quantized.onnx':'6f6e2e27c11303cf533682184543333e7ecb930a734197a0272a1e408aba2766',
    'onnx/decoder_model_quantized.onnx':'4cd3a527b1acd9893dec2ef8f02b5e759c0365e365976a2f44313c6095a8a256',
    'vocab.json':'3ba3c3109ff33976c4bd966589c11ee14fcaa1f4c9e5e154c2ed7f99d80709e7'
}
folder = Path(__file__).resolve().parent/'model'

def digest(file):
    with file.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()

if __name__=='__main__':
    folder.mkdir(exist_ok=True)
    for path,checksum in FILES.items():
        target = folder/Path(path).name
        if target.exists() and digest(target)==checksum:
            print('Verified',target.name)
            continue
        print('Downloading',target.name,flush=True)
        partial=target.with_suffix(target.suffix+'.part')
        with urllib.request.urlopen(BASE+path,timeout=120) as response, partial.open('wb') as dest:
            shutil.copyfileobj(response,dest)
        if digest(partial)!=checksum:
            raise ValueError('Incomplete or unexpected file: '+target.name)
        partial.replace(target)
