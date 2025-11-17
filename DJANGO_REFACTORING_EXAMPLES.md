# Django 5.2 Refactoring Examples

Real-world examples of refactoring Django code from 4.2 to 5.2 standards.

---

## Example 1: Complete Django Project Migration

### Project Structure
```
myproject/
├── myproject/
│   ├── settings.py
│   └── urls.py
├── blog/
│   ├── models.py
│   ├── views.py
│   └── admin.py
└── manage.py
```

### Step 1: Update settings.py

**Before (Django 4.2):**
```python
# myproject/settings.py

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# DEPRECATED: Old storage settings
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'

# Media settings
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# AWS S3 settings
AWS_ACCESS_KEY_ID = 'your-access-key'
AWS_SECRET_ACCESS_KEY = 'your-secret-key'
AWS_STORAGE_BUCKET_NAME = 'your-bucket'
AWS_S3_REGION_NAME = 'us-east-1'

# DEPRECATED: Password hashers
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.SHA1PasswordHasher',  # Deprecated!
]

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'mydb',
        'USER': 'myuser',
        'PASSWORD': 'mypassword',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

**After (Django 5.2):**
```python
# myproject/settings.py

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# NEW: Storage configuration using STORAGES
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
        "OPTIONS": {
            "access_key": os.environ.get('AWS_ACCESS_KEY_ID'),
            "secret_key": os.environ.get('AWS_SECRET_ACCESS_KEY'),
            "bucket_name": os.environ.get('AWS_STORAGE_BUCKET_NAME'),
            "region_name": "us-east-1",
            "default_acl": "private",
            "querystring_auth": True,
        },
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
    },
}

# Media settings (still needed)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# UPDATED: Modern password hashers (more secure)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',  # Recommended
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]

# Database with connection pooling (new in Django 5.1)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'mydb',
        'USER': 'myuser',
        'PASSWORD': 'mypassword',
        'HOST': 'localhost',
        'PORT': '5432',
        'OPTIONS': {
            # Connection pooling for better performance
            'pool': {
                'min_size': 2,
                'max_size': 10,
                'timeout': 30,
            },
        },
    }
}
```

### Step 2: Update models.py

**Before (Django 4.2):**
```python
# blog/models.py

from django.db import models
from django.contrib.auth.models import User

class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    views = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def increment_views(self):
        self.views += 1
        self.save(False)  # DEPRECATED: Positional argument

    def update_title(self, new_title):
        self.title = new_title
        self.save()  # Inefficient: updates all fields


class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def soft_delete(self):
        # DEPRECATED: Positional argument
        self.delete(False)
```

**After (Django 5.2):**
```python
# blog/models.py

from django.db import models
from django.contrib.auth.models import User

class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    views = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def increment_views(self):
        """Increment views without triggering updated_at."""
        self.views += 1
        # NEW: Use update_fields to only update specific field
        self.save(update_fields=['views'])

    def update_title(self, new_title):
        """Update title efficiently."""
        self.title = new_title
        # NEW: Only update the title field
        self.save(update_fields=['title'])

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['author', '-created_at']),
        ]


class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def soft_delete(self):
        """Soft delete instead of hard delete."""
        self.is_deleted = True
        self.save(update_fields=['is_deleted'])

    class Meta:
        ordering = ['-created_at']
```

### Step 3: Update views.py

**Before (Django 4.2):**
```python
# blog/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import EmailMultiAlternatives
from django.contrib.postgres.aggregates import ArrayAgg
from .models import Article, Comment

def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)

    # DEPRECATED: Will cause issues in Django 5.2
    article.views += 1
    article.save()  # Updates all fields including updated_at

    return render(request, 'article_detail.html', {'article': article})


def send_newsletter(request):
    """Send newsletter to users."""
    html_content = render_to_string('newsletter.html', {...})
    text_content = "Newsletter plain text"

    email = EmailMultiAlternatives(
        subject="Monthly Newsletter",
        body=text_content,
        to=['user@example.com']
    )

    # DEPRECATED: Direct append to alternatives
    email.alternatives.append((html_content, 'text/html'))
    email.send()

    return redirect('newsletter_sent')


def article_tags(request):
    """Get articles with aggregated tags."""
    # DEPRECATED: ordering parameter
    articles = Article.objects.values('id', 'title').annotate(
        tags=ArrayAgg('tags__name', ordering='tags__name')
    )

    return render(request, 'articles_tags.html', {'articles': articles})


def create_article_with_author(request):
    """Create article with new author."""
    if request.method == 'POST':
        # PROBLEM: Using unsaved instance in filter
        author = User(username=request.POST['username'])
        # DEPRECATED: This will raise ValueError in future
        existing = Article.objects.filter(author=author).exists()

        if not existing:
            author.save()
            article = Article.objects.create(
                title=request.POST['title'],
                content=request.POST['content'],
                author=author
            )
        return redirect('article_detail', pk=article.pk)
```

**After (Django 5.2):**
```python
# blog/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import F
from .models import Article, Comment

def article_detail(request, pk):
    """Display article and increment views efficiently."""
    article = get_object_or_404(Article, pk=pk)

    # NEW: Efficient view increment using update_fields
    article.increment_views()

    # Or use F() expression for atomic update
    # Article.objects.filter(pk=pk).update(views=F('views') + 1)

    return render(request, 'article_detail.html', {'article': article})


def send_newsletter(request):
    """Send newsletter to users with HTML alternative."""
    html_content = render_to_string('newsletter.html', {
        'articles': Article.objects.filter(is_published=True)[:5]
    })
    text_content = "Newsletter plain text version"

    email = EmailMultiAlternatives(
        subject="Monthly Newsletter",
        body=text_content,
        from_email='noreply@example.com',
        to=['user@example.com']
    )

    # NEW: Use attach_alternative() method
    email.attach_alternative(html_content, 'text/html')
    email.send()

    return redirect('newsletter_sent')


def article_tags(request):
    """Get articles with aggregated tags using proper ordering."""
    # NEW: Use order_by parameter instead of ordering
    articles = Article.objects.values('id', 'title').annotate(
        tags=ArrayAgg('tags__name', order_by='tags__name')
    )

    return render(request, 'articles_tags.html', {'articles': articles})


def create_article_with_author(request):
    """Create article with new or existing author."""
    if request.method == 'POST':
        username = request.POST['username']

        # NEW: Save author first, then use in queries
        author, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': request.POST.get('email', ''),
                'first_name': request.POST.get('first_name', ''),
            }
        )

        # NEW: author is now saved, safe to use in queries
        article = Article.objects.create(
            title=request.POST['title'],
            content=request.POST['content'],
            author=author  # Saved instance
        )

        return redirect('article_detail', pk=article.pk)

    return render(request, 'create_article.html')
```

---

## Example 2: Complex QuerySet Refactoring

**Before (Django 4.2):**
```python
from django.db.models import Count, Q
from django.contrib.postgres.aggregates import StringAgg

class ArticleManager(models.Manager):
    def with_stats(self):
        """Get articles with comment stats."""
        return self.annotate(
            comment_count=Count('comment'),
            # DEPRECATED: ordering parameter
            comment_authors=StringAgg(
                'comment__user__username',
                delimiter=', ',
                ordering='comment__created_at'
            )
        )

    def get_popular(self):
        """Get popular articles."""
        return self.filter(views__gte=100).select_related('author')

    def create_from_dict(self, data):
        """Create article from dictionary."""
        # PROBLEM: Inefficient saves
        article = Article()
        article.title = data['title']
        article.content = data['content']
        article.save()  # Save 1

        article.author = data['author']
        article.save()  # Save 2 (unnecessary)

        return article
```

**After (Django 5.2):**
```python
from django.db.models import Count, Q, F, Prefetch
from django.contrib.postgres.aggregates import StringAgg

class ArticleManager(models.Manager):
    def with_stats(self):
        """Get articles with comment stats using proper ordering."""
        return self.annotate(
            comment_count=Count('comment', filter=Q(comment__is_deleted=False)),
            # NEW: Use order_by parameter
            comment_authors=StringAgg(
                'comment__user__username',
                delimiter=', ',
                order_by='comment__created_at',
                filter=Q(comment__is_deleted=False)
            )
        )

    def get_popular(self, min_views=100):
        """Get popular articles with optimized queries."""
        return self.filter(
            views__gte=min_views
        ).select_related(
            'author'
        ).prefetch_related(
            Prefetch(
                'comments',
                queryset=Comment.objects.filter(is_deleted=False).select_related('user')
            )
        ).annotate(
            comment_count=Count('comments', filter=Q(comments__is_deleted=False))
        )

    def create_from_dict(self, data):
        """Create article from dictionary efficiently."""
        # NEW: Single save with all fields
        article = Article.objects.create(
            title=data['title'],
            content=data['content'],
            author=data['author']  # Must be saved instance
        )
        return article

    def bulk_update_views(self, article_ids):
        """Efficiently update views for multiple articles."""
        # Atomic update using F() expression
        return self.filter(id__in=article_ids).update(
            views=F('views') + 1
        )


class Article(models.Model):
    # ... fields ...

    objects = ArticleManager()

    def save(self, *args, **kwargs):
        """Override save with proper keyword arguments."""
        # Validation
        self.full_clean()

        # Use update_fields when appropriate
        if 'update_fields' in kwargs:
            super().save(*args, **kwargs)
        else:
            # First save or full update
            super().save(*args, **kwargs)
```

---

## Example 3: File Upload Handling

**Before (Django 4.2):**
```python
# models.py
from django.db import models
from django.core.files.storage import get_storage_class

# DEPRECATED: get_storage_class()
CustomStorage = get_storage_class('storages.backends.s3boto3.S3Boto3Storage')

class Document(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='documents/')
    thumbnail = models.ImageField(upload_to='thumbnails/', storage=CustomStorage())


# views.py
from django.shortcuts import render, redirect
from .models import Document

def upload_document(request):
    if request.method == 'POST' and request.FILES:
        doc = Document()
        doc.title = request.POST['title']
        doc.file = request.FILES['file']
        doc.save()  # Multiple saves if updating

        # Update thumbnail
        if 'thumbnail' in request.FILES:
            doc.thumbnail = request.FILES['thumbnail']
            doc.save()  # Second save

        return redirect('document_detail', pk=doc.pk)
```

**After (Django 5.2):**
```python
# models.py
from django.db import models
from django.core.files.storage import storages

class Document(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='documents/')
    # NEW: Use storages registry for custom storage
    thumbnail = models.ImageField(
        upload_to='thumbnails/',
        storage=lambda: storages['images']  # Defined in settings.STORAGES
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        """Ensure files have valid names before saving."""
        if self.file and not self.file.name:
            raise ValueError("File must have a name")

        if self.thumbnail and not self.thumbnail.name:
            raise ValueError("Thumbnail must have a name")

        super().save(*args, **kwargs)


# views.py
from django.shortcuts import render, redirect
from django.core.files.storage import storages
from .models import Document

def upload_document(request):
    """Upload document with efficient single save."""
    if request.method == 'POST' and request.FILES:
        # NEW: Create with all fields at once
        doc = Document.objects.create(
            title=request.POST['title'],
            file=request.FILES['file'],
            thumbnail=request.FILES.get('thumbnail')
        )

        return redirect('document_detail', pk=doc.pk)

    return render(request, 'upload.html')


def update_document_thumbnail(request, pk):
    """Update only thumbnail field."""
    doc = Document.objects.get(pk=pk)

    if request.method == 'POST' and 'thumbnail' in request.FILES:
        doc.thumbnail = request.FILES['thumbnail']
        # NEW: Only update thumbnail field
        doc.save(update_fields=['thumbnail'])

        return redirect('document_detail', pk=doc.pk)

    return render(request, 'update_thumbnail.html', {'document': doc})
```

---

## Example 4: Admin Customization

**Before (Django 4.2):**
```python
# admin.py
from django.contrib import admin
from django.db.models import Count
from .models import Article, Comment

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 1


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'views', 'created_at', 'comment_count']
    list_filter = ['created_at', 'author']
    search_fields = ['title', 'content']
    inlines = [CommentInline]

    def comment_count(self, obj):
        return obj.comment_set.count()  # N+1 query problem

    def save_model(self, request, obj, form, change):
        if not change:
            # Creating new article
            obj.save()  # Inefficient
            obj.author = request.user
            obj.save()  # Second save
        else:
            obj.save()
```

**After (Django 5.2):**
```python
# admin.py
from django.contrib import admin
from django.db.models import Count, Q
from django.utils.html import format_html
from .models import Article, Comment

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ['user', 'text', 'is_deleted', 'created_at']
    readonly_fields = ['created_at']

    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'views', 'created_at', 'comment_count', 'status_badge']
    list_filter = ['created_at', 'author']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at', 'views']
    inlines = [CommentInline]

    def get_queryset(self, request):
        """Optimize queryset to avoid N+1 queries."""
        qs = super().get_queryset(request)
        return qs.select_related('author').annotate(
            _comment_count=Count('comments', filter=Q(comments__is_deleted=False))
        )

    def comment_count(self, obj):
        """Display comment count from annotated value."""
        return obj._comment_count
    comment_count.admin_order_field = '_comment_count'
    comment_count.short_description = 'Comments'

    def status_badge(self, obj):
        """Display visual status badge."""
        if obj.views > 1000:
            color = 'green'
            status = 'Popular'
        elif obj.views > 100:
            color = 'orange'
            status = 'Growing'
        else:
            color = 'red'
            status = 'New'

        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            status
        )
    status_badge.short_description = 'Status'

    def save_model(self, request, obj, form, change):
        """Save model efficiently with single save."""
        if not change:
            # NEW: Set author before first save
            obj.author = request.user

        # NEW: Single save call
        super().save_model(request, obj, form, change)

    def delete_queryset(self, request, queryset):
        """Override bulk delete to use soft delete."""
        # Bulk update instead of delete
        queryset.update(is_deleted=True, deleted_by=request.user)
```

---

## Example 5: Testing Updates

**Before (Django 4.2):**
```python
# tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from .models import Article, Comment

class ArticleModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', 'test@example.com', 'password')

    def test_increment_views(self):
        article = Article.objects.create(
            title='Test Article',
            content='Content',
            author=self.user
        )

        initial_views = article.views
        article.increment_views()

        article.refresh_from_db()
        self.assertEqual(article.views, initial_views + 1)

    def test_filter_by_unsaved_author(self):
        # PROBLEM: This will fail in Django 5.2
        author = User(username='newuser')
        articles = Article.objects.filter(author=author)
        # This passes in 4.2 but will raise ValueError in 5.2
```

**After (Django 5.2):**
```python
# tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from django.db.models import F
from .models import Article, Comment

class ArticleModelTest(TestCase):
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password'
        )

    def test_increment_views(self):
        """Test that increment_views only updates views field."""
        article = Article.objects.create(
            title='Test Article',
            content='Content',
            author=self.user
        )

        initial_updated_at = article.updated_at
        initial_views = article.views

        # Increment views
        article.increment_views()

        # Refresh and verify
        article.refresh_from_db()
        self.assertEqual(article.views, initial_views + 1)
        # NEW: Verify updated_at didn't change (only views updated)
        self.assertEqual(article.updated_at, initial_updated_at)

    def test_atomic_view_increment(self):
        """Test atomic view increment using F() expression."""
        article = Article.objects.create(
            title='Test Article',
            content='Content',
            author=self.user,
            views=10
        )

        # Atomic update
        Article.objects.filter(pk=article.pk).update(views=F('views') + 1)

        article.refresh_from_db()
        self.assertEqual(article.views, 11)

    def test_filter_requires_saved_instance(self):
        """Test that filtering requires saved model instances."""
        # NEW: This is the correct approach
        author = User.objects.create(username='newuser')
        articles = Article.objects.filter(author=author)
        self.assertEqual(articles.count(), 0)

        # Alternative: filter by field value
        articles_by_username = Article.objects.filter(author__username='newuser')
        self.assertEqual(articles_by_username.count(), 0)

    def test_efficient_partial_update(self):
        """Test that partial updates only modify specified fields."""
        article = Article.objects.create(
            title='Original Title',
            content='Original Content',
            author=self.user
        )

        original_content = article.content

        # Update only title
        article.title = 'New Title'
        article.save(update_fields=['title'])

        article.refresh_from_db()
        self.assertEqual(article.title, 'New Title')
        self.assertEqual(article.content, original_content)


class EmailTest(TestCase):
    """Test email functionality with Django 5.2 patterns."""

    def test_send_html_email(self):
        """Test sending HTML email using attach_alternative."""
        from django.core.mail import EmailMultiAlternatives
        from django.core import mail

        text_content = 'Plain text'
        html_content = '<p>HTML content</p>'

        email = EmailMultiAlternatives(
            subject='Test Subject',
            body=text_content,
            from_email='from@example.com',
            to=['to@example.com']
        )

        # NEW: Use attach_alternative method
        email.attach_alternative(html_content, 'text/html')
        email.send()

        # Verify
        self.assertEqual(len(mail.outbox), 1)
        sent_email = mail.outbox[0]
        self.assertEqual(len(sent_email.alternatives), 1)
        self.assertEqual(sent_email.alternatives[0][0], html_content)
```

---

## Quick Migration Command Script

Create a bash script to help with migration:

```bash
#!/bin/bash
# migrate_to_django_52.sh

echo "Django 4.2 → 5.2 Migration Helper"
echo "=================================="

# Step 1: Backup
echo "Step 1: Creating backup..."
git checkout -b django-52-migration
git add .
git commit -m "Pre-migration backup"

# Step 2: Update dependencies
echo "Step 2: Updating Python packages..."
pip install --upgrade pip
pip install "Django>=5.2,<6.0"
pip install django-upgrade
pip install argon2-cffi  # For Argon2PasswordHasher

# Step 3: Run django-upgrade
echo "Step 3: Running automated code fixes..."
find . -name '*.py' -type f -not -path "*/migrations/*" -not -path "*/venv/*" -exec django-upgrade --target-version 5.2 {} +

# Step 4: Run custom scanner
echo "Step 4: Scanning for deprecated patterns..."
python django_deprecation_scanner.py . --format markdown --output migration_report.md

# Step 5: Run Django checks
echo "Step 5: Running Django system checks..."
python -Wa manage.py check --deploy

# Step 6: Run tests
echo "Step 6: Running tests..."
python -Wa manage.py test

echo "=================================="
echo "Migration steps completed!"
echo "Review migration_report.md for issues"
echo "Fix any failing tests before proceeding"
```

Make it executable:
```bash
chmod +x migrate_to_django_52.sh
./migrate_to_django_52.sh
```

---

**Last Updated**: 2025-11-17 | **Target**: Django 5.2
