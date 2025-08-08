#url.py in crm folder
from django.urls import path

from . import views

urlpatterns = [

    path('', views.homepage, name=""),

    path('register', views.register, name="register"),

    path('my-login', views.my_login, name="my-login"),

    path('dashboard', views.dashboard, name="dashboard"),
    
    path('staff-dashboard', views.staff_dashboard, name='staff-dashboard'),
    
    path('student-dashboard', views.student_dashboard, name='student-dashboard'),
    
    path('delete-video/<int:video_id>/', views.delete_video, name='delete-video'),
    
    path('submit-doubt/', views.submit_doubt, name='submit-doubt'),
    
    path('view-doubts/', views.view_doubts, name='view-doubts'),
    
    path('submit-feedback/', views.submit_feedback, name='submit-feedback'),
    
    path('view-feedbacks/', views.view_feedbacks, name='view-feedbacks'),
    
    path('watch/<int:video_id>/', views.watch_video, name='watch-video'),
    
    path('manage-students/', views.manage_students, name='manage-students'),

    path('assignments/', views.assignment_list, name='assignment-list'),
    
    path('assignments/create/', views.create_assignment, name='create-assignment'),
    
    path('assignments/<int:assignment_id>/submit/', views.submit_assignment, name='submit-assignment'),
    
    path('assignment/<int:assignment_id>/submissions/', views.view_submissions, name='view-submissions'),
    
    path('staff/submissions/', views.staff_submissions, name='staff_submissions'),
    
    path('staff/materials/', views.staff_uploaded_materials, name='staff-materials'),
    
    path('materials/', views.material_list, name='materials-list'),
    
    path('materials/upload/', views.upload_material, name='upload-material'),
    
    path('materials/edit/<int:material_id>/', views.edit_material, name='edit-material'),
    
    path('materials/delete/<int:material_id>/', views.delete_material, name='delete-material'),
    
    path('materials/download/<int:material_id>/', views.download_material, name='download-material'),


    path('user-logout', views.user_logout, name="user-logout"),
    
]










