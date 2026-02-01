import os
import json
import base64
import secrets
import hashlib
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import qrcode

# =========================
# CONFIGURAÇÃO DO PROTOCOLO
# =========================
PROTOCOL = b"SYRA-2027-v6.0-MFA-REAL"
BASE_DIR = "SYRA_2027_SECURE"

DIR_A   = os.path.join(BASE_DIR, "PARTE_A")
DIR_B   = os.path.join(BASE_DIR, "PARTE_B")
DIR_ENC = os.path.join(BASE_DIR, "ENC")
DIR_QR  = os.path.join(BASE_DIR, "QR")
DIR_DEC = os.path.join(BASE_DIR, "DEC")

for d in [DIR_A, DIR_B, DIR_ENC, DIR_QR, DIR_DEC]:
    os.makedirs(d, exist_ok=True)

# =========================
# FUNÇÕES CRIPTOGRÁFICAS
# =========================
def derive_knowledge_key(password: bytes, salt: bytes) -> bytes:
    """FATOR 1: O que você SABE (Senha -> K1)"""
    kdf = Scrypt(
        salt=salt,
        length=32,
        n=2**16, # Custo de memória
        r=8,
        p=1
    )
    return kdf.derive(password)

def combine_factors(k_knowledge: bytes, k_possession: bytes) -> bytes:
    """Combina os dois fatores independentes para criar a chave mestra."""
    # Context Binding com o nome do protocolo evita ataques de reutilização
    return hashlib.sha3_256(k_knowledge + k_possession + PROTOCOL).digest()

def split_possession_key(key: bytes):
    """Divide o FATOR 2 em duas partes físicas."""
    part_b = secrets.token_bytes(32)
    part_a = bytes(a ^ b for a, b in zip(key, part_b))
    return part_a, part_b

def rebuild_possession_key(part_a: bytes, part_b: bytes):
    """Reconstroi o FATOR 2."""
    return bytes(a ^ b for a, b in zip(part_a, part_b))

# =========================
# ENCRIPTAÇÃO
# =========================
def encrypt():
    print(f"\n🔐 PROTOCOLO {PROTOCOL.decode()}")
    print("🛡️  MFA VERDADEIRO: Fatores Independentes\n")

    password = input("🧠 Frase-chave Syra (Conhecimento): ").encode()
    secret   = input("📜 Token / Segredo (Dado sensível): ").encode()

    # 1. Preparação de Salts e Nonces
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(12)

    # 2. Geração dos Fatores (CORREÇÃO CRÍTICA AQUI)
    
    # Fator 1: Derivado da Senha
    k1_knowledge = derive_knowledge_key(password, salt)

    # Fator 2: Gerado aleatoriamente pelo sistema (Independente da senha)
    k2_possession = secrets.token_bytes(32) 

    # 3. Combinação
    final_key = combine_factors(k1_knowledge, k2_possession)

    # 4. Encriptação
    aes = AESGCM(final_key)
    ciphertext = aes.encrypt(nonce, secret, None)
    
    # ID baseada no hash do conteúdo criptografado
    token_id = hashlib.sha256(ciphertext).hexdigest()[:16]

    # 5. Dividir e Salvar APENAS o Fator 2 (Posse)
    part_a, part_b = split_possession_key(k2_possession)

    open(f"{DIR_A}/{token_id}.key", "wb").write(part_a)
    open(f"{DIR_B}/{token_id}.key", "wb").write(part_b)

    # QR codes das partes físicas
    qrcode.make(base64.b64encode(part_a).decode()).save(f"{DIR_QR}/{token_id}_A.png")
    qrcode.make(base64.b64encode(part_b).decode()).save(f"{DIR_QR}/{token_id}_B.png")

    # JSON Público (Metadados + Cripto)
    data = {
        "protocolo": PROTOCOL.decode(),
        "versao": "6.0",
        "token_id": token_id,
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode()
    }

    with open(f"{DIR_ENC}/{token_id}.json", "w") as f:
        json.dump(data, f, indent=2)

    print("\n✅ ENCRIPTAÇÃO BLINDADA (v6.0)")
    print(f"🆔 Token ID: {token_id}")
    print("⚠️  Segurança Matemática:")
    print("    - Se roubarem a Senha: Falha (Falta as chaves físicas)")
    print("    - Se roubarem Chaves A+B: Falha (Falta a entropia da senha)")
    print("    - Necessário ter TUDO para descriptografar.\n")

# =========================
# DESCRIPTAÇÃO
# =========================
def decrypt():
    print(f"\n🔓 DESCRIPTAÇÃO {PROTOCOL.decode()}")
    token_id = input("🆔 Token ID: ").strip()
    
    # Verifica existência dos arquivos antes de pedir senha
    path_a = f"{DIR_A}/{token_id}.key"
    path_b = f"{DIR_B}/{token_id}.key"
    
    if not (os.path.exists(path_a) and os.path.exists(path_b)):
        print("❌ ERRO CRÍTICO: Chaves físicas (A ou B) não encontradas.")
        print("   Sem o Fator 'Posse', a descriptografia é matematicamente impossível.")
        return

    password = input("🧠 Frase-chave Syra: ").encode()

    try:
        with open(f"{DIR_ENC}/{token_id}.json") as f:
            data = json.load(f)

        salt = base64.b64decode(data["salt"])
        nonce = base64.b64decode(data["nonce"])
        ciphertext = base64.b64decode(data["ciphertext"])

        # Carregar Fator Posse
        part_a = open(path_a, "rb").read()
        part_b = open(path_b, "rb").read()
        k2_possession = rebuild_possession_key(part_a, part_b)

        # Recriar Fator Conhecimento
        k1_knowledge = derive_knowledge_key(password, salt)

        # Combinar
        final_key = combine_factors(k1_knowledge, k2_possession)
        
        aes = AESGCM(final_key)
        plaintext = aes.decrypt(nonce, ciphertext, None)

        print("\n✅ SUCESSO! Fatores validados.")
        choice = input("Exibir na tela (1) ou Salvar em arquivo (2)? ")

        if choice == "1":
            print("\n--- INÍCIO DO SEGREDO ---")
            print(plaintext.decode())
            print("--- FIM DO SEGREDO ---\n")
        else:
            path = f"{DIR_DEC}/{token_id}.txt"
            open(path, "w").write(plaintext.decode())
            print(f"📁 Salvo em {path}")
            print("⚠️ ATENÇÃO: Apague este arquivo após o uso!")

    except Exception as e:
        print("\n❌ FALHA NA DESCRIPTAÇÃO")
        print("   Possíveis causas:")
        print("   1. Senha incorreta (K1 inválido)")
        print("   2. Chaves físicas corrompidas ou erradas (K2 inválido)")
        print(f"   Erro técnico: {e}")

# =========================
# MENU
# =========================
if __name__ == "__main__":
    print(f"\n=== {PROTOCOL.decode()} ===")
    print("1️⃣ Criptografar (Criar novo cofre)")
    print("2️⃣ Descriptografar (Abrir cofre)")
    op = input("> ")

    if op == "1":
        encrypt()
    elif op == "2":
        decrypt()
    else:
        print("Opção inválida.")