# FOIA Request Auto-Generator

> Generate tailored public records requests for ALPR transparency. Fight surveillance with paperwork.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Author:** [DecryptiousOnGH](https://github.com/DecryptiousOnGH)  
**Version:** 1.0.0

---

## What It Does

The FOIA Request Auto-Generator creates professional, state-specific public records requests targeting Automatic License Plate Reader (ALPR) systems. Instead of writing FOIA requests from scratch, this tool generates them instantly with the correct statutes, deadlines, and legal language for your state.

### Request Types

| Type | Description |
|------|-------------|
| **contract** | Vendor contracts, RFPs, invoices, MOUs, federal grants |
| **usage** | Scan counts, query logs, hit rates, federal access counts |
| **policy** | ALPR policies, training materials, privacy assessments, audits |
| **federal** | ICE/FBI/DHS access logs, MOUs, legal opinions, payments |
| **retention** | Data retention schedules, deletion logs, vendor ownership |
| **all** | Complete package — generates all five request types |

### State Law Database

Covers all 50 states + DC with:
- Statute citations
- Response deadlines
- Fee limits
- Appeal processes
- ALPR-specific legal notes

---

## Installation

```bash
git clone https://github.com/DecryptiousOnGH/foia-request-generator.git
cd foia-request-generator
pip install -r requirements.txt
```

---

## Usage

### Generate a Single Request

```bash
python foia_generator.py generate \
    -a "Springfield Police Department" \
    -s IL \
    -t contract \
    -n "Jane Doe" \
    -e "jane@example.com" \
    --format pdf
```

### Generate the Full Package

```bash
python foia_generator.py generate \
    -a "Austin Police Department" \
    -s TX \
    -t all \
    -n "John Smith" \
    -e "john@example.com" \
    --format pdf \
    -o austin_alpr_package.pdf
```

### Track Your Requests

```bash
# List all tracked requests
python foia_generator.py list

# Update status
python foia_generator.py update --id 1 --status "Fulfilled"
python foia_generator.py update --id 2 --status "Denied" --notes "Claimed investigatory exemption"
```

### Command Reference

```bash
python foia_generator.py generate \
    -a "Agency Name"          # Target police department \
    -s XX                     # State code (e.g., CA, TX, NY) \
    -t {contract|usage|policy|federal|retention|all} \
    -n "Your Name"            # Requester name \
    -e "your@email.com"       # Requester email \
    -p "555-123-4567"         # Optional phone \
    --address "123 Main St"   # Agency address (optional) \
    --address-self "Your Address" \
    --fee-limit 50            # Max fee without notice \
    -f {text|pdf|html}       # Output format \
    -o output.pdf             # Output path \
    --preview                 # Print preview to console \
    --no-track                # Skip adding to tracker
```

---

## Output Formats

| Format | Use Case |
|--------|----------|
| **Text** | Quick copy-paste into email or web form |
| **PDF** | Professional printable document for mailing |
| **HTML** | Dark-themed web page, easy to share or print |

---

## Project Structure

```
foia-request-generator/
├── foia_generator.py              # Main CLI tool
├── data/
│   ├── state_laws.json            # 50-state FOIA law database
│   └── alpr_vendors.json          # Known ALPR vendor intelligence
├── templates/
│   ├── contract_request.txt       # Vendor contract template
│   ├── usage_request.txt          # Usage statistics template
│   ├── policy_request.txt         # Policy/training template
│   ├── federal_access_request.txt # Federal access template
│   └── retention_deletion_request.txt # Retention template
├── request_tracker.json           # Auto-generated request log
├── requirements.txt
├── README.md
└── LICENSE
```

---

## Why This Matters

ALPR systems scan millions of license plates daily, building location histories on innocent drivers. Most agencies refuse to disclose how they use this data, who they share it with, or how long they keep it.

FOIA requests are one of the most powerful tools citizens have to force transparency. This tool lowers the barrier to filing effective, legally sound requests.

---

## Legal & Ethical Use

- Only file requests against agencies you have a legitimate interest in
- Do not use generated requests to harass public officials
- Respect response timelines and appeal processes
- This tool generates requests; it does not guarantee disclosure

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

> *"The best way to fight surveillance is to shine a light on it."* — DecryptiousOnGH
