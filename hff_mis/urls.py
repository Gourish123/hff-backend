"""
URL configuration for hff_mis project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path , include
from django.conf.urls.static import static
from django.conf import settings
from user_profile.web_views import Dashboard, Login, WebLogout

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', Login ,name ='web-login' ),
    path('logout/', WebLogout ,name ='web_logout' ),
    path('web-dashboard/', Dashboard, name='web-dashboard'),
    path('api/', include('user_profile.urls')),
    path('api/', include('lms.app_urls')), # Include Android Apis urls
    path('web/api/', include('user_profile.web_urls')),
    path('web/api/', include('project.web_urls')),
    path('web/api/', include('lms.web_urls')),
    path('web/api/', include('masterdata.web_urls')),
    path('web/api/', include('survey.web_urls')),
    path('project/', include('project.urls')),

]



urlpatterns += [
    path("ckeditor5/", include('django_ckeditor_5.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


# urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS)