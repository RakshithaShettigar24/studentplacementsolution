from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class College(models.Model):
    college_id = models.CharField(max_length=200, primary_key=True)
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table='colleges'

    def __str__(self):
        return self.name
    
class Admin(models.Model):
    admin_id = models.CharField(max_length=200,primary_key=True)
    name_first = models.CharField(max_length=100)
    name_last = models.CharField(max_length=100)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="admin_profile"
    )
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=10)
    college = models.ForeignKey(
        College,
        on_delete=models.CASCADE
    )
    role = models.CharField(max_length=100)
    stream=models.CharField(max_length=100);
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table='admins'

    def __str__(self):
        return self.name

class Student(models.Model):
    student_id = models.CharField(max_length=200,primary_key=True)
    rollno=models.CharField(max_length=100,null=True)
    name_first = models.CharField(max_length=100)
    name_last= models.CharField(max_length=100,null=True)
    email = models.EmailField(unique=True)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )
    student_class = models.CharField(max_length=20,null=True)
    year = models.CharField(max_length=20,null=True)
    phone = models.CharField(max_length=10)
    branch = models.CharField(max_length=100)
    cgpa = models.DecimalField(max_digits=8,decimal_places=2)
    skills = models.TextField(max_length=150)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    address=models.TextField(max_length=200,default='')
    college = models.ForeignKey(
        College,
        on_delete=models.CASCADE
    )
    class Meta:
        db_table='students'

    def __str__(self):
        return self.name_first 
    
class Job(models.Model):
    job_id = models.CharField(max_length=200,primary_key=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=200)
    salary = models.IntegerField()
    eligibility = models.CharField(max_length=200)
    experience=models.TextField(max_length=200,null=True)
    skills=models.TextField(max_length=200,null=True)
    start_date = models.DateTimeField(null=True)
    end_date = models.DateTimeField(null=True)
    interview_date = models.DateTimeField(null=True)
    mode = models.CharField(max_length=200,null=True)
    no_of_rounds = models.IntegerField(null=True)
    no_of_vacancies = models.IntegerField(null=True)
    created_at = models.DateTimeField(default=timezone.now)
    location=models.CharField(max_length=200,null=True)
    active=models.BooleanField(default=True)
    
    class Meta:
        db_table='jobs'

    def __str__(self):
        return self.name    

class JobRound(models.Model):
    job_round_id = models.CharField(max_length=200, primary_key=True)
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='rounds'
    )
    round_no = models.PositiveIntegerField()
    title = models.CharField(max_length=100, blank=True)
    description = models.CharField(max_length=300, blank=True)
    scheduled_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_rounds'
        unique_together = ('job', 'round_no')
        ordering = ['job', 'round_no']

    def __str__(self):
        return f"{self.job.name} - Round {self.round_no}"

class ApplicationRound(models.Model):
    application_round_id = models.CharField(max_length=200, primary_key=True)
    application = models.ForeignKey(
        'Application',
        on_delete=models.CASCADE,
        related_name='round_statuses'
    )
    job_round = models.ForeignKey(
        JobRound,
        on_delete=models.CASCADE,
        related_name='application_rounds'
    )
    status = models.CharField(max_length=100, default='pending')
    attended = models.BooleanField(null=True, blank=True)
    comments = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'application_rounds'
        unique_together = ('application', 'job_round')
        ordering = ['job_round__job', 'job_round__round_no']

    def __str__(self):
        return f"{self.application.student.email} - {self.job_round}"

class Report(models.Model):
    report_id = models.CharField(max_length=200,primary_key=True)
    name = models.CharField(max_length=100)
    generated_by = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table='reports'

    def __str__(self):
        return self.name

class Application(models.Model):
    application_id = models.CharField(max_length=200,primary_key=True)
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE
    )
    status = models.CharField(max_length=200)
    applied_date = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table='applications'

    def __str__(self):
        return f"{self.student} - {self.job}"

class Interview(models.Model):
    interview_id = models.CharField(max_length=200,primary_key=True)
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE
    )
    interview_date = models.DateTimeField()
    round_no = models.IntegerField();
    mode =models.CharField(max_length=200)
    is_attended = models.BooleanField(null=True);
    interview_status = models.CharField(max_length=200)
    comments = models.CharField(max_length=200)
    
    class Meta:
        db_table='interviews'

    def __str__(self):
        return f"{self.student} - {self.job}"

class Placement(models.Model):
    placement_id = models.CharField(max_length=200,primary_key=True)
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE
    )
    company_name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    package =models.CharField(max_length=200)
    placement_date = models.DateTimeField()

    class Meta:
        db_table='placements'

    def __str__(self):
        return f"{self.student} - {self.job}"