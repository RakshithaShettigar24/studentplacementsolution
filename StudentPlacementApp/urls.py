from django.urls import path
from . import views

urlpatterns = [
    # path('',views.Index,name='Index'),
    path('AdminLogin',views.AdminLogin,name='AdminLogin'),
    path('StudentLogin/',views.StudentLogin,name='StudentLogin'),
    path('Login/',views.Login,name='Login'),
    path('ForgotPassword/<str:user_type>/',views.ForgotPassword,name='ForgotPassword'),
    path('AdminHome/',views.AdminHome,name='AdminHome'),
    path('StudentHome/',views.StudentHome,name='StudentHome'),
    path('',views.Register,name='Register'),
    path('LogOut/',views.LogOut,name='LogOut'),

    # Admin - home

    path('studentspage/', views.AdminStudentList, name='AdminStudentList'),
    path('admin-menu/students/add/', views.AdminStudentAdd, name='AdminStudentAdd'),
    path('admin-menu/students/<str:id>/', views.AdminStudentView,name="AdminStudentView"),
    path('admin-menu/students/<str:id>/edit/', views.AdminStudentEdit,name="AdminStudentEdit"),
    path("admin-menu/students/delete/<str:student_id>/",views.AdminStudentDelete,name="AdminStudentDelete"),

    # Admin - Jobs
    path('admin-menu/', views.AdminDashboard, name='AdminDashboard'),
    path('admin-menu/jobs/', views.AdminJobList, name='AdminJobList'),
    path('admin-menu/jobs/add/', views.AdminJobAdd, name='AdminJobAdd'),
    path('admin-menu/jobs/<str:job_id>/', views.AdminJobView, name='AdminJobView'),
    path('admin-menu/jobs/<str:job_id>/edit/', views.AdminJobEdit, name='AdminJobEdit'),
    path('admin-menu/jobs/<str:job_id>/delete/', views.AdminJobDelete, name='AdminJobDelete'),
    # Student - Jobs

    path('student-menu/', views.StudentDashboard, name='StudentDashboard'),
    path('student-menu/jobs/', views.StudentJobList, name='StudentJobList'),
    # path('student-menu/jobs/add/', views.StudentJobAdd, name='StudentJobAdd'),
    path('student-menu/jobs/<str:job_id>/', views.StudentJobView, name='StudentJobView'),
    path('student-menu/jobs/<str:job_id>/edit/', views.StudentJobEdit, name='StudentJobEdit'),

   #student - profile
   path('student/profile/', views.StudentProfile, name='StudentProfile'),
   path('student/placements/', views.StudentPlacements, name='StudentPlacements'),
   
   path("student/jobs/<str:job_id>/apply/",views.StudentJobApply,name="StudentJobApply"),
   path('student/profile/edit/', views.StudentEditProfile, name='StudentEditProfile'),
   
   path("student/applications/", views.StudentApplications, name="StudentApplications"),
   path("student/applications/<str:application_id>/rounds/", views.ApplicationRounds, name="ApplicationRounds"),

   path("student/StudentInterviews/", views.StudentInterviews, name="StudentInterviews"),

   path("admin-menu/applications/", views.AdminApplications, name="AdminApplications"),
   path("admin-menu/application/status/<str:application_id>/", views.UpdateApplicationStatus, name="UpdateApplicationStatus"),

   path("admin-menu/interview/update/<str:interview_id>/",views.UpdateInterviewStatus,name="UpdateInterviewStatus"),

   # urls.py
   path("admin-menu/placements/", views.AdminPlacements, name="AdminPlacements"),

   path('update-password/', views.UpdatePassword, name='UpdatePassword'),
   path('update-round-status/<str:application_round_id>/', views.UpdateRoundStatus, name='UpdateRoundStatus'),

   
]