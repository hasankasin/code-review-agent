--- a/src/auth.py
+++ b/src/auth.py
@@ -10,6 +10,12 @@ from utils import hash_password
 def login(email, password):
     return db.find_user(email, hash_password(password))
 
+def get_user(user_id):
+    query = f"SELECT * FROM users WHERE id = {user_id}"
+    return db.execute(query)
+
+API_KEY = "sk-prod-AbCd1234XyZ"
+
 def logout(user_id):
     pass
