IDENTIFIER_TYPES = ((1, 'Aadhaar Number'), (2, 'Voter Id'), (3, 'PAN'), (4, "Other"))

PERIODICITY_CHOICES = (
    ('0', '---NA---'), ('1', 'Daily'), ('2', 'Weekly'),
    ('3', 'Monthly'), ('4', 'Quarterly'), ('5', 'Half Yearly'),
    ('6', 'Yearly'), ('7', 'Onetime'))

# QTYPE_CHOICES = (
#     ('T', 'Text Input'), ('S', 'Select One Choice'), ('R', 'Radio List'),
#     ('C', 'Checkbox List'), ('D', 'Date'), ('F', 'File'),('I', 'Image'), ('V', 'Videos'),
#     ('E', 'Email'),('GD', 'Grid with fixed rows'),('In', 'Grid with vis_skip_questionariable rows')
# )
QTYPE_CHOICES = (
    ('T', 'Text Input'), ('S', 'Select One Choice'),('MS', 'Multiselect Choice'), ('R', 'Radio List'),
    ('C', 'Checkbox List'), ('D', 'Date'), ('F', 'File'),('I', 'Image'), ('V', 'Videos'),
    ('E', 'Email'),('GD', 'Grid with fixed rows'),('In', 'Grid with vis_skip_questionariable rows'),('GH', 'Grid Line with Horizontal rows'),
    ('AI', "API Type"),('AW', 'Address widget')
)

# QTYPE_ID = {'N': 0, 'T': 1, 'S': 6, 'R': 4, 'C': 2, 'D': 5,
#               'G': 7, 'I': 8, 'V': 9,'E':10 ,'CL': 3, 'GD': 14, 'In': 16 , 'F':17}

# QTYPE_ID = {'N': 0, 'T': 1, 'S': 6, 'R': 4, 'C': 2, 'D': 5,
#               'G': 7, 'I': 8, 'V': 9,'CL': 3, 'F':17,'AW':18}
QTYPE_ID = {'N': 0, 'T': 1, 'S': 6, 'R': 4, 'C': 2, 'D': 5,
              'G': 7, 'I': 8, 'V': 9,'CL': 3, 'F':17,'MS':18 , 'AI':19 , 'AW': 20}

VALIDATION_CHOICES = (
    (0, 'Digit'), (1, 'Number'), (2, 'Alphabet'),
    (3, 'Alpha Numeric'), (6, 'Mobile Number'),
    (7, 'Landline'), (8, 'Date'), (9, 'Time'), (10, 'Only Alpha Numeric'),
    (12, 'Auto Calculate')
)
VALIDATION_CONDITIONS = (('>', 'Greather Than'), ('<', 'Less Than'),
                         ('>=', 'Greather Than Equal'), ('<=', 'Less Than Equal'), ('==', 'Equals'),
                         ('!=', 'Not Equal'),
                         ('+', 'Addition'), ('-', 'Subtraction'), ('*', 'Multiplication'), ('/', 'Division'),
                         ('past', 'Past Date'), ('current', 'Current Date'), ('future', 'Future Date'),
                         ('any date', 'Any Date'))

REGION_CHOICES = ((1,"East"),(2,"West"),(3,"North"),(4,"South"))
LOCATION_TYPE = ((1,"Rural"),(2,"Urban"))



GENDER_CHOICES = [ (1, 'Male'), (2, 'Female'), (3, 'Other') ]

RELATION_CHOICES = [
(1, 'Spouse'),
(2, 'Child'),
(3, 'Sibling'),
(4, 'Other')
]

IE_CHOICES = [(1, 'YES'),
(2, 'NO'),]

DEMO_SCALE = [
  (1, 'Demo'),
  (2, 'Scale Up')
]

YES_NO = [
  (1, 'Yes'),
  (2, 'No')
]

AI_CHOICES = [
  (1, 'Yes'),
  (0, 'No')
]


# ---------candidate details-------

CAST_CHOICES = [
  (1, 'General'),
  (2, 'OBC'),
  (3, 'SC'),
  (4, 'ST'),
  # Add more choices as needed
]

RELIGION_CHOICES = [
  (1, 'Hindu'),
  (2, 'Muslim'),
  (3, 'Christian'),
  (4, 'Sikh'),
  (5, 'Buddhist'),
  (6, 'Jain'),
  (7, 'Other'),
  # Add more choices as needed
]

MARITAL_STATUS_CHOICES = [
  (1, 'Single'),
  (2, 'Married'),
  (3, 'Divorced'),
  (4, 'Widowed'),
  # Add more choices as needed
]

CHILDREN_0_TO_6_CHOICES = [(i, str(i)) for i in range(11)]  # 0 to 10
CHILDREN_7_TO_14_CHOICES = [(i, str(i)) for i in range(11)]  # 0 to 10

STATUS_CHOICES = [
  (1, 'Pending'),
  (2, 'Approved'),
  (3, 'Rejected'),
]


RECOMMENDED_CHOICES = [
    (1, 'Pending'),
    (2, 'TC Recommended'),
    (3, 'TC Not Recommended'),
    (4, 'APM Recommended'),
    (5, 'APM Not Recommended'),
    (6, 'TM Recommended'),
    (7, 'TM Not Recommended'),
]


VILLAGE_RECOMMENDED_CHOICES = [
    (1, 'Pending'),
    (2, 'TC Recommended'),
    (3, 'TC Not Recommended'),
    (4, 'APM Recommended'),
    (5, 'APM Not Recommended'),
    (6, 'PM Recommended'),
    (7, 'PM Not Recommended'),
]

INTERFACE_CHOICE = [
    (1, 'WEB'),
    (2, 'APP'),
    (3, 'BOTH'),

]

CONTENT_TYPE = [
    ('PPT', 'PowerPoint'),
    ('Video', 'Video'),
    ('Docs', 'Document'),
]

VERSION_TYPE =[
  (1, 'Major'),
    (2, 'Minor'),
]

CORRECT_ANSWER = ((1,"YES"),(0,"NO") )

TOT_XM_PASSED = [(1, 'Yes'), (2, 'No')]

LOGIN_TYPE = [
    (1, 'OPT Based'),
    (2, 'Google Auth')
]


INTERFACE_TYPES = ((1,'Web'),(2,'App'),(3,'Both'))

RESPONSE_STATUS = [
    (1, 'In Progress')

]

YES_NO_CHOICE = [
    (0, 'No'),
    (1, 'Yes'),
]