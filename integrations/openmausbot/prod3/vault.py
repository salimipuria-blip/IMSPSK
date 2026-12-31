#!/usr/bin/env python3
"""Encrypt-at-rest vault for provider/MCP settings (OpenMausBot plaintext mitigation).

Construction (stdlib only): scrypt KDF -> separate enc/mac subkeys (HMAC labels),
SHAKE256(key,nonce) keystream XOR, encrypt-then-MAC HMAC-SHA256 over header+nonce+ct.
File mode 0600 enforced. Passphrase comes from env VAULT_PASSPHRASE, never argv/log.
This is a drop-in prototype; upstream integration still needs its own change.
"""
import hashlib, hmac, json, os, sys

MAGIC = b"IMSPSK-VAULT-1"

def _keys(passphrase: str, salt: bytes):
    master = hashlib.scrypt(passphrase.encode(), salt=salt, n=2**15, r=8, p=1, dklen=64, maxmem=128*1024*1024)
    return (hmac.new(master, b"enc", hashlib.sha256).digest(),
            hmac.new(master, b"mac", hashlib.sha256).digest())

def _xor(data: bytes, key: bytes, nonce: bytes) -> bytes:
    stream = hashlib.shake_256(key + nonce).digest(len(data))
    return bytes(a ^ b for a, b in zip(data, stream))

def encrypt(plaintext: bytes, passphrase: str) -> bytes:
    if len(passphrase) < 12: raise ValueError("passphrase too short")
    salt, nonce = os.urandom(16), os.urandom(16)
    enc, mac = _keys(passphrase, salt)
    ct = _xor(plaintext, enc, nonce)
    header = MAGIC + salt + nonce
    tag = hmac.new(mac, header + ct, hashlib.sha256).digest()
    return header + tag + ct

def decrypt(blob: bytes, passphrase: str) -> bytes:
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 64: raise ValueError("bad vault file")
    salt = blob[len(MAGIC):len(MAGIC)+16]; nonce = blob[len(MAGIC)+16:len(MAGIC)+32]
    tag = blob[len(MAGIC)+32:len(MAGIC)+64]; ct = blob[len(MAGIC)+64:]
    enc, mac = _keys(passphrase, salt)
    expect = hmac.new(mac, blob[:len(MAGIC)+32] + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expect): raise ValueError("authentication failed")
    return _xor(ct, enc, nonce)

def write_vault(path, obj, passphrase):
    blob = encrypt(json.dumps(obj).encode(), passphrase)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try: os.write(fd, blob)
    finally: os.close(fd)
    os.chmod(path, 0o600)

def read_vault(path, passphrase):
    if os.stat(path).st_mode & 0o077: raise PermissionError("vault file must be 0600")
    return json.loads(decrypt(open(path, "rb").read(), passphrase))

if __name__ == "__main__":
    pw = os.environ.get("VAULT_PASSPHRASE", "")
    if len(sys.argv) != 3 or sys.argv[1] not in ("check",): raise SystemExit("usage: vault.py check FILE")
    read_vault(sys.argv[2], pw); print("vault ok")
