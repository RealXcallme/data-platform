from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['POST'])
def check_permission(request):
    permission = request.data.get('permission')

    return Response({
        'permission': permission,
        'has_permission': True
    })


@api_view(['GET'])
def roles(request):
    return Response([
        {
            'id': 1,
            'name': 'system_admin',
            'label': '系统管理员'
        },
        {
            'id': 2,
            'name': 'project_manager',
            'label': '项目经理'
        },
        {
            'id': 3,
            'name': 'data_analyst',
            'label': '数据分析员'
        }
    ])


@api_view(['GET'])
def permission_preview(request):
    return Response({
        'departments': [1001, 1002, 1005],
        'projects': ['P_2023_001', 'P_2023_002'],
        'accessibleTree': [
            {
                'id': 'D1001',
                'name': '研发部',
                'children': [
                    {
                        'id': 'P2023001',
                        'name': '智能设备监控系统'
                    }
                ]
            },
            {
                'id': 'D1002',
                'name': '市场部',
                'children': [
                    {
                        'id': 'P2023002',
                        'name': '新零售数据分析'
                    }
                ]
            }
        ]
    })
