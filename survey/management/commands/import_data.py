from django.core.management.base import BaseCommand
from cProfile import label
import os
from django.db import transaction
from survey.models import  Survey ,SurveyDataEntryConfig,Block,Question,Choice
from django.contrib.contenttypes.models import ContentType
from survey.models import  *
import pandas as pd
from django.conf import settings
from openpyxl import load_workbook
from django.apps import apps
import json



def import_forms():
    upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/survey.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    df['Error Log'] = ''  # Create an empty column for error logging
    # lang = Language.objects.exclude(code = 'en')

    # Fill NaN values with defaults
    # df['Survey Name'].fillna('', inplace=True)
    # df['Report Code'].fillna('', inplace=True)  # Assuming 0 is an appropriate default
    # df['Slug'].fillna('', inplace=True)
    # df['Data Entery level'].fillna('', inplace=True)
    # df['Periodicity'].fillna('', inplace=True)  # Assuming 0 is an appropriate default
    # df['Age Config'].fillna({}, inplace=True)  # Adjust based on the actual data type
    # df['Config Model'].fillna('', inplace=True)
    # df['Config Model'].fillna('', inplace=True)  # Assuming 0 is an appropriate default
    df['Config Model'] = df['Config Model'].astype(str).fillna('', inplace=True)
    df['Config ID'] = df['Config ID'].astype(str).fillna('', inplace=True)
    # df['Config ID'].fillna(0 , inplace=True)  # Assuming 0 is an appropriate default
    # df['Order'].fillna('', inplace=True)
    # df['Role Id'].fillna('', inplace=True)

    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    survey_name = str(row['Survey Name'])  # Assuming 'Survey Name' is the column header
                    report_code = int(row['Report Code']) if row['Report Code'] else None
                    slug = str(row['Slug']).strip('')
                    data_entry_level = int(row['Data Entry level']) if row['Data Entry level'] else None
                    periodicity = int(row['Periodicity']) if row['Periodicity'] else '0' # Assuming 'Periodicity' is the column header
                    age_config = (row['Age Config'])
                    data_entry_config_modelname = str(row['Config Model']).strip('') if row['Config Model'] else None
                    data_entry_obj_id = row['Config ID'] if row['Config ID'] else None
                    order = int(row['Order']) if row['Order'] else None
                    program_id = (row['Program Id']) if row['Program Id'] else None
                    role_id = (row['Role Id']) if row['Role Id'] else None
                    interface = int(row['interface']) if row['interface'] else 3

                    survey_obj, sr_created = Survey.objects.get_or_create(report_code=report_code, slug=slug, defaults={
                        'name': survey_name,
                        'data_entry_level_id': data_entry_level,
                        'periodicity': periodicity if periodicity else '0',
                        'age_config': age_config if age_config is None else {},
                        'order': order,
                        'modified_by_id': 1,
                        'interface': interface
                    })
                    
                    survey_obj.name = survey_name
                    if data_entry_level:
                        survey_obj.data_entry_level_id = data_entry_level
                    survey_obj.periodicity = periodicity if periodicity else '0'  # Corrected typo in 'periodicity' attribute
                    survey_obj.age_config = age_config if age_config is None else {}
                    survey_obj.order = order if order else report_code
                    if program_id:
                        survey_obj.program_id = program_id
                    else:
                        print(program_id , "--------------")
                    survey_obj.modified_by_id = 1
                    survey_obj.save()

                    # print(data_entry_config_modelname , data_entry_obj_id )
                    if data_entry_config_modelname and data_entry_obj_id:
                        try:
                            content_type_instance = ContentType.objects.get(model=data_entry_config_modelname)
                            data_entry_obj= int(data_entry_obj_id)
                            if content_type_instance:
                                sd_config, created = SurveyDataEntryConfig.objects.get_or_create(
                                    survey=survey_obj,
                                    object_id=data_entry_obj,
                                    content_type=content_type_instance,
                                    modified_by_id=1
                                )

                                sd_config.save()
                        except Exception as e:
                            print(str(e))
                    

                    survey_obj.group.clear()
                    # print(role_id , "----role")
                    if role_id:
                        role_list = Group.objects.filter(id = int(role_id))
                        survey_obj.group.add(*role_list)
                        survey_obj.save()
                    
                    # content_survey_obj = ContentType.objects.get_for_model(Survey)
                    # for lng in lang:
                    #     master_trans_survey_obj = MasterTranslation.objects.filter(content_type=content_survey_obj, object_id=survey_obj.id ,language_id=lng.id).exists()
                    #     if master_trans_survey_obj:
                    #         # print(f"Translation Already Exist survey_obj: {survey_obj.id} - {survey_obj.name}")
                    #         pass
                    #     else:
                    #         text = survey_obj.name
                    #         # Translate text to Hindi using Google Translate
                    #         trans_text = translate_text(text, lng.code)
                    #         print(f"Hindi Translation: {trans_text}")
                    #         translation = MasterTranslation.objects.create(
                    #                 content_type=content_survey_obj,
                    #                 object_id=survey_obj.id,
                    #                 language_id=lng.id,
                    #                 text=trans_text,
                    #                 modified_by_id = 1
                    #             )
                    if sr_created:
                        print(f"SS Form {survey_obj.name} created")
                    else:
                        print(f"SS Form {survey_obj.name} updated")
                except Exception as e:
                    # Log the error in the 'Error Log' column
                    df.at[index, 'Error Log'] = str(e)
                    print(str(e), "error")
            
            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='Survey Format')  # Save updated DataFrame to Excel with error log
            print("---------------------")
            print("Form Import Completed")
    except Exception as e:
        print('Error ----')
        print(e)


# "F:\SocialBytes_2-hff\Hff_mis_git\hff-backend\static\survey_import\Candidate-Profile_Form.xlsx"
def import_survey_questions():
    upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/Candidate-Profile_Form.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    # df = pd.read_excel(path)[1]
    # data_issue = []
    erro_path = ""
    # lang = Language.objects.exclude(code = 'en')
    trans_data = []

     # Fill NaN values with defaults
    # df['Question Type'].fillna('', inplace=True)
    # df['Question Text'].fillna('', inplace=True)
    # df['Question Validation'].fillna('', inplace=True)
    # df['Help Text'].fillna('', inplace=True)
    # df['Mandatory'].fillna(0, inplace=True)
    # df['Max'].fillna(None, inplace=True)
    # df['Min'].fillna(None, inplace=True)
    # df['Validation Condition'].fillna('', inplace=True)
    # df['Validation Message'].fillna('', inplace=True)
    # df['Is Row'].fillna(0, inplace=True)
    # df['Horizantal'].fillna(0, inplace=True)
    # df['Config'].fillna('{}', inplace=True)  # Fill with empty JSON object as default
    df['Config'] = df['Config'].apply(lambda x: {} if pd.isna(x) else x)
    # df['API Json'].fillna('{}', inplace=True)  # Fill with empty JSON object as default
    df['API Json'] = df['API Json'].apply(lambda x: {} if pd.isna(x) else x)  # Fill with empty JSON object as default
    # df['Active Status'].fillna(0, inplace=True)
    # df['Parent Question'].fillna(None, inplace=True)
    # df['Single Upload'].fillna(1, inplace=True)
    # df['Skip Question Report Code'].fillna('', inplace=True)
    # df['Choice Text'].fillna('', inplace=True)
    
    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    s_report_code = int(row['Survey Report Code'])  # Assuming 'Survey Name' is the column header
                    b_report_code = int(row['Block Report Code'])
                    block_name = str(row['Block Name']).strip('')
                    block_order = int(row['Block Order'])
                    q_report_code = int(row['Question Report Code'])
                    q_type = str(row['Question Type'])
                    question_text = str(row['Question Text'])
                    q_validation = str(row['Question Validation']) if str(row['Question Validation']) != 'nan' else None
                    q_order = int(row['Question Order']) if row['Question Order'] != 'nan' else q_report_code
                    q_help_text = str(row['Help Text']) if str(row['Help Text']) != 'nan' else None
                    q_mandatory = int(row['Mandatory']) if row['Mandatory'] else None
                    q_max_value = int(row['Max']) if str(row['Max']) != 'nan' else None
                    q_min_value = int(row['Min']) if str(row['Min']) != 'nan' else None
                    q_validation_condition = str(row['Validation Condition'])
                    q_validation_message = str(row['Validation Message']) if str(row['Validation Message']) != 'nan' else None  
                    q_is_grid = int(row['Is Row'])
                    # q_horizantal = int(row['Horizantal'])
                    q_config_str = (row['Config'])
                    q_config = json.loads(q_config_str)
                    q_api_json_str = (row['API Json'])
                    q_api_json = json.loads(q_api_json_str)
                    active_status = int(row['Active Status']) if row['Active Status'] else 0
                    q_parent = int(row['Parent Question']) if str(row['Parent Question']) != 'nan' else None
                    q_single_uplode = int(row['Single Upload']) if row['Single Upload'] else 1 
                    c_report_code = str(row['Choice Report Code']) if str(row['Choice Report Code']) != 'nan' else None
                    choice_text = str(row['Choice Text'])
                    choice_order = int(row['Choice Order']) if str(row['Choice Order']) != 'nan' else None
                    c_skip_questions_r_code = str(row['Skip Question Report Code']) if str(row['Skip Question Report Code']) != 'nan' else None
                    # print(c_skip_questions_r_code , "---fff")    
                    if c_skip_questions_r_code:   
                        skip_question_report_code      =  c_skip_questions_r_code.strip('').strip(" ").split("|") # question id
                        skip_report_q_report_codes = [i.strip(" ") if i.strip(" ").isdigit()  else 0 for i in skip_question_report_code ]

                    # print(f"{s_report_code} - {q_report_code} - {c_report_code}")
                    try:
                        survey_obj   =  Survey.objects.get(report_code=s_report_code)
                    except:
                        survey_obj = None
                    
                    s = True
                    if survey_obj:
                        block, b_created = Block.objects.get_or_create(survey=survey_obj,report_code=b_report_code,defaults={
                            "name":block_name,
                            "order" : block_order,
                            "modified_by_id": 1,
                        })
                        block.order = block_order
                        block.name = block_name
                        block.modified_by_id= 1
                        # block.active = active_status
                        block.save()


                        if block:
                            question, q_created = Question.objects.get_or_create(block=block,report_code=q_report_code, defaults={
                            "text" : question_text,
                            "order" : q_order,
                            "qtype" : q_type,
                            "modified_by_id":1,

                            })



                            question.text = question_text
                            question.order = q_order
                            question.qtype = q_type
                            question.modified_by_id = 1
                            question.active = active_status if active_status else 0
                            
                            if q_mandatory == 1:
                                question.mandatory = True
                            else:
                                question.mandatory = False
                            question.save()

                            if q_help_text:
                                question.help_text = q_help_text
                            else:
                                question.help_text  = ""

                            if q_validation:
                                question.validation = (float(q_validation))
                                if q_max_value  == '' or q_min_value is None:
                                    question.max_value = None
                                elif q_type == 'D':
                                    # print('{:08d}'.format(q_max_value))
                                    question.max_value = '{:08d}'.format(q_max_value)
                                else:
                                    question.max_value = q_max_value
                                   
                                    
                                if q_min_value == '' or q_min_value is None:
                                    question.min_value = None
                                elif q_type == 'D':
                                    question.min_value = '{:08d}'.format(q_min_value)
                                else:
                                    question.min_value = q_min_value
                                    
                                    
                                validation_dict = dict(VALIDATION_CONDITIONS)
                                if q_validation_condition != 'nan':
                                    question.validation_condition = str(get_key_from_value(validation_dict,q_validation_condition))
        
                                if q_validation_message != 'nan':
                                    question.validation_message = q_validation_message
                                elif question.max_value and question.min_value:
                                    question.validation_message = 'Please Enter Between {0} and {1}'.format(q_min_value,q_max_value)
                                else:
                                    question.message = ''

                                question.save()

                            if q_parent:
                                parent_q_obj =Question.objects.get(report_code = q_parent)
                                question.parent = parent_q_obj
                            else:
                                question.parent = None

                            if q_is_grid == 1:
                                question.is_row = True
                            else :
                                question.is_row = False

                            # if q_horizantal == 1:
                            #     question.horizontal = True
                            # else :
                            #     question.horizontal = False

                            
                            question.config = q_config if q_config else {}
                            question.api_json = q_api_json if q_api_json else {}
                            # question.name = q_name if q_name else None
                            

                            print("created :", question.id)
                            # print(q_single_uplode , type(q_single_uplode))

                            if q_single_uplode == 1:
                                question.single_upload = True
                            else :
                                question.single_upload = False
                            
                            question.save()
                            
                            # # Genrate translation for Block
                            # content_block = ContentType.objects.get_for_model(Block)
                            # for lng in lang:
                            #     master_trans_block = MasterTranslation.objects.filter(content_type=content_block, object_id=block.id ,language_id=lng.id).exists()
                            #     if master_trans_block:
                            #         # print(f"Translation Already Exist Block: {block.id} - {block.name}")
                            #         pass
                            #     else:
                            #         text = block.name
                            #         # Translate text to Hindi using Google Translate
                            #         trans_text = translate_text(text, lng.code)
                            #         print(f"Hindi Translation: {trans_text}")
                            #         translation = MasterTranslation.objects.create(
                            #                 content_type=content_block,
                            #                 object_id=block.id,
                            #                 language_id=lng.id,
                            #                 text=trans_text,
                            #                 modified_by_id = 1
                            #             )
                                    
                            # choice creation and update
                            if c_report_code:
                                # if isinstance(choice_text, str):
                                choice_text = choice_text.strip('').strip('\n')
                                ch_obj, c_created = Choice.objects.get_or_create(report_code=int(float(c_report_code)),question=question, defaults={
                                    "text" :'None' if choice_text == 'nan' else choice_text,
                                    "order": choice_order if choice_order else 0,
                                    "modified_by_id": 1,

                                })
                                ch_obj.text = choice_text
                                ch_obj.order = choice_order if choice_order else 0
                                ch_obj.modified_by_id= 1
                                ch_obj.active = active_status
                                ch_obj.save()
                                # print(ch_obj , "---choice ")
                                #genrate translation for Choices
                                # for lng in lang:
                                #     choice_trans = ChoiceLanguageTranslation.objects.filter(choice_id=ch_obj.id, language_id=lng.id)
                                #     if choice_trans.exists():
                                #         # print(f"Translation Already Exist Question: {ch_obj.id} - {ch_obj.text}")
                                #         pass
                                #     else:
                                #         text = ch_obj.text
                                #         # Translate text to Hindi using Google Translate
                                #         trans_text = translate_text(text, lng.code)
                                #         print(f"Hindi Translation: {trans_text}")
                                #         translation = ChoiceLanguageTranslation.objects.create(
                                #                 choice_id=ch_obj.id,
                                #                 language_id=lng.id,
                                #                 text=trans_text
                                #             )

                                # # skip configuration
                                # if  c_skip_questions_r_code:
                                #         skipquestions = Question.objects.filter(block__survey=survey_obj,report_code__in=skip_report_q_report_codes)
                                #         ch_obj.skip_question.add(*skipquestions)
                                # ch_obj.save()
                                       
                            # genrate translation for Questions
                            # if question:
                            #     for lng in lang:
                            #         translations = QuestionLanguageTranslation.objects.filter(question_id=question.id, language_id=lng.id)
                            #         if translations.exists():
                            #             # print(f"Already Exist Question: {question.id} - {question.text}")
                            #             pass
                            #         else:
                            #             text = question.text
                            #             # Translate text to Hindi using Google Translate
                            #             trans_text = translate_text(text, lng.code)
                            #             # trans_data.append([question.id, text, trans_text])
                            #             print(f"Hindi Translation: {trans_text}")
                            #             translation = QuestionLanguageTranslation.objects.create(
                            #                     question_id=question.id,
                            #                     language_id=lng.id,
                            #                     text=trans_text
                            #                 )
                                        
                           
                                
                                        
                    else:
                        s = False
                        print( "Error: Survey code is not available")
                        

                # print(survey_obj ,block , question , ch_obj, "\n" )
                except Exception as e:
                        df.at[index, 'Error Log'] = str(e).encode("utf-8")
                        s = False
                        print('------------Error:------------ ')
                        print(e.args[0])
                        print(str(e))

            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='Question Format')  # Save updated DataFrame to Excel with error log
            if s:
                # print("---------------------")
                import_skip_config(upload_path)
                print("file path: " , upload_path)
                print("Form Import Completed")
            else:
                print("Import failed.")
                print("file path: " , upload_path)
    except Exception as e:
        print('------------Error:------------ ')
        print(e.args[0])
        print(str(e))

def get_key_from_value(dictionary, target_value):
    for key, value in dictionary.items():
        if value == target_value:
            return key
    return None



def import_skip_config(upload_path):
    # upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/question_import.xlsx')
    # upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/REH-Forms-Question_Format.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    # df = pd.read_excel(path)[1]
    # data_issue = []
    erro_path = ""
    s = True
    
    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    s_report_code = int(row['Survey Report Code'])
                    b_report_code = int(row['Block Report Code'])
                    c_report_code = int(row['Choice Report Code']) if str(row['Choice Report Code']) != 'nan' else None
                    c_skip_questions_r_code = str(row['Skip Question Report Code']) if str(row['Skip Question Report Code']) != 'nan' else None
                     
                    if c_skip_questions_r_code:   
                        skip_question_report_code      =  c_skip_questions_r_code.strip('').strip(" ").split("|") # question id
                        skip_report_q_report_codes = [i.strip(" ") if i.strip(" ").isdigit()  else 0 for i in skip_question_report_code ]
                        # print(c_skip_questions_r_code , "===>", skip_report_q_report_codes , "\n")
                        
                    # block = Block.objects.get(report_code=b_report_code)
                    if c_report_code:
                        # ch_obj = Choice.objects.get(report_code=c_report_code)
                        ch_obj = Choice.objects.get(report_code=c_report_code,question__block__survey__report_code=s_report_code)
                        # skip configuration
                        if  c_skip_questions_r_code:
                                ch_obj.skip_question.clear()
                                # skipquestions = Question.objects.filter(block=block,report_code__in=skip_report_q_report_codes)
                                skipquestions = Question.objects.filter(block__survey__report_code=s_report_code ,report_code__in=skip_report_q_report_codes)
                                # print(c_report_code , skipquestions )
                                ch_obj.skip_question.add(*skipquestions)
                        # ch_obj.save()
                    
                # print(survey_obj ,block , question , ch_obj, "\n" )
                except Exception as e:
                        df.at[index, 'Error Log for Skip'] = str(e).encode("utf-8")
                        s = False
                        print('------------Error Skip Questin:------------ ')
                        print(e.args[0])
                        print(str(e))

            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='Question Format')  # Save updated DataFrame to Excel with error log
            
            if s:
                print("Skip Question configuration done.")
            else:
                print("Skip Question config failed!")
    except Exception as e:
        print('------------Error:------------ ')
        print(e.args[0])
        print(str(e))


from googletrans import Translator

def translate_text(text, code):
    translator = Translator()
    translation = translator.translate(text, dest=code)
    return translation.text

         

def import_master_translation():
    # This is for import translation for survey and block and masterlookup etc
    upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/master_trans.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    df['Error Log'] = ''  # Create an empty column for error logging
    lang = Language.objects.exclude(code = 'en')
    success = True
    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    modelname = str(row['Model Name']).strip('')
                    label_name = str(row['Label Name'])
                    label_id  = int(row['label Id'])
                    translation  = str(row['Translation'])
                    lang_code  = str(row['Language Code'])

                    try:
                        content_obj = ContentType.objects.get(model = modelname)
                    except:
                        content_obj = None
                    if content_obj:
                        model_obj = apps.get_model(app_label='activity', model_name=modelname)
                        
                        lang_obj = Language.objects.get(code = lang_code)
                       
                        trans, created = MasterTranslation.objects.get_or_create(
                            content_type=content_obj,
                            object_id=label_id,
                            language_id=lang_obj.id,
                            defaults={
                                'text': translation,
                                'modified_by_id': 1,
                            }
                        )
                        
                        # Update Translation Text
                        trans.text = translation  
                        trans.modified_by_id = 1  
                        trans.save()  

                    else:
                        print("Wrong Modele name")

                    if created:
                        print(f"{trans.text} : created")
                    else:
                        print(f"{trans.text} : updated")
                except Exception as e:
                    success = False
                    # Log the error in the 'Error Log' column
                    df.at[index, 'Error Log'] = str(e)
            
            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='master translation')  # Save updated DataFrame to Excel with error log
            if success:
                print("---------------------")
                print("Import Translation Completed")
            else:
                print("Import Translation Failed !")
    except Exception as e:
        print('Error ----')
        print(e)


def import_question_translation():
    # This is for import translation for survey and block
    upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/question_trans.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    df['Error Log'] = ''  # Create an empty column for error logging
    lang = Language.objects.exclude(code = 'en')
    success = True
    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    q_text = str(row['Question Text']).strip('')
                    q_id  = int(row['Question Id'])
                    translation  = str(row['Translation'])
                    lang_code  = str(row['Language Code'])

                    lang_obj = Language.objects.get(code = lang_code)
                    print(q_id)
                    Q_trans, created = QuestionLanguageTranslation.objects.get_or_create(
                            question_id =q_id,
                            language_id = lang_obj.id,
                            defaults={
                            'text': translation,
                            'modified_by_id': 1,
                        }
                        )
                    
                    # Update Translations text
                    Q_trans.text = translation  
                    Q_trans.modified_by_id = 1  
                    Q_trans.save()  
                

                    if created:
                        print(f"HFF Form {Q_trans.text} created")
                    else:
                        print(f"HFF Form {Q_trans.text} updated")
                except Exception as e:
                    print(e)
                    success = False
                    # Log the error in the 'Error Log' column
                    df.at[index, 'Error Log'] = str(e)
            
            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='Question translation')  # Save updated DataFrame to Excel with error log
            if success:
                print("---------------------")
                print("Import Translation Completed")
            else:
                print("Import Translation Failed !")
    except Exception as e:
        print('Error ----')
        print(e)

def import_choice_translation():
    # This is for import translation for survey and block
    upload_path = os.path.join(settings.BASE_DIR, 'static/survey_import/choice_trans.xlsx')
    excel_data = pd.read_excel(upload_path, sheet_name=None)
    df = excel_data[list(excel_data.keys())[0]]
    df['Error Log'] = ''  # Create an empty column for error logging
    lang = Language.objects.exclude(code = 'en')
    success = True
    try:
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    c_text = str(row['Choice Text']).strip('')
                    c_id  = int(row['Choice Id'])
                    translation  = str(row['Translation'])
                    lang_code  = str(row['Language Code'])

                    lang_obj = Language.objects.get(code = lang_code)
                   
                    c_trans, created = ChoiceLanguageTranslation.objects.get_or_create(
                            choice_id =c_id,
                            language_id = lang_obj.id,
                            defaults={
                            'text': translation,
                            'modified_by_id': 1,
                        }
                        )
                    
                    # Update Translations text
                    c_trans.text = translation  
                    c_trans.modified_by_id = 1  
                    c_trans.save()  
                

                    if created:
                        print(f"HFF Form {c_trans.text} created")
                    else:
                        print(f"HFF Form {c_trans.text} updated")
                except Exception as e:
                    success = False
                    # Log the error in the 'Error Log' column
                    df.at[index, 'Error Log'] = str(e)
            
            with pd.ExcelWriter(upload_path) as writer:
                df.to_excel(writer, index=False, sheet_name='choice translation')  # Save updated DataFrame to Excel with error log
            if success:
                print("---------------------")
                print("Import Translation Completed")
            else:
                print("Import Translation Failed !")
    except Exception as e:
        print('Error ----')
        print(e)



class Command(BaseCommand):
    help = 'This will generate survey meta data and survey data with skip Question:'

    def add_arguments(self, parser):
        parser.add_argument(
            'main_command',
            type=str,
            help='Specify the main command: import_form_config , update_skip_config or translation',
        )
        parser.add_argument(
            '--survey',
            action='store_true',
            help='Import Survey data',
        )
        parser.add_argument(
            '--master',
            action='store_true',
            help='Import Survey data',
        )
        parser.add_argument(
            '--attributes',
            action='store_true',
            help='Import attributes data',
        )
        parser.add_argument(
            '--question',
            action='store_true',
            help='Import Question translation data',
        )
        parser.add_argument(
            '--choice',
            action='store_true',
            help='Import Choice translation data',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Import Translation for : Master , Question , Choice',
        )
        parser.add_argument(
            '--path',
            type=str,
            help='Specify the file path for skip config import',
        )


    def handle(self, *args, **options):
        main_command = options['main_command']

        if main_command == 'import_form_config':
            if options['survey']:
                print("Importing survey data...")
                import_forms()
            elif options['attributes']:
                print("Importing attributes data...")
                import_survey_questions()
            else:
                print("Invalid command. Please specify either '--master' or '--attributes' with 'import_form_config'.")
        elif main_command == 'translation':
            if options['master']:
                print("Importing Master Translation...")
                import_master_translation()
            elif options['question']:
                print("Importing Question Translation data...")
                import_question_translation()
            elif options['choice']:
                print("Importing Choice Translation data...")
                import_choice_translation()
            elif options['all']:
                print("Importing Translation for all...")
                import_master_translation()
                import_choice_translation()
                import_choice_translation()
            else:
                print("Invalid command. Please specify either '--master' or '--attributes' with 'translation'.")
        elif main_command == 'update_skip_config':
            if options['path']:
                upload_path = options['path']
                print(f"Updating skip config from path: {upload_path}")
                import_skip_config(upload_path)
            else:
                print("Please specify a valid file path using '--path' for 'update_skip_config'.")
        else:
            print("Invalid command. Please use 'import_form_config' or 'translation' as the main command.")


# uses:
# for survey inport 
# python manage.py import_data import_form_config --survey
# ----------
#  for Question import
# python manage.py import_data import_form_config --attributes
# ----------
# for Skip Question update only :
# python manage.py import_data update_skip_config --path /path/to/your/file.csv
# -----------Translation -----
#  python manage.py import_data translation --master
#  python manage.py import_data translation --question
#  python manage.py import_data translation --choice
#  python manage.py import_data translation --all