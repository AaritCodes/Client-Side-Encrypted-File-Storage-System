# client.py
import requests
import os
import json
import getpass
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes

SERVER = "http://127.0.0.1:5000"  # change to server IP when deploying

# --- crypto params
PBKDF2_ITER = 200_000
KEY_LEN = 32  # 256-bit AES
SALT_LEN = 16
NONCE_LEN = 12  # recommended for GCM
TAG_LEN = 16

def derive_key(password: str, salt: bytes) -> bytes:
    return PBKDF2(password, salt, dkLen=KEY_LEN, count=PBKDF2_ITER)

def encrypt_file(filepath: str, password: str):
    data = open(filepath, "rb").read()
    salt = get_random_bytes(SALT_LEN)
    key = derive_key(password, salt)
    nonce = get_random_bytes(NONCE_LEN)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    # store: salt + nonce + tag + ciphertext
    blob = salt + nonce + tag + ciphertext
    return blob, {
        "salt_len": SALT_LEN,
        "nonce_len": NONCE_LEN,
        "tag_len": TAG_LEN
    }

def decrypt_blob(blob: bytes, password: str, meta: dict):
    sl = meta.get("salt_len", 16)
    nl = meta.get("nonce_len", 12)
    tl = meta.get("tag_len", 16)
    salt = blob[:sl]
    nonce = blob[sl:sl+nl]
    tag = blob[sl+nl:sl+nl+tl]
    ciphertext = blob[sl+nl+tl:]
    key = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    return plaintext

# -------------------------
# CLI helpers
# -------------------------
def upload_file(path):
    if not os.path.exists(path):
        print("file not found")
        return
    password = getpass.getpass("Enter encryption password: ")
    blob, meta = encrypt_file(path, password)
    files = {"file": ("blob.bin", blob)}
    data = {"filename": os.path.basename(path), "meta": json.dumps(meta)}
    r = requests.post(SERVER + "/upload", files=files, data=data)
    print("Server response:", r.status_code, r.text)

def list_files():
    r = requests.get(SERVER + "/list")
    print(r.json())

def download_file(file_id, out_path):
    password = getpass.getpass("Enter decryption password: ")
    r = requests.get(SERVER + "/download/" + file_id)
    if r.status_code != 200:
        print("Error:", r.status_code)
        print(r.text)
        return
    blob = r.content
    # For simplicity we saved meta inside metadata.json on server; client does not fetch meta separately here.
    # If you want to fetch meta, extend server /list or /meta endpoint. For now assume standard meta used.
    meta = {"salt_len":16,"nonce_len":12,"tag_len":16}
    try:
        plaintext = decrypt_blob(blob, password, meta)
    except Exception as e:
        print("Decryption failed:", e)
        return
    with open(out_path, "wb") as f:
        f.write(plaintext)
    print("Saved decrypted file to", out_path)

# -------------------------
# Simple CLI
# -------------------------
def print_help():
    print("Usage:")
    print(" python client.py upload <path>")
    print(" python client.py list")
    print(" python client.py download <file_id> <out_path>")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print_help()
        sys.exit(0)
    cmd = sys.argv[1]
    if cmd == "upload" and len(sys.argv) == 3:
        upload_file(sys.argv[2])
    elif cmd == "list":
        list_files()
    elif cmd == "download" and len(sys.argv) == 4:
        download_file(sys.argv[2], sys.argv[3])
    else:
        print_help()
