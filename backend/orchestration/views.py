from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import (
    Workflow,
    WorkflowNode,
    WorkflowEdge
)

from .serializers import (
    WorkflowSerializer
)


@api_view(['GET'])
def workflow_list(request):
    queryset = Workflow.objects.all()

    serializer = WorkflowSerializer(
        queryset,
        many=True
    )

    return Response(serializer.data)


@api_view(['POST'])
def create_workflow(request):
    serializer = WorkflowSerializer(
        data=request.data
    )

    if serializer.is_valid():
        item = serializer.save()

        return Response(
            WorkflowSerializer(item).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
def workflow_detail(request, workflow_id):
    workflow = Workflow.objects.get(id=workflow_id)

    serializer = WorkflowSerializer(workflow)

    return Response(serializer.data)
