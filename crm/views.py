from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.models import auth, User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from .models import Assignment, AssignmentSubmission
from .forms import AssignmentForm, AssignmentSubmissionForm
from .models import Material
from .forms import MaterialForm
from django.http import FileResponse

import os

from .models import Profile, Video, Doubt, Feedback, VideoWatchRecord
from .forms import (
    CreateUserForm,
    LoginForm,
    VideoUploadForm,
    DoubtForm,
    StaffReplyForm,
    FeedbackForm,
)

# -------------------------------
# Basic Pages & Auth
# -------------------------------

def homepage(request):
    return render(request, 'crm/index.html')

def register(request):
    form = CreateUserForm()
    if request.method == "POST":
        form = CreateUserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("my-login")
    return render(request, 'crm/register.html', {'registerform': form})

def my_login(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if hasattr(user, 'profile'):
                    if user.profile.role == 'staff':
                        return redirect("staff-dashboard")
                    else:
                        return redirect("student-dashboard")
                return redirect("dashboard")
    return render(request, 'crm/my-login.html', {'loginform': form})

def user_logout(request):
    logout(request)
    return redirect("")

@login_required(login_url="my-login")
def dashboard(request):
    return render(request, 'crm/dashboard.html')


# -------------------------------
# Staff Dashboard
# -------------------------------

@login_required(login_url="my-login")
def staff_dashboard(request):
    if request.user.profile.role != 'staff':
        return redirect('student-dashboard')

    form = VideoUploadForm()
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.uploaded_by = request.user
            video.save()
            return redirect('staff-dashboard')

    videos = Video.objects.filter(uploaded_by=request.user)
    video_data = []
    for video in videos:
        watchers = VideoWatchRecord.objects.filter(video=video).select_related('student')
        video_data.append({
            'video': video,
            'watchers': [record.student for record in watchers]
        })

    return render(request, 'crm/staff_dashboard.html', {
        'form': form,
        'video_data': video_data,
        'videos': videos
    })


# -------------------------------
# Manage Students (Add / Block / Activate / Delete)
# -------------------------------

@login_required(login_url='my-login')
def manage_students(request):
    if request.user.profile.role != 'staff':
        return redirect('dashboard')

    if request.method == 'POST':
        if 'create_student' in request.POST:
            username = request.POST.get('username')
            password = request.POST.get('password')
            email = request.POST.get('email')

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = User.objects.create_user(username=username, password=password, email=email)
                Profile.objects.create(user=user, role='student')
                messages.success(request, f"Student '{username}' created successfully.")

        elif 'block_student' in request.POST:
            user_id = request.POST.get('user_id')
            try:
                user = User.objects.get(id=user_id)
                user.is_active = False
                user.save()
                messages.info(request, f"Student '{user.username}' has been blocked.")
            except User.DoesNotExist:
                messages.error(request, "User not found.")

        elif 'activate_student' in request.POST:
            user_id = request.POST.get('user_id')
            try:
                user = User.objects.get(id=user_id)
                user.is_active = True
                user.save()
                messages.success(request, f"Student '{user.username}' has been activated.")
            except User.DoesNotExist:
                messages.error(request, "User not found.")

        elif 'delete_student' in request.POST:
            user_id = request.POST.get('user_id')
            try:
                user = User.objects.get(id=user_id)
                username = user.username
                user.delete()
                messages.warning(request, f"Student '{username}' has been deleted.")
            except User.DoesNotExist:
                messages.error(request, "User not found.")

    query = request.GET.get('q', '')
    sort = request.GET.get('sort', 'username')

    students = User.objects.filter(profile__role='student')

    if query:
        students = students.filter(username__icontains=query) | students.filter(email__icontains=query)

    if sort == 'username':
        students = students.order_by('username')
    elif sort == 'username_desc':
        students = students.order_by('-username')
    elif sort == 'status_active':
        students = students.order_by('-is_active', 'username')
    elif sort == 'status_blocked':
        students = students.order_by('is_active', 'username')

    return render(request, 'crm/manage_students.html', {
        'students': students,
        'query': query,
        'sort': sort,
    })


# -------------------------------
# Student Dashboard (Filter videos by staff)
# -------------------------------

@login_required(login_url="my-login")
def student_dashboard(request):
    if request.user.profile.role != 'student':
        return redirect('staff-dashboard')

    selected_staff_id = request.GET.get('staff')
    staff_list = User.objects.filter(profile__role='staff')

    if selected_staff_id:
        videos = Video.objects.filter(uploaded_by__id=selected_staff_id)
    else:
        videos = Video.objects.all()

    form = DoubtForm()
    if request.method == 'POST':
        form = DoubtForm(request.POST)
        if form.is_valid():
            doubt = form.save(commit=False)
            doubt.student = request.user
            doubt.save()
            return redirect('student-dashboard')

    doubts = Doubt.objects.filter(student=request.user).order_by('-submitted_at')

    return render(request, 'crm/student_dashboard.html', {
        'videos': videos,
        'staff_list': staff_list,
        'selected_staff_id': selected_staff_id,
        'form': form,
        'doubts': doubts,
    })


# -------------------------------
# Watch Video
# -------------------------------

@login_required
def watch_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    if hasattr(request.user, 'profile') and request.user.profile.role == 'student':
        VideoWatchRecord.objects.get_or_create(video=video, student=request.user)
    return render(request, 'crm/watch.html', {'video': video})


# -------------------------------
# Doubts: Student Submit / Staff View & Reply
# -------------------------------

@login_required(login_url='my-login')
def submit_doubt(request):
    if request.user.profile.role != 'student':
        return redirect('dashboard')

    form = DoubtForm()
    if request.method == 'POST':
        form = DoubtForm(request.POST)
        if form.is_valid():
            doubt = form.save(commit=False)
            doubt.student = request.user
            doubt.save()
            return redirect('submit-doubt')

    doubts = Doubt.objects.filter(student=request.user).order_by('-submitted_at')
    return render(request, 'crm/submit_doubt.html', {'form': form, 'doubts': doubts})


@login_required(login_url='my-login')
def view_doubts(request):
    if request.user.profile.role != 'staff':
        return redirect('dashboard')

    doubts = Doubt.objects.all().order_by('-submitted_at')

    if request.method == 'POST':
        doubt_id = request.POST.get('doubt_id')
        doubt = get_object_or_404(Doubt, id=doubt_id)
        form = StaffReplyForm(request.POST, instance=doubt)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.replied_at = timezone.now()
            reply.save()
            return redirect('view-doubts')

    for doubt in doubts:
        doubt.reply_form = StaffReplyForm(instance=doubt)

    return render(request, 'crm/view_doubts.html', {'doubts': doubts})


# -------------------------------
# Feedback: Student Submit / Staff View
# -------------------------------

@login_required(login_url='my-login')
def submit_feedback(request):
    if request.user.profile.role != 'student':
        return redirect('dashboard')

    form = FeedbackForm()
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.student = request.user
            feedback.save()
            return redirect('submit-feedback')

    feedbacks = Feedback.objects.filter(student=request.user).order_by('-submitted_at')
    return render(request, 'crm/submit_feedback.html', {'form': form, 'feedbacks': feedbacks})


@login_required(login_url='my-login')
def view_feedbacks(request):
    if request.user.profile.role != 'staff':
        return redirect('dashboard')

    feedbacks = Feedback.objects.all().order_by('-submitted_at')
    return render(request, 'crm/view_feedbacks.html', {'feedbacks': feedbacks})


# -------------------------------
# Delete Video (Only by staff who uploaded)
# -------------------------------

@login_required(login_url='my-login')
def delete_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    if request.user.profile.role == 'staff' and video.uploaded_by == request.user:
        if video.file and os.path.isfile(video.file.path):
            os.remove(video.file.path)
        video.delete()
        return redirect('staff-dashboard')
    return HttpResponseForbidden("You are not allowed to delete this video.")





#assignment



@login_required
def assignment_list(request):
    assignments = Assignment.objects.all()
    return render(request, 'crm/assignment_list.html', {
        'assignments': assignments,
        'is_staff': request.user.is_staff
    })

@login_required
def create_assignment(request):
    #if not request.user.is_staff:
     #   return redirect('assignment-list')
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'staff':
        return redirect('assignment-list')
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.created_by = request.user
            assignment.save()
            messages.success(request, "Assignment created successfully!")
            return redirect('assignment-list')
    else:
        form = AssignmentForm()
    return render(request, 'crm/create_assignment.html', {'form': form})

@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    if request.method == 'POST':
        form = AssignmentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.save()
            messages.success(request, "Assignment submitted successfully!")
            return redirect('assignment-list')
    else:
        form = AssignmentSubmissionForm()
    return render(request, 'crm/submit_assignment.html', {
        'form': form,
        'assignment': assignment
    })


@login_required
def view_submissions(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    # Only the staff who created it can view submissions
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'staff' or assignment.created_by != request.user:
        return redirect('assignment-list')  # or show a permission denied page

    submissions = assignment.assignmentsubmission_set.all()


    return render(request, 'crm/view_submissions.html', {
        'assignment': assignment,
        'submissions': submissions
    })




@login_required
def staff_submissions(request):
    if not request.user.is_staff:
        return render(request, 'unauthorized.html')  # Or redirect

    # Get all submissions related to assignments created by this staff member
    submissions = AssignmentSubmission.objects.filter(
        assignment__created_by=request.user
    ).select_related('assignment', 'student')

    return render(request, 'crm/staff_submissions.html', {'submissions': submissions})







@login_required
def upload_material(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'staff':
    #if not request.user.is_staff:
        return redirect('student-dashboard')  # or show permission denied

    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()
            return redirect('materials-list')
    else:
        form = MaterialForm()

    return render(request, 'crm/upload_material.html', {'form': form})
    
@login_required
def staff_uploaded_materials(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'staff':
    #if not request.user.is_staff:
        return redirect('student-dashboard')

    materials = Material.objects.filter(uploaded_by=request.user) .order_by('-uploaded_at')
    return render(request, 'crm/staff_uploaded_materials.html', {'materials': materials})



@login_required
def material_list(request):
    materials = Material.objects.all().order_by('-uploaded_at')
    return render(request, 'crm/material_list.html', {'materials': materials})


@login_required
def edit_material(request, material_id):
    material = get_object_or_404(Material, id=material_id, uploaded_by=request.user)
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()
            return redirect('materials-list')
    else:
        form = MaterialForm(instance=material)
    return render(request, 'crm/edit_material.html', {'form': form})


@login_required
def delete_material(request, material_id):
    material = get_object_or_404(Material, id=material_id, uploaded_by=request.user)
    material.delete()
    return redirect('materials-list')



@login_required
def download_material(request, material_id):
    material = get_object_or_404(Material, id=material_id)
    material.download_count += 1
    material.save()
    return FileResponse(open(material.file.path, 'rb'), as_attachment=True, filename=material.title)
