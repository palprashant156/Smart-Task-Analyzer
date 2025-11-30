from django.test import TestCase
from .algorithms import TaskPriorityAnalyzer
from datetime import datetime, timedelta, date

class TaskPriorityAnalyzerTests(TestCase):
    """Test suite for task priority algorithm"""

    def setUp(self):
        self.analyzer = TaskPriorityAnalyzer()
        self.today = date.today()

    def test_overdue_task_scoring(self):
        """Overdue tasks should have high urgency scores"""
        task = {
            'id': 1,
            'title': 'Overdue task',
            'due_date': (self.today - timedelta(days=5)).isoformat(),
            'importance': 5,
            'estimated_hours': 2,
            'dependencies': []
        }
        urgency = self.analyzer._calculate_urgency_score(task)
        self.assertGreater(urgency, 40)

    def test_quick_win_effort_scoring(self):
        """Tasks under 1 hour should get max effort score"""
        task = {
            'id': 1,
            'title': 'Quick task',
            'estimated_hours': 0.5,
        }
        effort = self.analyzer._calculate_effort_score(task, [])
        self.assertEqual(effort, 20)

    def test_importance_scoring(self):
        """Importance should scale 1-10 to 3-30 points"""
        task_low = {'importance': 1}
        task_high = {'importance': 10}

        score_low = self.analyzer._calculate_importance_score(task_low)
        score_high = self.analyzer._calculate_importance_score(task_high)

        self.assertLess(score_low, score_high)
        self.assertAlmostEqual(score_high, 30)

    def test_circular_dependency_detection(self):
        """Should detect circular dependencies"""
        tasks = [
            {'id': 1, 'title': 'Task 1', 'dependencies': [2]},
            {'id': 2, 'title': 'Task 2', 'dependencies': [3]},
            {'id': 3, 'title': 'Task 3', 'dependencies': [1]},
        ]

        circular = self.analyzer._detect_circular_dependencies(tasks)
        self.assertGreater(len(circular), 0)

    def test_strategy_fastest_wins(self):
        """Fastest wins should prioritize low-effort tasks"""
        analyzer = TaskPriorityAnalyzer(strategy='fastest_wins')

        tasks = [
            {
                'id': 1,
                'title': 'Quick task',
                'due_date': (self.today + timedelta(days=30)).isoformat(),
                'importance': 3,
                'estimated_hours': 0.5,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Important task',
                'due_date': (self.today + timedelta(days=30)).isoformat(),
                'importance': 10,
                'estimated_hours': 10,
                'dependencies': []
            }
        ]

        scored, _ = analyzer.analyze_tasks(tasks)
        # Quick task should rank higher
        self.assertGreater(scored[0]['score'], scored[1]['score'])

    def test_strategy_deadline_driven(self):
        """Deadline driven should prioritize due dates"""
        analyzer = TaskPriorityAnalyzer(strategy='deadline_driven')

        tasks = [
            {
                'id': 1,
                'title': 'Soon task',
                'due_date': (self.today + timedelta(days=1)).isoformat(),
                'importance': 1,
                'estimated_hours': 10,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Important task',
                'due_date': (self.today + timedelta(days=30)).isoformat(),
                'importance': 10,
                'estimated_hours': 0.5,
                'dependencies': []
            }
        ]

        scored, _ = analyzer.analyze_tasks(tasks)
        # Soon task should rank higher despite low importance
        self.assertGreater(scored[0]['score'], scored[1]['score'])

    def test_missing_data_handling(self):
        """Should handle missing data gracefully"""
        tasks = [
            {
                'title': 'Incomplete task',
                # Missing: due_date, importance, estimated_hours
            }
        ]

        scored, warnings = self.analyzer.analyze_tasks(tasks)
        # Should add defaults and succeed
        self.assertEqual(len(scored), 1)
        self.assertGreater(len(warnings), 0)

    def test_dependency_scoring(self):
        """Tasks blocking others should score higher"""
        tasks = [
            {
                'id': 1,
                'title': 'Blocking task',
                'due_date': self.today.isoformat(),
                'importance': 5,
                'estimated_hours': 2,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Blocked task',
                'due_date': self.today.isoformat(),
                'importance': 5,
                'estimated_hours': 2,
                'dependencies': [1]
            }
        ]

        dep_score_1 = self.analyzer._calculate_dependency_score(tasks[0], tasks)
        dep_score_2 = self.analyzer._calculate_dependency_score(tasks[1], tasks)

        # Task 1 blocks task 2, so should have higher dependency score
        self.assertGreater(dep_score_1, dep_score_2)
