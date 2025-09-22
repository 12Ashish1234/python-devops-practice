import os
import re
from datetime import datetime

# Configuration
LOG_DIR = "/var/log"
OUTPUT_REPORT_FILE = "reports/log_analysis_report.txt"
KEYWORDS_TO_SEARCH = ["ERROR", "CRITICAL", "FAILED", "WARNING"]  # Customize keywords


def parse_log_file(filepath, keywords):
    """Parses a single log file for specified keywords."""
    found_entries = []
    try:
        with open(filepath, "r", errors="ignore") as f:
            for line_num, line in enumerate(f, 1):
                for keyword in keywords:
                    if re.search(
                        r"\b" + re.escape(keyword) + r"\b", line, re.IGNORECASE
                    ):
                        found_entries.append(
                            f"[{keyword}] {filepath}:{line_num}: {line.strip()}"
                        )
                        break  # Avoid duplicate entries for multiple keywords in one line
    except Exception as e:
        found_entries.append(f"Error reading {filepath}: {e}")
    return found_entries


def generate_report(all_found_entries, output_file):
    """Generates a report from the parsed log entries."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w") as out_f:
        out_f.write(f"Log Analysis Report - Generated on: {datetime.now()}\n")
        out_f.write(f"Searching for keywords: {', '.join(KEYWORDS_TO_SEARCH)}\n\n")

        if not all_found_entries:
            out_f.write("No relevant entries found.\n")
        else:
            for entry in all_found_entries:
                out_f.write(entry + "\n")
    print(f"Analysis complete. Report saved to {output_file}")


def main():
    all_found_entries = []

    for root, _, files in os.walk(LOG_DIR):
        for filename in files:
            # Filter out compressed or binary files if necessary
            if filename.endswith(
                (".log", ".syslog", ".messages")
            ) and not filename.endswith((".gz", ".bz2", ".zip")):
                filepath = os.path.join(root, filename)
                print(f"Processing: {filepath}")
                entries = parse_log_file(filepath, KEYWORDS_TO_SEARCH)
                all_found_entries.extend(entries)

    generate_report(all_found_entries, OUTPUT_REPORT_FILE)


if __name__ == "__main__":
    main()
