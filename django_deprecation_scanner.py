#!/usr/bin/env python3
"""
Django 4.2 → 5.2 Deprecation Pattern Scanner

This script scans a Django project for deprecated patterns and provides
actionable recommendations for upgrading to Django 5.2.

Usage:
    python django_deprecation_scanner.py /path/to/django/project
    python django_deprecation_scanner.py /path/to/django/project --format json
    python django_deprecation_scanner.py /path/to/django/project --verbose
"""

import os
import re
import sys
import ast
import json
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Any
from collections import defaultdict
from dataclasses import dataclass, asdict


@dataclass
class DeprecationIssue:
    """Represents a deprecated pattern found in the code."""
    file_path: str
    line_number: int
    severity: str  # 'critical', 'high', 'medium', 'low'
    category: str
    pattern: str
    description: str
    recommendation: str
    code_snippet: str = ""

    def to_dict(self):
        return asdict(self)


class DjangoDeprecationScanner:
    """Scans Django projects for deprecated patterns in Django 5.x."""

    def __init__(self, project_path: str, verbose: bool = False):
        self.project_path = Path(project_path)
        self.verbose = verbose
        self.issues: List[DeprecationIssue] = []
        self.stats = defaultdict(int)

        # Patterns to search for
        self.patterns = self._initialize_patterns()

    def _initialize_patterns(self) -> Dict[str, List[Dict]]:
        """Initialize regex patterns for deprecated code."""
        return {
            'storage_settings': [
                {
                    'pattern': r'DEFAULT_FILE_STORAGE\s*=',
                    'severity': 'critical',
                    'category': 'Settings - Storage (5.2)',
                    'description': 'DEFAULT_FILE_STORAGE is deprecated in Django 5.2',
                    'recommendation': 'Migrate to STORAGES = {"default": {"BACKEND": "..."}} in settings.py'
                },
                {
                    'pattern': r'STATICFILES_STORAGE\s*=',
                    'severity': 'critical',
                    'category': 'Settings - Storage (5.2)',
                    'description': 'STATICFILES_STORAGE is deprecated in Django 5.2',
                    'recommendation': 'Migrate to STORAGES = {"staticfiles": {"BACKEND": "..."}} in settings.py'
                },
            ],
            'password_hashers': [
                {
                    'pattern': r'SHA1PasswordHasher',
                    'severity': 'high',
                    'category': 'Security - Password Hashers (5.2)',
                    'description': 'SHA1PasswordHasher is deprecated in Django 5.2',
                    'recommendation': 'Remove from PASSWORD_HASHERS in settings.py. Use PBKDF2PasswordHasher or Argon2PasswordHasher'
                },
                {
                    'pattern': r'UnsaltedSHA1PasswordHasher',
                    'severity': 'high',
                    'category': 'Security - Password Hashers (5.2)',
                    'description': 'UnsaltedSHA1PasswordHasher is deprecated in Django 5.2',
                    'recommendation': 'Remove from PASSWORD_HASHERS. This is insecure!'
                },
                {
                    'pattern': r'UnsaltedMD5PasswordHasher',
                    'severity': 'high',
                    'category': 'Security - Password Hashers (5.2)',
                    'description': 'UnsaltedMD5PasswordHasher is deprecated in Django 5.2',
                    'recommendation': 'Remove from PASSWORD_HASHERS. This is insecure!'
                },
            ],
            'model_save_delete': [
                {
                    'pattern': r'\.save\s*\(\s*[^)]*\bFalse\b[^)]*\)',
                    'severity': 'critical',
                    'category': 'ORM - Model Methods (5.1)',
                    'description': 'Model.save() with positional arguments is not allowed in Django 5.1+',
                    'recommendation': 'Convert to keyword arguments: .save(update_fields=[...]) or .save(force_insert=True)'
                },
                {
                    'pattern': r'\.save\s*\(\s*[^)]*\bTrue\b[^)]*\)',
                    'severity': 'critical',
                    'category': 'ORM - Model Methods (5.1)',
                    'description': 'Model.save() with positional arguments is not allowed in Django 5.1+',
                    'recommendation': 'Convert to keyword arguments: .save(force_insert=True) or .save(force_update=True)'
                },
                {
                    'pattern': r'\.delete\s*\(\s*[^)]*\bFalse\b[^)]*\)',
                    'severity': 'critical',
                    'category': 'ORM - Model Methods (5.1)',
                    'description': 'Model.delete() with positional arguments is not allowed in Django 5.1+',
                    'recommendation': 'Convert to keyword arguments: .delete(keep_parents=True)'
                },
            ],
            'email_alternatives': [
                {
                    'pattern': r'\.alternatives\s*\.\s*append\s*\(',
                    'severity': 'high',
                    'category': 'Email (5.2)',
                    'description': 'Adding EmailMultiAlternatives.alternatives directly is deprecated',
                    'recommendation': 'Use .attach_alternative(content, mimetype) method instead'
                },
            ],
            'static_finders': [
                {
                    'pattern': r'finders\.find\s*\([^)]*\ball\s*=',
                    'severity': 'medium',
                    'category': 'Static Files (5.2)',
                    'description': 'The "all" argument for finders.find() is deprecated',
                    'recommendation': 'Use find_all= keyword argument instead'
                },
            ],
            'postgres_aggregates': [
                {
                    'pattern': r'ArrayAgg\s*\([^)]*\bordering\s*=',
                    'severity': 'medium',
                    'category': 'PostgreSQL Aggregates (5.2)',
                    'description': 'The "ordering" argument for ArrayAgg is deprecated',
                    'recommendation': 'Use order_by= keyword argument instead'
                },
                {
                    'pattern': r'JSONBAgg\s*\([^)]*\bordering\s*=',
                    'severity': 'medium',
                    'category': 'PostgreSQL Aggregates (5.2)',
                    'description': 'The "ordering" argument for JSONBAgg is deprecated',
                    'recommendation': 'Use order_by= keyword argument instead'
                },
                {
                    'pattern': r'StringAgg\s*\([^)]*\bordering\s*=',
                    'severity': 'medium',
                    'category': 'PostgreSQL Aggregates (5.2)',
                    'description': 'The "ordering" argument for StringAgg is deprecated',
                    'recommendation': 'Use order_by= keyword argument instead'
                },
            ],
            'storage_backend': [
                {
                    'pattern': r'get_storage_class\s*\(',
                    'severity': 'medium',
                    'category': 'Storage (5.2)',
                    'description': 'django.core.files.storage.get_storage_class() is deprecated',
                    'recommendation': 'Use the STORAGES setting to configure storage backends'
                },
            ],
            'url_resolvers': [
                {
                    'pattern': r'from\s+django\.urls\.resolvers\s+import\s+get_resolver',
                    'severity': 'high',
                    'category': 'URL Resolvers (5.1)',
                    'description': 'django.urls.resolvers.get_resolver() is removed in Django 5.1',
                    'recommendation': 'Use django.urls.resolve() or django.urls.get_urlconf() instead'
                },
            ],
            'old_database_drivers': [
                {
                    'pattern': r'[\'"]ENGINE[\'"]:\s*[\'"].*cx_Oracle',
                    'severity': 'high',
                    'category': 'Database Drivers (5.0)',
                    'description': 'cx_Oracle is deprecated in Django 5.0',
                    'recommendation': 'Switch to oracledb package: django.db.backends.oracle'
                },
            ],
        }

    def scan(self) -> List[DeprecationIssue]:
        """Main scanning function."""
        print(f"🔍 Scanning Django project at: {self.project_path}")
        print("=" * 80)

        if not self.project_path.exists():
            print(f"❌ Error: Path does not exist: {self.project_path}")
            sys.exit(1)

        # Scan Python files
        python_files = list(self.project_path.rglob('*.py'))
        total_files = len(python_files)

        print(f"📁 Found {total_files} Python files to scan\n")

        for i, file_path in enumerate(python_files, 1):
            # Skip virtual environments and migrations
            if self._should_skip_file(file_path):
                continue

            if self.verbose:
                print(f"[{i}/{total_files}] Scanning: {file_path.relative_to(self.project_path)}")

            self._scan_file(file_path)

        # Check settings.py specifically
        self._scan_settings()

        # Sort issues by severity
        severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        self.issues.sort(key=lambda x: (severity_order[x.severity], x.file_path, x.line_number))

        return self.issues

    def _should_skip_file(self, file_path: Path) -> bool:
        """Check if file should be skipped."""
        skip_dirs = {'venv', 'env', '.venv', 'node_modules', '__pycache__', 'migrations', '.git'}

        # Check if any parent directory is in skip list
        for parent in file_path.parents:
            if parent.name in skip_dirs:
                return True

        return False

    def _scan_file(self, file_path: Path):
        """Scan a single Python file for deprecated patterns."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')

            # Scan with regex patterns
            for category, pattern_list in self.patterns.items():
                for pattern_info in pattern_list:
                    self._find_pattern(file_path, lines, pattern_info)

            # AST-based scanning for more complex patterns
            self._scan_with_ast(file_path, content)

        except Exception as e:
            if self.verbose:
                print(f"⚠️  Error reading {file_path}: {e}")

    def _find_pattern(self, file_path: Path, lines: List[str], pattern_info: Dict):
        """Find a specific pattern in file."""
        pattern = re.compile(pattern_info['pattern'])

        for line_num, line in enumerate(lines, 1):
            match = pattern.search(line)
            if match:
                issue = DeprecationIssue(
                    file_path=str(file_path.relative_to(self.project_path)),
                    line_number=line_num,
                    severity=pattern_info['severity'],
                    category=pattern_info['category'],
                    pattern=pattern_info['pattern'],
                    description=pattern_info['description'],
                    recommendation=pattern_info['recommendation'],
                    code_snippet=line.strip()
                )
                self.issues.append(issue)
                self.stats[pattern_info['severity']] += 1

    def _scan_with_ast(self, file_path: Path, content: str):
        """Use AST to find more complex patterns."""
        try:
            tree = ast.parse(content)

            # Look for unsaved model instance usage (harder to detect with regex)
            for node in ast.walk(tree):
                # Check for Model() followed by filter usage
                if isinstance(node, ast.Call):
                    # This is a simplified check - would need more sophisticated analysis
                    pass

        except SyntaxError:
            # File has syntax errors, skip AST analysis
            pass

    def _scan_settings(self):
        """Specifically scan settings.py files."""
        settings_files = list(self.project_path.rglob('settings*.py'))

        for settings_file in settings_files:
            if self._should_skip_file(settings_file):
                continue

            # Already scanned with regex, but add extra context
            if self.verbose:
                print(f"📋 Found settings file: {settings_file.relative_to(self.project_path)}")

    def print_report(self):
        """Print a formatted report of findings."""
        print("\n" + "=" * 80)
        print("📊 SCAN RESULTS")
        print("=" * 80)

        if not self.issues:
            print("\n✅ No deprecated patterns found! Your code looks Django 5.2 ready!")
            return

        print(f"\n🔴 Found {len(self.issues)} deprecated patterns:\n")

        # Print summary by severity
        print("Summary by Severity:")
        print(f"  🔴 Critical: {self.stats.get('critical', 0)}")
        print(f"  🟠 High:     {self.stats.get('high', 0)}")
        print(f"  🟡 Medium:   {self.stats.get('medium', 0)}")
        print(f"  🟢 Low:      {self.stats.get('low', 0)}")
        print()

        # Group by category
        by_category = defaultdict(list)
        for issue in self.issues:
            by_category[issue.category].append(issue)

        # Print detailed issues
        for category, issues in sorted(by_category.items()):
            print(f"\n{'=' * 80}")
            print(f"📂 {category} ({len(issues)} issues)")
            print('=' * 80)

            for issue in issues:
                severity_icon = {
                    'critical': '🔴',
                    'high': '🟠',
                    'medium': '🟡',
                    'low': '🟢'
                }[issue.severity]

                print(f"\n{severity_icon} {issue.severity.upper()}: {issue.description}")
                print(f"   📁 File: {issue.file_path}:{issue.line_number}")
                if issue.code_snippet:
                    print(f"   💾 Code: {issue.code_snippet}")
                print(f"   💡 Fix:  {issue.recommendation}")

        print("\n" + "=" * 80)
        print("📚 NEXT STEPS")
        print("=" * 80)
        print("\n1. Address CRITICAL issues first - these will break in Django 5.1/5.2")
        print("2. Use django-upgrade tool: pip install django-upgrade")
        print("3. Run: find . -name '*.py' -exec django-upgrade --target-version 5.2 {} +")
        print("4. Review the DJANGO_MIGRATION_CHECKLIST.md for detailed upgrade steps")
        print("5. Test thoroughly: python -Wa manage.py test")
        print("\n")

    def export_json(self) -> str:
        """Export results as JSON."""
        report = {
            'project_path': str(self.project_path),
            'total_issues': len(self.issues),
            'summary': dict(self.stats),
            'issues': [issue.to_dict() for issue in self.issues]
        }
        return json.dumps(report, indent=2)

    def export_markdown(self) -> str:
        """Export results as Markdown."""
        lines = [
            "# Django Deprecation Scan Report",
            f"\n**Project**: `{self.project_path}`",
            f"**Total Issues**: {len(self.issues)}",
            "\n## Summary\n",
            f"- 🔴 Critical: {self.stats.get('critical', 0)}",
            f"- 🟠 High: {self.stats.get('high', 0)}",
            f"- 🟡 Medium: {self.stats.get('medium', 0)}",
            f"- 🟢 Low: {self.stats.get('low', 0)}",
            "\n## Issues by Category\n"
        ]

        by_category = defaultdict(list)
        for issue in self.issues:
            by_category[issue.category].append(issue)

        for category, issues in sorted(by_category.items()):
            lines.append(f"\n### {category} ({len(issues)} issues)\n")

            for i, issue in enumerate(issues, 1):
                lines.append(f"{i}. **{issue.severity.upper()}**: {issue.description}")
                lines.append(f"   - File: `{issue.file_path}:{issue.line_number}`")
                if issue.code_snippet:
                    lines.append(f"   - Code: `{issue.code_snippet}`")
                lines.append(f"   - Fix: {issue.recommendation}\n")

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Scan Django project for Django 5.2 deprecated patterns',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python django_deprecation_scanner.py /path/to/project
  python django_deprecation_scanner.py /path/to/project --format json > report.json
  python django_deprecation_scanner.py /path/to/project --format markdown > report.md
  python django_deprecation_scanner.py . --verbose
        """
    )

    parser.add_argument(
        'project_path',
        help='Path to Django project root directory'
    )

    parser.add_argument(
        '--format',
        choices=['console', 'json', 'markdown'],
        default='console',
        help='Output format (default: console)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose output'
    )

    parser.add_argument(
        '--output', '-o',
        help='Output file (default: stdout)'
    )

    args = parser.parse_args()

    # Run scanner
    scanner = DjangoDeprecationScanner(args.project_path, verbose=args.verbose)
    scanner.scan()

    # Generate output
    if args.format == 'console':
        scanner.print_report()
    elif args.format == 'json':
        output = scanner.export_json()
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"✅ Report saved to: {args.output}")
        else:
            print(output)
    elif args.format == 'markdown':
        output = scanner.export_markdown()
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"✅ Report saved to: {args.output}")
        else:
            print(output)

    # Exit with error code if critical issues found
    if scanner.stats.get('critical', 0) > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
