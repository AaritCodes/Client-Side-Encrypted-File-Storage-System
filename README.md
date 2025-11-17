# 🔐 Client-Side Encrypted File Storage System

A simple and secure file-storage system that ensures **complete privacy** by encrypting all files **on the client side** before uploading.  
The server stores **only encrypted blobs**, with *zero knowledge* of the plaintext or the keys.  
Even if the server is breached, user data remains fully protected.

---

## 🚀 Features

- 🔒 **Client-Side Encryption (AES-256-GCM)**  
  Files are encrypted locally before upload. The server never sees plaintext.

- 🔑 **Password-Based Key Derivation (PBKDF2)**  
  Secure key generation using random salt + high iteration count.

- 🛡 **Zero-Knowledge Server**  
  Only ciphertext + metadata stored. No passwords, no keys, no decryption ability.

- 🌐 **REST API Backend (Flask)**  
  Endpoints for upload, download, and file listing.

- 📁 **Supports Any File Type**  
  `.txt`, `.pdf`, `.jpg`, `.zip`, `.mp4`, anything.

- 🧪 **Integrity Protection**  
  AES-GCM authentication tag ensures tamper detection.

---

## 🗂️ Project Structure

```bash
📁 File Encryption System
│
├── 🐍 client.py          # Handles encryption/decryption + upload/download
├── 🐍 server.py          # Flask API server storing encrypted blobs
├── 📄 metadata.json      # Maps file IDs to original filenames (no keys stored)
├── 📄 Sample.txt         # Example plaintext file
│
└── 📁 storage/           # Encrypted files saved by the server
