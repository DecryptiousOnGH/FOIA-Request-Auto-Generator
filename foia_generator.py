#!/usr/bin/env python3
"""
FOIA Request Auto-Generator for ALPR Transparency
Author: DecryptiousOnGH
Generate tailored public records requests for ALPR vendor contracts,
usage data, policies, federal access logs, and retention practices.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

from colorama import Fore, Style, init
from jinja2 import Environment, FileSystemLoader

# Try to import reportlab for PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

init(autoreset=True)

SCRIPT_DIR = Path(__file__).parent.resolve()
DATA_DIR = SCRIPT_DIR / "data"
TEMPLATES_DIR = SCRIPT_DIR / "templates"

BANNER = r"""
  _____  _____  _____ _____      _   _ ______ _______ 
 |  __ \|  ___|/ ____|_   _|    | \ | |  ____|__   __|
 | |  | | |__ | |  __  | |______|  \| | |__     | |   
 | |  | |  __|| | |_ | | |______| . ` |  __|    | |   
 | |__| | |___| |__| |_| |_     | |\  | |       | |   
 |_____/|_____|\_____|_____|    |_| \_|_|       |_|   

    FOIA Request Auto-Generator v1.0.0 | DecryptiousOnGH
    For ALPR Transparency & Anti-Surveillance Advocacy
"""


class FOIARequestGenerator:
    REQUEST_TYPES = {
        "contract": {
            "name": "Vendor Contract & Procurement",
            "template": "contract_request.txt",
            "description": "Contracts, RFPs, invoices, MOUs, federal grant records"
        },
        "usage": {
            "name": "Usage Statistics & Query Logs",
            "template": "usage_request.txt",
            "description": "Scan counts, query logs, hit rates, federal access counts"
        },
        "policy": {
            "name": "Policies, Training & Privacy Assessments",
            "template": "policy_request.txt",
            "description": "ALPR policies, training materials, PIAs, audits, complaints"
        },
        "federal": {
            "name": "Federal Agency Access Records",
            "template": "federal_access_request.txt",
            "description": "ICE/FBI/DHS access logs, MOUs, legal opinions, payments"
        },
        "retention": {
            "name": "Data Retention & Deletion Practices",
            "template": "retention_deletion_request.txt",
            "description": "Retention schedules, deletion logs, vendor data ownership"
        },
        "all": {
            "name": "Complete ALPR Transparency Package",
            "template": None,
            "description": "Generates all five request types as a package"
        }
    }

    def __init__(self):
        self.state_laws = self._load_json(DATA_DIR / "state_laws.json", "states")
        self.vendors = self._load_json(DATA_DIR / "alpr_vendors.json", "vendors")
        self.jinja = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
        self.tracker_file = SCRIPT_DIR / "request_tracker.json"
        self.tracker = self._load_tracker()

    def _load_json(self, path, key):
        try:
            with open(path, "r") as f:
                data = json.load(f)
            return data.get(key, {})
        except Exception as e:
            print(f"{Fore.RED}[!] Failed to load {path}: {e}{Style.RESET_ALL}")
            return {}

    def _load_tracker(self):
        if self.tracker_file.exists():
            try:
                with open(self.tracker_file, "r") as f:
                    return json.load(f)
            except:
                pass
        return {"requests": []}

    def _save_tracker(self):
        with open(self.tracker_file, "w") as f:
            json.dump(self.tracker, f, indent=2)

    def _get_state_info(self, state_code):
        state_code = state_code.upper()
        info = self.state_laws.get(state_code)
        if not info:
            print(f"{Fore.RED}[!] Unknown state code: {state_code}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}    Available: {', '.join(sorted(self.state_laws.keys()))}{Style.RESET_ALL}")
            sys.exit(1)
        return info

    def _get_vendor_list(self):
        names = [v["name"] for v in self.vendors]
        return ", ".join(names[:-1]) + ", and " + names[-1] if len(names) > 1 else names[0]

    def _build_context(self, args, state_info, request_type):
        today = datetime.now()
        fiscal_start = today.year - 1 if today.month < 7 else today.year
        fiscal_years = f"{fiscal_start-1}-{fiscal_start} and {fiscal_start}-{fiscal_start+1}"
        date_range = f"{today.strftime('%B %Y')} to {(today - timedelta(days=365)).strftime('%B %Y')}"
        audit_period = f"January {today.year - 2} to {today.strftime('%B %Y')}"

        contact = state_info.get("contact_template", "Records Officer").format(agency=args.agency)

        return {
            "contact_name": contact,
            "agency_name": args.agency,
            "agency_address": args.address or "[AGENCY ADDRESS]",
            "date": today.strftime("%B %d, %Y"),
            "state_law_name": state_info["law_name"],
            "state_statute": state_info["statute"],
            "fee_limit": args.fee_limit,
            "response_days": str(state_info["response_days"]),
            "appeal_process": state_info["appeal_process"],
            "requester_name": args.name,
            "requester_address": args.address_self or "[YOUR ADDRESS]",
            "requester_email": args.email,
            "requester_phone": args.phone or "[YOUR PHONE]",
            "vendor_list": self._get_vendor_list(),
            "fiscal_years": fiscal_years,
            "date_range": date_range,
            "audit_period": audit_period,
        }

    def generate_text(self, request_type, context):
        if request_type == "all":
            parts = []
            for rt in ["contract", "usage", "policy", "federal", "retention"]:
                template = self.jinja.get_template(self.REQUEST_TYPES[rt]["template"])
                parts.append(f"{'='*80}\n{self.REQUEST_TYPES[rt]['name'].upper()}\n{'='*80}\n\n")
                parts.append(template.render(**context))
                parts.append("\n\n\n")
            return "\n".join(parts)
        else:
            template = self.jinja.get_template(self.REQUEST_TYPES[request_type]["template"])
            return template.render(**context)

    def generate_pdf(self, request_type, context, output_path):
        if not PDF_AVAILABLE:
            print(f"{Fore.YELLOW}[!] reportlab not installed. Install with: pip install reportlab{Style.RESET_ALL}")
            return False

        doc = SimpleDocTemplate(str(output_path), pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
        styles = getSampleStyleSheet()
        story = []

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=14,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=20,
            alignment=0
        )
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=10,
            leading=14,
            spaceAfter=8
        )

        text = self.generate_text(request_type, context)
        paragraphs = text.split("\n")

        for para in paragraphs:
            para = para.strip()
            if not para:
                story.append(Spacer(1, 6))
                continue
            if para.startswith("="):
                story.append(Spacer(1, 12))
                story.append(Paragraph(para.replace("=", "").strip(), title_style))
                story.append(Spacer(1, 6))
            elif para.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.")):
                story.append(Paragraph(para, body_style))
            elif para.startswith(("Dear ", "To:", "Date:", "Re:", "Sincerely,")):
                story.append(Paragraph(f"<b>{para}</b>", body_style))
            else:
                story.append(Paragraph(para, body_style))

        doc.build(story)
        return True

    def generate_html(self, request_type, context, output_path):
        text = self.generate_text(request_type, context)
        # Convert plain text to HTML
        html_lines = []
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                html_lines.append("<br>")
            elif line.startswith("="):
                html_lines.append(f'<h2 style="color:#58a6ff;border-bottom:2px solid #30363d;padding:10px 0;">{line.replace("=","").strip()}</h2>')
            elif line.startswith(("Dear ", "To:", "Date:", "Re:", "Sincerely,")):
                html_lines.append(f'<p style="font-weight:bold;margin:8px 0;">{line}</p>')
            elif line.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.")):
                html_lines.append(f'<p style="margin:6px 0;padding-left:20px;">{line}</p>')
            else:
                html_lines.append(f'<p style="margin:6px 0;">{line}</p>')

        html_body = "\n".join(html_lines)
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>FOIA Request — {context["agency_name"]}</title>
    <style>
        body {{ font-family: 'Segoe UI', Georgia, serif; background: #0d1117; color: #c9d1d9; max-width: 800px; margin: 40px auto; padding: 40px; line-height: 1.6; }}
        h2 {{ color: #58a6ff; border-bottom: 2px solid #30363d; padding-bottom: 10px; margin-top: 30px; }}
        p {{ margin: 8px 0; }}
        .header {{ text-align: center; border-bottom: 2px solid #30363d; padding-bottom: 20px; margin-bottom: 30px; }}
        .header h1 {{ color: #58a6ff; margin: 0; }}
        .meta {{ color: #8b949e; font-size: 0.9em; margin-top: 10px; }}
        .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #30363d; color: #8b949e; font-size: 0.85em; text-align: center; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>FOIA Request Auto-Generated</h1>
        <div class="meta">{context["agency_name"]} | {context["date"]} | {context["state_law_name"]}</div>
    </div>
    {html_body}
    <div class="footer">
        Generated by FOIA Request Auto-Generator v1.0.0 | DecryptiousOnGH<br>
        For ALPR transparency and anti-surveillance advocacy.
    </div>
</body>
</html>"""
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

    def add_to_tracker(self, args, request_type, output_path):
        entry = {
            "id": len(self.tracker["requests"]) + 1,
            "date": datetime.now().isoformat(),
            "agency": args.agency,
            "state": args.state.upper(),
            "request_type": request_type,
            "request_type_name": self.REQUEST_TYPES[request_type]["name"],
            "output_file": str(output_path),
            "status": "Submitted",
            "response_due": (datetime.now() + timedelta(days=int(self._get_state_info(args.state)["response_days"]) if str(self._get_state_info(args.state)["response_days"]).isdigit() else 10)).strftime("%Y-%m-%d"),
            "notes": ""
        }
        self.tracker["requests"].append(entry)
        self._save_tracker()
        return entry["id"]

    def list_tracker(self):
        if not self.tracker["requests"]:
            print(f"{Fore.YELLOW}[!] No tracked requests yet.{Style.RESET_ALL}")
            return

        print(f"\n{Fore.CYAN}{'ID':<5}{'Date':<12}{'Agency':<25}{'Type':<30}{'Status':<12}{'Due':<12}{Style.RESET_ALL}")
        print("-" * 100)
        for req in self.tracker["requests"]:
            status_color = Fore.GREEN if req["status"] == "Fulfilled" else Fore.YELLOW if req["status"] == "Pending" else Fore.RED
            print(f"{req['id']:<5}{req['date'][:10]:<12}{req['agency'][:24]:<25}{req['request_type_name'][:29]:<30}{status_color}{req['status']:<12}{Style.RESET_ALL}{req['response_due']:<12}")

    def update_tracker(self, req_id, status, notes=""):
        for req in self.tracker["requests"]:
            if req["id"] == req_id:
                req["status"] = status
                if notes:
                    req["notes"] = notes
                self._save_tracker()
                print(f"{Fore.GREEN}[+] Updated request #{req_id} to '{status}'{Style.RESET_ALL}")
                return
        print(f"{Fore.RED}[!] Request #{req_id} not found{Style.RESET_ALL}")

    def run(self, args):
        if args.command == "list":
            self.list_tracker()
            return
        if args.command == "update":
            self.update_tracker(args.id, args.status, args.notes or "")
            return

        state_info = self._get_state_info(args.state)
        request_type = args.type

        print(BANNER)
        print(f"{Fore.CYAN}[*] Agency: {args.agency}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] State: {state_info['name']} ({args.state.upper()}){Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Law: {state_info['law_name']} — {state_info['statute']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Request Type: {self.REQUEST_TYPES[request_type]['name']}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Response Due: {state_info['response_days']} business days{Style.RESET_ALL}")
        print("-" * 80)

        context = self._build_context(args, state_info, request_type)

        # Determine output path
        safe_agency = "".join(c if c.isalnum() else "_" for c in args.agency)[:30]
        if args.output:
            output_path = Path(args.output)
        else:
            ext = "pdf" if args.format == "pdf" else "html" if args.format == "html" else "txt"
            output_path = Path(f"foia_{safe_agency}_{request_type}_{datetime.now().strftime('%Y%m%d')}.{ext}")

        # Generate
        if args.format == "pdf":
            if self.generate_pdf(request_type, context, output_path):
                print(f"{Fore.GREEN}[+] PDF generated: {output_path}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] Falling back to text format{Style.RESET_ALL}")
                output_path = output_path.with_suffix(".txt")
                text = self.generate_text(request_type, context)
                with open(output_path, "w") as f:
                    f.write(text)
                print(f"{Fore.GREEN}[+] Text generated: {output_path}{Style.RESET_ALL}")
        elif args.format == "html":
            self.generate_html(request_type, context, output_path)
            print(f"{Fore.GREEN}[+] HTML generated: {output_path}{Style.RESET_ALL}")
        else:
            text = self.generate_text(request_type, context)
            with open(output_path, "w") as f:
                f.write(text)
            print(f"{Fore.GREEN}[+] Text generated: {output_path}{Style.RESET_ALL}")

        # Track
        if not args.no_track:
            req_id = self.add_to_tracker(args, request_type, output_path)
            print(f"{Fore.CYAN}[*] Tracked as request #{req_id}{Style.RESET_ALL}")

        # Print preview
        if args.preview:
            print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}PREVIEW:{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
            print(self.generate_text(request_type, context)[:2000])
            print(f"{Fore.CYAN}... [truncated]{Style.RESET_ALL}")


def main():
    parser = argparse.ArgumentParser(
        description="FOIA Request Auto-Generator for ALPR Transparency",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a contract request
  python foia_generator.py generate -a "Springfield Police Department" -s IL -t contract -n "Jane Doe" -e "jane@example.com"

  # Generate all request types as a package
  python foia_generator.py generate -a "Austin PD" -s TX -t all -n "John Smith" -e "john@example.com" --format pdf

  # List tracked requests
  python foia_generator.py list

  # Update request status
  python foia_generator.py update --id 1 --status "Fulfilled"
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate a FOIA request")
    gen_parser.add_argument("-a", "--agency", required=True, help="Target agency name (e.g., 'Chicago Police Department')")
    gen_parser.add_argument("-s", "--state", required=True, help="State code (e.g., IL, TX, CA)")
    gen_parser.add_argument("-t", "--type", choices=list(FOIARequestGenerator.REQUEST_TYPES.keys()),
                            default="contract", help="Request type (default: contract)")
    gen_parser.add_argument("-n", "--name", required=True, help="Your full name")
    gen_parser.add_argument("-e", "--email", required=True, help="Your email address")
    gen_parser.add_argument("-p", "--phone", help="Your phone number")
    gen_parser.add_argument("--address", help="Agency mailing address")
    gen_parser.add_argument("--address-self", help="Your mailing address")
    gen_parser.add_argument("--fee-limit", type=int, default=50, help="Max fee willing to pay without notice (default: $50)")
    gen_parser.add_argument("-o", "--output", help="Output file path")
    gen_parser.add_argument("-f", "--format", choices=["text", "pdf", "html"], default="text",
                            help="Output format (default: text)")
    gen_parser.add_argument("--no-track", action="store_true", help="Do not add to request tracker")
    gen_parser.add_argument("--preview", action="store_true", help="Print preview to console")
    gen_parser.add_argument("--no-banner", action="store_true", help="Suppress banner")

    # List command
    subparsers.add_parser("list", help="List tracked FOIA requests")

    # Update command
    upd_parser = subparsers.add_parser("update", help="Update request status")
    upd_parser.add_argument("--id", type=int, required=True, help="Request ID to update")
    upd_parser.add_argument("--status", required=True,
                            choices=["Submitted", "Pending", "Fulfilled", "Denied", "Appealed", "Overdue"],
                            help="New status")
    upd_parser.add_argument("--notes", help="Additional notes")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    generator = FOIARequestGenerator()

    if args.command == "generate" and args.no_banner:
        global BANNER
        BANNER = ""

    generator.run(args)


if __name__ == "__main__":
    main()
