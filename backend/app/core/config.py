import os

# Determine project root directory (two levels up from this file)
CURRENT_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))

STATIC_DIR = os.path.join(ROOT_DIR, "frontend", "static")
TEMPLATE_DIR = os.path.join(ROOT_DIR, "frontend", "templates")
