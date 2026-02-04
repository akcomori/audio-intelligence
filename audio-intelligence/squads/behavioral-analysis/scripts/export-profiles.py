#!/usr/bin/env python3

"""
Audio Intelligence - Profile Export Utility
Export behavioral profiles to various formats (PDF, CSV, JSON)
"""

import argparse
import json
import os
import sys
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import yaml

# Color codes
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

class ProfileExporter:
    """Export behavioral profiles to multiple formats"""

    def __init__(self, profiles_dir: str = None, output_dir: str = None):
        """Initialize exporter"""
        if profiles_dir is None:
            project_root = Path(__file__).parent.parent.parent.parent
            profiles_dir = project_root / "data" / "profiles"

        if output_dir is None:
            output_dir = Path.cwd() / "exports"

        self.profiles_dir = Path(profiles_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def log_info(self, message: str):
        """Log info message"""
        print(f"{GREEN}[INFO]{NC} {message}")

    def log_warn(self, message: str):
        """Log warning message"""
        print(f"{YELLOW}[WARN]{NC} {message}")

    def log_error(self, message: str):
        """Log error message"""
        print(f"{RED}[ERROR]{NC} {message}")

    def log_debug(self, message: str):
        """Log debug message"""
        print(f"{BLUE}[DEBUG]{NC} {message}")

    def load_profiles(self) -> Dict[str, Any]:
        """Load all profiles from YAML files"""
        profiles = {}

        if not self.profiles_dir.exists():
            self.log_warn(f"Profiles directory not found: {self.profiles_dir}")
            return profiles

        for yaml_file in self.profiles_dir.glob("*.yaml"):
            try:
                with open(yaml_file, 'r') as f:
                    profile = yaml.safe_load(f)
                    person_id = yaml_file.stem
                    profiles[person_id] = profile
                    self.log_debug(f"Loaded profile: {person_id}")
            except Exception as e:
                self.log_warn(f"Failed to load {yaml_file.name}: {e}")

        return profiles

    def export_to_json(self, profiles: Dict[str, Any], filename: str = None):
        """Export profiles to JSON format"""
        if filename is None:
            filename = f"profiles-export-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"

        filepath = self.output_dir / filename

        try:
            data = {
                "exported": datetime.now().isoformat(),
                "total_profiles": len(profiles),
                "profiles": profiles
            }

            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)

            self.log_info(f"Exported to JSON: {filepath}")
            return True
        except Exception as e:
            self.log_error(f"Failed to export JSON: {e}")
            return False

    def export_to_csv(self, profiles: Dict[str, Any], filename: str = None):
        """Export profiles summary to CSV"""
        if filename is None:
            filename = f"profiles-summary-{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"

        filepath = self.output_dir / filename

        try:
            rows = []

            for person_id, profile in profiles.items():
                row = {
                    'person_id': person_id,
                    'name': profile.get('name', 'N/A'),
                    'description': profile.get('description', ''),
                    'created': profile.get('created_at', 'N/A'),
                    'last_analysis': profile.get('last_analysis_date', 'N/A'),
                    'total_analyses': len(profile.get('analyses', [])),
                }

                # Add latest analysis info if available
                if profile.get('latest_analysis'):
                    latest = profile['latest_analysis']
                    row.update({
                        'disc_profile': latest.get('disc', {}).get('profile', 'N/A'),
                        'mbti_type': latest.get('mbti', {}).get('type', 'N/A'),
                        'enneagram_type': latest.get('enneagram', {}).get('type', 'N/A'),
                        'avg_confidence': latest.get('confidence_summary', {}).get('average', 'N/A'),
                    })

                rows.append(row)

            if not rows:
                self.log_warn("No profiles to export")
                return False

            # Get all possible keys
            fieldnames = set()
            for row in rows:
                fieldnames.update(row.keys())
            fieldnames = sorted(list(fieldnames))

            with open(filepath, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

            self.log_info(f"Exported to CSV: {filepath}")
            return True
        except Exception as e:
            self.log_error(f"Failed to export CSV: {e}")
            return False

    def export_to_markdown(self, profiles: Dict[str, Any], filename: str = None):
        """Export profiles to Markdown format"""
        if filename is None:
            filename = f"profiles-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.md"

        filepath = self.output_dir / filename

        try:
            content = []
            content.append("# Behavioral Profiles Report\n")
            content.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            content.append(f"**Total Profiles**: {len(profiles)}\n\n")

            for person_id, profile in sorted(profiles.items()):
                content.append(f"## {profile.get('name', person_id)}\n")
                content.append(f"**ID**: `{person_id}`\n\n")

                if profile.get('description'):
                    content.append(f"**Description**: {profile['description']}\n\n")

                content.append(f"**Created**: {profile.get('created_at', 'N/A')}\n")
                content.append(f"**Last Analysis**: {profile.get('last_analysis_date', 'N/A')}\n")
                content.append(f"**Total Analyses**: {len(profile.get('analyses', []))}\n\n")

                # Latest analysis
                if profile.get('latest_analysis'):
                    latest = profile['latest_analysis']
                    content.append("### Latest Analysis\n\n")

                    if latest.get('disc'):
                        disc = latest['disc']
                        content.append(f"**DISC**: {disc.get('profile', 'N/A')}\n")
                        content.append(f"- Confidence: {disc.get('confidence', 0):.1%}\n")

                    if latest.get('mbti'):
                        mbti = latest['mbti']
                        content.append(f"**MBTI**: {mbti.get('type', 'N/A')}\n")
                        content.append(f"- Confidence: {mbti.get('confidence', 0):.1%}\n")

                    if latest.get('enneagram'):
                        enn = latest['enneagram']
                        wing = f"w{enn.get('wing')}" if enn.get('wing') else ""
                        content.append(f"**Enneagram**: Type {enn.get('type', 'N/A')} {wing}\n")
                        content.append(f"- Confidence: {enn.get('confidence', 0):.1%}\n")

                    avg_conf = latest.get('confidence_summary', {}).get('average', 0)
                    content.append(f"\n**Average Confidence**: {avg_conf:.1%}\n\n")

                content.append("---\n\n")

            with open(filepath, 'w') as f:
                f.writelines(content)

            self.log_info(f"Exported to Markdown: {filepath}")
            return True
        except Exception as e:
            self.log_error(f"Failed to export Markdown: {e}")
            return False

    def generate_report(self, profiles: Dict[str, Any]) -> str:
        """Generate summary report"""
        lines = []
        lines.append("\n" + "=" * 60)
        lines.append("PROFILE EXPORT SUMMARY")
        lines.append("=" * 60)
        lines.append(f"\nTotal profiles: {len(profiles)}")

        # Statistics
        total_analyses = sum(len(p.get('analyses', [])) for p in profiles.values())
        lines.append(f"Total analyses: {total_analyses}")

        # Framework distribution
        disc_count = sum(1 for p in profiles.values() if p.get('latest_analysis', {}).get('disc'))
        mbti_count = sum(1 for p in profiles.values() if p.get('latest_analysis', {}).get('mbti'))
        enn_count = sum(1 for p in profiles.values() if p.get('latest_analysis', {}).get('enneagram'))

        lines.append(f"\nFramework Coverage:")
        lines.append(f"  DISC: {disc_count} profiles")
        lines.append(f"  MBTI: {mbti_count} profiles")
        lines.append(f"  Enneagram: {enn_count} profiles")

        # Average confidence
        confidences = []
        for p in profiles.values():
            avg_conf = p.get('latest_analysis', {}).get('confidence_summary', {}).get('average')
            if avg_conf is not None:
                confidences.append(avg_conf)

        if confidences:
            avg = sum(confidences) / len(confidences)
            lines.append(f"\nAverage Confidence: {avg:.1%}")

        lines.append(f"\nExport Location: {self.output_dir}")
        lines.append("=" * 60 + "\n")

        return "\n".join(lines)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Export behavioral profiles to multiple formats"
    )

    parser.add_argument(
        "--profiles-dir",
        help="Directory containing profile YAML files"
    )

    parser.add_argument(
        "--output-dir",
        help="Output directory for exports",
        default="./exports"
    )

    parser.add_argument(
        "--format",
        choices=["json", "csv", "markdown", "all"],
        default="all",
        help="Export format(s)"
    )

    parser.add_argument(
        "--json-file",
        help="JSON export filename"
    )

    parser.add_argument(
        "--csv-file",
        help="CSV export filename"
    )

    parser.add_argument(
        "--markdown-file",
        help="Markdown export filename"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output"
    )

    args = parser.parse_args()

    print(f"{BLUE}╔════════════════════════════════════════════════════════════╗{NC}")
    print(f"{BLUE}║ Audio Intelligence - Profile Export Utility{NC}")
    print(f"{BLUE}╚════════════════════════════════════════════════════════════╝{NC}")
    print()

    # Initialize exporter
    exporter = ProfileExporter(
        profiles_dir=args.profiles_dir,
        output_dir=args.output_dir
    )

    # Load profiles
    print(f"{YELLOW}Loading profiles from: {exporter.profiles_dir}{NC}")
    profiles = exporter.load_profiles()

    if not profiles:
        exporter.log_error("No profiles found to export")
        sys.exit(1)

    exporter.log_info(f"Loaded {len(profiles)} profiles")
    print()

    # Export
    success_count = 0

    if args.format in ["json", "all"]:
        if exporter.export_to_json(profiles, args.json_file):
            success_count += 1

    if args.format in ["csv", "all"]:
        if exporter.export_to_csv(profiles, args.csv_file):
            success_count += 1

    if args.format in ["markdown", "all"]:
        if exporter.export_to_markdown(profiles, args.markdown_file):
            success_count += 1

    print()

    # Report
    print(exporter.generate_report(profiles))

    if success_count == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
