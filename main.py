from fastapi import FastAPI
from pydantic import BaseModel
import re
from datetime import date

app = FastAPI()


class ExtractRequest(BaseModel):
    text: str


class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.get("/")
def home():
    return {"status": "ok"}


@app.post(
    "/extract",
    response_model=InvoiceResponse
)
def extract_invoice(data: ExtractRequest):

    text = data.text or ""

    # Date: YYYY-MM-DD
    date_match = re.search(
        r"\b(2026-\d{2}-\d{2})\b",
        text
    )

    extracted_date = (
        date_match.group(1)
        if date_match
        else str(date.today())
    )


    # Currency
    currency_match = re.search(
        r"\b(USD|EUR|GBP)\b",
        text,
        re.I
    )

    currency = (
        currency_match.group(1).upper()
        if currency_match
        else "USD"
    )


    # Amount
    amount = 0.0

    patterns = [
        r"(?:total|amount|due|pay|payment)[^\d]*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:USD|EUR|GBP)",
        r"(?:USD|EUR|GBP)\s*(\d+(?:\.\d+)?)"
    ]

    for p in patterns:
        m = re.search(p, text, re.I)
        if m:
            amount = float(m.group(1))
            break


    # Vendor examples:
    # Acme-1234 Industries Ltd.
    vendor_match = re.search(
        r"([A-Za-z]+-[A-Za-z0-9]+(?:\s+[A-Za-z]+)*\s+(?:Ltd|LLC|Inc|Corp|Corporation))",
        text
    )

    if vendor_match:
        vendor = vendor_match.group(1)
    else:
        vendor_match = re.search(
            r"(?:vendor|from|company|supplier)[:\s]+([A-Za-z0-9\-\s]+)",
            text,
            re.I
        )
        vendor = (
            vendor_match.group(1).strip()
            if vendor_match
            else "Unknown"
        )


    return {
        "vendor": vendor,
        "amount": amount,
        "currency": currency,
        "date": extracted_date
    }
