from django.urls import path
from .views import (
    DataExportView,
    DataImportUploadView,
    DataImportResolveConflictsView,
    VersionManagementView,
    TemplateLibraryView,
    ApplyTemplateView,
    CustomTemplatesView,
    DatasetPreviewView
)

urlpatterns = [
    path('export', DataExportView.as_view(), name='data-export'),
    path('import/upload', DataImportUploadView.as_view(), name='data-import-upload'),
    path('import/resolve-conflicts', DataImportResolveConflictsView.as_view(), name='data-import-resolve-conflicts'),
    path('versions/<str:report_id>', VersionManagementView.as_view(), name='version-management'),
    path('templates/library', TemplateLibraryView.as_view(), name='template-library'),
    path('templates/apply', ApplyTemplateView.as_view(), name='apply-template'),
    path('templates/custom', CustomTemplatesView.as_view(), name='custom-templates'),
    path('preview/<str:dataset_id>', DatasetPreviewView.as_view(), name='dataset-preview'),
]
