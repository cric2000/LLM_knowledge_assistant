from django.urls import path
from .views import DocumentUploadView, AskQuestionView, InteractionListView

urlpatterns = [
    path('upload/', DocumentUploadView.as_view(), name='document-upload'),
    path('ask-question/', AskQuestionView.as_view(), name='ask-question'),
    path('interactions/', InteractionListView.as_view(), name='interaction-list'),
]
