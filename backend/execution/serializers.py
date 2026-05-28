from rest_framework import serializers
from .models import ExecutionTask


class ExecutionTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExecutionTask
        fields = '__all__'
