
import requests
from bs4 import BeautifulSoup
import json
import time
from pathlib import Path

# Government scheme list URL
BASE_URL = "https://www.tn.gov.in"
LIST_URL = BASE_URL + "/scheme_list.php?dep_id=Mg=="

session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0"
})


def get_scheme_links():

    response = session.get(LIST_URL, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    schemes = []

    for link in soup.find_all("a"):

        href = link.get("href", "")
        name = link.get_text(" ", strip=True)

        if "scheme_details.php" in href:

            full_url = requests.compat.urljoin(BASE_URL, href)

            schemes.append({
                "scheme_name": name,
                "url": full_url
            })

    return schemes


def extract_scheme_details(scheme):

    response = session.get(scheme["url"], timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    scheme_data = {
        "scheme_name": scheme["scheme_name"],
        "source_url": scheme["url"]
    }

    rows = soup.find_all("tr")

    for row in rows:

        columns = row.find_all(["td", "th"])

        if len(columns) >= 2:

            field_name = columns[0].get_text(
                " ", strip=True
            ).rstrip(":").strip()

            field_value = columns[1].get_text(
                " ", strip=True
            )

            if field_name:
                scheme_data[field_name] = field_value

    return scheme_data


def main():

    print("Starting scheme extraction...")

    schemes = get_scheme_links()

    print("Total schemes found:", len(schemes))

    all_scheme_data = []

    for index, scheme in enumerate(schemes, start=1):

        try:

            print(
                f"\nExtracting {index}/{len(schemes)}: "
                f"{scheme['scheme_name']}"
            )

            details = extract_scheme_details(scheme)

            all_scheme_data.append(details)

            time.sleep(0.5)

        except requests.RequestException as error:

            print("Failed:", scheme["scheme_name"])
            print("Error:", error)

    # Save JSON file inside data folder
    output_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "schemes.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            all_scheme_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nExtraction completed!")
    print("Successfully extracted:", len(all_scheme_data))
    print("Saved file:", output_path)


if __name__ == "__main__":
    main()
