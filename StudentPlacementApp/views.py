from statistics import mode

from django.shortcuts import redirect, render,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.hashers import check_password
from django.contrib.auth.decorators import login_required
from django.utils.dateparse import parse_datetime
from .forms import StudentProfileForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.db import transaction
from datetime import datetime
from django.utils import timezone
from collections import defaultdict
import uuid

from .models import *;

MESSAGE_TAGS = {
    messages.ERROR: 'danger',
}

def GenerateGUId():
    return str(uuid.uuid4())

def Index(request):
    return render(request,'index.html')

def StudentLogin(request):
    return render(request,'StudentLogin.html')

def AdminLogin(request):
    return render(request,'AdminLogin.html')

def Login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user_type = request.POST.get("user_type") 

        # 🔐 Credential check
        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect(request.META.get('HTTP_REFERER'))

        # ✅ Login user
        login(request, user)

        # 🔀 Role-based redirect
        if user_type == 'admin' and user.is_staff:
            return redirect("AdminDashboard")

        if user_type == 'student' and hasattr(user, "student_profile"):
            return redirect("StudentDashboard")

        messages.error(request, "Unauthorized access")
        return redirect(request.META.get('HTTP_REFERER'))

def ForgotPassword(request, user_type):
    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')

        try:
            user = User.objects.get(email=email)

            # 🔐 Update password correctly
            user.set_password(new_password)
            user.save()

            messages.success(request, 'Password updated successfully.')

            # Redirect based on role
            if user_type == 'admin':
                return redirect('AdminLogin')
            elif user_type == 'student':
                return redirect('StudentLogin')

        except User.DoesNotExist:
            messages.error(request, 'User with this email does not exist.')
            return redirect('ForgotPassword', user_type=user_type)

    return render(request, 'ForgotPassword.html', {
        'user_type': user_type
    })

def StudentHome(request):
    return render(request,'StudentHome.html')

def AdminHome(request):
    return render(request, 'AdminHome.html', {
        'active_menu': 'students'   # 👈 default
    })

def Register(request):
    colleges = College.objects.all()
    if request.method == "POST":
        # Common fields
        usertype=request.POST.get("user_type").strip()
        rollno=request.POST.get("roll_no")
        role = request.POST.get("admin_role")
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        email = request.POST.get("email")
        college_id = request.POST.get("college")
        phone=request.POST.get("phone")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'Register/Register.html', {
                'colleges': colleges
            })

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'Register/Register.html', {
                'colleges': colleges
            })

        if User.objects.filter(email=email).exists():
            messages.warning(request, "Student with this email already registered.")
            return render(request, 'Register/Register.html', {
                'colleges': colleges
            })

        if len(phone)!=10:
            messages.warning(request, "Invalid phone number length and it should contain only digits")
            return render(request, 'Register/Register.html', {
                'colleges': colleges
            })
        
        user = User(
            username=username,
            email=email,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
        )
        user.set_password(password)  
        user.save()

        if usertype == 'admin':
            if not role:
                messages.error(request, "Role is required.")
                return render(request, 'Register/Register.html', {
                    'colleges': colleges
                })

            Admin.objects.create(
                user=user,
                admin_id=GenerateGUId(),
                name_first=request.POST.get("first_name"),
                name_last=request.POST.get("last_name"),
                college = College.objects.get(college_id=college_id),
                email=email,
                phone=phone,
                role=request.POST.get("admin_role"),
                stream=request.POST.get("stream"),
                created_at=datetime.now()
            )

            messages.success(request, "You registered successfully.")
            return render(request, 'AdminLogin.html')


        elif usertype == 'student':
            if Student.objects.filter(phone=phone).exists():
                messages.error(request, "Student with this phone number already registered")
                return render(request, 'Register/Register.html', {
                    'colleges': colleges
                })
            
            if Student.objects.filter(rollno=rollno).exists():
                messages.error(request, "Roll number already exists")
                return render(request, 'Register/Register.html', {
                    'colleges': colleges
                })

            Student.objects.create(
                user=user,
                student_id=GenerateGUId(),               
                rollno=request.POST.get("roll_no"),               
                name_first=request.POST.get("first_name"),
                name_last=request.POST.get("last_name"),
                email=email,
                college = College.objects.get(college_id=college_id),
                student_class=request.POST.get("student_class"),
                year=request.POST.get("year"),
                branch=request.POST.get("branch"),
                cgpa=request.POST.get("cgpa"),
                resume=request.FILES.get("resume"),
                phone=phone,
                skills=request.POST.get("skills"),
                address=request.POST.get('address'),
            )

            messages.success(request, "You registered successfully.")
            return render(request, 'StudentLogin.html')
   
    return render(request, 'Register/Register.html', {
        'colleges': colleges
    })

def LogOut(request):
    user = request.user
    
    if user.is_authenticated:
        if user.is_staff:
            list(messages.get_messages(request))
            logout(request)
            return redirect('AdminLogin')

        if hasattr(user, 'student_profile'):
            list(messages.get_messages(request))
            logout(request)
            return redirect('StudentLogin')
        
# Admin - Menus

def AdminStudentList(request):
    students = Student.objects.select_related('user', 'college').all()
    return render(request, 'Admin/Students/list.html', {
        'students': students,
        'active_menu': 'students'
    })

def AdminStudentEdit(request, id):
    student = Student.objects.select_related('user').get(pk=id)
    colleges = College.objects.all()

    if request.method == 'POST':
        # ❌ DO NOT update student_id (primary key)

        # Update foreign key properly
        college_id = request.POST.get('college')
        if college_id:
            student.college_id = College.objects.get(pk=college_id)

        student.cgpa = request.POST.get('cgpa')
        student.phone = request.POST.get('phone')

        # Update USER fields (email must live here)
        student.user.first_name = request.POST.get('first_name')
        student.user.last_name = request.POST.get('last_name')
        student.user.email = request.POST.get('email')
        student.name_first = request.POST.get('first_name')
        student.name_last = request.POST.get('last_name')
        student.email = request.POST.get('email')

        student.user.save()
        student.save()

        messages.success(request, 'Student updated successfully')
        return redirect('AdminStudentList')

    return render(request, 'Admin/Students/edit.html', {
        'student': student,
        'colleges': colleges,
        'active_menu': 'students'
    })

def AdminStudentView(request, id):
    student = Student.objects.select_related('user', 'college').get(pk=id)

    return render(request, 'Admin/Students/view.html', {
        'student': student,
        'active_menu': 'students'
    })

# Admin - Jobs

def AdminJobList(request):
    jobs = Job.objects.filter(active = True)
    job=jobs.count 
    # for j in jobs:
    #     placement_count = Placement.objects.filter(job=j).count()
    #     if j.no_of_vacancies is not None and j.no_of_vacancies == placement_count:
    #         j.active = False
    #         j.save()
            
    return render(request, 'Admin/Jobs/list.html', {
        'jobs': jobs,
        'active_menu': 'jobs'
    })

def common_form_view(request, model, template_title, fields, redirect_url, instance=None):
    is_add = instance is None
    if is_add:
        instance = model()

    field_meta = {}

    for field in fields:
        model_field = model._meta.get_field(field)

        if model_field.get_internal_type() in ["DateField"]:
            field_meta[field] = "date"
        elif model_field.get_internal_type() in ["DateTimeField"]:
            field_meta[field] = "date"
        elif model_field.get_internal_type() in ["IntegerField"]:
            field_meta[field] = "number"
        else:
            field_meta[field] = "text"

    if request.method == "POST":
        pk_field = model._meta.pk
        pk_name = pk_field.name

        if not getattr(instance, pk_name):
            setattr(instance, pk_name, str(uuid.uuid4()))

        for field in fields:
            value = request.POST.get(field)
            if value in [None, ""]:
                continue

            model_field = model._meta.get_field(field)

            if model_field.get_internal_type() == "IntegerField":
                value = int(value)
            elif model_field.get_internal_type() in ["DateField", "DateTimeField"]:
                from datetime import datetime
                value = datetime.strptime(value, "%Y-%m-%d")

            setattr(instance, field, value)

        instance.save()
        return redirect(redirect_url)

    return render(request, "common/form.html", {
        "title": template_title,
        "fields": fields,
        "instance": instance,
        "field_meta": field_meta,   # 👈 important
        'active_menu': 'jobs'
    })

def common_detail_view(request, instance, title, fields):
    return render(request, 'common/view.html', {
        'title': title,
        'instance': instance,
        'fields': fields,
        'active_menu': 'jobs'
    })

def AdminJobAdd(request):
    if request.method == 'POST':
        job = Job()
        job.job_id = str(uuid.uuid4())
        job.name = request.POST.get('name')
        job.role = request.POST.get('role')
        job.salary = int(request.POST.get('salary') or 0)
        job.eligibility = request.POST.get('eligibility')
        job.skills = request.POST.get('skills')
        job.experience = request.POST.get('experience')
        job.mode = request.POST.get('mode')
        job.location = request.POST.get('location')
        job.no_of_vacancies = int(request.POST.get('no_of_vacancies') or 0)
        job.active = True;    
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        interview_date = request.POST.get('interview_date')

        if start_date:
            job.start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            job.end_date = datetime.strptime(end_date, '%Y-%m-%d')
        if interview_date:
            job.interview_date = datetime.strptime(interview_date, '%Y-%m-%d')

        no_of_rounds = int(request.POST.get('no_of_rounds') or 0)
        job.no_of_rounds = no_of_rounds
        job.created_at = timezone.now()
        job.save()

        for round_index in range(1, no_of_rounds + 1):
            title = request.POST.get(f'round_{round_index}_title') or f'Round {round_index}'
            description = request.POST.get(f'round_{round_index}_description') or ''
            scheduled_date_value = request.POST.get(f'round_{round_index}_scheduled_date')
            scheduled_date = None
            if scheduled_date_value:
                scheduled_date = datetime.strptime(scheduled_date_value, '%Y-%m-%d')

            JobRound.objects.create(
                job_round_id=str(uuid.uuid4()),
                job=job,
                round_no=round_index,
                title=title,
                description=description,
                scheduled_date=scheduled_date,
            )

        messages.success(request, 'Job and rounds added successfully.')
        return redirect('AdminJobList')

    return render(request, 'admin/jobs/add.html', {
        'active_menu': 'jobs'
    })


def AdminJobEdit(request, job_id):
    job = get_object_or_404(Job, job_id=job_id)

    # return common_form_view(
    #     request=request,
    #     model=Job,
    #     template_title='Edit Job',
    #     fields=[  "name",
    #         "role",
    #         "salary",
    #         "eligibility",
    #         "location",
    #         "start_date",
    #         "end_date",
    #         "interview_date",
    #         "mode",
    #         "no_of_rounds",
    #         "no_of_vacancies",
    #     ],
    #     redirect_url='AdminJobList',
    #     instance=job
    # )

    if request.method == 'POST':
        job.role = request.POST.get('role')
        job.name = request.POST.get('name')

        job.salary = request.POST.get('salary')
        
        placements = Placement.objects.filter(job_id =job_id).all()
        for place in placements:
            place.package = request.POST.get('salary')
            place.role = request.POST.get('role')
            place.company_name = request.POST.get('name')
            place.save()
            
        job.eligibility = request.POST.get('eligibility')
        job.skills = request.POST.get('skills')
        job.experience =  request.POST.get('experience')
        job.mode = request.POST.get('mode')
        job.location = request.POST.get('location')

        job.name_last = request.POST.get('last_name')
        job.email = request.POST.get('email')


        job.no_of_vacancies=request.POST.get('no_of_vacancies')

        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        interview_date = request.POST.get('interview_date')

        if start_date:
            job.start_date = datetime.strptime(start_date, '%Y-%m-%d')
            
        if end_date:
            job.end_date = datetime.strptime(end_date, '%Y-%m-%d')
        if interview_date:
            job.interview_date = datetime.strptime(interview_date, '%Y-%m-%d')

        job.save()

        messages.success(request, 'Job updated successfully')
        return redirect('AdminJobList')

    return render(request, 'Admin/Jobs/edit.html', {
        'job': job,
        'active_menu': 'jobs'
    })

def AdminJobDelete(request, job_id):
    if request.method != "POST":
        return redirect("AdminJobList")

    job = get_object_or_404(Job, job_id=job_id)

    # 🔎 Dependency checks
    has_applications = Application.objects.filter(job=job).exists()
    has_jobrounds = JobRound.objects.filter(job=job).exists()
    has_placements = Placement.objects.filter(job=job).exists()

    if has_applications:
        messages.error(
            request,
            "Cannot delete job. This job has application(s) linked to it."
        )
        return redirect("AdminJobList")
    
    if has_placements:
        messages.error(
            request,
            "Cannot delete job. This job has placement(s) linked to it."
        )
        return redirect("AdminJobList")
    
    if has_jobrounds:
        JobRound.objects.filter(job=job).delete()
      #  JobRound.save()

    # ✅ Safe to delete
    job.delete()
    messages.success(request, "Job deleted successfully.")

    return redirect("AdminJobList")
   
def AdminJobView(request, job_id):
    job = get_object_or_404(Job, job_id=job_id)
    # job=Student.objects.all()

    # return common_detail_view(
    #     request,
    #     instance=job,
    #     title='Job Details',
    #     fields=[ "name",
    #         "role",
    #         "salary",
    #         "eligibility",
    #         "start_date",
    #         "end_date",
    #         "location",
    #         "interview_date",
    #         "mode",
    #         "no_of_rounds",
    #         "no_of_vacancies",
    #     ]
    # )
 
    
    return render(request, 'Admin/Jobs/view.html', {
        'job': job,
        'active_menu': 'jobs'
    })

def AdminStudentAdd(request):
    return common_form_view(
        request,
        Student,
        'Add Student',
        ['student_id', 'name_first', 'name_last', 'email'],
        'AdminStudentList'
    )

def AdminStudentDelete(request, student_id):
    if request.method != "POST":
        return redirect("AdminStudentList")

    student = get_object_or_404(Student, student_id=student_id)

    has_applications = Application.objects.filter(student=student).exists()
    has_placements = Placement.objects.filter(student=student).exists()

    if has_applications or has_placements:
        reasons = []

        if has_applications:
            reasons.append("applications")
        if has_placements:
            reasons.append("placements")

        messages.error(
            request,
            f"Cannot delete student. Student has linked {' and '.join(reasons)}."
        )
        return redirect("AdminStudentList")

    # ✅ Safe to delete
    student.delete()
    messages.success(request, "Student deleted successfully.")

    return redirect("AdminStudentList")

def AdminDashboard(request):
    # Summary counts
    student_count = Student.objects.count()
    job_count = Job.objects.count()
    
    applications=Application.objects.count()

    applied_count = Application.objects.filter(
        status='APPLIED'
    ).count()

    shortlisted_count = Application.objects.filter(
        status='SHORTLISTED'
    ).count()

    rejected_count=Application.objects.filter(
        status='REJECTED'
    ).count()

    placement_count = Application.objects.filter(
        status='PLACED'
    ).count()

    # Chart data (simple & clean)
    chart_data = {
        "applications": applied_count,
        "shortlisted": shortlisted_count,
        "rejected":rejected_count,
        "placements": placement_count,
    }

    context = {
        "active_menu": "dashboard",
        "student_count": student_count,
        "job_count": job_count,
        "applications": applications,
        "placement_count": placement_count,
        "chart_data": chart_data
    }
    return render(request, "Admin/AdminDashboard.html", context)

def StudentJobList(request):
    student = request.user.student_profile  # adjust if needed

   # jobs = Job.objects.all()
    # jobs = Job.objects.filter(end_date__gte = timezone.now())
    jobs = Job.objects.filter(
        active=True
       ,end_date__gte=timezone.now()
    )
    # Fetch all applications of this student
    applications = Application.objects.filter(student=student)

    # Create lookup: { job_id : application }
    application_map = {
        app.job.job_id: app for app in applications
    }

    context = {
        "jobs": jobs,
        "application_map": application_map,
        'active_menu': 'jobs'
    }
   
    return render(request, 'Student/Jobs/list.html',context)

def StudentJobEdit(request, job_id):
    job = get_object_or_404(Job, job_id=job_id)

    return common_form_view(
        request=request,
        model=Job,
        template_title='Edit Job',
        fields=['name', 'role', 'salary', 'eligibility'],
        redirect_url='StudentJobList',
        instance=job
    )

def UpdateApplicationStatus(request, application_id):
    application = get_object_or_404(Application, application_id=application_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        application.status = new_status
        application.save()

        interview = Interview.objects.filter(
            student=application.student,
            job=application.job
        ).first()

        # SHORTLIST → schedule interview
        if new_status == "SHORTLISTED":
            Interview.objects.get_or_create(
                student=application.student,
                job=application.job,
                defaults={
                    "interview_id": str(uuid.uuid4()),
                    "interview_date": timezone.now(),
                    "interview_status": "SCHEDULED",
                    "attendance": "NOT_MARKED",
                }
            )

        # PASSED → attended + placement
        elif new_status == "PASSED" and interview:
            interview.attendance = "PRESENT"
            interview.interview_status = "PASSED"
            interview.save()

            Placement.objects.get_or_create(
                student=application.student,
                job=application.job,
                defaults={
                    "placement_id": str(uuid.uuid4()),
                    "name": application.job.name,
                    "role": application.job.role,
                    "package": application.job.salary,
                    "placement_date": timezone.now()
                }
            )

        # FAILED
        elif new_status == "FAILED" and interview:
            interview.attendance = "PRESENT"
            interview.interview_status = "FAILED"
            interview.save()

        # NO SHOW
        elif new_status == "NO_SHOW" and interview:
            interview.attendance = "ABSENT"
            interview.interview_status = "FAILED"
            interview.save()

        messages.success(request, "Application status updated successfully")

    return redirect("AdminApplications")

def StudentJobView(request, job_id):
    student = request.user.student_profile

    job = Job.objects.get(pk=job_id)

    is_applied = Application.objects.filter(
        student=student,
        job=job
    ).exists()

    return render(request, 'Student/jobs/view.html', {
        'job': job,
        'active_menu': 'jobs',
        'is_applied':is_applied

    })

def StudentProfile(request):
    student = request.user.student_profile
    return render(request, 'student/student_profile.html', {
        'student': student,
        'active_menu': 'profile'
    })


def StudentJobApply(request, job_id):
    job = get_object_or_404(Job, job_id=job_id)

    # Get logged-in student
    try:
        student = request.user.student_profile
    except:
        messages.error(request, "Student profile not found")
        return redirect("StudentJobList")

    # ❌ Prevent duplicate application
    if Application.objects.filter(student=student, job=job).exists():
        messages.warning(request, "You have already applied for this job")
        return redirect("StudentJobList")

    # ✅ Create application
    Application.objects.create(
        application_id=str(uuid.uuid4()),
        student=student,
        job=job,
        status="APPLIED",
        applied_date=timezone.now(),
    )

    messages.success(request, "Successfully applied for the job")
    return redirect("StudentJobList")


def StudentApplications(request):
    try:
        student = request.user.student_profile
    except:
        messages.error(request, "Student profile not found")
        return redirect("StudentJobList")

    applications = Application.objects.filter(
        student=student
    ).select_related("job")

    return render(request, "student/jobapplication.html", {
        "applications": applications,
        'active_menu': 'applications'
    })

def ApplicationRounds(request, application_id):
    try:
        student = request.user.student_profile
    except:
        messages.error(request, "Student profile not found")
        return redirect("StudentJobList")

    application = get_object_or_404(
        Application,
        application_id=application_id,
        student=student
    )

    # Get all round statuses for this application
    round_statuses = ApplicationRound.objects.filter(
        application=application
    ).select_related('job_round').order_by('job_round__round_no')

    return render(request, "student/application_rounds.html", {
        "application": application,
        "round_statuses": round_statuses,
        'active_menu': 'applications'
    })

def AdminApplications(request):
    applications = Application.objects.select_related(
        "student", "job"
    ).all().order_by("-applied_date")

    # Get round statuses for each application
    application_rounds = {}
    for app in applications:
        rounds = ApplicationRound.objects.filter(
            application=app
        ).select_related('job_round').order_by('job_round__round_no')
        application_rounds[app.application_id] = rounds

    return render(request, "admin/studentjobapplication.html", {
        "applications": applications,
        "application_rounds": application_rounds,
        'active_menu': 'applications'
    })

def UpdateApplicationStatus(request, application_id):
    application = get_object_or_404(Application, application_id=application_id)

    if request.method == "POST":
        status = request.POST.get("status")
        interview_date = request.POST.get("interview_date")
        mode = request.POST.get("mode")
        comments = request.POST.get("comments")

        # Update application status
        application.status = status
        application.save()

        # ✅ If shortlisted → ensure Round 1 exists
        if status == "SHORTLISTED":

            # Get Round 1 definition
            round1 = JobRound.objects.filter(
                job=application.job,
                round_no=1
            ).first()

            if round1:
                # Create or fetch ApplicationRound
                app_round, created = ApplicationRound.objects.get_or_create(

                    application=application,
                    job_round=round1,
                    defaults={
                        "application_round_id": str(uuid.uuid4()),
                        "status": "scheduled",
                        "comments": comments or "",
                    }
                )

                # Set interview date ONLY if not already set
                if interview_date and not app_round.interview_date:
                    app_round.interview_date = parse_datetime(interview_date)

                # Set mode ONLY if not already set
                if mode and not app_round.mode:
                    app_round.mode = mode

                app_round.save()

        messages.success(request, "Application status updated successfully")
        return redirect("AdminApplications")

def UpdateRoundStatus(request, application_round_id):
    application_round = get_object_or_404(
        ApplicationRound,
        application_round_id=application_round_id
    )

    if request.method == "POST":
        status = request.POST.get("status")
        attended = request.POST.get("attended")
        comments = request.POST.get("comments", "")

        application_round.status = status
        if attended:
            application_round.attended = attended == "true"
        application_round.comments = comments
        application_round.save()

        application = application_round.application
        job = application.job
        student = application.student
        current_round_no = application_round.job_round.round_no

        # ❌ FAILED → Reject application
        if status == "failed":
            application.status = "REJECTED"
            application.save()
            messages.success(request, "Application rejected due to round failure")
            return redirect("AdminApplications")

        # ✅ PASSED
        if status == "passed":
            next_round_no = current_round_no + 1

            next_job_round = JobRound.objects.filter(
                job=job,
                round_no=next_round_no
            ).first()

            if next_job_round:
                # 🔁 Create next round
                ApplicationRound.objects.get_or_create(
                    application=application,
                    job_round=next_job_round,
                    defaults={
                        "application_round_id": str(uuid.uuid4()),
                        "status": "scheduled",
                    }
                )
                application.status = "SHORTLISTED"

            else:
                # 🎉 FINAL ROUND PASSED → PLACEMENT
                application.status = "PLACED"

                # ✅ CREATE PLACEMENT RECORD (ONLY ONCE)
                Placement.objects.get_or_create(
                    student=student,
                    job=job,
                    defaults={
                        "placement_id": str(uuid.uuid4()),
                        "company_name": job.name,
                        "role": job.role,
                        "package": job.salary,
                        "placement_date": timezone.now(),
                    }
                )

                placement_count = Placement.objects.filter(job=job).count()
                if job.no_of_vacancies is not None and job.no_of_vacancies == placement_count:
                    job.active = False    
                    job.save()

            application.save()

        messages.success(
            request,
            f"Round {current_round_no} updated successfully"
        )

    return redirect("AdminApplications")

def StudentInterviews(request):
    student = request.user.student_profile

    interviews = Interview.objects.filter(student=student)

    return render(request, "Student/Interviews.html", {
        "interviews": interviews,
        'active_menu':'interviews'
    })

def UpdateInterviewStatus(request, interview_id):
    interview = get_object_or_404(Interview, interview_id=interview_id)

    if request.method == "POST":
        status = request.POST.get("status")
        comments = request.POST.get("comments", "")

        interview.interview_status = status
        interview.comments = comments

        # ✅ Mark attended only if interview happened
        if status in ["PASSED", "FAILED"]:
            interview.is_attended = True

        interview.save()

        # ✅ Create placement ONLY when PASSED
        if status == "PASSED":
            Placement.objects.get_or_create(
                student=interview.student,
                job=interview.job,
                defaults={
                    "placement_id": str(uuid.uuid4()),
                    "company_name": interview.job.name,
                    "role": interview.job.role,
                    "package": str(interview.job.salary),
                    "placement_date": timezone.now()
                }
            )

            # Also update application
            Application.objects.filter(
                student=interview.student,
                job=interview.job
            ).update(status="PLACED")

        elif status == "FAILED":
            Application.objects.filter(
                student=interview.student,
                job=interview.job
            ).update(status="REJECTED")

        messages.success(request, "Interview status updated successfully")
        return redirect("AdminInterviews")
       
def AdminPlacements(request):
    placements = Placement.objects.select_related("student", "job")

    return render(
        request,
        "Admin/Placements.html",
        {"placements": placements,"active_menu":"placements"}
   )

def StudentDashboard(request):
    student = request.user.student_profile

    total_jobs = Job.objects.filter(active= True,end_date__gte=timezone.now()).count()

    placements=Placement.objects.filter(student=student)

    applications=Application.objects.filter(
        student=student,
    ).count()

    applied_count = Application.objects.filter(
        student=student,
        status='APPLIED'
    ).count()

    shortlisted_count = Application.objects.filter(
        student=student,
        status='SHORTLISTED'
    ).count()

    rejected_count=Application.objects.filter(
        student=student,
        status='REJECTED'
    ).count()

    placement_count = Application.objects.filter(
        student=student,
        status='PLACED'
    ).count()

    context = {
        'student': student,
        'total_jobs': total_jobs,
        'applied_count': applied_count,
        'shortlisted_count': shortlisted_count,
        'placement_count': placement_count,
        'rejected_count': rejected_count,
        'active_menu': 'dashboard',
        'applications':applications,
        'placements': placements,
    }

    return render(request, 'student/dashboard.html', context)

def UpdatePassword(request):
    if request.method == "POST":
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        user = request.user

        # ❌ Current password wrong
        if not check_password(current_password, user.password):
            messages.error(request, "Current password is incorrect")
            return redirect("UpdatePassword")

        # ❌ New password mismatch
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match")
            return redirect("UpdatePassword")

        # ❌ Same as old password
        if current_password == new_password:
            messages.error(request, "New password cannot be same as old password")
            return redirect("UpdatePassword")

        # ✅ Update password
        user.set_password(new_password)
        user.save()

        # 🔐 KEEP USER LOGGED IN
        update_session_auth_hash(request, user)

        messages.success(request, "Password updated successfully")
        return redirect("UpdatePassword")

    return render(request, "common/update_password.html")

def StudentEditProfile(request):
    student = request.user.student_profile

    if request.method == "POST":
        form = StudentProfileForm(
            request.POST,
            request.FILES,
            instance=student
        )

        if form.is_valid():
            form.save()

            # Optional: keep User model in sync
            request.user.first_name = student.name_first
            request.user.last_name = student.name_last
            request.user.email = student.email
            request.user.save()

            messages.success(request, "Profile updated successfully.")
            return redirect('StudentProfile')

    else:
        form = StudentProfileForm(instance=student)

    return render(request, 'Student/profile_edit.html', {
        'form': form,
        'active_menu':'profile'
    })

def AddPlacement(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id)

    if request.method == 'POST':
        Placement.objects.create(
            placement_id=f"PLC{timezone.now().strftime('%Y%m%d%H%M%S')}",
            student=interview.student,
            job=interview.job,
            company_name=interview.job.name,
            role=interview.job.role,
            package=interview.job.package,
            placement_date=timezone.now()
        )

        # Optional: update interview status
        interview.status = 'PLACED'
        interview.save()

        return redirect('AdminPlacements')

    return render(request, 'admin/add_placement_confirm.html', {
        'interview': interview
    })

def StudentPlacements(request):
    student = request.user.student_profile

    placements = Placement.objects.filter(student=student)

    placement_rounds = defaultdict(list)

    for placement in placements:
        try:
            application = Application.objects.get(
                student=student,
                job=placement.job
            )

            rounds = ApplicationRound.objects.filter(
                application=application
            ).select_related('job_round')

            placement_rounds[placement.placement_id] = rounds

        except Application.DoesNotExist:
            placement_rounds[placement.placement_id] = []

    return render(request, 'Student/placements.html', {
        'placements': placements,
        'placement_rounds': placement_rounds,
        'active_menu':'placements'
    })