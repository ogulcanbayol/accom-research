#!/usr/bin/env python3
"""Generate correctly pre-filled accommodation search links for one trip.

Search widgets on these sites routinely revert to the wrong month or guest
count once you start clicking around. This script builds the deep links
once, from explicit inputs, so every source starts from the right dates.

Usage:
    search_links.py DESTINATION CHECKIN CHECKOUT [--adults N] [--format markdown|text|json]

Example:
    search_links.py "Berlin, Germany" 2026-09-02 2026-09-06 --adults 1
"""

import argparse
import json
import sys
from datetime import datetime
from urllib.parse import quote, urlencode

DATE_FMT = "%Y-%m-%d"

APARTHOTEL_CHAINS = {
    "Limehome": "https://limehome.com/en/search?q={dest_q}",
    "Numa": "https://www.numahotels.com/en/search?location={dest_q}",
    "Adina": "https://www.tfehotels.com/brands/adina-apartment-hotels/search?destination={dest_q}",
    "citizenM": "https://www.citizenm.com/destinations",
}


def parse_date(label, value):
    try:
        return datetime.strptime(value, DATE_FMT).date()
    except ValueError:
        sys.exit(f"error: {label} '{value}' must be in YYYY-MM-DD format")


def airbnb_path(destination):
    return quote(destination.replace(",", "").replace("  ", " ").strip().replace(" ", "-"))


def build_links(destination, checkin, checkout, adults):
    nights = (checkout - checkin).days
    ci, co = checkin.strftime(DATE_FMT), checkout.strftime(DATE_FMT)
    ci_us, co_us = checkin.strftime("%m/%d/%Y"), checkout.strftime("%m/%d/%Y")
    dest_q = quote(destination)
    dest_path = airbnb_path(destination)

    links = {
        "Airbnb (entire homes)": (
            f"https://www.airbnb.com/s/{dest_path}/homes"
            f"?checkin={ci}&checkout={co}&adults={adults}"
            f"&room_types%5B%5D=Entire+home%2Fapt"
        ),
        "Airbnb (private rooms)": (
            f"https://www.airbnb.com/s/{dest_path}/homes"
            f"?checkin={ci}&checkout={co}&adults={adults}"
            f"&room_types%5B%5D=Private+room"
        ),
        "Google Hotels": (
            f"https://www.google.com/travel/hotels/{dest_path}"
            f"?checkin={ci}&checkout={co}&adults={adults}"
        ),
        "Booking.com": "https://www.booking.com/searchresults.html?" + urlencode(
            {
                "ss": destination,
                "checkin": ci,
                "checkout": co,
                "group_adults": adults,
                "no_rooms": 1,
                "group_children": 0,
            }
        ),
        "Expedia": (
            f"https://www.expedia.com/Hotel-Search?destination={dest_q}"
            f"&startDate={ci_us}&endDate={co_us}&adults={adults}"
        ),
        "Hotels.com": (
            f"https://www.hotels.com/Hotel-Search?destination={dest_q}"
            f"&startDate={ci_us}&endDate={co_us}&adults={adults}"
        ),
    }
    aparthotels = {
        name: url.format(dest_q=dest_q) for name, url in APARTHOTEL_CHAINS.items()
    }
    return nights, links, aparthotels


def render(destination, checkin, checkout, adults, nights, links, aparthotels, fmt):
    if fmt == "json":
        print(
            json.dumps(
                {
                    "destination": destination,
                    "checkin": checkin.strftime(DATE_FMT),
                    "checkout": checkout.strftime(DATE_FMT),
                    "nights": nights,
                    "adults": adults,
                    "links": links,
                    "aparthotel_chains": aparthotels,
                    "note": "Aparthotel chain links have no reliable date deep-link; set dates manually.",
                },
                indent=2,
            )
        )
        return

    header = f"{destination} | {checkin} -> {checkout} ({nights} nights) | {adults} adult(s)"
    if fmt == "text":
        print(header)
        for name, url in links.items():
            print(f"{name}: {url}")
        print("\nAparthotel chains (verify dates manually on the site):")
        for name, url in aparthotels.items():
            print(f"{name}: {url}")
        print(
            "\nReminder: re-verify dates and guest count once each page loads — "
            "these widgets sometimes ignore query params."
        )
        return

    # markdown (default)
    print(f"## {header}\n")
    for name, url in links.items():
        print(f"- **{name}**: {url}")
    print("\n### Aparthotel chains (verify dates manually on the site)")
    for name, url in aparthotels.items():
        print(f"- **{name}**: {url}")
    print(
        "\n> Re-verify dates and guest count once each page loads — these "
        "widgets sometimes ignore query params."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("destination", help='e.g. "Berlin, Germany"')
    parser.add_argument("checkin", help="YYYY-MM-DD")
    parser.add_argument("checkout", help="YYYY-MM-DD")
    parser.add_argument("--adults", type=int, default=1)
    parser.add_argument(
        "--format", choices=["markdown", "text", "json"], default="markdown"
    )
    args = parser.parse_args()

    checkin = parse_date("checkin", args.checkin)
    checkout = parse_date("checkout", args.checkout)
    if checkout <= checkin:
        sys.exit("error: checkout must be after checkin")
    if args.adults < 1:
        sys.exit("error: --adults must be at least 1")

    nights, links, aparthotels = build_links(args.destination, checkin, checkout, args.adults)
    render(args.destination, checkin, checkout, args.adults, nights, links, aparthotels, args.format)


if __name__ == "__main__":
    main()
