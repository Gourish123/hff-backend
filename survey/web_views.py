from django.shortcuts import render
from .models import *
from .serializers import *
from rest_framework.views import APIView
from hff_mis.paginations import CustomPagination
from rest_framework import status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
# from django.contrib.contenttypes.models import ContentType
from django.views import View
from user_profile.web_views import *
from survey.forms import *
from lms.models import *

pg_size = 10

# Create your views here.

##### Question API #####
class QuestionViewAPI(APIView):
    # permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    def post(self, request, *args, **kwargs):
        question_id = request.data.get('question_id')
        search = request.data.get('search')
        response_data = {}
        response_status = status.HTTP_200_OK
        try:
            question_data = Question.objects.filter().order_by('-id')
            content_type=ContentType.objects.get_for_model(Question).model
            if question_id:
                question_data = question_data.filter(id=question_id)
                if question_data.exists():
                    serializer = QuestionAPISerializer(question_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
                    # response_status = status.HTTP_404_NOT_FOUND
            elif search:
                question_data = question_data.filter(text__icontains=search)
                if question_data.exists():
                    serializer = QuestionListAPISerializer(question_data, many=True)
                    response_data = {'status': 2, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'No Serach Results'}
                    # response_status = status.HTTP_404_NOT_FOUND
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(question_data, request)
                if page is not None:
                    serializer = QuestionListAPISerializer(page, many=True)
                    # response_data = {"status": 2, 'content_type' : content_type, 'data': serializer.data}
                    return paginator.get_paginated_response({"status": 2, 'content_type' : content_type, 'data': serializer.data})

                else:
                    response_data = {'status': 2, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        return Response(response_data, status=response_status)
    
class QuestionCreateUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication
    def post(self, request):
        question_id = request.data.get('id', None)
        response_data = {}
        response_status = status.HTTP_200_OK
        if question_id:
            # Update existing content
            question_instance = get_object_or_404(Question, id=question_id)
            serializer = QuestionAPISerializer(question_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        else:
            # Create new content
            serializer = QuestionAPISerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
                # response_status = status.HTTP_201_CREATED
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=response_status)
    
##### Choice API #####
class ChoiceViewAPI(APIView):
    # permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    def post(self, request, *args, **kwargs):
        choice_id = request.data.get('choice_id')
        question_id = request.data.get('question_id')
        response_data = {}
        response_status = status.HTTP_200_OK
        try:
            choice_data = Choice.objects.filter().order_by('-id')
            content_type=ContentType.objects.get_for_model(Choice).model
            if question_id:
                choice_data = choice_data.filter(question_id=question_id)
            if choice_id:
                choice_data = choice_data.filter(id=choice_id)
                if choice_data.exists():
                    serializer = ChoiceAPISerializer(choice_data, many=True)
                    response_data = {'status': 2, 'content_type' : content_type, "data": serializer.data}
                else:
                    response_data = {'status': 0, 'msg': 'Invalid ID'}
                    # response_status = status.HTTP_404_NOT_FOUND
            else:
                paginator = self.pagination_class()
                page = paginator.paginate_queryset(choice_data, request)
                if page is not None:
                    serializer = ChoiceListSerializer(page, many=True)
                    # response_data = {"status": 2, 'data': serializer.data}
                    return paginator.get_paginated_response({"status": 2, 'content_type' : content_type, 'data': serializer.data})
                else:
                    response_data = {'status': 2, 'data': []}
        except Exception as e:
            response_data = {'status': 0, "msg": str(e)}
        return Response(response_data, status=response_status)
    

class ChoiceCreateUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated] # Uncomment if using JWT authentication
    def post(self, request):
        choice_id = request.data.get('id', None)
        response_data = {}
        response_status = status.HTTP_200_OK
        if choice_id:
            # Update existing content
            choice_instance = get_object_or_404(Choice, id=choice_id)
            serializer = ChoiceAPISerializer(choice_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        else:
            # Create new content
            serializer = ChoiceAPISerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                response_data = {'status': 2, 'data': serializer.data}
                # response_status = status.HTTP_201_CREATED
            else:
                response_data = {'status': 0, 'msg': serializer.errors}
                # response_status = status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=response_status)
    
from django.http import JsonResponse
def get_batches_by_project(request):
    project_id = request.GET.get('project_id')
    batches = Batch.objects.filter(project_id=project_id).values('id', 'batch_name')
    print("Project ID:", project_id)
    print("Batches:", list(batches))  # Add this line for debugging
    return JsonResponse({'batches': list(batches)})

#candidate listing
class CandidateListingView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        selected_project = request.GET.get('project', '')
        selected_batch = request.GET.get('batch', '')
        role_id = request.session.get('role') 
        user = request.user
        # import ipdb; ipdb.set_trace()
        candidates = CandidateDetails.objects.filter(active=2)
        if role_id == 4:  # TC 
            candidates = candidates.filter(batch__tc=user)  
            batches = Batch.objects.filter(tc = user)  
            projects = Project.objects.filter(id__in=batches.values('project'))
        elif role_id == 5: # FC
            candidates = candidates.filter(batch__fc=user) 
            batches = Batch.objects.filter(fc = user)  
            projects = Project.objects.filter(id__in=batches.values('project'))
        elif role_id == 6: # PM
            projects = Project.objects.filter(pm=user)
            batches = Batch.objects.filter(project__in=projects) 
            candidates = candidates.filter(batch__project__in=projects) 
        elif role_id == 7: # APM
            projects = Project.objects.filter(apm=user)
            batches = Batch.objects.filter(project__in=projects) 
            candidates = candidates.filter(batch__project__in=projects) 
        else:
            projects = Project.objects.filter(active=2)
            batches = Batch.objects.filter(project__in=projects) 

        if search_query:
            candidates = candidates.filter(Q(candidate_name__icontains=search_query) | Q(mobile_number__icontains=search_query)) 

        candidate_data = [
            {
                'id': candidate.id,
                'name': candidate.candidate_name,
                'submission_date': candidate.submission_date,
                'village': candidate.village.name,
                'approval_status': dict(RECOMMENDED_CHOICES).get(candidate.approval_status),
                'ng_score': candidate.ng_score,
                'overall_score': candidate.overall_score,
            }
            for candidate in candidates
        ]

        paginated_data = get_pagination(request, candidate_data, pg_size)
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'candidates': candidates,
            'batches': batches,
            'projects': projects,
            'selected_batch': int(selected_batch) if selected_batch else '',
            'selected_project': int(selected_project) if selected_project else '',
            'search_query': search_query,
            'heading': 'Candidate Details'
        }
        return render(request, 'survey/candidatelist.html', context)

##### TC Recommend and Non Recommend Flow #####
from django.utils import timezone

def candidate_approval(request, candidate_id):
    login_role = request.session.get('role')
    candidate_data = CandidateDetails.objects.get(id=candidate_id)
    current_status = candidate_data.approval_status
    if request.method == 'POST':
        remarks = request.POST.get('remarks')
        approval_status = request.POST.get('approval_status')

        if login_role == 4 and (current_status == 1):  # TC
            if approval_status == '2':  
                candidate_data.approval_status = 2
            elif approval_status == '3':  
                candidate_data.approval_status = 3

        elif login_role == 7 and (current_status == 2 or current_status == 3):  # APM
            if approval_status == '4':  
                candidate_data.approval_status = 4
            elif approval_status == '5':  
                candidate_data.approval_status = 5
        
        elif login_role == 13 and (current_status == 4 or current_status == 5): 
            if approval_status == '6':  
                candidate_data.approval_status = 6
            elif approval_status == '7':  
                candidate_data.approval_status = 7

        candidate_data.save()

        user_groups = request.user.groups.all() 
        role_id = request.session.get('role')
        reviewer_role = None
        if role_id:
            reviewer_role = user_groups.filter(id=role_id).first()

        if reviewer_role:
            CandidateReview.objects.update_or_create(
                candidate=candidate_data, 
                reviewer_role=reviewer_role,
                reviewer=request.user,
                defaults={
                    'timestamp': timezone.now(),
                    'remark': remarks,
                    'status': approval_status,
                }
            )
        return redirect('web-candidate')
    tc_review = CandidateReview.objects.filter(candidate=candidate_id, reviewer_role__id=4).first()
    apm_review = CandidateReview.objects.filter(candidate=candidate_id, reviewer_role__id=7).first()
    tm_review = CandidateReview.objects.filter(candidate=candidate_id, reviewer_role__id=13).first()
    approval_status = candidate_data.approval_status
    final_approval_status = ""
    if approval_status == 1:
        final_approval_status = "Pending"
    elif approval_status == 2:
        final_approval_status = "TC Recommended"
    elif approval_status == 3:
        final_approval_status = "TC Not Recommended"
    elif approval_status == 4:
        final_approval_status = "APM Recommended"
    elif approval_status == 5:
        final_approval_status = "APM Not Recommended"
    elif approval_status == 6:
        final_approval_status = "TM Recommended"
    elif approval_status == 7:
        final_approval_status = "APM Not Recommended"
    return render(request, 'survey/candidate_approval.html', locals())

    remark_data = CandidateReview.objects.filter(candidate__id=candidate_id).first()
    if remark_data:
        remark = remark_data.remark
    else:
        remark = None
    if approval_status in [2, 3]:
        approval_message = f"Approval Status: {approval_status} -- Remark: {remark if remark else 'No remarks provided.'}"
    else:
        approval_message = None
    return render(request, 'survey/candidate_approval.html', {
        'candidate_data': candidate_data,
        'approval_message': approval_message,
        'approval_status': approval_status,
        'remark_data': remark_data
    })

#village listing
class VillageDetailsListingView(View):
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '').strip()
        role_id = request.session.get('role')
        user = request.user

        if role_id == 4:  # TC
            boundary_list = Batch.objects.filter(tc=user).values_list("boundary__id", flat= True)

        elif role_id == 5:  # FC
            boundary_list = Batch.objects.filter(fc=user).values_list("boundary__id", flat= True)

        elif role_id == 6:  # PM
            projects = Project.objects.filter(pm=user)
            boundary_list = Batch.objects.filter(project__in=projects).values_list("boundary__id", flat= True)

        elif role_id == 7:  # APM
            projects = Project.objects.filter(apm=user)
            boundary_list = Batch.objects.filter(project__in=projects).values_list("boundary__id", flat= True)

        else:
            projects = Project.objects.filter(active=2)
            boundary_list = Batch.objects.filter(project__in=projects).values_list("boundary__id", flat= True)

        village_data = VillageDetails.objects.select_related('village').filter(village_id__in=list(boundary_list))

        if search_query:
            village_data = village_data.filter(models.Q(village__name__icontains=search_query) | models.Q(village__code__icontains=search_query))

        village_data = [
            {
                'id': village.id,
                'village': village.village.name,
                'submission_date': village.submission_date,
                'approval_status': village.get_approval_status_display(),
            }
            for village in village_data
        ]

        paginated_data = get_pagination(request, village_data, pg_size)
        display_page_range = range(max(paginated_data.number - 2, 1), min(paginated_data.number + 3, paginated_data.paginator.num_pages + 1))

        context = {
            'data': paginated_data,
            'display_page_range': display_page_range,
            'search_query': search_query,
            'heading': 'Village Listing'
        }
        return render(request, 'survey/villagelist.html', context)
