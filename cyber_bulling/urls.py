"""cyber_bulling URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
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
from django.urls import path
from . import views
from django.conf.urls import url
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.first, name='home'),
    path('index/', views.index, name='index'),
    path('register/addreg', views.addreg),
    path('register/', views.register, name='register'),
    path('login/addlogin', views.addlogin),
    path('addreg/', views.addreg, name='addreg'),
    path('login/', views.login, name='login'),
    path('addlogin/', views.addlogin, name='addlogin'),

    path('v_users/', views.v_users, name='v_users'),
    path('view_users/', views.v_users, name='view_users'),
    path('block_user/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock_user/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('manage_staff/', views.manage_staff, name='manage_staff'),
    path('add_staff/', views.add_staff, name='add_staff'),

    path('profile/', views.profile, name='profile'),

    path('upload/', views.upload, name='upload'),
    path('addupload/', views.addupload, name='addupload'),
    path('add_post/', views.add_post, name='add_post'),
    path('view_post/', views.view_post, name='view_post'),
    path('view_cyberbully_post/', views.view_cyberbully_post, name='view_cyberbully_post'),
    path('view_flagged_post/', views.view_cyberbully_post, name='view_flagged_post'),
    path('delete_post/<int:post_id>/', views.delete_post, name='delete_post'),
    path('viewresult/', views.viewresult, name='viewresult'),

    path('logout/', views.logout, name='logout'),
    path('admin/', admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
