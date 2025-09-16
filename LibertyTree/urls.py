"""
URL configuration for LibertyTree project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from master import views as master_views
from vision import views as vision_views
from drop import views as drop_views

urlpatterns = [
    path('admin/', admin.site.urls),


    path('', master_views.login_view, name='login'),
    path('dashboard/', master_views.dashboard, name='dashboard'),
    path('logout/', master_views.logout_view, name='logout'),

    # Vision URLs
    path('visions/', vision_views.vision_list, name='vision_list'),
    path('visions/add/', vision_views.vision_add, name='vision_add'),
    path('visions/<int:pk>/', vision_views.vision_detail, name='vision_detail'),
    path('visions/<int:pk>/edit/', vision_views.vision_edit, name='vision_edit'),
    path('visions/<int:pk>/delete/', vision_views.vision_delete, name='vision_delete'),
    path('visions/<int:pk>/chart/', vision_views.vision_chart, name='vision_chart'),

    # Drop URLs
    path('visions/<int:vision_id>/drops/', drop_views.drop_list, name='drop_list'),
    path('visions/<int:vision_id>/drops/add/', drop_views.drop_add, name='drop_add'),
    path('drops/<int:pk>/', drop_views.drop_detail, name='drop_detail'),
    path('drops/<int:pk>/edit/', drop_views.drop_edit, name='drop_edit'),
    path('drops/<int:pk>/delete/', drop_views.drop_delete, name='drop_delete'),
]
