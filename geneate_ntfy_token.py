import secrets
import string
import sys
from dotenv import set_key, load_dotenv
from pathlib import Path
import bcrypt
from getpass import getpass

env_path = Path(".env")
load_dotenv()

user = input("Enter your username: ")

if not user:
    print("Username cannot be empty.")
    sys.exit(1)

password = getpass("Enter your password: ")
password_confirm = getpass("Confirm your password: ")

if not password:
    print("Password cannot be empty.")
    sys.exit(1)

if password != password_confirm:
    print("Passwords do not match.")
    sys.exit(1)

confirm = input("This will overwrite TELENTFY_NOTIFY_TOKEN in .env, continue? (Y/n) ")

if not confirm:
    confirm = "y"

if confirm.lower() != "y":
    print("Aborted.")
    sys.exit(0)

password_hash: bytes = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
password_hash_str: str = password_hash.decode("utf-8")
password_hash_str_escaped: str = password_hash_str.replace("$", "$$")

alphabet = string.ascii_lowercase + string.digits
token = "tk_" + "".join(secrets.choice(alphabet) for _ in range(29))

set_key(env_path, "TELENTFY_NOTIFY_TOKEN", token)

msg = f"""
Your new token is: {token}

example to /etc/ntfy/server.yml:

auth-default-access: "deny-all"
auth-file: "/var/lib/ntfy/user.db"
auth-users:
  - "{user}:{password_hash_str}:admin"
auth-tokens:
  - "{user}:{token}"

example to docker-compose.yml:

volumes:
  - ./ntfy-data:/var/lib/ntfy
environment:
  NTFY_AUTH_DEFAULT_ACCESS: 'deny-all'
  NTFY_AUTH_FILE: '/var/lib/ntfy/user.db'
  NTFY_AUTH_USERS: '{user}:{password_hash_str_escaped}:admin'
  NTFY_AUTH_TOKENS: '{user}:{token}'
"""

print(msg)