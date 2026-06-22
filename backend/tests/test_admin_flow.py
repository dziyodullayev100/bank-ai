"""Admin flow API testlari"""
import requests

BASE = "http://localhost:8000"

def test_admin_flow():
    # 1. Admin login
    r = requests.post(f"{BASE}/auth/login", data={"username": "admin", "password": "ChangeMe123!"})
    assert r.status_code == 200, f"Admin login FAIL: {r.text}"
    data = r.json()
    assert data["must_change_password"] == True
    assert data["role"] == "admin"
    token = data["access_token"]
    admin_user_id = data["user_id"]
    headers = {"Authorization": f"Bearer {token}"}
    print("1. Admin login: OK")

    # 2. Xodim yaratish
    r2 = requests.post(f"{BASE}/auth/admin/create-user",
        json={"employee_id": "EMP_TEST", "full_name": "Test Xodim", "role": "employee"},
        headers=headers)
    assert r2.status_code == 201, f"Create user FAIL: {r2.text}"
    cdata = r2.json()
    assert cdata["temporary_password"]
    assert cdata["must_change_password"] == True
    temp_pass = cdata["temporary_password"]
    print(f"2. Xodim yaratish: OK (temp_pass={temp_pass})")

    # 3. Xodim login — must_change_password=True
    r3 = requests.post(f"{BASE}/auth/login", data={"username": "EMP_TEST", "password": temp_pass})
    assert r3.status_code == 200, f"Employee login FAIL: {r3.text}"
    d3 = r3.json()
    assert d3["must_change_password"] == True
    emp_user_id = d3["user_id"]
    emp_token = d3["access_token"]
    print("3. Xodim birinchi login: OK (must_change_password=True)")

    # 4. Employee admin endpointga kira olmasligi
    r4 = requests.get(f"{BASE}/auth/admin/users", headers={"Authorization": f"Bearer {emp_token}"})
    assert r4.status_code == 403, f"Employee admin kirdi! XATO: {r4.text}"
    print("4. Employee admin endpointga kira OLMADI: OK")

    # 5. Xodimni bloklash
    r5 = requests.post(f"{BASE}/auth/admin/toggle-status/{emp_user_id}", headers=headers)
    assert r5.status_code == 200
    assert r5.json()["is_active"] == False
    print("5. Xodimni bloklash: OK")

    # 6. Bloklangan xodim login qila olmasligi
    r6 = requests.post(f"{BASE}/auth/login", data={"username": "EMP_TEST", "password": temp_pass})
    assert r6.status_code == 403, f"Bloklangan xodim kirdi! XATO: {r6.text}"
    print("6. Bloklangan xodim login RAD etildi: OK")

    # 7. Admin o'z-o'zini bloklay olmasligi
    r7 = requests.post(f"{BASE}/auth/admin/toggle-status/{admin_user_id}", headers=headers)
    assert r7.status_code == 400, f"Admin o'zini blokladi! XATO: {r7.text}"
    print("7. Admin o'z-o'zini bloklashdan HIMOYALANGAN: OK")

    # Tozalash: EMP_TEST o'chirish (test uchun)
    import sqlite3
    conn = sqlite3.connect("bank_ai.db")
    conn.execute("DELETE FROM users WHERE employee_id='EMP_TEST'")
    conn.execute("DELETE FROM audit_logs WHERE details LIKE '%EMP_TEST%'")
    conn.commit()
    conn.close()

    print("\n" + "="*40)
    print("BARCHA 7 TA TEST MUVAFFAQIYATLI!")

if __name__ == "__main__":
    test_admin_flow()
