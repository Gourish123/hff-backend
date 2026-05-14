from django import template
from cache_configuration.views import *
from constants import data
from django.contrib.auth.models import User
# from survey.models import BeneficiaryStatus, JsonAnswer
# from user_profile.models import Menus, RoleConfig, RoleTypes, UserRoles, UserProfileTheme
from user_profile.models import Menus, RoleConfig, UserProfile
# from projectmanagement.models import (LineitemTheme,ProjectTheme)
# from beneficiary.models import BeneficiaryResponse,BeneficiaryLink
import urllib3
import json 
from django.core.serializers import serialize
from django.conf import settings
register = template.Library()

@register.filter
def get_permission(request=''):

    # Find Permission
    request = data['request']
    if request.user.is_superuser:
        return 'superuser'
    try:
        return request.user.userprofile_set.get().designation.name
    except:
        pass

# Register function as template tag
@register.simple_tag
def get_request():
    # Takes model name as argument and return Queryset
    request = data['request']
    return request

@register.filter
def get_all_menus(value):
    #
    # filtering active menus
    #
    return Menus.objects.filter(active = 2).order_by('name')

### to get the role configuration object ###
@register.filter
def get_role_config_obj(value, rid):
    try:
        return RoleConfig.objects.get(menu__id = value, role__id = rid)
    except:
        return None

### for getting the list of menus which are assigned to a user ###
@register.filter
def get_user_menu_list(request):
    user = request.user.id or None
    menu_list = []
    if user is not None:
        user_role = UserProfile.objects.get(user__id = user)
        role_ids = user_role.role_type.all().values_list('id', flat = True)
        role_configs = RoleConfig.objects.filter(role__id__in = role_ids,
                        view = 2).order_by('menu__name')
        menu_ids = list(set(role_configs.values_list('menu__id', flat = True)))
        menus = Menus.objects.filter(id__in = menu_ids, active = 2).distinct()
        parent_menus = menus.filter(parent = None)
        menu_list = [(menu, 
                        [(menu1, 
                            [(menu2, 
                                [(menu3, menus.filter(parent=menu3))
                                    for menu3 in menus.filter(parent = menu2)])
                                for menu2 in menus.filter(parent = menu1)])
                            for menu1 in menus.filter(parent = menu)])
                        for menu in parent_menus]

    return menu_list


@register.simple_tag
def get_login_role(request):
    role_id = 0
    ur = request.user.UserProfile.role_type.all()
    if ur:
        role_id = ur.latest("id").id
    print(role_id)
    return role_id


@register.filter
def has_permission_for_action(request, key):
 
     
    # 
    # Check for the permission of user for the action of menu 
    # 
    
    user = request.user or None
    menu, permission_key = key.split('&')
    # if menu == "users":
    #     import ipdb;ipdb.set_trace()
    success = False
    if user is not None:
        user_role = UserProfile.objects.get(user = user)
        for role in user_role.role_type.all():
            role_config = RoleConfig.objects.get(role = role,
                        menu__slug = menu)
            if getattr(role_config, permission_key):
                success = True
                break

    return success

### concatenate of two strings ###
@register.filter
def make_string(val1, val2):
    return val1+"&"+val2

# @register.simple_tag
# def check_menu_permission(user,menuname_value):

#     # 
#     # to check for the permission of user for the menu section
#     #
#     status = False
#     menuname = menuname_value
#     if user and menuname:
#         try:
#             user_obj = UserProfile.objects.get(user=user)
#         except:
#             user_obj = None
#         if user_obj:
#             Group = user_obj.role_type.all().values("id")
#             mlist = list(set(RoleConfig.objects.filter(active=2).filter(role__id__in=\
#                                             Group).values_list('menu__name',flat=True)))
#             new_mlist = [i.lower() for i in mlist]
#             if menuname in new_mlist:
#                 status = True
#     if user.is_superuser:
#         status = True
#     return status

### to get all menus which doesn't have parent ###
@register.simple_tag
def get_menu_list(): 
    cache_key = generate_cache_key("main_menu_list") # generate cache key

    # menu_dict = cache.get(cache_key)
    menu_dict = None
    # print(menu_dict , "-----------menu dict")
    if menu_dict is None:
        # Results not found in cache, execute the query and cache the results
        menu = Menus.objects.filter(active=2,parent=None).only('id','name','backend_link','icon','slug')
        # menu = Menus.objects.filter(active=2,parent=None)
        menu_dict = {menu_item.id: menu_item for menu_item in menu}
        cache_set_with_namespace("Menu",cache_key, menu_dict,settings.CACHES.get("default")['DEFAULT_SHORT_DURATION'])  # Cache for 1 hour (3600 seconds)
    return menu_dict

@register.simple_tag
def get_sub_menus(menu_id):
        cache_key = generate_cache_key(f"sub_menu_{menu_id}") # generate cache key
        # Check if the results are already cached
        sub_menu_dict = cache.get(cache_key) 
        if sub_menu_dict is None:
            # Results not found in cache, execute the query and cache the results
            sub_menu = Menus.objects.filter(parent_id=menu_id, inner_display=False, active=2).only('id','name','backend_link','icon','slug')
            sub_menu_dict = {menu_item.id: menu_item for menu_item in sub_menu}
            cache_set_with_namespace("Sub_Menu",cache_key, sub_menu_dict,settings.CACHES.get("default")['DEFAULT_SHORT_DURATION'])  # Cache for 1 hour (3600 seconds)
        
        return sub_menu_dict

@register.simple_tag
def get_role_main_menus(request):
    role_slug = request.session.get('role', '')
    role_confs = []
    menu = None
    if not menu:
        menu = {"data": [], "permission": {}}
        if role_slug:
            role_config = RoleConfig.objects.filter(group=role_slug, active=2, view=True)
        elif request.user.is_superuser:
            role_config = RoleConfig.objects.filter(group=1, active=2, view=True)
        else:
            role_config = RoleConfig.objects.none()  # Handle the case where neither condition is met

        perm_dict = {i.get('menu__slug'): {"A": i.get('add'), "E": i.get('edit'), "D": i.get('delete')} for i in role_config.values("menu__slug", 'add', 'edit', 'delete')}
        menu.get('permission').update(perm_dict)

        role_confs = Menus.objects.filter(id__in=role_config.values_list('menu', flat=True), active=2).order_by("order")

        for rm in role_confs.filter(parent=None):
            menu_dic = {
                "name": rm.name,
                "backend_link": rm.backend_link if rm.backend_link else 'javascript: void(0);',
                "icon": rm.icon,
                "sub_menu": []
            }

            sub_menus = role_confs.filter(parent=rm)
            for sb_me in sub_menus:
                sub_menus_dic = {
                    "name": sb_me.name,
                    "backend_link": sb_me.backend_link if sb_me.backend_link else 'javascript: void(0);',
                    "icon": sb_me.icon,
                    "sub_menu": []
                }

                sub_menus3 = role_confs.filter(parent=sb_me)
                for sb_me3 in sub_menus3:
                    sub_menus_dic3 = {
                        "name": sb_me3.name,
                        "backend_link": sb_me3.backend_link if sb_me3.backend_link else 'javascript: void(0);',
                        "icon": sb_me3.icon,
                        "sub_menu": []
                    }

                    sub_menus4 = role_confs.filter(parent=sb_me3)
                    for sb_me4 in sub_menus4:
                        sub_menus_dic4 = {
                            "name": sb_me4.name,
                            "backend_link": sb_me4.backend_link if sb_me4.backend_link else 'javascript: void(0);',
                            "icon": sb_me4.icon,
                            "sub_menu": []
                        }
                        sub_menus_dic3["sub_menu"].append(sub_menus_dic4)

                    sub_menus_dic["sub_menu"].append(sub_menus_dic3)
                menu_dic["sub_menu"].append(sub_menus_dic)
            menu['data'].append(menu_dic)
    return menu


''' This tag gets the response value from jsonanwer responce column  for the question id to display the value in the form'''
@register.simple_tag
def get_res_value(res,qtype,quest_id,row_quest=None,col_quest=None):
    value = None
    if res:
        value = res.get(str(quest_id),{}).get(str(col_quest),{}).get(str(row_quest))
    return value

''' this function evaluates if the value is there in the list or not '''
@register.filter
def in_list(value, list_str):
    if type(list_str):
        statement = str(value) in list_str
    else:
        statement = str(value) in list_str.split(',')
    return statement