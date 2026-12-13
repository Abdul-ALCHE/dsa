"""Parse MoMo SMS XML backup into structured JSON transactions."""
import xml.etree.ElementTree as ET
import json, re
from datetime import datetime, timezone, timedelta

KIGALI = timezone(timedelta(hours=2))

# Order matters: check failed/reversal/OTP BEFORE "payment" patterns,
# because failed payments also contain the phrase "Your payment of".
CATEGORIES = [
    ("otp",          r"one-time password"),
    ("failed",       r"has failed|failed at"),
    ("reversal",     r"reversal has been initiated|has been reversed"),
    ("received",     r"You have received ([\d,]+) RWF from (.+?) \("),
    ("transfer",     r"\*165\*S\*([\d,]+) RWF transferred to (.+?) \("),
    ("deposit",      r"bank deposit of ([\d,]+) RWF"),
    ("withdrawal",   r"withdrawn ([\d,]+) RWF"),
    ("bill_payment", r"\*162\*TxId:\d+\*S\*Your payment of ([\d,]+) RWF to (.+?) with token"),
    ("merchant",     r"\*164\*S\*Y'ello,A transaction of ([\d,]+) RWF by (.+?) on your MOMO"),
    ("payment",      r"TxId:\s*\d+\.\s*Your payment of ([\d,]+) RWF to (.+?) \d+"),
    ("bank_transfer",r"You have transferred ([\d,]+) RWF to (.+?) \("),
    ("promo",        r"^Yello!"),
]

def num(s):  # "1,000" -> 1000
    return int(s.replace(",", ""))

def parse_body(body):
    txn_type, counterparty = "other", None
    for name, pattern in CATEGORIES:
        m = re.search(pattern, body)
        if m:
            txn_type = name
            if m.lastindex and m.lastindex >= 2:
                counterparty = m.group(2).strip()
            break
    amount  = re.search(r"(?:received|of|withdrawn|transferred)\s+([\d,]+)\s*RWF", body)
    fee     = re.search(r"Fee (?:was:?|paid:)\s*([\d,]+) RWF", body)
    balance = re.search(r"(?:new balance\s*:?\s*|NEW BALANCE\s*:\s*)([\d,]+) RWF", body, re.I)
    txn_id  = re.search(r"(?:TxId:\s*|Financial Transaction Id:\s*)(\d+)", body)
    return {
        "type": txn_type,
        "amount": num(amount.group(1)) if amount else None,
        "fee": num(fee.group(1)) if fee else 0,
        "balance": num(balance.group(1)) if balance else None,
        "counterparty": counterparty,
        "transaction_id": txn_id.group(1) if txn_id else None,
        "status": "failed" if txn_type == "failed" else
                  "reversed" if txn_type == "reversal" else "completed",
    }

def parse_xml(xml_path, json_path):
    root = ET.parse(xml_path).getroot()
    records = []
    for i, sms in enumerate(root.findall("sms"), start=1):
        ts = datetime.fromtimestamp(int(sms.get("date")) / 1000, tz=KIGALI)
        record = {
            "id": i,
            "timestamp": ts.isoformat(),
            "readable_date": sms.get("readable_date"),
            "raw_body": sms.get("body"),
            **parse_body(sms.get("body", "")),
        }
        records.append(record)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"Parsed {len(records)} records -> {json_path}")
    return records

if __name__ == "__main__":
    parse_xml("modified_sms_v2.xml", "transactions.json")