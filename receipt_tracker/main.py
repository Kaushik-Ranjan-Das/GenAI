"""
Receipt Image Excel Tracker
----------------------------
Reads receipt images using Claude's vision API and updates an Excel spreadsheet.

Usage:
    python main.py <image_or_directory> [options]

Examples:
    python main.py receipt.jpg
    python main.py ./receipts/
    python main.py receipt.png --output my_expenses.xlsx
    python main.py ./receipts/ --output expenses_2024.xlsx --summary
"""

import argparse
import os
import sys
from pathlib import Path

from receipt_extractor import ReceiptExtractor, ReceiptData
from excel_tracker import ExcelTracker


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def process_image(
    image_path: Path,
    extractor: ReceiptExtractor,
    tracker: ExcelTracker,
    verbose: bool = False,
) -> bool:
    """Process a single receipt image. Returns True on success."""
    print(f"  Processing: {image_path.name} ...", end=" ", flush=True)
    try:
        receipt = extractor.extract_from_file(image_path)
        row = tracker.add_receipt(receipt, str(image_path))

        vendor = receipt.vendor_name or "Unknown vendor"
        total = f"{receipt.currency} {receipt.total:.2f}" if receipt.total else "N/A"
        print(f"✓  Row {row} | {vendor} | Total: {total}")

        if verbose:
            _print_receipt_details(receipt)

        return True
    except Exception as e:
        print(f"✗  Error: {e}")
        return False


def _print_receipt_details(receipt: ReceiptData):
    """Print detailed receipt information."""
    indent = "      "
    fields = [
        ("Date", receipt.date),
        ("Vendor", receipt.vendor_name),
        ("Category", receipt.category),
        ("Subtotal", f"{receipt.currency} {receipt.subtotal:.2f}" if receipt.subtotal else None),
        ("Tax", f"{receipt.currency} {receipt.tax:.2f}" if receipt.tax else None),
        ("Tip", f"{receipt.currency} {receipt.tip:.2f}" if receipt.tip else None),
        ("Total", f"{receipt.currency} {receipt.total:.2f}" if receipt.total else None),
        ("Payment", receipt.payment_method),
    ]
    for label, value in fields:
        if value:
            print(f"{indent}{label}: {value}")

    if receipt.items:
        print(f"{indent}Items ({len(receipt.items)}):")
        for item in receipt.items[:5]:  # Show first 5 items
            item_total = f" = {receipt.currency}{item.total:.2f}" if item.total else ""
            print(f"{indent}  - {item.description}{item_total}")
        if len(receipt.items) > 5:
            print(f"{indent}  ... and {len(receipt.items) - 5} more items")


def print_summary(tracker: ExcelTracker):
    """Print a summary of all tracked receipts."""
    summary = tracker.get_summary()
    print("\n" + "=" * 50)
    print("  EXPENSE TRACKER SUMMARY")
    print("=" * 50)
    print(f"  Total Receipts : {summary['receipt_count']}")
    print(f"  Total Spent    : ${summary['total_spent']:,.2f}")

    if summary["categories"]:
        print("\n  By Category:")
        sorted_cats = sorted(summary["categories"].items(), key=lambda x: x[1], reverse=True)
        for category, amount in sorted_cats:
            pct = amount / summary["total_spent"] * 100 if summary["total_spent"] else 0
            print(f"    {category:<20} ${amount:>10,.2f}  ({pct:.1f}%)")

    print(f"\n  Excel file: {summary['filepath']}")
    print("=" * 50)


def collect_images(path: Path) -> list[Path]:
    """Collect all supported image files from a path (file or directory)."""
    if path.is_file():
        if path.suffix.lower() in SUPPORTED_EXTENSIONS:
            return [path]
        print(f"Warning: {path.name} is not a supported image format.")
        return []

    if path.is_dir():
        images = sorted(
            p for p in path.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        )
        if not images:
            print(f"No supported image files found in: {path}")
        return images

    print(f"Error: Path does not exist: {path}")
    return []


def main():
    parser = argparse.ArgumentParser(
        description="Extract receipt data from images and update an Excel tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "input",
        help="Image file or directory containing receipt images",
    )
    parser.add_argument(
        "--output", "-o",
        default="receipts_tracker.xlsx",
        help="Output Excel file path (default: receipts_tracker.xlsx)",
    )
    parser.add_argument(
        "--summary", "-s",
        action="store_true",
        help="Print a summary after processing",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print detailed receipt information for each image",
    )
    parser.add_argument(
        "--api-key",
        help="Anthropic API key (defaults to ANTHROPIC_API_KEY env var)",
    )

    args = parser.parse_args()

    # Validate API key
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: Anthropic API key required.")
        print("Set ANTHROPIC_API_KEY environment variable or use --api-key flag.")
        sys.exit(1)

    # Collect images
    input_path = Path(args.input)
    images = collect_images(input_path)
    if not images:
        sys.exit(1)

    print(f"\nReceipt Image Excel Tracker")
    print(f"{'=' * 40}")
    print(f"  Images to process : {len(images)}")
    print(f"  Output file       : {args.output}")
    print(f"{'=' * 40}\n")

    extractor = ReceiptExtractor(api_key=api_key)
    tracker = ExcelTracker(filepath=args.output)

    success_count = 0
    for image_path in images:
        if process_image(image_path, extractor, tracker, verbose=args.verbose):
            success_count += 1

    print(f"\n{'=' * 40}")
    print(f"  Done: {success_count}/{len(images)} receipts processed")
    print(f"  Saved to: {args.output}")

    if args.summary or success_count > 0:
        print_summary(tracker)


if __name__ == "__main__":
    main()
