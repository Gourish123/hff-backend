from django import forms
from lms.models import Content, TrainingMaster, Trainer
from survey.models import MasterQuestion, MasterChoice
from project.models import Donor, Component
from masterdata. models import *

class ContentForm(forms.ModelForm):
    class Meta:
        model = Content
        fields = '__all__'

class ContentAddForm(forms.ModelForm):
    tags = forms.CharField(required=True)

    class Meta:
        model = Content
        fields = ['name', 'type', 'major_version', 'minor_version', 'tags', 'duration', 'description', 'file']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['tags'].initial = ', '.join(tag.name for tag in self.instance.tags.all())

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        tags = self.cleaned_data['tags']
        tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
        instance.tags.set(tag_list)
        return instance
    
class QuestionForm(forms.ModelForm):
    tags = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Enter tags/keywords'}))

    class Meta:
        model = MasterQuestion
        fields = '__all__'
        widgets = {
            'tags': forms.TextInput(attrs={'placeholder': 'Enter tags/keywords'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:  
            self.fields['tags'].initial = ', '.join(tag.name for tag in self.instance.tags.all())  
        self.fields['active'].required = False  

    def save(self, commit=True):
        instance = super().save(commit=False)
        tags = self.cleaned_data.get('tags', '')
    
        tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
        if commit:
            instance.save()  
            instance.tags.set(tag_list)  
    
        return instance

class ChoiceForm(forms.ModelForm):
    class Meta:
        model = MasterChoice
        exclude = ['question']

class DonorForm(forms.ModelForm):
    class Meta:
        model = Donor
        exclude = ['active', 'created', 'modified', 'modified_by']

class ComponentForm(forms.ModelForm):
    class Meta:
        model = Component
        exclude = ['active', 'created', 'modified', 'modified_by']

class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'email']  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({'readonly': True})

class TemplateForm(forms.ModelForm):
    class Meta:
        model = TrainingMaster
        exclude = ['active', 'created', 'modified', 'modified_by'] 


class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = ['name', 'contact_number', 'cv', 'topic']