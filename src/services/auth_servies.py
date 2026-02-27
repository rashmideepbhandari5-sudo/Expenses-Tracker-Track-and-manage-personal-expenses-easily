from src.services.database_services import (
    get_user_password,
    insert_into_db,
    check_user_exists,
    is_user_not_exists,
)
import re
from src.utilities.utility import encrypt_decrypt


def handle_logic(form_data):
    print("Login successful")

    # check empty fields
    if form_data["email"] == "" or form_data["password"] == "":
        return {"status": "error", "message": "All fields are required"}

    if is_user_not_exists(form_data["email"]):
        return {"status": "error", "message": "the user with this email doesnot exist"}

    # check the user pass and verify
    stored_password = get_user_password(form_data["email"])
    if not encrypt_decrypt("decrypt", form_data["password"], stored_password):
        return {"status": "error", "message": "Incorrect password"}

    return {"status": "success", "message": "Login successful! Redirecting..."}


def handle_register(form_data):
    # check empty fields
    if (
        form_data["fullname"] == ""
        or form_data["email"] == ""
        or form_data["password"] == ""
        or form_data["confirm_password"] == ""
    ):
        return {"status": "error", "message": "All fields are required"}

    # check name
    if (
        len(form_data["fullname"]) <= 5
        or re.search(r"[0-9]", form_data["fullname"])
        or re.search(r"[!@#$%^&*(),.?\":{}|<>]", form_data["fullname"])
    ):
        return {"status": "error", "message": "Please enter a valid name"}

    # check if user already exists
    if check_user_exists(form_data["email"]):
        return {"status": "error", "message": "User with this email already exists"}

    # check valid email
    if not re.match(
        r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", form_data["email"]
    ):
        return {"status": "error", "message": "Please enter a valid email"}

    # check pass and confirm pass
    if form_data["password"] != form_data["confirm_password"]:
        return {"status": "error", "message": "Passwords do not match"}

    # remove confirm_password before saving
    form_data.pop("confirm_password")

    # check length of pass
    if len(form_data["password"]) <= 8:
        return {
            "status": "error",
            "message": "Password must be at least 8 characters long",
        }

    # Check capital letter
    if not re.search(r"[A-Z]", form_data["password"]):
        return {
            "status": "error",
            "message": "Password must contain at least one capital letter",
        }

    # Check number
    if not re.search(r"[0-9]", form_data["password"]):
        return {
            "status": "error",
            "message": "Password must contain at least one number",
        }

    # Check symbol
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", form_data["password"]):
        return {
            "status": "error",
            "message": "Password must contain at least one symbol",
        }

    # encrypt pass
    hash_password = encrypt_decrypt("encrypt", form_data["password"])
    form_data["password"] = hash_password

    response = insert_into_db("users", form_data)
    if response["status"] == "success":
        return {
            "status": "success",
            "message": "User registered successfully! Redirecting to login...",
        }
    else:
        return {"status": "error", "message": "something went wrong on server side"}
