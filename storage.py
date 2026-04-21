import json
import os

FILE = "workflows.json"


def load_data():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return {}


def save_data(workflows):
    with open(FILE, "w") as f:
        json.dump(workflows, f, indent=4)
