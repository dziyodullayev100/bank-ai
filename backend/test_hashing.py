import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from auth import pwd_context

try:
    p = "test"
    print(f"Hashing '{p}'...")
    h = pwd_context.hash(p)
    print(f"Hash: {h}")
    print(f"Verify: {pwd_context.verify(p, h)}")
except Exception as e:
    import traceback
    traceback.print_exc()
