# Django 5.2 Code Pattern Migration Guide

This guide provides specific before/after code examples for migrating from Django 4.2 to Django 5.2.

---

## Table of Contents

1. [Settings Configuration](#settings-configuration)
2. [Model Methods](#model-methods)
3. [Password Hashers](#password-hashers)
4. [Email Handling](#email-handling)
5. [Static Files](#static-files)
6. [PostgreSQL Aggregates](#postgresql-aggregates)
7. [ORM Queries](#orm-queries)
8. [URL Resolvers](#url-resolvers)
9. [Storage Backends](#storage-backends)
10. [Database Configuration](#database-configuration)

---

## Settings Configuration

### 1. File Storage Settings (Django 5.2 - CRITICAL)

**❌ OLD (Deprecated in 5.2, will be removed in 6.0):**
```python
# settings.py

# Media files storage
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'

# Static files storage
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'
```

**✅ NEW (Required for Django 5.2+):**
```python
# settings.py

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
}
```

**Advanced Example with Options:**
```python
# settings.py

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": "my-media-bucket",
            "querystring_auth": False,
            "default_acl": "public-read",
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
    # Custom storage aliases
    "images": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": "my-images-bucket",
        },
    },
}
```

**Accessing Custom Storage:**
```python
from django.core.files.storage import storages

# Get specific storage
image_storage = storages["images"]

# Use in model
from django.db import models

class Photo(models.Model):
    image = models.ImageField(storage=storages["images"])
```

---

## Model Methods

### 2. Model.save() - Positional Arguments (Django 5.1 - CRITICAL)

**❌ OLD (Breaks in Django 5.1+):**
```python
# Using positional arguments
model.save(False)  # TypeError!
model.save(True)   # TypeError!
model.save(False, True)  # TypeError!
```

**✅ NEW (Required for Django 5.1+):**
```python
# Update only specific fields
model.save(update_fields=['name', 'email'])

# Force insert
model.save(force_insert=True)

# Force update
model.save(force_update=True)

# Save without updating timestamps (custom example)
model.save(update_fields=['status'])
```

**Real-world Examples:**
```python
# Example 1: Conditional field updates
class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    views = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def increment_views(self):
        self.views += 1
        # Only update views field, not updated_at
        self.save(update_fields=['views'])

# Example 2: Bulk operations
def update_user_status(user_ids, new_status):
    users = User.objects.filter(id__in=user_ids)
    for user in users:
        user.status = new_status
        user.save(update_fields=['status'])  # Efficient partial update
```

### 3. Model.delete() - Positional Arguments (Django 5.1 - CRITICAL)

**❌ OLD (Breaks in Django 5.1+):**
```python
model.delete(False)  # TypeError!
model.delete(True)   # TypeError!
```

**✅ NEW (Required for Django 5.1+):**
```python
# Delete with keeping parent instances
model.delete(keep_parents=True)

# Normal delete
model.delete()
```

**Real-world Example:**
```python
class Child(Parent):
    # Multi-table inheritance
    extra_field = models.CharField(max_length=100)

# Delete child but keep parent record
child = Child.objects.get(pk=1)
child.delete(keep_parents=True)
```

---

## Password Hashers

### 4. Remove Deprecated Password Hashers (Django 5.2 - HIGH PRIORITY)

**❌ OLD (Deprecated in 5.2):**
```python
# settings.py

PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.SHA1PasswordHasher',  # ❌ Deprecated!
    'django.contrib.auth.hashers.UnsaltedSHA1PasswordHasher',  # ❌ Deprecated!
    'django.contrib.auth.hashers.UnsaltedMD5PasswordHasher',  # ❌ Deprecated!
]
```

**✅ NEW (Django 5.2+):**
```python
# settings.py

PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',  # Recommended
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
    'django.contrib.auth.hashers.ScryptPasswordHasher',
]
```

**Best Practice Configuration:**
```python
# settings.py

# For production (most secure)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]

# Install argon2 library
# pip install django[argon2]
```

---

## Email Handling

### 5. EmailMultiAlternatives (Django 5.2)

**❌ OLD (Breaks in Django 5.2):**
```python
from django.core.mail import EmailMultiAlternatives

email = EmailMultiAlternatives(
    subject='Welcome',
    body='Plain text version',
    to=['user@example.com']
)

# Direct append is deprecated
email.alternatives.append((html_content, 'text/html'))  # ❌ Will break!
```

**✅ NEW (Required for Django 5.2+):**
```python
from django.core.mail import EmailMultiAlternatives

email = EmailMultiAlternatives(
    subject='Welcome',
    body='Plain text version',
    to=['user@example.com']
)

# Use attach_alternative() method
email.attach_alternative(html_content, 'text/html')  # ✅ Correct
email.send()
```

**Complete Example:**
```python
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

def send_welcome_email(user):
    subject = f'Welcome, {user.first_name}!'
    text_content = f'Welcome to our site, {user.first_name}!'
    html_content = render_to_string('emails/welcome.html', {'user': user})

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email='noreply@example.com',
        to=[user.email]
    )

    # Attach HTML version
    email.attach_alternative(html_content, 'text/html')

    # Optionally attach files
    email.attach_file('/path/to/attachment.pdf')

    email.send()
```

---

## Static Files

### 6. Static Files Finders (Django 5.2)

**❌ OLD (Deprecated in 5.2):**
```python
from django.contrib.staticfiles import finders

# Deprecated 'all' argument
result = finders.find('css/style.css', all=True)  # ⚠️ Deprecated
```

**✅ NEW (Django 5.2+):**
```python
from django.contrib.staticfiles import finders

# Use 'find_all' argument
result = finders.find('css/style.css', find_all=True)  # ✅ Correct
```

**Complete Example:**
```python
from django.contrib.staticfiles import finders

# Find single file
style_path = finders.find('css/style.css')
print(f"Found at: {style_path}")

# Find all occurrences
all_styles = finders.find('css/style.css', find_all=True)
for path in all_styles:
    print(f"Found at: {path}")
```

---

## PostgreSQL Aggregates

### 7. PostgreSQL Aggregate Functions (Django 5.2)

**❌ OLD (Deprecated in 5.2):**
```python
from django.contrib.postgres.aggregates import ArrayAgg, JSONBAgg, StringAgg

# Deprecated 'ordering' parameter
Article.objects.aggregate(
    tags=ArrayAgg('tag__name', ordering='tag__name')  # ⚠️ Deprecated
)

Comment.objects.aggregate(
    usernames=StringAgg('user__username', delimiter=', ', ordering='created_at')  # ⚠️ Deprecated
)
```

**✅ NEW (Django 5.2+):**
```python
from django.contrib.postgres.aggregates import ArrayAgg, JSONBAgg, StringAgg

# Use 'order_by' parameter
Article.objects.aggregate(
    tags=ArrayAgg('tag__name', order_by='tag__name')  # ✅ Correct
)

Comment.objects.aggregate(
    usernames=StringAgg('user__username', delimiter=', ', order_by='created_at')  # ✅ Correct
)
```

**Advanced Examples:**
```python
from django.contrib.postgres.aggregates import ArrayAgg, JSONBAgg, StringAgg
from django.db.models import F

# ArrayAgg with multiple ordering fields
Book.objects.values('author').annotate(
    titles=ArrayAgg('title', order_by=['publication_year', 'title'])
)

# ArrayAgg with descending order
Product.objects.values('category').annotate(
    recent_names=ArrayAgg('name', order_by=F('created_at').desc())
)

# JSONBAgg with ordering
User.objects.aggregate(
    posts_data=JSONBAgg('posts', order_by='posts__created_at')
)

# StringAgg with filtering and ordering
Article.objects.aggregate(
    published_tags=StringAgg(
        'tag__name',
        delimiter=', ',
        order_by='tag__name',
        filter=Q(tag__is_published=True)
    )
)
```

---

## ORM Queries

### 8. Unsaved Model Instances in Filters (Django 5.2 - CRITICAL)

**❌ OLD (Deprecated in 5.2, will raise ValueError):**
```python
# Creating unsaved instance and using in filter
author = Author(name="John Doe")  # Not saved yet!
books = Book.objects.filter(author=author)  # ❌ ValueError in future versions
```

**✅ NEW (Required for Django 5.2+):**
```python
# Option 1: Save first, then filter
author = Author.objects.create(name="John Doe")
books = Book.objects.filter(author=author)  # ✅ Correct

# Option 2: Get existing instance
author = Author.objects.get(name="John Doe")
books = Book.objects.filter(author=author)  # ✅ Correct

# Option 3: Filter by field value directly
books = Book.objects.filter(author__name="John Doe")  # ✅ Correct
```

**Real-world Examples:**
```python
# Example 1: Creating related objects
def create_article_with_tags(title, tag_names):
    article = Article.objects.create(title=title)

    for tag_name in tag_names:
        # Save tag before using
        tag, created = Tag.objects.get_or_create(name=tag_name)
        article.tags.add(tag)  # ✅ tag is saved

    return article

# Example 2: Conditional filtering
def get_user_posts(user_id=None, username=None):
    if user_id:
        # Filter by ID directly
        return Post.objects.filter(author_id=user_id)  # ✅ Correct
    elif username:
        # Get user first
        user = User.objects.get(username=username)
        return Post.objects.filter(author=user)  # ✅ Correct
    else:
        return Post.objects.none()

# Example 3: Avoiding the issue in forms
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author']

    def save(self, commit=True):
        book = super().save(commit=False)

        # Ensure author is saved
        if book.author and not book.author.pk:
            book.author.save()

        if commit:
            book.save()
        return book
```

---

## URL Resolvers

### 9. URL Resolver Functions (Django 5.1 - Removed)

**❌ OLD (Removed in Django 5.1):**
```python
from django.urls.resolvers import get_resolver  # ❌ Removed!

resolver = get_resolver()
```

**✅ NEW (Django 5.1+):**
```python
# Option 1: Use django.urls.resolve()
from django.urls import resolve

match = resolve('/path/to/view/')
print(match.func)
print(match.url_name)
print(match.kwargs)

# Option 2: Use get_urlconf()
from django.urls import get_urlconf
from django.urls import get_resolver

urlconf = get_urlconf()
# Access resolver through other means if needed
```

**Practical Examples:**
```python
from django.urls import resolve, reverse
from django.http import Http404

# Example 1: Check if URL exists
def url_exists(path):
    try:
        resolve(path)
        return True
    except Http404:
        return False

# Example 2: Get view function from path
def get_view_from_path(path):
    match = resolve(path)
    return match.func

# Example 3: Reverse URL resolution
url = reverse('article-detail', kwargs={'pk': 123})
print(url)  # /articles/123/
```

---

## Storage Backends

### 10. Storage Class Loading (Django 5.2)

**❌ OLD (Deprecated in 5.2):**
```python
from django.core.files.storage import get_storage_class  # ⚠️ Deprecated

StorageClass = get_storage_class('storages.backends.s3boto3.S3Boto3Storage')
storage = StorageClass()
```

**✅ NEW (Django 5.2+):**
```python
# Use STORAGES setting and storages registry
from django.core.files.storage import storages

# Access configured storage
storage = storages['default']

# Or configure programmatically
from storages.backends.s3boto3 import S3Boto3Storage

storage = S3Boto3Storage(
    bucket_name='my-bucket',
    access_key='...',
    secret_key='...'
)
```

**Complete Example:**
```python
# settings.py
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": "my-media",
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
    "archives": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "bucket_name": "my-archives",
        },
    },
}

# views.py
from django.core.files.storage import storages

def upload_to_archive(file):
    archive_storage = storages["archives"]
    filename = archive_storage.save(file.name, file)
    return archive_storage.url(filename)
```

---

## Database Configuration

### 11. Oracle Database Driver (Django 5.0+)

**❌ OLD (Deprecated in Django 5.0):**
```python
# settings.py

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': 'xe',
        # Uses cx_Oracle (deprecated)
    }
}
```

**✅ NEW (Django 5.0+):**
```python
# settings.py

# Install: pip install oracledb

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': 'xe',
        'USER': 'username',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '1521',
        # Uses oracledb automatically in Django 5.0+
    }
}
```

### 12. MySQL Character Set (Django 5.2)

**⚠️ Change in Default (Django 5.2):**
```python
# Django 5.2 now defaults to utf8mb4 instead of utf8

# settings.py - Explicitly set if needed
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mydb',
        'OPTIONS': {
            'charset': 'utf8mb4',  # Now the default
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
```

**Migration Consideration:**
```sql
-- Check existing table character sets
SELECT TABLE_NAME, TABLE_COLLATION
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'your_database';

-- Convert existing tables to utf8mb4 (if needed)
ALTER TABLE your_table CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 13. PostgreSQL Connection Pooling (Django 5.1 - New Feature)

**✅ NEW (Django 5.1+):**
```python
# settings.py

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'mydb',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
        'OPTIONS': {
            # Enable connection pooling (new in 5.1)
            'pool': {
                'min_size': 2,
                'max_size': 10,
                'timeout': 30,
            },
        },
    }
}
```

---

## Quick Reference Table

| Pattern | Old (Deprecated) | New (Required) | Django Version | Severity |
|---------|-----------------|----------------|----------------|----------|
| File Storage | `DEFAULT_FILE_STORAGE = '...'` | `STORAGES = {"default": {...}}` | 5.2 | Critical |
| Static Storage | `STATICFILES_STORAGE = '...'` | `STORAGES = {"staticfiles": {...}}` | 5.2 | Critical |
| Model.save() | `model.save(False)` | `model.save(update_fields=[...])` | 5.1 | Critical |
| Model.delete() | `model.delete(False)` | `model.delete(keep_parents=True)` | 5.1 | Critical |
| Email alternatives | `email.alternatives.append(...)` | `email.attach_alternative(...)` | 5.2 | High |
| Password hashers | `SHA1PasswordHasher` | `Argon2PasswordHasher` | 5.2 | High |
| Static finders | `find(..., all=True)` | `find(..., find_all=True)` | 5.2 | Medium |
| PG aggregates | `ArrayAgg(..., ordering=...)` | `ArrayAgg(..., order_by=...)` | 5.2 | Medium |
| Unsaved instances | `filter(author=unsaved)` | `filter(author=saved)` | 5.2 | High |

---

## Testing Your Changes

After applying these patterns, run:

```bash
# Check for deprecation warnings
python -Wa manage.py check --deploy

# Run tests with warnings
python -Wa manage.py test

# Check specific settings
python manage.py diffsettings

# Validate database
python manage.py migrate --plan
```

---

## Additional Resources

- [Django 5.2 Release Notes](https://docs.djangoproject.com/en/5.2/releases/5.2/)
- [Django 5.1 Release Notes](https://docs.djangoproject.com/en/5.1/releases/5.1/)
- [Django Deprecation Timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/)
- [django-upgrade Tool](https://github.com/adamchainz/django-upgrade)

---

**Last Updated**: 2025-11-17 | **Django Target Version**: 5.2
