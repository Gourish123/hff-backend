from django import forms
from survey.models import *

class CandidateForm(forms.ModelForm):
    class Meta:
        model = CandidateDetails
        fields = '__all__'