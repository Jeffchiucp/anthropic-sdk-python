# Django 4.2 → 5.2 Upgrade Toolkit

A comprehensive toolkit for upgrading Django projects from version 4.2 to 5.2 (LTS).

## 📚 What's Included

This toolkit provides everything you need for a successful Django upgrade:

### 1. **DJANGO_MIGRATION_CHECKLIST.md**
   - Complete step-by-step migration checklist
   - Covers Django 5.0, 5.1, and 5.2 changes
   - Organized by severity (Critical, High, Medium, Low)
   - Pre-migration, migration, and post-migration steps
   - Testing and validation procedures

### 2. **django_deprecation_scanner.py**
   - Automated scanner to detect deprecated patterns in your code
   - Scans entire Django projects
   - Identifies issues by severity and category
   - Provides actionable recommendations
   - Exports results as console output, JSON, or Markdown

### 3. **DJANGO_CODE_PATTERNS.md**
   - Before/after code examples for all major changes
   - Covers 12+ different pattern categories
   - Real-world usage examples
   - Quick reference table
   - Testing guidance

### 4. **DJANGO_REFACTORING_EXAMPLES.md**
   - Complete refactoring examples
   - Full Django project migration walkthrough
   - Models, views, admin, and testing patterns
   - Migration automation script

---

## 🚀 Quick Start

### Step 1: Review the Checklist

Start by reading the migration checklist:

```bash
cat DJANGO_MIGRATION_CHECKLIST.md
```

This gives you an overview of all changes needed.

### Step 2: Scan Your Django Project

Run the deprecation scanner on your Django project:

```bash
# Basic scan with console output
python django_deprecation_scanner.py /path/to/your/django/project

# Generate detailed markdown report
python django_deprecation_scanner.py /path/to/your/project --format markdown --output report.md

# Generate JSON report for CI/CD
python django_deprecation_scanner.py /path/to/your/project --format json --output report.json

# Verbose mode to see all files being scanned
python django_deprecation_scanner.py /path/to/your/project --verbose
```

**Example Output:**
```
🔍 Scanning Django project at: /path/to/project
================================================================================
📁 Found 142 Python files to scan

================================================================================
📊 SCAN RESULTS
================================================================================

🔴 Found 23 deprecated patterns:

Summary by Severity:
  🔴 Critical: 8
  🟠 High:     7
  🟡 Medium:   6
  🟢 Low:      2

================================================================================
📂 Settings - Storage (5.2) (2 issues)
================================================================================

🔴 CRITICAL: DEFAULT_FILE_STORAGE is deprecated in Django 5.2
   📁 File: myproject/settings.py:45
   💾 Code: DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
   💡 Fix:  Migrate to STORAGES = {"default": {"BACKEND": "..."}} in settings.py
```

### Step 3: Address Issues by Priority

1. **Critical Issues** - Fix these first (will break in Django 5.1/5.2)
   - Storage settings migration
   - Model.save()/delete() positional arguments
   - Unsaved model instance usage

2. **High Priority** - Fix soon
   - Password hashers
   - Email alternatives
   - Database version upgrades

3. **Medium/Low Priority** - Can be addressed over time
   - Static file finders
   - PostgreSQL aggregates

### Step 4: Reference Code Patterns

While fixing issues, reference the code patterns guide:

```bash
# View specific sections
less DJANGO_CODE_PATTERNS.md

# Search for specific pattern
grep -A 10 "Model.save" DJANGO_CODE_PATTERNS.md
```

### Step 5: Use Refactoring Examples

For complex refactoring, check the examples:

```bash
cat DJANGO_REFACTORING_EXAMPLES.md
```

---

## 📋 Common Issues & Quick Fixes

### Issue 1: Storage Settings

**Scanner Output:**
```
🔴 CRITICAL: DEFAULT_FILE_STORAGE is deprecated in Django 5.2
```

**Quick Fix:**
```python
# In settings.py, replace:
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'

# With:
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
}
```

### Issue 2: Model.save() Positional Arguments

**Scanner Output:**
```
🔴 CRITICAL: Model.save() with positional arguments is not allowed in Django 5.1+
```

**Quick Fix:**
```python
# Replace:
model.save(False)

# With:
model.save(update_fields=['field1', 'field2'])
# or
model.save(force_insert=True)
```

### Issue 3: Email Alternatives

**Scanner Output:**
```
🟠 HIGH: Adding EmailMultiAlternatives.alternatives directly is deprecated
```

**Quick Fix:**
```python
# Replace:
email.alternatives.append((html_content, 'text/html'))

# With:
email.attach_alternative(html_content, 'text/html')
```

---

## 🔧 Automated Migration Tools

### Using django-upgrade

Install and run django-upgrade for automated fixes:

```bash
# Install
pip install django-upgrade

# Run on all Python files
find . -name '*.py' -type f -not -path "*/migrations/*" -not -path "*/venv/*" -exec django-upgrade --target-version 5.2 {} +

# Or use the provided script
chmod +x migrate_to_django_52.sh
./migrate_to_django_52.sh
```

### Custom Migration Script

The `DJANGO_REFACTORING_EXAMPLES.md` includes a migration script:

```bash
#!/bin/bash
# See DJANGO_REFACTORING_EXAMPLES.md for full script

# 1. Create backup branch
git checkout -b django-52-migration

# 2. Update packages
pip install "Django>=5.2,<6.0" django-upgrade argon2-cffi

# 3. Run automated fixes
find . -name '*.py' -exec django-upgrade --target-version 5.2 {} +

# 4. Scan for issues
python django_deprecation_scanner.py . --format markdown --output report.md

# 5. Run checks
python -Wa manage.py check --deploy

# 6. Run tests
python -Wa manage.py test
```

---

## 📊 Scanner Output Formats

### Console Output (Default)

Best for interactive development:

```bash
python django_deprecation_scanner.py /path/to/project
```

Provides colored, formatted output with issue details and recommendations.

### Markdown Report

Best for documentation and sharing:

```bash
python django_deprecation_scanner.py /path/to/project --format markdown --output report.md
```

Generates a markdown file with:
- Summary statistics
- Issues grouped by category
- Code snippets and recommendations

### JSON Report

Best for CI/CD integration:

```bash
python django_deprecation_scanner.py /path/to/project --format json --output report.json
```

Generates structured JSON:
```json
{
  "project_path": "/path/to/project",
  "total_issues": 23,
  "summary": {
    "critical": 8,
    "high": 7,
    "medium": 6,
    "low": 2
  },
  "issues": [
    {
      "file_path": "myapp/models.py",
      "line_number": 42,
      "severity": "critical",
      "category": "ORM - Model Methods (5.1)",
      "description": "...",
      "recommendation": "..."
    }
  ]
}
```

---

## 🧪 Testing Your Migration

### Run Django Checks

```bash
# With deprecation warnings
python -Wa manage.py check --deploy

# Look for specific warnings
python -Wa manage.py check 2>&1 | grep -i "deprecat"
```

### Run Test Suite

```bash
# Run all tests with warnings
python -Wa manage.py test

# Run specific app tests
python -Wa manage.py test myapp

# Run with verbose output
python -Wa manage.py test --verbosity=2
```

### Check Migration Plan

```bash
# See what migrations would run
python manage.py migrate --plan

# Dry run migration
python manage.py migrate --dry-run
```

---

## 🎯 Migration Priority Matrix

| Priority | Action | Timeframe | Impact |
|----------|--------|-----------|--------|
| **Critical** | Storage settings, Model.save()/delete() | Before upgrade | App breaks |
| **High** | Password hashers, Email changes | Week 1 | Security/functionality |
| **Medium** | Static finders, PG aggregates | Week 2-3 | Deprecation warnings |
| **Low** | Documentation, refactoring | Week 4+ | Code quality |

---

## 📖 Documentation Reference

### Official Django Documentation

- [Django 5.2 Release Notes](https://docs.djangoproject.com/en/5.2/releases/5.2/)
- [Django 5.1 Release Notes](https://docs.djangoproject.com/en/5.1/releases/5.1/)
- [Django 5.0 Release Notes](https://docs.djangoproject.com/en/5.0/releases/5.0/)
- [Django Deprecation Timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/)
- [How to Upgrade Django](https://docs.djangoproject.com/en/5.2/howto/upgrade-version/)

### Community Resources

- [django-upgrade GitHub](https://github.com/adamchainz/django-upgrade)
- [Upgrade Django Website](https://upgradedjango.com/)
- [Django Packages](https://djangopackages.org/)

---

## 🤝 Contributing

Found an issue or want to add more patterns? The scanner can be extended with new patterns in the `_initialize_patterns()` method.

---

## 📝 Checklist Summary

- [ ] Read DJANGO_MIGRATION_CHECKLIST.md
- [ ] Run django_deprecation_scanner.py on your project
- [ ] Fix Critical issues (storage, model methods)
- [ ] Fix High priority issues (passwords, email)
- [ ] Update Python to 3.10+
- [ ] Update PostgreSQL to 14+ (if applicable)
- [ ] Migrate storage settings to STORAGES dict
- [ ] Update PASSWORD_HASHERS
- [ ] Fix Model.save()/delete() calls
- [ ] Run django-upgrade tool
- [ ] Run python -Wa manage.py check --deploy
- [ ] Run full test suite
- [ ] Review Medium/Low priority issues
- [ ] Update documentation
- [ ] Deploy to staging
- [ ] Deploy to production

---

## 🆘 Getting Help

If you encounter issues:

1. Check the DJANGO_CODE_PATTERNS.md for specific examples
2. Review the DJANGO_REFACTORING_EXAMPLES.md for complete workflows
3. Run the scanner with `--verbose` flag for more details
4. Check Django's official documentation
5. Search Django Forum or Stack Overflow

---

## 📄 License

This toolkit is provided as-is for helping with Django upgrades.

**Last Updated**: 2025-11-17
**Target Django Version**: 5.2 (LTS)
**Compatible From**: Django 4.2 (LTS)
