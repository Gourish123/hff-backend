
import traceback
import sys
import logging
import datetime , os
import json
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated 
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import connection
from masterdata.models import MasterLookUp , Boundary 
from django.contrib.auth.models import Group
from user_profile.models import UserDeviceDetails, UserLocationMapping
from custom_classes import  CustomizeError
from config import COUSTOM_LIMIT
from hff_mis.settings import BASE_DIR 
# from .common_method import convert_ist_to_utc
from lms.app_serializers import *
from survey.models import *
import pytz
from datetime import datetime
from survey.serializers import *
from user_profile.serializer import UserLocationMappingSerializer , UserBoundarySerializer

def convert_ist_to_utc(string):
    date_object = datetime.strptime(string, '%Y-%m-%d %H:%M:%S.%f')
    date_object = pytz.timezone('Asia/Kolkata').localize(date_object)
    date_object = date_object.astimezone(pytz.timezone('UTC'))
    return date_object

def get_data_entry_config(survey_id):
    data_config = SurveyDataEntryConfig.objects.filter(survey_id__in= survey_id , active = 2).values('survey_id','object_id',)

    config_dict ={}
    # Use a list comprehension to update trans_dic
    [config_dict.setdefault(item['survey_id'], []).append(item['object_id']) for item in data_config]
    # print(config_dict)
    return config_dict

def get_quest_trans(trans_id):
    trans = QuestionLanguageTranslation.objects.filter(question_id__in = trans_id).values('question_id', 'language_id', 'text')

    trans_dic ={}
    # Use a list comprehension to update trans_dic
    [trans_dic.setdefault(item['question_id'], []).append({
        "language": item['language_id'],
        "text": item['text']
    }) for item in trans]
    # print(trans_dic)
    return trans_dic

def get_choice_trans(trans_id):
    trans = ChoiceLanguageTranslation.objects.filter(choice_id__in = trans_id).values('choice_id', 'language_id', 'text')
    trans_dic ={}
    # Use a list comprehension to update trans_dic
    [trans_dic.setdefault(item['choice_id'], []).append({
        "language": item['language_id'],
        "text": item['text']
    }) for item in trans]

    return trans_dic

# Master pull api
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
class MasterApi(CustomizeError,APIView):
    def post(self, request, *args, **kwargs):
        data = request.data
        userid = data.get('uid') #User Id
        version = data.get('vc') # app version
        roleid = str(data.get('roleid',''))
        project_modified = data.get('pm') #last project modified date
        batch_modified = data.get('batch_m') #last batch modified date
        comp_modified = data.get('comp_m') #last component modified date
        ml_modified = data.get('ml_m') #last masterlookup modified date
        bd_modified = data.get('bd_m') #last boundary / location modified date

        p_id = data.get('pid') #last project id
        batch_id = data.get('batch_id') #last batch id
        comp_id = data.get('comp_id') #last batch id
        bd_id = data.get('bd_id') #last boundary id

        survey_modified = data.get('sm') #last survey modified date
        block_modified = data.get('bm')  #last block modified date
        question_modified = data.get('qm')  #last question modified date
        choice_modified = data.get('cm')

        s_id = data.get('sid') #last survey id
        b_id = data.get('bid') #last block id
        q_id = data.get('qid') #last question id
        c_id = data.get('cid') #last choice translation id
        stop_call = False
        # connection.force_debug_cursor = True

        userloc_serializer = []
        user_loc_data = []

        if roleid:
            survey_obj = Survey.objects.filter(interface__in = [2,3] , group__id = int(roleid) ) # 2,3 app, both
        else:
            survey_obj = Survey.objects.filter(interface__in = [2,3])

        if survey_modified and s_id:
            survey_modified = convert_ist_to_utc(survey_modified)
            survey_queryset = survey_obj.filter(Q(modified__gt=survey_modified)|Q(modified=survey_modified,id__gt=s_id)).order_by('modified', 'id')
        else:
            survey_queryset = survey_obj.order_by('modified','id')
        survey_queryset = survey_queryset[:COUSTOM_LIMIT]
        data_config_dict= get_data_entry_config(survey_queryset.values_list('id'))
        survey_serializer = SurveySerializer(survey_queryset, many=True , context={'data_config': data_config_dict})
       

        # block data
        block_obj = Block.objects.filter(survey__in = survey_obj)
        if block_modified and b_id:
            block_modified = convert_ist_to_utc(block_modified)
            block_queryset = block_obj.filter(Q(modified__gt=block_modified)|Q(modified=block_modified,id__gt=b_id)).order_by('modified', 'id')
        else:
            block_queryset = block_obj.filter().order_by('modified','id')
        block_queryset = block_queryset[:COUSTOM_LIMIT]
        block_serializer = BlockSerializer(block_queryset, many=True)
        

        # Question data
        question_obj = Question.objects.filter(block__in = block_obj)
        if question_modified and q_id:
            question_modified = convert_ist_to_utc(question_modified)
            question_queryset = question_obj.filter(Q(modified__gt=question_modified)|Q(modified=question_modified,id__gt=q_id)).select_related('block').order_by('modified', 'id')
        else:
            question_queryset = question_obj.filter().select_related('block').order_by('modified','id')
        question_queryset = question_queryset[:COUSTOM_LIMIT]
        trans_q_dic = get_quest_trans(question_queryset.values_list('id'))
        question_serializer = QuestionSerializer(question_queryset, many=True, context={'trans': trans_q_dic})


        # Choice data
        choice_obj = Choice.objects.filter(question__in = question_obj)
        if choice_modified and c_id:
            choice_modified = convert_ist_to_utc(choice_modified)
            choice_queryset = choice_obj.filter(Q(modified__gt=choice_modified)|Q(modified=choice_modified,id__gt=c_id)).select_related('question' , 'question__block',).prefetch_related('skip_question').order_by('modified', 'id')
        else:
            choice_queryset = choice_obj.filter().select_related('question' , 'question__block',).prefetch_related('skip_question').order_by('modified','id')
        choice_queryset = choice_queryset[:COUSTOM_LIMIT]
        trans_c_dic = get_choice_trans(choice_queryset.values_list('id'))
        choice_serializer = ChoiceSerializer(choice_queryset, many=True, context={'trans': trans_c_dic})

        # Batch list 
        # based on fc/tc user, it will send the batches
        if roleid in ('5', '4'):  # 5 : FC , 4 : TC
            filter_field = 'fc__in' if roleid == '5' else 'tc__in'
            batch_obj = Batch.objects.filter(**{filter_field: [userid]})
            if batch_modified and batch_id:
                batch_modified = convert_ist_to_utc(batch_modified)
                batch_queryset = batch_obj.filter(
                    Q(modified__gt=batch_modified) | Q(modified=batch_modified, id__gt=batch_id)
                ).order_by('modified', 'id')
            else:
                batch_queryset = batch_obj.order_by('modified', 'id')
                        
            batch_queryset = batch_queryset[:COUSTOM_LIMIT]
            batch_serializer = BatchSerializer(batch_queryset, many=True)
            
            loc_list=[]
            for i in batch_obj:
                loc_list.extend(i.boundary.all())
            loc_list_serializer = UserBoundarySerializer(loc_list, many= True)
            user_loc_data = loc_list_serializer.data
            # print(loc_list , "--------------")
        else:
            # Handle the case where the roleid is not 5 or 4
            batch_serializer = BatchSerializer([], many=True)

            ##### UserLocationMapping
            user_loc_queryset = UserLocationMapping.objects.select_related('user', 'boundary').filter(active = 2, user = userid)
            userloc_serializer = UserLocationMappingSerializer(user_loc_queryset , many= True)
            userloc_serializer = userloc_serializer.data

        # Project list :
        project_list = batch_obj.values_list("project" ,flat=True )
        project_obj = Project.objects.filter(id__in = project_list)
        if project_modified and p_id:
            project_modified = convert_ist_to_utc(project_modified)
            project_queryset = project_obj.filter(Q(modified__gt=project_modified )|Q(modified=project_modified,id__gt=p_id )).order_by('modified', 'id')
        else:
            project_queryset = project_obj.filter(active = 2).order_by('modified','id')
        project_queryset = project_queryset[:COUSTOM_LIMIT]
        project_serializer = ProjectSerializer(project_queryset, many=True)


        # Component list 
        if comp_modified and comp_id:
            compnent_modified = convert_ist_to_utc(comp_modified)
            component_queryset = Component.objects.filter(Q(modified__gt=compnent_modified )|Q(modified=compnent_modified,id__gt=comp_id )).order_by('modified', 'id')
        else:
            component_queryset = Component.objects.filter(active = 2).order_by('modified','id')
        component_queryset = component_queryset[:COUSTOM_LIMIT]
        component_serializer = ComponentSerializer(component_queryset, many=True)

        # List of Boundry data
        if bd_modified and bd_id:
            bd_modified = convert_ist_to_utc(bd_modified)
            bd_queryset = Boundary.objects.filter(Q(modified__gt=bd_modified)|Q(modified=bd_modified,id__gt=bd_id)).order_by('modified', 'id')
        else:
            bd_queryset = Boundary.objects.filter().order_by('modified','id')
        bd_queryset = bd_queryset[:COUSTOM_LIMIT]
        bd_serializer = BoundarySerializer(bd_queryset, many=True)

        # Master Lookup data
        if ml_modified:
            ml_modified = convert_ist_to_utc(ml_modified)
            ml_queryset = MasterLookUp.objects.exclude(parent__isnull=True).filter(modified__gt=ml_modified).order_by('modified', 'id')
        else:
            ml_queryset = MasterLookUp.objects.exclude(parent__isnull=True).filter().order_by('modified','id')
        ml_queryset = ml_queryset[:COUSTOM_LIMIT]
        masterloopup_serializer = MasterLookUpSerializer(ml_queryset, many=True)

        ##### UserLocationMapping
        # user_loc_queryset = UserLocationMapping.objects.select_related('user', 'boundary').filter(active = 2, user = userid)
        # print(user_loc_queryset, '-----------------')
        # loc_list = user_loc_queryset.values_list('boundary_id' , flat=True)
        

        # connection.force_debug_cursor = False
                    
        response_data = {
        'project': project_serializer.data,
        'batch': batch_serializer.data,
        'component': component_serializer.data,
        'ml': masterloopup_serializer.data,
        'loc':bd_serializer.data,
        'survey': survey_serializer.data,
        'blk': block_serializer.data,
        'quest': question_serializer.data,
        'choice': choice_serializer.data,
        'user_loc' : userloc_serializer or user_loc_data
        
        }

        if all(not response_data[key] for key in response_data.keys()):
            response_data["stopCalling"] = True
            response_data['status']=2
        else:
            response_data["stopCalling"] = False
            response_data['status']=2

        # response_data.update({'rn':vc_data})

        api_status = status.HTTP_200_OK
        return Response(response_data, status=api_status)
    



# pull api
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
class PullApi(CustomizeError,APIView):
    def post(self, request, *args, **kwargs):
        # Your custom logic here
        data = request.data
        userid = data.get('uid')
        roleid = str(data.get('roleid'))
        candidate_m       = data.get('candidate_m')                   #last Candidate modified
        candidate_id       = int(data.get('candidate_id','0'))            #last Candidate id
        village_m       = data.get('village_m')                   #last village modified
        village_id       = int(data.get('village_id','0'))            #last village id
        stop_call = False

        candidate_list = CandidateDetails.objects.all().order_by('modified', 'id')
        if roleid in ('5', '4'):  # 5 : FC , 4 : TC
            filter_field = 'fc__in' if roleid == '5' else 'tc__in'
            batch_obj = Batch.objects.filter(**{filter_field: [userid]})
            candidate_list = candidate_list.filter(batch_id__in=batch_obj.values('id'))
        if candidate_m and candidate_id:
            candidate_m = convert_ist_to_utc(candidate_m)
            candidate_list = candidate_list.filter(Q(modified__gt=candidate_m)|Q(modified=candidate_m,id__gt=candidate_id))
        
        candidate_list = candidate_list[:COUSTOM_LIMIT]
        candidate_serializer = CandidateDetailSerializer(candidate_list, many=True)

        # Viilage details for Approraval flow
        villagedetails_list = VillageDetails.objects.all().order_by('modified', 'id')
        if village_m and village_id:
            village_m = convert_ist_to_utc(village_m)
            villagedetails_list = villagedetails_list.filter(Q(modified__gt=village_m)|Q(modified=village_m,id__gt=village_id))

        villagedetails_list = villagedetails_list[:COUSTOM_LIMIT]
        village_serializer = villageDetailSerializer(villagedetails_list, many=True)


        # connection.force_debug_cursor = False
        response_data = {
            # 'status': 2,
            'candidate_detail' : candidate_serializer.data ,
            'village_detail' : village_serializer.data
            
        }

        if all(not response_data[key] for key in response_data.keys()):
            response_data["stopCalling"] = True
            response_data['status']=2
        else:
            response_data["stopCalling"] = False
            response_data['status']=2
        
        api_status = status.HTTP_200_OK
        return Response(response_data, status=api_status)
    

def datetime_serializer(obj):
    if isinstance(obj, datetime):
        return obj.strftime('%Y-%m-%d %H:%M:%S')
    raise TypeError("Type not serializable")


def create_post_log(request, data, response):
    today_date = datetime.now()
    year = today_date.strftime("%Y")
    dt = today_date.strftime("%d")
    m = today_date.strftime("%m")
    hour = today_date.strftime("%H")
    minute = today_date.strftime("%M")
    new_file_path = '%s/media/logSync/%s/%s/%s' % (BASE_DIR, year, m, dt)
    if not os.path.exists(new_file_path):
        os.makedirs(new_file_path)
    file_name = "SyncLog" + "-" + year + "-" + m + "-" + dt + ".txt"
    full_filename = os.path.join(BASE_DIR, new_file_path, file_name)
    with open(full_filename, 'a', encoding='utf8') as f:
        f.writelines("\n\n\n==================================================\n\n")
        f.writelines("\nLog Date & Time : " + datetime.now().strftime("%m/%d/%Y, %H:%M:%S")+"hrs")
        f.writelines("\nRequest: {}\n".format(request))
        json.dump(data, f, ensure_ascii=False, indent=4, default=datetime_serializer)
        f.writelines("\nResponse: {}\n".format(response))
    return True


# common method to store error log in table
def CreateSyncErrorLog(user,param,error,type,uuid ):

    error_log = SyncErrorLog(
    error_msg=error,
    user_id=user,
    modified_by_id=user,
    parameter=param,
    type=type,
    uuid=uuid
    )
    error_log.save()

class PushApi(APIView):
    @method_decorator(csrf_exempt)
    def post(self, request):
        candidate_success = []
        village_success = []
        data = request.data
        userid= data.get('uid') # user id
        # print(userid, '-----------------')
        partner_id = data.get('partner_id')
        av = data.get('av') #android version
        candidate_success = candidate_fun(request)
        village_success = village_fun(request)  # Viilage details for Approraval flow
        response = {
            "status": 2,
            "msg": "data synced",
            "candidate" : candidate_success ,
            "village" : village_success
     
        }
        create_post_log(request,request.POST ,response)

        return Response(response)


def candidate_fun(self):
    objlist = []
    msg = ''
    
    # Ensure 'candidates' data is being retrieved from request.data
    candidates_data = json.loads(self.POST.get('candidates'))
    # Loop over the candidates list
    for data in candidates_data:
        try:
            uid = int(self.data.get('uid'))
            if data.get('id'):
                # Update existing candidate details
                obj = CandidateDetails.objects.get(id=data.get('id'))
                obj.modified_by_id = uid
                obj.batch_id = data.get('batch')
                obj.village_id = data.get('village')
                obj.submission_date = data.get('submission_date')
                obj.mobile_number = data.get('mobile_number')
                obj.candidate_name = data.get('candidate_name')
                obj.response = data.get('response')
                obj.operator_details= eval(self.POST.get('OperatorDetails', '{}'))
                obj.save()
                msg = ''
            else:
                obj,created = CandidateDetails.objects.get_or_create(
                    uuid=str(data.get('uuid')),
                    defaults={
                    "modified_by_id" : uid,
                    "operator_details" :eval(self.POST.get('OperatorDetails','{}')),
                    "batch_id":data.get('batch'),
                    "village_id" : data.get('village'),
                    "submission_date" : data.get('submission_date'),
                    # # "parent": Beneficiary.objects.get(uuid = data.get("parent_uuid")) if parent_uuid is not '' else None
                    "mobile_number":data.get('mobile_number'),
                    "candidate_name":  data.get('candidate_name'),
                    "response": data.get('response')})
                msg = ''
            sync = 2
            id = obj.id
            uuid = obj.uuid
            msg = msg
        except CandidateDetails.DoesNotExist:
            sync = 3
            id = data.get('id', 0)
            uuid = data.get('uuid')
            msg = "Candidate does not exist"
            CreateSyncErrorLog(uid, data, msg, "Candidate", uuid)

        except Exception as e:
            # Check if the error is due to a unique constraint violation on mobile_number
            if 'survey_candidatedetails_mobile_number_key' in str(e):
                # Handle the specific case where the mobile_number already exists
                # print("Mobile number already exists!")
                sync = 4
                id = data.get('id', 0)
                uuid = data.get('uuid')
                msg = "Mobile number already exists!"
            else:
                sync = 0
                id = data.get('id', 0)
                uuid = data.get('uuid')
                msg = str(e)
            CreateSyncErrorLog(uid, data, msg, "Candidate", uuid)

        objlist.append({"id": id, "uuid": uuid, "sync": sync, "msg": msg})

    return objlist


# Village detail capture
def village_fun(self):
    objlist = []
    msg = ''
    print(self.POST.get('village') , "--------village")
    # Ensure 'candidates' data is being retrieved from request.data
    village_data = json.loads(self.POST.get('village'))
    # Loop over the candidates list
    for data in village_data:
        try:
            uid = int(self.data.get('uid'))
            if data.get('id'):
                # Update existing candidate details
                obj = VillageDetails.objects.get(id=data.get('id'))
                obj.modified_by_id = uid
                obj.village_id = data.get('village')
                obj.submission_date = data.get('submission_date')
                obj.response = data.get('response')
                obj.operator_details= eval(self.POST.get('OperatorDetails', '{}'))
                obj.save()
                msg = ''
            else:
                obj,created = VillageDetails.objects.get_or_create(
                    uuid=str(data.get('uuid')),
                    defaults={
                    "modified_by_id" : uid,
                    "operator_details" :eval(self.POST.get('OperatorDetails','{}')),
                    # "batch_id":data.get('batch'),
                    "village_id" : data.get('village'),
                    "submission_date" : data.get('submission_date'),
                    "response": data.get('response')})
                msg = ''
            sync = 2
            id = obj.id
            uuid = obj.uuid
            msg = msg
        except VillageDetails.DoesNotExist:
            sync = 3
            id = data.get('id', 0)
            uuid = data.get('uuid')
            msg = "Village does not exist"
            CreateSyncErrorLog(uid, data, msg, "Village", uuid)

        except Exception as e:
            # Check if the error is due to a unique constraint violation on mobile_number
            if 'survey_villagedetails_village_id_key' in str(e):
                # Handle the specific case where the mobile_number already exists
                # print("Village already exists!")
                sync = 4
                id = data.get('id', 0)
                uuid = data.get('uuid')
                msg = "Village id already exists!"
            else:
                sync = 0
                id = data.get('id', 0)
                uuid = data.get('uuid')
                msg = str(e)
            CreateSyncErrorLog(uid, data, msg, "Vilage", uuid)

        objlist.append({"id": id, "uuid": uuid, "sync": sync, "msg": msg})

    return objlist
