from .models import *
# from rest_framework import serializers
#
# class QuestionAPISerializer(serializers.ModelSerializer):
#     active = serializers.IntegerField(read_only=True)
#     class Meta:
#         model = Question
#         fields = ['id','active','text' ,'qtype','score']
#         # exclude = ['created', 'modified_by','modified',]
#
#
# class QuestionListAPISerializer(serializers.ModelSerializer):
#     qtype = serializers.SerializerMethodField()
#     active = serializers.IntegerField(read_only=True)
#     class Meta:
#         model = Question
#         fields = ['id','active','text' ,'qtype','score']
#         # exclude = ['created', 'modified_by','modified',]
#     def get_qtype(self, obj):
#         return obj.get_qtype_display()
#
# class ChoiceAPISerializer(serializers.ModelSerializer):
#     active = serializers.IntegerField(read_only=True)
#     class Meta:
#         model = Choice
#         fields = ['id','active' ,'text','question','correct_answer']
#         # exclude = ['created', 'modified_by','modified',]
#
#
#     # def to_representation(self, instance):
#     #     representation = super().to_representation(instance)
#     #     representation['correct_answer'] =  instance.get_correct_answer_display()
#
#     #     return representation
#
# class ChoiceListSerializer(serializers.ModelSerializer):
#     active = serializers.IntegerField(read_only=True)
#     class Meta:
#         model = Choice
#         fields = ['id','active' ,'text','question','correct_answer']
#         # exclude = ['created', 'modified_by','modified',]
#
#
#     def to_representation(self, instance):
#         representation = super().to_representation(instance)
#         representation['correct_answer'] =  instance.get_correct_answer_display()
#
#         return representation


##################################
# serializers.py

from rest_framework import serializers
import pytz
from datetime import datetime
from choices import QTYPE_ID
from .models import Survey, Block, Question , Choice

class SurveySerializer(serializers.ModelSerializer):
    data_entry_config = serializers.SerializerMethodField()
    class Meta:
        model = Survey
        # fields = '__all__'
        # exclude = ['created', 'modified_by', 'slug', 'report_code',]
        fields = ['id', 'active','modified','name', 'order', 'periodicity', 'data_entry_level', 'data_entry_config' ,'age_config', 'rule_engine','levels','labels']

    def to_representation(self, instance):
        # Customize the representation here
        representation = super().to_representation(instance)

        # Convert the 'modified' field to a datetime object
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')

        # Add additional fields or modify existing ones
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        representation['rule_engine'] = []  if representation['rule_engine'] == {} else representation['rule_engine']
        representation['levels'] = representation['levels'] if representation['levels'] else ''
        representation['labels'] = representation['labels'] if representation['labels'] else ''


        return representation
    
    def get_data_entry_config(self, instance):
        data = self.context.get('data_config', {})
        return data.get(instance.id, [])
        

class BlockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Block
        # fields = '__all__'
        exclude = ['created', 'modified_by', 'report_code']

    def to_representation(self, instance):
        # Customize the representation here
        representation = super().to_representation(instance)

        # Convert the 'modified' field to a datetime object
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')

        # Add additional fields or modify existing ones
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        
        return representation

class QuestionSerializer(serializers.ModelSerializer):
    survey_id = serializers.SerializerMethodField()
    qtype_id = serializers.SerializerMethodField()
    lang_text = serializers.SerializerMethodField()
    auto_cal = serializers.SerializerMethodField()
    # lang_text = QuestionLanguageTranslationSerializer(many=True, read_only=True, source="questionlanguagetranslation_set")
    class Meta:
        model = Question
        # fields = '__all__'
        exclude = ['created', 'modified_by','config']
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        # Handle None / null values
        fields_to_handle = ['validation_condition', 'validation_message', 'max_value', 'min_value']
        representation.update({field: '' for field in fields_to_handle if representation[field] is None})
        # convert boolean to Integer

        representation['validation'] = '' if representation['validation'] is None else  str(representation['validation'])
        representation['parent'] = representation['parent'] if representation['parent'] else ''
        representation['order'] = representation['order'] if representation['order'] else 0
        representation['report_code'] = int(representation['report_code']) if representation['report_code'] and representation['report_code'].isdigit() else 0
        representation['mandatory'] = int(representation['mandatory'])
        return representation
    

    def get_survey_id(self, instance):
        return instance.block.survey_id or  None
    
    def get_auto_cal(self, instance):
        return instance.api_auto_fill()
    
    def get_qtype_id(self, instance):
        qtype = instance.qtype
        return QTYPE_ID.get(qtype, None)
    
    def get_lang_text(self, instance):
            # Assuming trans is passed as context during serializer initialization
            trans = self.context.get('trans', {})
            # Use instance.id as the key to retrieve the lang_text
            return trans.get(instance.id, [])
    

class ChoiceSerializer(serializers.ModelSerializer):
    survey_id = serializers.SerializerMethodField()
    lang_text = serializers.SerializerMethodField()
    # lang_text = ChoiceLanguageTranslationSerializer(many=True, read_only=True)
    # lang_text = ChoiceLanguageTranslationSerializer(many=True, read_only=True, source="choicelanguagetranslation_set")

    class Meta:
        model = Choice
        exclude = ['created', 'modified_by','show_question','hide_question']


    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        representation['report_code'] = int(representation['report_code']) if representation['report_code'] and representation['report_code'].isdigit() else 0
        return representation

    def get_survey_id(self, instance):
        return instance.question.block.survey_id or  None
    
    def get_lang_text(self, instance):
        # Assuming trans is passed as context during serializer initialization
        trans = self.context.get('trans', {})
        # Use instance.id as the key to retrieve the lang_text
        return trans.get(instance.id, [])

class CandidateReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = CandidateReview  # Replace with CandidateDetails if needed
        exclude = ['timestamp','id','candidate' ,'active','modified','modified_by',]

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        # Convert 'modified' datetime to 'Asia/Kolkata' timezone
        modified_datetime = datetime.strptime(representation['created'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['created'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')

        # Add the human-readable approval status
        representation['status_text'] = instance.get_status_display()

        return representation

class CandidateDetailSerializer(serializers.ModelSerializer):
    reviewer_details = serializers.SerializerMethodField()
    class Meta:
        model = CandidateDetails  # This should be CandidateDetails instead of Choice
        exclude = ['created', 'modified_by','user','operator_details']

    def get_reviewer_details(self, obj):
        review = CandidateReview.objects.filter(candidate=obj).order_by('id')
        return CandidateReviewSerializer(review, many=True).data

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        representation['status_text'] = instance.get_approval_status_display()
        representation['response']=str(representation['response'])
        return representation
    


class VillageReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = VillageReview  # Replace with CandidateDetails if needed
        exclude = ['timestamp','village', 'id', 'active','modified','modified_by',]

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        # Convert 'modified' datetime to 'Asia/Kolkata' timezone
        modified_datetime = datetime.strptime(representation['created'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['created'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')

        # Add the human-readable approval status
        representation['status_text'] = instance.get_status_display()

        return representation


class villageDetailSerializer(serializers.ModelSerializer):
    reviewer_details = serializers.SerializerMethodField()

    class Meta:
        model = VillageDetails  # Replace with CandidateDetails if needed
        exclude = ['created', 'modified_by', 'operator_details']

    def get_reviewer_details(self, obj):
        review = VillageReview.objects.filter(village=obj).order_by('id')
        return VillageReviewSerializer(review, many=True).data
    

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # Convert 'modified' datetime to 'Asia/Kolkata' timezone
        modified_datetime = datetime.strptime(representation['modified'], '%Y-%m-%dT%H:%M:%S.%f%z')
        representation['modified'] = modified_datetime.astimezone(pytz.timezone('Asia/Kolkata')).replace(tzinfo=None).strftime('%Y-%m-%d %H:%M:%S.%f')
        # Add the human-readable approval status
        representation['status_text'] = instance.get_approval_status_display()
        representation['response']=str(representation['response'])

        return representation