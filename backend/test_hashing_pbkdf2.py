from passlib.context import CryptContext

try:
    ctx = CryptContext(schemes=["pbkdf2_sha256", "sha256_crypt"])
    p = "test_password"
    h = ctx.hash(p)
    print(f"Hash: {h}")
    print(f"Verify: {ctx.verify(p, h)}")
except Exception as e:
    import traceback
    traceback.print_exc()
