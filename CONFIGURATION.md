# Configuration Guide

## Backend Configuration

### Django Settings (`backend/config/settings.py`)

#### CORS Configuration
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

**To add more origins**:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5500",
    "http://example.com",
    "https://app.example.com",
]
```

#### Database Configuration
Current: SQLite (development)

**To use PostgreSQL**:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'task_analyzer',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

#### Installed Apps
```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',  # CORS support
    'tasks',        # Our tasks app
]
```

#### Middleware Order
CORS middleware must come early in the middleware list:
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS first
    'django.contrib.sessions.middleware.SessionMiddleware',
    ...
]
```

---

## Frontend Configuration

### API Base URL (`frontend/utils.js`)

Default configuration:
```javascript
class TaskManager {
    constructor() {
        this.tasks = [];
        this.apiUrl = 'http://localhost:8000/api';  // Change this for production
    }
}
```

**For production**:
```javascript
const apiUrl = process.env.API_URL || 'https://api.example.com/api';
```

---

## Algorithm Configuration

### Scoring Parameters (`backend/tasks/algorithms.py`)

You can customize scoring by modifying these methods:

#### 1. Urgency Scoring
```python
def _calculate_urgency_score(self, task: Dict) -> float:
    # Modify these thresholds:
    if days_until_due < 0:
        return 40 * (1 + abs(days_until_due) * 0.5)  # Overdue multiplier
    elif days_until_due == 0:
        return 40  # Due today
    elif days_until_due <= 3:
        return 35  # Very soon
    # ... etc
```

#### 2. Importance Scoring
```python
def _calculate_importance_score(self, task: Dict) -> float:
    importance = task.get('importance', 5)
    return (importance / 10) * 30  # Max 30 points
```

**To change max points**:
```python
return (importance / 10) * 50  # Now max 50 points
```

#### 3. Effort Scoring
```python
def _calculate_effort_score(self, task: Dict, all_tasks: List[Dict]) -> float:
    hours = task.get('estimated_hours', 2)
    
    if hours <= 1:
        effort_score = 20  # Quick win threshold
    # ... etc
```

#### 4. Dependency Scoring
```python
def _calculate_dependency_score(self, task: Dict, all_tasks: List[Dict]) -> float:
    # Modify how blocked tasks are scored
    if blocked_count == 0:
        return 0
    elif blocked_count == 1:
        return 3
    # ... etc
```

#### 5. Strategy Weights
```python
def _calculate_score(self, task: Dict, all_tasks: List[Dict]) -> float:
    if self.strategy == 'fastest_wins':
        total = (urgency_score * 0.2 +      # 20%
                importance_score * 0.1 +    # 10%
                effort_score * 0.6 +        # 60%
                dependency_score * 0.1)     # 10%
```

**Create a custom strategy**:
```python
elif self.strategy == 'my_custom_strategy':
    total = (urgency_score * 0.25 +
            importance_score * 0.25 +
            effort_score * 0.30 +
            dependency_score * 0.20)
```

---

## Environment Variables (Optional)

### Backend `.env` file

```bash
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

**To use with Python decouple**:
```bash
pip install python-decouple
```

```python
from decouple import config

DEBUG = config('DEBUG', default=True, cast=bool)
SECRET_KEY = config('SECRET_KEY')
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')
```

---

## Performance Tuning

### Database Optimization
For large task lists, add indexes:

```python
class Task(models.Model):
    # ... fields ...
    
    class Meta:
        indexes = [
            models.Index(fields=['due_date']),
            models.Index(fields=['importance']),
            models.Index(fields=['created_at']),
        ]
```

### Caching
Add caching for frequently accessed data:

```python
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # Cache for 5 minutes
def analyze_tasks(request):
    # ...
```

### Pagination
For large result sets, implement pagination:

```python
class TaskPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 100
```

---

## Deployment Configuration

### Production Checklist

1. **Set DEBUG to False**:
   ```python
   DEBUG = False
   ```

2. **Use a production database**:
   - PostgreSQL recommended
   - Configure connection pooling

3. **Configure ALLOWED_HOSTS**:
   ```python
   ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
   ```

4. **Set up HTTPS**:
   ```python
   SECURE_SSL_REDIRECT = True
   SESSION_COOKIE_SECURE = True
   CSRF_COOKIE_SECURE = True
   ```

5. **Use environment variables for secrets**:
   ```python
   SECRET_KEY = os.environ.get('SECRET_KEY')
   ```

6. **Configure static files**:
   ```python
   STATIC_URL = '/static/'
   STATIC_ROOT = '/var/www/static/'
   ```

7. **Set up logging**:
   ```python
   LOGGING = {
       'version': 1,
       'disable_existing_loggers': False,
       'handlers': {
           'file': {
               'level': 'INFO',
               'class': 'logging.FileHandler',
               'filename': '/var/log/django.log',
           },
       },
   }
   ```

---

## Customization Examples

### Example 1: Add Weight to Quick Wins
Increase emphasis on short tasks:

```python
def _calculate_effort_score(self, task: Dict, all_tasks: List[Dict]) -> float:
    hours = task.get('estimated_hours', 2)
    
    if hours <= 0.5:
        return 25  # Increased from 20
    elif hours <= 1:
        return 23  # Increased from 20
    elif hours <= 2:
        return 20  # Increased from 18
```

### Example 2: Exponential Urgency for Critical Tasks
Make critical tasks more urgent:

```python
def _calculate_urgency_score(self, task: Dict) -> float:
    due_date = task['due_date']
    days_until_due = (due_date - self.today).days
    
    if days_until_due < -5:
        return 40 * (1 + abs(days_until_due) ** 1.5)  # Exponential
    elif days_until_due < 0:
        return 40 * (1 + abs(days_until_due) * 2)  # Increased multiplier
    # ... rest of method
```

### Example 3: Add Task Category Weighting
Prioritize certain task types:

```python
TASK_CATEGORY_WEIGHTS = {
    'security': 1.5,
    'performance': 1.3,
    'bug': 1.2,
    'feature': 1.0,
}

def _calculate_score(self, task: Dict, all_tasks: List[Dict]) -> float:
    category = task.get('category', 'feature')
    weight = TASK_CATEGORY_WEIGHTS.get(category, 1.0)
    
    total = (...)
    return total * weight
```

---

## Debugging

### Enable Verbose Logging

**Backend**:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
}
```

**Frontend**:
```javascript
// Enable verbose logging
const DEBUG = true;

function log(message, data) {
    if (DEBUG) {
        console.log(`[${new Date().toISOString()}] ${message}`, data);
    }
}
```

### Common Issues & Fixes

1. **CORS errors**:
   - Verify `CORS_ALLOWED_ORIGINS`
   - Check browser console for specific origin

2. **API 404 errors**:
   - Verify URL path matches `urls.py`
   - Check HTTP method (GET vs POST)

3. **Database errors**:
   - Run migrations: `python manage.py migrate`
   - Check database connection

4. **Scoring inconsistencies**:
   - Verify date format (YYYY-MM-DD)
   - Check importance range (1-10)
   - Ensure strategy name is correct

---

## Performance Metrics

Typical response times:
- **Health check**: < 10ms
- **Single task analysis**: 20-50ms
- **Batch 100 tasks**: 100-200ms
- **Batch 1000 tasks**: 500-1000ms

Optimize by:
- Using database indexes
- Implementing caching
- Reducing task validation overhead
- Using connection pooling
