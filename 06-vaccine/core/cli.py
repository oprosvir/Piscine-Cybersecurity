import argparse
from urllib.parse import urlparse


def build_parser():
    parser = argparse.ArgumentParser(
        description="Vaccine: Educational SQL injection testing tool",
    )

    parser.add_argument(
        "url",
        help="Target URL, e.g. http://localhost:8000",
    )

    parser.add_argument(
        "-o",
        "--output",
        dest="archive_path",
        default="vaccine_archive.json",
        help="Archive file path (default: vaccine_archive.json)",
    )

    parser.add_argument(
        "-X",
        "--method",
        dest="method",
        default="GET",
        choices=["GET", "POST"],
        help="HTTP method to use (default: GET)",
    )

    parser.add_argument(
        "-d",
        "--data",
        dest="post_data",
        default=None,
        help="POST body, e.g., 'id=1&name=test'",
    )

    parser.add_argument(
        "-H",
        "--header",
        dest="headers",
        action="append",
        default=[],
        help='Extra header, repeatable, e.g. --header "Cookie: session=abc"',
    )

    return parser


def validate_args(args):
    parsed = urlparse(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid URL: {args.url}")

    if args.method == "GET" and args.post_data:
        raise ValueError("Data parameter is only valid with POST method")

    if args.method == "GET" and not parsed.query:
        raise ValueError("GET testing requires at least one query parameter, e.g. ?id=1")

    if args.method == "POST" and not args.post_data:
        raise ValueError("POST method requires --data with at least one parameter")

    if not args.archive_path.endswith(".json"):
        raise ValueError("Invalid archive path: must end with .json")


def parse_args():
    parser = build_parser()
    args = parser.parse_args()
    validate_args(args)

    return args
