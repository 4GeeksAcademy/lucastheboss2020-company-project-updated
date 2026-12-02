"""Trusted local operator only: python -m backend.approve_user EMAIL.

Run while the API is stopped (TinyDB is single-process storage). Verify staff
identity out of band before approval. Does not change roles or existing users.
"""
import argparse
from tinydb import Query
from . import services


def approve(email):
    user = services.get_user_by_email(email)
    if not user:
        raise ValueError("Account not found")
    services.users_table.update({"is_active": True}, Query().id == user["id"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("email")
    args = parser.parse_args()
    approve(args.email)
    print("Account approved. No role changes were made.")
