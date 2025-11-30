from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .algorithms import TaskPriorityAnalyzer
from datetime import datetime, timedelta
import json

class TaskAnalyzeView(APIView):
    """Analyze and score tasks"""

    def post(self, request):
        try:
            data = request.data

            # Get strategy (default: smart_balance)
            strategy = data.get('strategy', 'smart_balance')

            # Validate strategy
            valid_strategies = ['smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven']
            if strategy not in valid_strategies:
                return Response(
                    {'error': f'Invalid strategy. Valid options: {valid_strategies}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get tasks
            tasks = data.get('tasks', [])
            if not isinstance(tasks, list):
                return Response(
                    {'error': 'Tasks must be a list'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not tasks:
                return Response(
                    {'error': 'No tasks provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Analyze tasks
            analyzer = TaskPriorityAnalyzer(strategy=strategy)
            sorted_tasks, warnings = analyzer.analyze_tasks(tasks)

            # Detect circular dependencies
            circular_deps = analyzer._detect_circular_dependencies(tasks)

            return Response({
                'success': True,
                'strategy': strategy,
                'tasks': sorted_tasks,
                'warnings': warnings,
                'circular_dependencies': [
                    {'from': dep[0], 'to': dep[1]} for dep in circular_deps
                ],
                'task_count': len(sorted_tasks)
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TaskSuggestView(APIView):
    """Get top 3 suggested tasks for today"""

    def post(self, request):
        try:
            data = request.data
            tasks = data.get('tasks', [])
            strategy = data.get('strategy', 'smart_balance')

            if not tasks:
                return Response(
                    {'error': 'No tasks provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Analyze all tasks first
            analyzer = TaskPriorityAnalyzer(strategy=strategy)
            sorted_tasks, warnings = analyzer.analyze_tasks(tasks)

            # Get top 3 suggestions
            suggestions = sorted_tasks[:3]

            return Response({
                'success': True,
                'suggestions': suggestions,
                'count': len(suggestions),
                'warnings': warnings
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class HealthCheckView(APIView):
    """Health check endpoint"""

    def get(self, request):
        return Response({
            'status': 'healthy',
            'message': 'Smart Task Analyzer API is running'
        })
