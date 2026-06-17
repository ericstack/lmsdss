import hashlib

from django.contrib.auth.hashers import BasePasswordHasher
from django.utils.crypto import constant_time_compare


class LegacyUnsaltedMD5Hasher(BasePasswordHasher):
    """Validates the legacy PHP app's raw md5() password hashes.

    Stored hashes have no algorithm prefix, so this hasher is only used to verify
    a bare 32-char hex digest during login. Because it is listed *after* the
    PBKDF2 hasher in PASSWORD_HASHERS, Django auto-upgrades the user to PBKDF2 the
    first time they authenticate successfully (`User.set_password` on login).
    """

    algorithm = "unsalted_md5"

    def salt(self):
        return ""

    def encode(self, password, salt=""):
        return hashlib.md5(password.encode()).hexdigest()

    def verify(self, password, encoded):
        encoded = encoded.split("$", 1)[-1] if "$" in encoded else encoded
        return constant_time_compare(self.encode(password), encoded)

    def safe_summary(self, encoded):
        return {"algorithm": self.algorithm, "hash": "***"}

    def harden_runtime(self, password, encoded):
        pass
