# Django 4.2 → 5.2 Migration Checklist

## Overview
This comprehensive checklist guides you through upgrading from Django 4.2 to Django 5.2 (LTS), covering all intermediate versions (5.0, 5.1, 5.2).

---

## Pre-Migration Steps

### 1. Environment Assessment
- [ ] **Python Version Check**
  - Current: `python --version`
  - Required: Python 3.10+ (Django 5.x drops 3.8 and 3.9)
  - Supported: 3.10, 3.11, 3.12, 3.13, 3.14
  - Action: Upgrade Python if necessary

- [ ] **Database Version Check**
  - PostgreSQL: Must be 14+ (dropped support for 13)
  - MySQL/MariaDB: MariaDB 10.5+
  - SQLite: 3.31.0+
  - Oracle: oracledb 2.3.0+

- [ ] **Dependency Audit**
  - Run: `pip list --outdated`
  - Check all third-party packages for Django 5.2 compatibility
  - Review: https://djangopackages.org/ for compatibility info

### 2. Backup & Safety
- [ ] Create full database backup
- [ ] Commit all current changes to version control
- [ ] Create a new feature branch: `git checkout -b upgrade/django-5.2`
- [ ] Document current Django version: `python -m django --version`

### 3. Test Coverage
- [ ] Run existing test suite: `python manage.py test`
- [ ] Document test results (passing/failing tests)
- [ ] Ensure test coverage is adequate (aim for 80%+)

---

## Phase 1: Django 5.0 Breaking Changes

### Python & Core Changes
- [ ] **Python Support** (5.0)
  - Dropped: Python 3.8, 3.9
  - Added: Python 3.12 support
  - Action: Update CI/CD pipelines

- [ ] **PBKDF2 Password Hasher** (5.0)
  - Default iteration count increased: 600,000 → 720,000
  - Impact: Password hashing will be slower (more secure)
  - Action: Test authentication performance

### Database Changes (5.0)
- [ ] **cx_Oracle Deprecation**
  - Deprecated: `cx_Oracle` support
  - Replacement: Use `oracledb` package
  - Action: Update Oracle database connections if applicable

### ORM & Model Changes (5.0)
- [ ] **Aggregation Changes**
  - Deprecated: Passing positional arguments to aggregates
  - Action: Convert to keyword arguments
  ```python
  # OLD
  Model.objects.aggregate(Count('field'))
  # NEW
  Model.objects.aggregate(count=Count('field'))
  ```

---

## Phase 2: Django 5.1 Breaking Changes

### Database Support (5.1)
- [ ] **MariaDB** (5.1)
  - Minimum version: 10.5+
  - Action: Upgrade if using MariaDB 10.4 or lower

- [ ] **PostgreSQL** (5.1)
  - Minimum version: 13+
  - Action: Upgrade if using PostgreSQL 12 or lower

- [ ] **SQLite** (5.1)
  - Minimum version: 3.31.0+
  - Action: Check version with `python -c "import sqlite3; print(sqlite3.sqlite_version)"`

### Model & ORM Changes (5.1)
- [ ] **Model.save() & Model.delete()** (5.1 - CRITICAL)
  - Breaking: No longer accept positional arguments
  - Action: Convert all calls to keyword arguments
  ```python
  # OLD (will break)
  model.save(False)
  model.delete(False)

  # NEW (required)
  model.save(update_fields=['field1'])
  model.delete(keep_parents=True)
  ```

- [ ] **FileField Validation** (5.1)
  - Breaking: Raises `FieldError` when saving file without name
  - Action: Ensure all file uploads have names

- [ ] **ImageField Behavior** (5.1)
  - Changed: `update_dimension_fields(force=True)` no longer called after save
  - Action: Manually call if needed after saving images

### Admin Changes (5.1)
- [ ] **delete_selected Action** (5.1)
  - Changed: Now uses `QuerySet.bulk_create()`
  - Impact: `pre_save` and `post_save` signals for LogEntry not sent
  - Action: Update custom admin actions relying on these signals

- [ ] **JavaScript Files** (5.1)
  - Removed: `collapse.js` (no longer needed)
  - Action: Remove references if you've customized admin JS

### URL Resolvers (5.1)
- [ ] **URL Converter Changes** (5.1)
  - Removed: `django.urls.resolvers.get_resolver()` (undocumented)
  - Breaking: Overriding registered URL converters no longer allowed
  - Action: Remove any custom URL converter overrides

### GDAL Support (5.1)
- [ ] **GIS/GDAL** (5.1)
  - Removed: Support for GDAL 2.4
  - Minimum: GDAL 2.5+
  - Action: Upgrade GDAL if using GeoDjango

### Minimum Dependency Versions (5.1)
- [ ] **asgiref** (5.1)
  - Minimum: 3.8.1 (was 3.7.0)
  - Action: `pip install "asgiref>=3.8.1"`

---

## Phase 3: Django 5.2 Breaking Changes & Deprecations

### Database Changes (5.2)
- [ ] **PostgreSQL** (5.2 - CRITICAL)
  - Minimum version: 14+
  - Dropped: PostgreSQL 13 support
  - Action: Upgrade PostgreSQL before Django upgrade

- [ ] **MySQL Character Set** (5.2 - IMPORTANT)
  - Changed: Default charset `utf8` → `utf8mb4`
  - Impact: Affects new connections and tables
  - Action: Audit existing tables, consider migration
  ```python
  # In settings.py - explicitly set if needed
  DATABASES = {
      'default': {
          'OPTIONS': {
              'charset': 'utf8mb4',
          }
      }
  }
  ```

- [ ] **Oracle Database** (5.2)
  - Minimum: oracledb 2.3.0 (was 1.3.2)
  - Action: `pip install "oracledb>=2.3.0"`

### Storage Settings (5.2 - CRITICAL DEPRECATION)
- [ ] **File Storage Settings** (5.2)
  ```python
  # OLD (deprecated - will be removed in Django 6.0)
  DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
  STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.StaticFilesStorage'

  # NEW (required)
  STORAGES = {
      "default": {
          "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
      },
      "staticfiles": {
          "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
      },
  }
  ```
  - Action: Migrate all storage settings to `STORAGES` dict
  - Check: `python manage.py check` for deprecation warnings

### Password Hashers (5.2 - SECURITY)
- [ ] **Deprecated Password Hashers** (5.2)
  - Deprecated & will be removed:
    - `SHA1PasswordHasher`
    - `UnsaltedSHA1PasswordHasher`
    - `UnsaltedMD5PasswordHasher`
  ```python
  # In settings.py - Remove these from PASSWORD_HASHERS
  PASSWORD_HASHERS = [
      'django.contrib.auth.hashers.PBKDF2PasswordHasher',
      'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
      'django.contrib.auth.hashers.Argon2PasswordHasher',
      'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
      # Remove: SHA1PasswordHasher, UnsaltedSHA1PasswordHasher, UnsaltedMD5PasswordHasher
  ]
  ```

### ORM & Query Changes (5.2)
- [ ] **Unsaved Model Instances** (5.2 - CRITICAL)
  - Deprecated: Passing unsaved model instances to related filters
  - Will raise: `ValueError` in future versions
  ```python
  # OLD (now deprecated, will error)
  unsaved_author = Author(name="John")
  Book.objects.filter(author=unsaved_author)  # ValueError!

  # NEW (required)
  author = Author.objects.create(name="John")
  Book.objects.filter(author=author)
  ```
  - Action: Find all queries using unsaved instances

- [ ] **Aggregate Functions** (5.2)
  - Changed: Built-in aggregates now raise `TypeError` for incorrect arguments
  - Impact: More strict validation
  - Action: Review all aggregate function calls

### Email Changes (5.2)
- [ ] **EmailMultiAlternatives** (5.2)
  - Breaking: Adding `.alternatives` directly no longer supported
  - Required: Use `attach_alternative()` method
  ```python
  # OLD (will break)
  email.alternatives.append((html_content, 'text/html'))

  # NEW (required)
  email.attach_alternative(html_content, 'text/html')
  ```

### Static Files (5.2)
- [ ] **Staticfiles Finders** (5.2)
  - Deprecated: `all` argument in `django.contrib.staticfiles.finders.find()`
  - Replacement: Use `find_all` argument
  ```python
  # OLD
  from django.contrib.staticfiles import finders
  finders.find('style.css', all=True)

  # NEW
  finders.find('style.css', find_all=True)
  ```

### PostgreSQL Aggregates (5.2)
- [ ] **Postgres-Specific Aggregates** (5.2)
  - Deprecated: `ordering` keyword argument
  - Replacement: Use `order_by` argument
  ```python
  from django.contrib.postgres.aggregates import ArrayAgg, JSONBAgg, StringAgg

  # OLD
  Model.objects.aggregate(ArrayAgg('field', ordering='created_at'))

  # NEW
  Model.objects.aggregate(ArrayAgg('field', order_by='created_at'))
  ```

### HTTP Request Changes (5.2)
- [ ] **HttpRequest.accepted_types** (5.2)
  - Changed: Now sorted by client preference (Accept header)
  - Impact: Order of content types may differ
  - Action: Review code that relies on `accepted_types` order

### i18n/Localization (5.2)
- [ ] **gettext Version** (5.2)
  - Minimum: 0.19 (was 0.15)
  - Action: Upgrade gettext if necessary

### GIS/GDAL (5.2)
- [ ] **GDAL Support** (5.2)
  - Removed: GDAL 3.0 support
  - Minimum: GDAL 3.1+
  - Action: Upgrade GDAL if using GeoDjango

### Model Constraints (5.2)
- [ ] **UniqueConstraint** (5.2)
  - Changed: `violation_error_code` and `violation_error_message` always used when provided
  - Action: Review custom constraint error handling

---

## Migration Execution Plan

### Step 1: Update Dependencies
```bash
# Update Python (if needed)
# Install Python 3.10+ using your system package manager

# Update pip and tools
pip install --upgrade pip setuptools wheel

# Install django-upgrade tool (automated code fixes)
pip install django-upgrade

# Update Django
pip install "Django>=5.2,<6.0"

# Update database drivers
pip install --upgrade psycopg2-binary  # PostgreSQL
# or
pip install --upgrade mysqlclient      # MySQL

# Update other dependencies
pip install --upgrade -r requirements.txt
```

### Step 2: Run Automated Fixes
```bash
# Use django-upgrade to automatically fix deprecated patterns
find . -name '*.py' -type f -exec django-upgrade --target-version 5.2 {} +

# This will automatically fix:
# - Old-style decorators
# - Deprecated imports
# - String formatting
# - URL patterns
# - And more...
```

### Step 3: Manual Code Review
- [ ] Search for deprecated patterns (use provided scanner script)
- [ ] Update settings.py (especially STORAGES)
- [ ] Update all Model.save() and Model.delete() calls
- [ ] Migrate storage settings
- [ ] Update password hashers
- [ ] Fix unsaved model instance queries

### Step 4: Testing
```bash
# Run with deprecation warnings enabled
python -Wa manage.py check --deploy

# Run full test suite
python -Wa manage.py test

# Check for deprecation warnings in output
# Address all warnings before proceeding

# Test migrations
python manage.py makemigrations --dry-run
python manage.py migrate --plan

# Run actual migrations (in development first!)
python manage.py migrate
```

### Step 5: Performance Testing
- [ ] Test authentication (password hashing changes)
- [ ] Test file uploads (storage changes)
- [ ] Test database queries (ORM changes)
- [ ] Check for N+1 queries
- [ ] Profile slow pages

### Step 6: Deployment Preparation
- [ ] Update production requirements.txt
- [ ] Update Docker files (if applicable)
- [ ] Update CI/CD pipelines
- [ ] Prepare rollback plan
- [ ] Schedule maintenance window

---

## Common Issues & Solutions

### Issue 1: Unsaved Model Instance Errors
**Error**: `ValueError: Cannot use unsaved model instance`

**Solution**:
```python
# Search for patterns like:
Book.objects.filter(author=unsaved_author)

# Replace with:
author.save()
Book.objects.filter(author=author)
```

### Issue 2: Storage Settings Not Working
**Error**: `ImproperlyConfigured: DEFAULT_FILE_STORAGE is deprecated`

**Solution**: Migrate to STORAGES dict (see Phase 3)

### Issue 3: Model.save() TypeError
**Error**: `TypeError: save() takes 1 positional argument but 2 were given`

**Solution**:
```python
# Change:
model.save(False)

# To:
model.save(update_fields=['field1', 'field2'])
# or
model.save(force_insert=True)
```

### Issue 4: Password Hasher Warnings
**Warning**: `SHA1PasswordHasher is deprecated`

**Solution**: Remove from PASSWORD_HASHERS in settings.py

### Issue 5: PostgreSQL Connection Issues
**Error**: Connection errors after upgrade

**Solution**:
- Verify PostgreSQL version: `SELECT version();`
- Check connection pooling settings (new in 5.1)
- Update connection parameters if needed

---

## Post-Migration Validation

### Functional Testing
- [ ] Test user authentication and login
- [ ] Test file uploads and downloads
- [ ] Test admin interface
- [ ] Test forms and validation
- [ ] Test email sending
- [ ] Test API endpoints
- [ ] Test background tasks/celery

### Performance Validation
- [ ] Compare response times (before/after)
- [ ] Check database query performance
- [ ] Monitor memory usage
- [ ] Check for new deprecation warnings

### Security Review
- [ ] Verify password hashing is working
- [ ] Check CSRF protection
- [ ] Verify authentication backends
- [ ] Review security settings: `python manage.py check --deploy`

### Documentation
- [ ] Update README with new Django version
- [ ] Update deployment documentation
- [ ] Document any breaking changes for team
- [ ] Update CI/CD documentation

---

## Rollback Plan

If issues arise during deployment:

1. **Database Rollback**
   ```bash
   # Revert to previous migration state
   python manage.py migrate app_name previous_migration_name
   ```

2. **Code Rollback**
   ```bash
   git revert <commit-hash>
   # or
   git checkout main
   ```

3. **Dependencies Rollback**
   ```bash
   pip install Django==4.2.x
   pip install -r requirements-old.txt
   ```

---

## Resources

- [Django 5.0 Release Notes](https://docs.djangoproject.com/en/5.0/releases/5.0/)
- [Django 5.1 Release Notes](https://docs.djangoproject.com/en/5.1/releases/5.1/)
- [Django 5.2 Release Notes](https://docs.djangoproject.com/en/5.2/releases/5.2/)
- [Django Deprecation Timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/)
- [Django Upgrade Tool](https://github.com/adamchainz/django-upgrade)
- [Upgrade Django Website](https://upgradedjango.com/)

---

## Checklist Summary

**Critical Actions** (Must Do):
1. ✅ Upgrade Python to 3.10+
2. ✅ Upgrade PostgreSQL to 14+ (if applicable)
3. ✅ Migrate storage settings to STORAGES dict
4. ✅ Fix Model.save()/delete() positional arguments
5. ✅ Remove deprecated password hashers
6. ✅ Fix unsaved model instance queries

**High Priority**:
- Update database drivers
- Run django-upgrade tool
- Run full test suite with warnings
- Update CI/CD pipelines

**Medium Priority**:
- Update static file finders
- Update PostgreSQL aggregates
- Review file upload handling

**Low Priority** (Deprecation Warnings):
- Can be addressed over time
- Won't break immediately but plan to fix

---

**Status**: ⬜ Not Started | 🟡 In Progress | ✅ Completed

Last Updated: 2025-11-17
