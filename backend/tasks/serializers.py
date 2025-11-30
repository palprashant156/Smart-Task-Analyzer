from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    dependencies = serializers.PrimaryKeyRelatedField(
        queryset=Task.objects.all(),
        many=True,
        required=False
    )
    score = serializers.FloatField(read_only=True)
    priority_level = serializers.CharField(read_only=True)
    explanation = serializers.CharField(read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'due_date', 'estimated_hours',
            'importance', 'dependencies', 'completed', 'score',
            'priority_level', 'explanation'
        ]

class TaskInputSerializer(serializers.Serializer):
    """Serializer for bulk task input"""
    tasks = serializers.ListField(
        child=serializers.DictField()
    )

class TaskAnalysisSerializer(serializers.Serializer):
    """Serializer for task analysis requests"""
    tasks = serializers.ListField(
        child=serializers.DictField()
    )
    strategy = serializers.ChoiceField(
        choices=['smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven'],
        default='smart_balance'
    )
