"""Create the crew login secrets (salt + hashed PINs) and write them to .env (never committed).

    python scripts/make_crew_env.py            # asks for each crew member and PIN (PIN is not echoed)
    python scripts/make_crew_env.py --demo     # the old demo crew: CAPT-001 and FO-002
    python scripts/make_crew_env.py --force    # overwrite an existing .env
For Google Secret Manager it also prints the gcloud commands that store the same two secrets.
"""
import getpass
import json
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.alerts import hash_pin  # noqa: E402

DEMO = {"CAPT-001": ("Capt. One", "4721"), "FO-002": ("F/O Two", "5832")}


def ask_crew() -> dict:
    crew = {}
    while True:
        cid = input("Crew ID (empty = done): ").strip().upper()
        if not cid:
            break
        name = input("  Display name: ").strip() or cid
        pin = getpass.getpass("  PIN (hidden): ")
        if len(pin) < 4:
            print("  PIN must be at least 4 characters.")
            continue
        crew[cid] = (name, pin)
    return crew


def main() -> None:
    env = ROOT / ".env"
    if env.exists() and "--force" not in sys.argv:
        sys.exit(f"{env} already exists. Use --force to replace it.")
    crew = DEMO if "--demo" in sys.argv else ask_crew()
    if not crew:
        sys.exit("No crew entered.")
    salt = secrets.token_hex(16)
    crew_json = json.dumps({cid: {"name": n, "pin_hash": hash_pin(p, salt)} for cid, (n, p) in crew.items()})
    env.write_text(f"AEROASSIST_SALT={salt}\nAEROASSIST_CREW='{crew_json}'\n", encoding="utf-8")
    env.chmod(0o600)
    print(f"Wrote {env} (permissions 600). Crew: {', '.join(crew)}")
    print("\nTo keep the same secrets in Google Secret Manager instead:")
    print(f"  printf %s '{salt}' | gcloud secrets create AEROASSIST_SALT --data-file=-")
    print(f"  printf %s '{crew_json}' | gcloud secrets create AEROASSIST_CREW --data-file=-")
    print("  then start the server with AEROASSIST_SECRET_MANAGER=1 (and no .env).")


if __name__ == "__main__":
    main()
