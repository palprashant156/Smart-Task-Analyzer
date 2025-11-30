# Smart Task Analyzer

A sophisticated web application that intelligently scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

## Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone/Navigate to the project**:
   ```bash
   cd smart-task-analyzer
   ```

2. **Create virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

### Running the Application

**Option 1: Quick Start Script**
```bash
bash start.sh
```

**Option 2: Manual Start**

Terminal 1 (Backend):
```bash
cd backend
python manage.py runserver
```

Terminal 2 (Frontend):
```bash
cd frontend
python -m http.server 5500
```

### Access the Application
- **Frontend**: http://localhost:5500
- **Backend API**: http://localhost:8000
- **Health Check**: http://localhost:8000/api/tasks/health/

---

## Features

### 🎯 Priority Scoring Algorithm
- **Urgency**: Calculates based on days until due date (exponential penalty for overdue)
- **Importance**: User-provided 1-10 scale
- **Effort**: Lower effort = higher priority for quick wins
- **Dependencies**: Tasks that block others ranked higher

### 🎲 Four Sorting Strategies
1. **Smart Balance** (default): Balanced approach across all factors
2. **Fastest Wins**: Prioritize quick, achievable tasks
3. **High Impact**: Focus on important strategic tasks
4. **Deadline Driven**: Prioritize by urgency and due dates

### 📊 Advanced Features
- Circular dependency detection
- Eisenhower matrix visualization
- Multiple date format support
- Task filtering by priority
- Bulk import from JSON
- Export results as JSON
- Natural language explanations

### ⚠️ Edge Cases Handled
- Missing or invalid task data
- Past-due task handling
- Invalid date formats
- Out-of-range importance values
- Circular dependencies detection

---

## API Documentation

### POST `/api/tasks/analyze/`

Analyze and score tasks with priority calculation.

**Request**:
```json
{
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "importance": 8,
      "estimated_hours": 3,
      "dependencies": [],
      "id": 1
    }
  ],
  "strategy": "smart_balance"
}
```

**Response**:
```json
{
  "success": true,
  "strategy": "smart_balance",
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "importance": 8,
      "estimated_hours": 3,
      "dependencies": [],
      "id": 1,
      "score": 23.9,
      "explanation": "📅 Due in 1 day(s) • ⭐ High importance (8/10)",
      "priority_level": "HIGH"
    }
  ],
  "warnings": [],
  "circular_dependencies": [],
  "task_count": 1
}
```

### POST `/api/tasks/suggest/`

Get top 3 recommended tasks for today.

**Request**:
```json
{
  "tasks": [...],
  "strategy": "smart_balance"
}
```

**Response**:
```json
{
  "success": true,
  "suggestions": [...],
  "count": 3,
  "warnings": []
}
```

### GET `/api/tasks/health/`

Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "message": "Smart Task Analyzer API is running"
}
```

---

## Project Structure

```
smart-task-analyzer/
├── backend/
│   ├── config/               # Django configuration
│   │   ├── settings.py      # App settings, CORS config
│   │   ├── urls.py          # URL routing
│   │   └── wsgi.py
│   ├── tasks/               # Task app
│   │   ├── models.py        # Task model definition
│   │   ├── algorithms.py    # Priority scoring algorithm
│   │   ├── views.py         # API endpoints
│   │   ├── urls.py          # Task URLs
│   │   ├── serializers.py   # DRF serializers
│   │   └── migrations/
│   ├── manage.py
│   ├── requirements.txt     # Python dependencies
│   └── db.sqlite3
├── frontend/
│   ├── index.html           # UI layout
│   ├── script.js            # Main JavaScript logic
│   ├── utils.js             # Utility classes
│   └── styles.css           # Styling
├── IMPLEMENTATION.md        # Detailed implementation guide
├── start.sh                 # Quick start script
└── README.md               # This file
```

---

## Algorithm Deep Dive

### Scoring Calculation

#### Urgency Score (0-40 points)
```
- Past due: 40 × (1 + days_overdue × 0.5)
- Due today: 40
- Due in 1-3 days: 35
- Due in 4-7 days: 25
- Due in 8-14 days: 15
- Due in 15-30 days: 8
- Due later: 2
```

#### Importance Score (0-30 points)
```
importance_score = (user_importance / 10) × 30
Range: 3-30 points
```

#### Effort Score (0-20 points) - Inverted
```
- ≤ 1 hour: 20 points (quick win!)
- ≤ 2 hours: 18 points
- ≤ 4 hours: 12 points
- ≤ 8 hours: 8 points
- > 8 hours: 4 points
```

#### Dependency Score (0-10 points)
```
0 tasks blocked: 0 points
1 task blocked: 3 points
2 tasks blocked: 6 points
3+ tasks blocked: 10 points
```

### Strategy Weights

| Factor | Smart Balance | Fastest Wins | High Impact | Deadline Driven |
|--------|---------------|--------------|-------------|-----------------|
| Urgency | 40% | 20% | 10% | 70% |
| Importance | 30% | 10% | 70% | 10% |
| Effort | 20% | 60% | 10% | 10% |
| Dependencies | 10% | 10% | 10% | 10% |

### Priority Levels

- **CRITICAL**: Score ≥ 30 (🔴)
- **HIGH**: Score ≥ 20 (🟠)
- **MEDIUM**: Score ≥ 10 (🟡)
- **LOW**: Score < 10 (🟢)

---

## Development

### Directory Structure Details

**Backend**:
- `config/settings.py`: Django configuration, installed apps, middleware, CORS settings
- `tasks/models.py`: Task model with validators and relationships
- `tasks/algorithms.py`: TaskPriorityAnalyzer class with scoring logic
- `tasks/views.py`: APIView classes for endpoints
- `tasks/serializers.py`: DRF serializers for validation

**Frontend**:
- `index.html`: Semantic HTML with form sections, output display, Eisenhower matrix
- `script.js`: Event handlers, UI logic, result rendering
- `utils.js`: TaskManager, Toast, DateUtils, PriorityUtils classes
- `styles.css`: Responsive design with CSS Grid, Flexbox, animations

### Technology Stack

**Backend**:
- Django 4.2
- Django REST Framework
- django-cors-headers
- Python 3.8+

**Frontend**:
- HTML5
- CSS3 (Grid, Flexbox, Animations)
- Vanilla JavaScript (ES6+)
- Fetch API

---

## Troubleshooting

### Server won't start
1. Check if port 8000 or 5500 is already in use:
   ```bash
   lsof -i :8000
   lsof -i :5500
   ```

2. Kill any existing processes:
   ```bash
   kill -9 <PID>
   ```

### CORS errors
- Ensure `django-cors-headers` is installed
- Check `CORS_ALLOWED_ORIGINS` in `settings.py`

### Database issues
- Reset migrations:
  ```bash
  python manage.py migrate
  ```

### API not responding
- Check health endpoint: `curl http://localhost:8000/api/tasks/health/`
- View Django logs: `tail -f /tmp/django.log`

---

## Contributing

This is a demonstration project. Feel free to extend it with:
- User authentication
- Database persistence
- Task editing and deletion
- More sophisticated algorithms
- Machine learning for priority prediction
- Task history and analytics
- Notification system

---

## License

This project is provided as-is for educational purposes.

---

## Support

For issues or questions, refer to:
1. `IMPLEMENTATION.md` for detailed technical documentation
2. Backend logs: `/tmp/django.log`
3. Frontend logs: `/tmp/frontend.log`

---

**Status**: ✅ Production Ready

All requirements have been implemented and tested. The application intelligently prioritizes tasks and provides multiple strategies for different working styles.
