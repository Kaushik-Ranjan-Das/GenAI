"""
Receipt Extractor - Uses Claude's vision API to extract structured data from receipt images.
"""

import base64
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
import anthropic


@dataclass
class ReceiptItem:
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None


@dataclass
class ReceiptData:
    vendor_name: str = ""
    vendor_address: str = ""
    date: str = ""
    time: str = ""
    receipt_number: str = ""
    items: list[ReceiptItem] = field(default_factory=list)
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    tip: Optional[float] = None
    discount: Optional[float] = None
    total: Optional[float] = None
    payment_method: str = ""
    currency: str = "USD"
    category: str = ""
    notes: str = ""
    raw_text: str = ""


EXTRACTION_PROMPT = """Analyze this receipt image and extract all available information.

Return a JSON object with this exact structure (use null for missing fields):
{
  "vendor_name": "Store/Restaurant name",
  "vendor_address": "Full address if visible",
  "date": "Date in YYYY-MM-DD format if possible, otherwise as shown",
  "time": "Time if shown",
  "receipt_number": "Receipt/order number if shown",
  "items": [
    {
      "description": "Item name",
      "quantity": 1.0,
      "unit_price": 0.00,
      "total": 0.00
    }
  ],
  "subtotal": 0.00,
  "tax": 0.00,
  "tip": 0.00,
  "discount": 0.00,
  "total": 0.00,
  "payment_method": "Cash/Credit/Debit/etc",
  "currency": "USD",
  "category": "Guess the category: Groceries/Restaurant/Gas/Retail/Healthcare/Travel/Entertainment/Other",
  "notes": "Any other relevant information",
  "raw_text": "Key text from the receipt"
}

Be precise with numbers. Return ONLY the JSON object, no other text."""


class ReceiptExtractor:
    def __init__(self, api_key: Optional[str] = None):
        self.client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    def _encode_image(self, image_path: Path) -> tuple[str, str]:
        """Encode image to base64 and determine media type."""
        suffix = image_path.suffix.lower()
        media_type_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }
        media_type = media_type_map.get(suffix, "image/jpeg")

        with open(image_path, "rb") as f:
            image_data = base64.standard_b64encode(f.read()).decode("utf-8")

        return image_data, media_type

    def extract_from_file(self, image_path: str | Path) -> ReceiptData:
        """Extract receipt data from an image file."""
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        image_data, media_type = self._encode_image(image_path)
        return self._extract_from_base64(image_data, media_type)

    def extract_from_url(self, image_url: str) -> ReceiptData:
        """Extract receipt data from an image URL."""
        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            thinking={"type": "adaptive"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {"type": "url", "url": image_url},
                        },
                        {"type": "text", "text": EXTRACTION_PROMPT},
                    ],
                }
            ],
        )
        return self._parse_response(response)

    def _extract_from_base64(self, image_data: str, media_type: str) -> ReceiptData:
        """Extract receipt data from base64-encoded image."""
        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            thinking={"type": "adaptive"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {"type": "text", "text": EXTRACTION_PROMPT},
                    ],
                }
            ],
        )
        return self._parse_response(response)

    def _parse_response(self, response) -> ReceiptData:
        """Parse Claude's response into a ReceiptData object."""
        text = next(
            (block.text for block in response.content if block.type == "text"), ""
        )

        # Strip markdown code fences if present
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1]) if lines[-1] == "```" else "\n".join(lines[1:])

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # Attempt to extract JSON from the text
            import re
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                data = json.loads(match.group())
            else:
                return ReceiptData(notes=f"Could not parse response: {text[:200]}")

        items = [
            ReceiptItem(
                description=item.get("description", ""),
                quantity=item.get("quantity"),
                unit_price=item.get("unit_price"),
                total=item.get("total"),
            )
            for item in data.get("items", [])
        ]

        return ReceiptData(
            vendor_name=data.get("vendor_name", ""),
            vendor_address=data.get("vendor_address", ""),
            date=data.get("date", ""),
            time=data.get("time", ""),
            receipt_number=data.get("receipt_number", ""),
            items=items,
            subtotal=data.get("subtotal"),
            tax=data.get("tax"),
            tip=data.get("tip"),
            discount=data.get("discount"),
            total=data.get("total"),
            payment_method=data.get("payment_method", ""),
            currency=data.get("currency", "USD"),
            category=data.get("category", "Other"),
            notes=data.get("notes", ""),
            raw_text=data.get("raw_text", ""),
        )
