from django.contrib import admin
from django.urls import path, include
from .web_views import *
urlpatterns = [

   
    path('content/', ContentListAPIView.as_view(), name='content-list'),
    path('content/save/', ContentCreateUpdateAPIView.as_view(), name='content-create-update'),


    path('batch/', BatchListAPIView.as_view(), name='batch-list'),
    path('batch/save/', BatchCreateUpdateApiViews.as_view(), name='batch-create-update'),

    #web content
    path('web-content/', ContentListing.as_view(), name='web-contentlist'),
    path('web-content-add/', ContentAddView.as_view(), name='web-content-add'),
    path('web-content-edit/<int:pk>/', ContentEditView.as_view(), name='web-content-edit'),
    path('web-content-detail/<int:id>/', ContentDetail.as_view(), name='web-content-det'),
    path('deactivate-content/<int:pk>/', DeleteContent.as_view(), name='deactivate-content'),
    #web question
    path('web-question/', QuestionListing.as_view(), name='web-questionlist'),
    path('web-question-add/', QuestionAddEditView.as_view(), name='web-question-add'),
    path('question-edit/<int:pk>/', QuestionAddEditView.as_view(), name='web-question-edit'),
    path('deactivate-question/<int:pk>/', DeleteQuestion.as_view(), name='deactivate-question'),
    #web choices
    path('web-question-detail/<int:id>/', QuestionDetail.as_view(), name='web-question-detail'),
    path('web-qstn-choices/<int:question_id>/', QuestionChoicesListView.as_view(), name='web-qstn-choices'),
    path('web-qstn-choices/add/<int:question_id>/', ChoiceAddEditView.as_view(), name='web-choice-add'),
    path('web-qstn-choices/edit/<int:question_id>/<int:choice_id>/', ChoiceAddEditView.as_view(), name='web-choice-edit'),
    #web donor
    path('web-donor/', DonorListingView.as_view(), name='web-donorlist'),
    path('web-donor-add/', DonorAddEditView.as_view(), name='web-donor-add'),
    path('donor-edit/<int:pk>/', DonorAddEditView.as_view(), name='web-donor-edit'),
    path('deactivate-donor/<int:pk>/', DeleteDonor.as_view(), name='deactivate-donor'),
    #user
    path('web-user/', UserListing.as_view(), name='web-user'),
    path('web-user-add/', UserAddView.as_view(), name='web-user-add'),
    path('web-user-edit/<int:pk>/', UserEditView.as_view(), name='web-user-edit'),
    path('web-user-detail/<int:id>/', UserDetail.as_view(), name='user-detail'),
    path('reset-password/<int:id>/', UserPasswordChange.as_view(), name='reset-password'),
    path('deactivate-user/<int:pk>/', ActivateDeactivateUser.as_view(), name='deactivate-user'),
    #component
    path('web-component/', ComponentListing.as_view(), name='web-complist'),
    path('web-component-add/', ComponentAddEditView.as_view(), name='web-comp-add'),
    path('web-component-edit/<int:pk>/', ComponentAddEditView.as_view(), name='web-comp-edit'),
    path('web-comp-detail/<int:id>/', ComponentDetail.as_view(), name='web-comp-detail'),
    path('deactivate-comp/<int:pk>/', DeleteComponent.as_view(), name='deactivate-comp'),
    #template
    path('web-template/', TemplateListingView.as_view(), name='web-templatelist'),
    path('web-template-add/', TemplateAddEditView.as_view(), name='web-template-add'),
    path('web-template-edit/<int:pk>/', TemplateAddEditView.as_view(), name='web-template-edit'),
    path('deactivate-template/<int:pk>/', DeleteTemplate.as_view(), name='deactivate-template'),
    #trainer
    path('web-trainer/', TrainerListingView.as_view(), name='web-trainer'),
    path('web-trainer-add/', TrainerAddEditView.as_view(), name='web-trainer-add'),
    path('web-trainer-edit/<int:pk>/', TrainerAddEditView.as_view(), name='web-trainer-edit'),
    path('deactivate-trainer/<int:pk>/', DeleteTrainer.as_view(), name='deactivate-trainer'),
    path('trainer-approval/', TrainerApprovalView.as_view(), name='web-trainer-approval'),
]