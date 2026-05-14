from django.urls import path
from .web_views import *

urlpatterns = [
    path('question-view/', QuestionViewAPI.as_view(), name = 'question-view'),
    path('question-add-edit/', QuestionCreateUpdateAPIView.as_view(), name = 'question-add-edit'),
    path('choice-view/', ChoiceViewAPI.as_view(), name = 'choice-view'),
    path('choice-add-edit/', ChoiceCreateUpdateAPIView.as_view(), name = 'choice-add-edit'),

    #candidate
    path('get-batches/', get_batches_by_project, name='get_batches_by_project'),
    path('web-candidate/', CandidateListingView.as_view(), name='web-candidate'),
    path('candidate-approval/<candidate_id>/', candidate_approval, name = 'candidate-approval'),
    #village
    path('web-village/', VillageDetailsListingView.as_view(), name='web-village')
]