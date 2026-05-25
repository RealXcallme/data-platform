from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import ExecutionTask
from .serializers import ExecutionTaskSerializer


@api_view(['GET'])
def execution_task_list(request):
    queryset = ExecutionTask.objects.all()

    serializer = ExecutionTaskSerializer(
        queryset,
        many=True
    )

    return Response(serializer.data)


@api_view(['POST'])
def create_execution_task(request):
    serializer = ExecutionTaskSerializer(
        data=request.data
    )

    if serializer.is_valid():
        item = serializer.save()

        return Response(
            ExecutionTaskSerializer(item).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
