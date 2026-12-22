
import json
from pathlib import Path

# Locate JSON file
file_path = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "schemes.json"
)

# Load JSON data
with open(file_path, "r", encoding="utf-8") as file:
    schemes = json.load(file)

print("=" * 50)
print("DATASET VALIDATION REPORT")
print("=" * 50)

# Total schemes
print("\nTotal schemes:", len(schemes))

# Check missing scheme names
missing_names = [
    scheme for scheme in schemes
    if not scheme.get("scheme_name", "").strip()
]

print("Missing scheme names:", len(missing_names))

# Check missing URLs
missing_urls = [
    scheme for scheme in schemes
    if not scheme.get("source_url", "").strip()
]

print("Missing URLs:", len(missing_urls))

# Check empty descriptions
empty_descriptions = [
    scheme for scheme in schemes
    if not scheme.get("Description", "").strip()
]

print("Empty descriptions:", len(empty_descriptions))

# Check duplicate URLs
urls = [scheme.get("source_url") for scheme in schemes]

print("Duplicate URLs:", len(urls) - len(set(urls)))

# Display first scheme
print("\nFIRST SCHEME DETAILS")
print("=" * 50)

print(json.dumps(
    schemes[0],
    indent=4,
    ensure_ascii=False
))

print("\nValidation completed!")
