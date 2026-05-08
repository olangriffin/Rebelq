import os
import hashlib
import hmac
from binascii import hexlify, unhexlify

from dotenv import load_dotenv
from itsdangerous import BadSignature, URLSafeSerializer

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")

serializer = URLSafeSerializer(SECRET_KEY)

PASSWORD_ITERATIONS = 260_000


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )

    return (
        f"pbkdf2_sha256${PASSWORD_ITERATIONS}$"
        f"{hexlify(salt).decode('ascii')}$"
        f"{hexlify(password_hash).decode('ascii')}"
    )


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations, salt, stored_hash = password_hash.split("$", 3)
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    calculated_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        unhexlify(salt),
        int(iterations),
    )

    return hmac.compare_digest(
        hexlify(calculated_hash).decode("ascii"),
        stored_hash,
    )


def create_admin_token() -> str:
    return serializer.dumps({"role": "admin"})


def create_user_token(user_id: int) -> str:
    return serializer.dumps({"role": "user", "user_id": user_id})


def get_user_id_from_token(token: str | None) -> int | None:
    if not token:
        return None

    try:
        data = serializer.loads(token)
    except BadSignature:
        return None

    if data.get("role") != "user":
        return None

    return data.get("user_id")


def verify_admin_token(token: str | None) -> bool:
    if not token:
        return False

    try:
        data = serializer.loads(token)
    except BadSignature:
        return False

    return data.get("role") == "admin"


def check_admin_password(password: str) -> bool:
    return password == ADMIN_PASSWORD
