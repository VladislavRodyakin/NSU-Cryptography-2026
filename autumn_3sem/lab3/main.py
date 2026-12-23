import hashlib
import hmac
import secrets
import struct
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


def ecbc_mac(key1: bytes, key2: bytes, message: bytes) -> bytes:
    """
    Реализация ECBC-MAC на базе блочного шифра AES-128 (CBC + финальное шифрование).
    key1 — ключ для режима CBC (16 байт)
    key2 — ключ для шифрования последнего блока (16 байт)
    """
    # 1. Дополняем сообщение до размера блока (16 байт)
    padded_message = pad(message, AES.block_size)

    # 2. Шифруем в режиме CBC с нулевым IV и ключом key1
    cipher_cbc = AES.new(key1, AES.MODE_CBC, iv=b'\x00' * 16)
    cbc_result = cipher_cbc.encrypt(padded_message)

    # 3. Берем последний блок и шифруем его вторым ключом key2 (ECBC)
    last_block = cbc_result[-AES.block_size:]
    cipher_ecb = AES.new(key2, AES.MODE_ECB)
    tag = cipher_ecb.encrypt(last_block)

    return tag


if __name__ == "__main__":
    # Два 128-битных ключа
    k1 = b'0123456789abcdef'
    k2 = b'fedcba9876543210'

    msg1 = b"Message for authentication"
    msg2 = b"Another secret message 123"

    mac1 = ecbc_mac(k1, k2, msg1)
    mac2 = ecbc_mac(k1, k2, msg2)

    print("Сообщение 1:", msg1.decode())
    print("ECBC-MAC 1 (hex):", mac1.hex(), f"(длина: {len(mac1)*8} бит)")
    print("Сообщение 2:", msg2.decode())
    print("ECBC-MAC 2 (hex):", mac2.hex())


# Формат пакета: [Версия (1 байт)] [IV (16 байт)] [Длина AAD (4 байта)] [AAD] [Шифротекст] [MAC (32 байта)]
VERSION = 1
IV_SIZE = AES.block_size
MAC_SIZE = 32  # SHA-256


def derive_keys(master_key: bytes) -> tuple[bytes, bytes]:
    """
    Разделение ключей (Key Separation) из одного мастер-ключа.
    Нельзя использовать один и тот же ключ для шифрования и HMAC.
    """
    enc_key = hmac.new(master_key, b"ENC_KEY_DERIVATION", hashlib.sha256).digest()
    mac_key = hmac.new(master_key, b"MAC_KEY_DERIVATION", hashlib.sha256).digest()
    return enc_key, mac_key


def compute_mac(mac_key: bytes, header: bytes, aad: bytes, ciphertext: bytes) -> bytes:
    """HMAC-SHA256 по заголовку, AAD и шифротексту."""
    h = hmac.new(mac_key, digestmod=hashlib.sha256)
    h.update(header)
    h.update(aad)
    h.update(ciphertext)
    return h.digest()


def encrypt_etm(master_key: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    """
    Аутентифицированное шифрование (Encrypt-then-MAC).
    :param master_key: секретный ключ (>= 32 байт)
    :param plaintext: открытый текст
    :param aad: ассоциированные данные (передаются открыто, но защищены MAC)
    :return: упакованный пакет (header + aad + ciphertext + mac)
    """
    enc_key, mac_key = derive_keys(master_key)
    iv = secrets.token_bytes(IV_SIZE)  # случайный IV для каждого сообщения

    # Шифруем
    cipher = AES.new(enc_key, AES.MODE_CBC, iv=iv)
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))

    # Формируем заголовок и считаем MAC
    header = struct.pack("!B16sI", VERSION, iv, len(aad))
    mac = compute_mac(mac_key, header, aad, ciphertext)

    # Итоговый пакет
    return header + aad + ciphertext + mac


def decrypt_etm(master_key: bytes, package: bytes) -> tuple[bytes, bytes]:
    """
    Проверка подлинности и расшифровка.
    Возвращает (plaintext, aad).
    """
    min_len = 1 + IV_SIZE + 4 + AES.block_size + MAC_SIZE
    if len(package) < min_len:
        raise ValueError("Пакет слишком короткий")

    enc_key, mac_key = derive_keys(master_key)

    # 1. Разбор заголовка
    header_len = 1 + IV_SIZE + 4
    header = package[:header_len]
    version, iv, aad_len = struct.unpack("!B16sI", header)

    if version != VERSION:
        raise ValueError("Неподдерживаемая версия протокола")

    # 2. Извлечение частей пакета
    aad_start = header_len
    aad_end = aad_start + aad_len
    ct_end = len(package) - MAC_SIZE

    if ct_end < aad_end:
        raise ValueError("Некорректная длина AAD")

    aad = package[aad_start:aad_end]
    ciphertext = package[aad_end:ct_end]
    received_mac = package[ct_end:]

    # 3. Проверка MAC ДО расшифровки (постоянное время)
    expected_mac = compute_mac(mac_key, header, aad, ciphertext)
    if not hmac.compare_digest(expected_mac, received_mac):
        raise ValueError("Ошибка аутентификации: MAC не совпадает (данные подделаны)")

    # 4. Расшифровка
    cipher = AES.new(enc_key, AES.MODE_CBC, iv=iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)

    return plaintext, aad


if __name__ == "__main__":
    master_key = secrets.token_bytes(32)  # 256-битный мастер-ключ
    message = "Секретное сообщение: secretBCAтеркес.".encode("utf-8")
    aad = b"user_id=42;session=abc123"

    print()
    print("=== Cистема аутентифицированного шифрования ===")
    packet = encrypt_etm(master_key, message, aad)
    print("Размер пакета (байт):", len(packet))
    print("Пакет (hex, первые 80 байт):", packet[:80].hex(), "...")

    pt, extracted_aad = decrypt_etm(master_key, packet)
    print("Расшифровано:", pt.decode("utf-8"))
    print("AAD:", extracted_aad.decode("utf-8"))

    print()
    print('Проверка реакции на подделку')
    tampered = bytearray(packet)
    tampered[len(packet) // 2] ^= 0x01  # меняем 1 бит в шифротексте
    try:
        decrypt_etm(master_key, bytes(tampered))
    except ValueError as e:
        print("Обнаружена подделка:", e)