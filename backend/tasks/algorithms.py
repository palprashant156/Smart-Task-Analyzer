from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import math

class TaskPriorityAnalyzer:
    """Intelligent task priority scoring and analysis system"""

    def __init__(self, strategy: str = 'smart_balance'):
        self.strategy = strategy
        self.today = datetime.now().date()

    def analyze_tasks(self, tasks: List[Dict]) -> Tuple[List[Dict], List[str]]:
        """
        Analyze and score tasks, return sorted list with explanations
        
        Args:
            tasks: List of task dictionaries
            
        Returns:
            Tuple of (scored_tasks, warnings)
        """
        warnings = []

        # Validate tasks
        validated_tasks, validation_warnings = self._validate_tasks(tasks)
        warnings.extend(validation_warnings)

        # Calculate scores
        scored_tasks = []
        for task in validated_tasks:
            try:
                score = self._calculate_score(task, validated_tasks)
                explanation = self._generate_explanation(task, score)

                scored_task = task.copy()
                scored_task['score'] = score
                scored_task['explanation'] = explanation
                scored_task['priority_level'] = self._get_priority_level(score)

                scored_tasks.append(scored_task)
            except Exception as e:
                warnings.append(f"Error scoring task '{task.get('title', 'Unknown')}': {str(e)}")

        # Sort by strategy
        sorted_tasks = self._sort_by_strategy(scored_tasks)

        return sorted_tasks, warnings

    def _validate_tasks(self, tasks: List[Dict]) -> Tuple[List[Dict], List[str]]:
        """Validate task data and handle missing/invalid fields"""
        validated = []
        warnings = []

        for idx, task in enumerate(tasks):
            try:
                # Check required fields
                if 'title' not in task or not task['title']:
                    warnings.append(f"Task {idx}: Missing or empty title")
                    continue

                # Validate due_date
                if 'due_date' in task:
                    try:
                        due_date = self._parse_date(task['due_date'])
                        task['due_date'] = due_date
                    except Exception as e:
                        warnings.append(f"Task '{task['title']}': Invalid date format")
                        task['due_date'] = self.today + timedelta(days=7)  # Default: 1 week
                else:
                    task['due_date'] = self.today + timedelta(days=7)

                # Validate estimated_hours
                if 'estimated_hours' not in task:
                    task['estimated_hours'] = 2.0
                else:
                    try:
                        task['estimated_hours'] = float(task['estimated_hours'])
                        if task['estimated_hours'] < 0.5:
                            task['estimated_hours'] = 0.5
                    except:
                        warnings.append(f"Task '{task['title']}': Invalid estimated_hours, using default")
                        task['estimated_hours'] = 2.0

                # Validate importance
                if 'importance' not in task:
                    task['importance'] = 5
                else:
                    try:
                        task['importance'] = int(task['importance'])
                        task['importance'] = max(1, min(10, task['importance']))
                    except:
                        warnings.append(f"Task '{task['title']}': Invalid importance, using default")
                        task['importance'] = 5

                # Handle dependencies
                if 'dependencies' not in task:
                    task['dependencies'] = []
                elif not isinstance(task['dependencies'], list):
                    task['dependencies'] = []

                # Add task ID if missing
                if 'id' not in task:
                    task['id'] = f"task_{len(validated)}"

                validated.append(task)

            except Exception as e:
                warnings.append(f"Task {idx}: Skipped due to error: {str(e)}")

        return validated, warnings

    def _detect_circular_dependencies(self, tasks: List[Dict]) -> List[Tuple[str, str]]:
        """Detect circular dependencies using DFS"""
        circular_deps = []
        task_map = {task['id']: task for task in tasks}

        def has_cycle(task_id, visited, rec_stack, path):
            visited.add(task_id)
            rec_stack.add(task_id)
            path.append(task_id)

            task = task_map.get(task_id)
            if task:
                for dep_id in task.get('dependencies', []):
                    if dep_id not in visited:
                        if has_cycle(dep_id, visited, rec_stack, path):
                            return True
                    elif dep_id in rec_stack:
                        # Found circular dependency
                        idx = path.index(dep_id) if dep_id in path else -1
                        if idx >= 0:
                            circular_deps.append((dep_id, task_id))
                        return True

            rec_stack.remove(task_id)
            path.pop()
            return False

        visited = set()
        for task in tasks:
            if task['id'] not in visited:
                has_cycle(task['id'], visited, set(), [])

        return circular_deps

    def _calculate_score(self, task: Dict, all_tasks: List[Dict]) -> float:
        """
        Calculate priority score based on strategy
        
        Score components:
        - Urgency (0-40 points): Days until due date
        - Importance (0-30 points): User-provided importance (1-10)
        - Effort (0-20 points): Estimated hours (lower is better for quick wins)
        - Dependencies (0-10 points): Number of tasks blocked by this one
        """
        urgency_score = self._calculate_urgency_score(task)
        importance_score = self._calculate_importance_score(task)
        effort_score = self._calculate_effort_score(task, all_tasks)
        dependency_score = self._calculate_dependency_score(task, all_tasks)

        if self.strategy == 'fastest_wins':
            # Prioritize low-effort tasks
            total = (urgency_score * 0.2 + importance_score * 0.1 +
                    effort_score * 0.6 + dependency_score * 0.1)
        elif self.strategy == 'high_impact':
            # Prioritize importance
            total = (urgency_score * 0.1 + importance_score * 0.7 +
                    effort_score * 0.1 + dependency_score * 0.1)
        elif self.strategy == 'deadline_driven':
            # Prioritize urgency
            total = (urgency_score * 0.7 + importance_score * 0.1 +
                    effort_score * 0.1 + dependency_score * 0.1)
        else:  # smart_balance (default)
            total = (urgency_score * 0.4 + importance_score * 0.3 +
                    effort_score * 0.2 + dependency_score * 0.1)

        return round(total, 2)

    def _calculate_urgency_score(self, task: Dict) -> float:
        """
        Calculate urgency based on due date
        Max 40 points
        """
        due_date = task['due_date']
        if isinstance(due_date, str):
            due_date = self._parse_date(due_date)

        days_until_due = (due_date - self.today).days

        if days_until_due < 0:
            # Past due - exponential penalty
            return 40 * (1 + abs(days_until_due) * 0.5)
        elif days_until_due == 0:
            return 40  # Due today
        elif days_until_due <= 3:
            return 35  # Due very soon
        elif days_until_due <= 7:
            return 25  # Due this week
        elif days_until_due <= 14:
            return 15  # Due next week
        elif days_until_due <= 30:
            return 8  # Due this month
        else:
            return 2  # Due later

    def _calculate_importance_score(self, task: Dict) -> float:
        """
        Calculate importance score
        Max 30 points
        Maps 1-10 scale to 3-30 points
        """
        importance = task.get('importance', 5)
        return (importance / 10) * 30

    def _calculate_effort_score(self, task: Dict, all_tasks: List[Dict]) -> float:
        """
        Calculate effort score (lower effort = higher score)
        Max 20 points
        Quick wins (under 2 hours) get bonus points
        """
        hours = task.get('estimated_hours', 2)

        # Normalize effort: fewer hours = higher score
        if hours <= 1:
            effort_score = 20  # Quick win!
        elif hours <= 2:
            effort_score = 18
        elif hours <= 4:
            effort_score = 12
        elif hours <= 8:
            effort_score = 8
        else:
            effort_score = 4

        return effort_score

    def _calculate_dependency_score(self, task: Dict, all_tasks: List[Dict]) -> float:
        """
        Calculate dependency score
        Max 10 points
        Tasks that block many other tasks rank higher
        """
        task_id = task['id']
        blocked_count = 0

        for other_task in all_tasks:
            if task_id in other_task.get('dependencies', []):
                blocked_count += 1

        # Logarithmic scale: blocking more tasks = higher score
        if blocked_count == 0:
            return 0
        elif blocked_count == 1:
            return 3
        elif blocked_count == 2:
            return 6
        else:
            return 10

    def _generate_explanation(self, task: Dict, score: float) -> str:
        """Generate human-readable explanation for score"""
        reasons = []

        # Urgency
        due_date = task['due_date']
        if isinstance(due_date, str):
            due_date = self._parse_date(due_date)

        days_until = (due_date - self.today).days
        if days_until < 0:
            reasons.append(f"⚠️ OVERDUE by {abs(days_until)} days")
        elif days_until == 0:
            reasons.append("🔥 Due TODAY")
        elif days_until <= 3:
            reasons.append(f"📅 Due in {days_until} day(s)")

        # Importance
        importance = task.get('importance', 5)
        if importance >= 8:
            reasons.append(f"⭐ High importance ({importance}/10)")
        elif importance <= 3:
            reasons.append(f"📌 Low importance ({importance}/10)")

        # Effort
        hours = task.get('estimated_hours', 2)
        if hours <= 1:
            reasons.append(f"⚡ Quick win ({hours}h)")
        elif hours >= 8:
            reasons.append(f"🏗️ Complex ({hours}h)")

        # Dependencies
        dependencies = task.get('dependencies', [])
        if dependencies:
            reasons.append(f"🔗 Blocks {len(dependencies)} other task(s)")

        if not reasons:
            reasons.append("Standard priority")

        return " • ".join(reasons)

    def _get_priority_level(self, score: float) -> str:
        """Convert score to priority level"""
        if score >= 30:
            return "CRITICAL"
        elif score >= 20:
            return "HIGH"
        elif score >= 10:
            return "MEDIUM"
        else:
            return "LOW"

    def _sort_by_strategy(self, tasks: List[Dict]) -> List[Dict]:
        """Sort tasks based on selected strategy"""
        return sorted(tasks, key=lambda x: x['score'], reverse=True)

    def get_top_suggestions(self, tasks: List[Dict], count: int = 3) -> List[Dict]:
        """
        Get top N tasks recommended for today
        
        Returns top 3 with personalized recommendations
        """
        if not tasks:
            return []

        # Filter incomplete tasks
        incomplete_tasks = [t for t in tasks if not t.get('completed', False)]

        if not incomplete_tasks:
            return []

        # Sort and get top N
        sorted_tasks = sorted(incomplete_tasks, key=lambda x: x['score'], reverse=True)
        return sorted_tasks[:count]

    def _parse_date(self, date_str) -> datetime.date:
        """Parse various date formats"""
        if isinstance(date_str, datetime):
            return date_str.date()

        formats = [
            '%Y-%m-%d',
            '%Y-%m-%dT%H:%M:%S',
            '%m/%d/%Y',
            '%d/%m/%Y',
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue

        raise ValueError(f"Could not parse date: {date_str}")
