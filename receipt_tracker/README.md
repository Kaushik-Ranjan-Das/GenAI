# Receipt Image Excel Tracker

Automatically extracts data from receipt images using Claude's vision AI and logs everything into a formatted Excel spreadsheet.

## Features

- **AI-powered extraction** — Uses Claude Opus 4.6 vision to read any receipt (restaurant, grocery, retail, gas, etc.)
- **Structured data** — Extracts vendor, date, line items, subtotal, tax, tip, total, payment method, and category
- **Excel tracker** — Creates a formatted `.xlsx` file with:
  - **Receipts** sheet — one row per receipt with all fields
  - **Item Details** sheet — individual line items from every receipt
  - **Summary** sheet — totals, averages, and breakdown by category
- **Batch processing** — Point at a folder to process all images at once
- **Supported formats** — JPG, JPEG, PNG, GIF, WebP

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_api_key_here
```

## Usage

### Single receipt
```bash
python main.py receipt.jpg
```

### Entire folder of receipts
```bash
python main.py ./receipts/
```

### Custom output file + summary
```bash
python main.py ./receipts/ --output expenses_2024.xlsx --summary
```

### Verbose output (shows extracted details)
```bash
python main.py receipt.png --verbose
```

### All options
```
python main.py <input> [--output FILE] [--summary] [--verbose] [--api-key KEY]

positional arguments:
  input               Image file or directory of receipt images

options:
  --output, -o FILE   Output Excel file (default: receipts_tracker.xlsx)
  --summary, -s       Print a summary after processing
  --verbose, -v       Print extracted details for each receipt
  --api-key KEY       Anthropic API key (overrides env var)
```

## Excel Output

### Receipts Sheet
| Date | Vendor | Category | Subtotal | Tax | Tip | Discount | Total | Payment Method | Receipt # | Currency | Items Count | Notes | Image File |

### Item Details Sheet
| Receipt Row | Date | Vendor | Item Description | Quantity | Unit Price | Item Total |

### Summary Sheet
- Total receipts processed
- Total amount spent
- Total tax, tips, discounts
- Average receipt value
- Spending breakdown by category

## Project Structure

```
receipt_tracker/
├── main.py                # CLI entry point
├── receipt_extractor.py   # Claude vision API integration
├── excel_tracker.py       # Excel workbook management
├── requirements.txt
├── .env.example
└── sample_receipts/       # Place test images here
```

## How It Works

1. Each image is base64-encoded and sent to **Claude Opus 4.6** with a structured extraction prompt
2. Claude returns a JSON object with all receipt fields
3. The data is written to the Excel tracker with formatting, borders, and alternating row colors
4. The Summary sheet is recalculated after every receipt is added
