import os

GREY = "\033[90m"
RESET = "\033[0m"

def log(message):
    if os.getenv("DEBUG") == "True":
        print(f"{GREY}    └── {message}{RESET}")