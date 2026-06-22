from passlib.context import CryptContext

try:
    ctx = CryptContext(schemes=["bcrypt"], bcrypt__ident="2b")
    p = "test"
    h = ctx.hash(p)
    print(f"Hash: {h}")
    print(f"Verify: {ctx.verify(p, h)}")
except Exception as e:
    import traceback
    traceback.print_exc()
