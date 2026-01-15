from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect
# FILE UPLOAD AND VIEW
from  django.core.files.storage import FileSystemStorage
# SESSION
from django.conf import settings
from .models import *
import joblib
import os

def first(request):
    return render(request,'index.html')
def index(request):
    return render(request,'index.html')
def addreg(request):
    if request.method=="POST":
        a=request.POST.get('name')
        b=request.POST.get('phone_number')
        c=request.POST.get('email')
        d=request.POST.get('password')
        e=regtable(name=a,phone_number=b,email=c,password=d)
        e.save()
    return redirect(login) 

def register(request):
    return render(request,'register.html')

def login(request):
    return render(request,'login.html')

def addlogin(request):
    email = request.POST.get('email')
    password = request.POST.get('password')
    if email == 'admin@gmail.com' and password =='admin':
        request.session['admin'] = 'admin'
        return render(request,'index.html')

    elif regtable.objects.filter(email=email,password=password).exists():
            userdetails=regtable.objects.get(email=request.POST['email'], password=password)
            if userdetails.is_blocked:
                return render(request, 'login.html', {'message':'Your account has been blocked due to violations.'})
            request.session['uid'] = userdetails.id
            return render(request,'index.html')

    elif stafftable.objects.filter(email=email,password=password).exists():
            staffdetails=stafftable.objects.get(email=email, password=password)
            request.session['staff_id'] = staffdetails.id
            request.session['staff_role'] = staffdetails.role
            return render(request,'index.html')

    else:
        return render(request, 'login.html', {'message':'Invalid Email or Password'})
    



def v_users(request):
    if not (request.session.get('admin') or request.session.get('staff_id')):
        return redirect(login)
    users = regtable.objects.all()
    blocked_count = users.filter(is_blocked=True).count()
    active_count = users.filter(is_blocked=False).count()
    return render(request,'viewusers.html',{
        'result': users,
        'total_users': users.count(),
        'blocked_count': blocked_count,
        'active_count': active_count
    })

# Block User
def block_user(request, user_id):
    if not request.session.get('staff_id'):
        return redirect(login)
    
    try:
        user = regtable.objects.get(id=user_id)
        user.is_blocked = True
        user.save()
    except regtable.DoesNotExist:
        pass
    
    return redirect('view_users')

# Unblock User
def unblock_user(request, user_id):
    if not request.session.get('staff_id'):
        return redirect(login)
    
    try:
        user = regtable.objects.get(id=user_id)
        user.is_blocked = False
        user.save()
    except regtable.DoesNotExist:
        pass
    
    return redirect('view_users')

# Manage Staff
def manage_staff(request):
    if not request.session.get('admin'):
        return redirect(login)
    staff = stafftable.objects.all().order_by('-date_joined')
    return render(request, 'manage_staff.html', {'staff': staff})

def add_staff(request):
    if not request.session.get('admin'):
        return redirect(login)
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone_number')
        password = request.POST.get('password')
        role = request.POST.get('role', 'Staff')
        
        if not all([name, email, phone, password]):
            return render(request, 'add_staff.html', {'message': 'All fields are required.'})
        
        if stafftable.objects.filter(email=email).exists():
            return render(request, 'add_staff.html', {'message': 'Email already exists.'})
        
        staff = stafftable(name=name, email=email, phone_number=phone, password=password, role=role)
        staff.save()
        return render(request, 'add_staff.html', {'message': 'Staff member added successfully.'})
    
    return render(request, 'add_staff.html')





def profile(request):
    uid = request.session.get('uid')
    if not uid:
        return redirect(login)
    try:
        user = regtable.objects.get(id=uid)
    except regtable.DoesNotExist:
        return redirect(login)
    return render(request, 'profile.html', {'user': user})

def logout(request):
    session_keys=list(request.session.keys())
    for key in session_keys:
        del request.session[key]
    return redirect(first)

# Upload
def upload(request):
    uid = request.session.get('uid')
    if not uid:
        return redirect(login)
    return render(request, 'upload.html')

def addupload(request):
    uid = request.session.get('uid')
    if not uid:
        return redirect(login)
    if request.method == "POST":
        file = request.FILES.get('uploadfile')
        if not file:
            return render(request, 'upload.html', { 'message': 'Please select a file to upload.' })
        try:
            user = regtable.objects.get(id=uid)
        except regtable.DoesNotExist:
            return redirect(login)
        # Save via model FileField (stores to MEDIA_ROOT/uploads/)
        record = uploadtable(uid=user, uploadfile=file, result='Pending')
        record.save()
        return render(request, 'upload.html', { 'message': 'File uploaded successfully.' })
    return redirect(upload)

# Add Post
def add_post(request):
    uid = request.session.get('uid')
    if not uid:
        return redirect(login)
    
    try:
        user = regtable.objects.get(id=uid)
        if user.is_blocked:
            return render(request, 'add_post.html', {'message': 'Your account is blocked and cannot post content.'})
    except regtable.DoesNotExist:
        return redirect(login)
        content = request.POST.get('content')
        if not content:
            return render(request, 'add_post.html', { 'message': 'Please enter some content.' })
        try:
            user = regtable.objects.get(id=uid)
        except regtable.DoesNotExist:
            return redirect(login)
        # Load ML model
        model_path = os.path.join(settings.BASE_DIR, 'ML', 'model.pkl')
        vectorizer_path = os.path.join(settings.BASE_DIR, 'ML', 'tokenizer.pickle')
        labels_path = os.path.join(settings.BASE_DIR, 'ML', 'labels.pkl')
        
        try:
            model = joblib.load(model_path)
            vectorizer = joblib.load(vectorizer_path)
            le = joblib.load(labels_path)
        except FileNotFoundError:
            result = 'Model files not found'
        else:
            # Preprocess content (similar to notebook)
            import re
            TAG_RE = re.compile(r'<[^>]+>')
            def remove_tags(text):
                return TAG_RE.sub('', text)
            def preprocess_text(sen):
                sentence = remove_tags(sen)
                sentence = re.sub('[^a-zA-Z]', ' ', sentence)
                sentence = re.sub(r"\s+[a-zA-Z]\s+", ' ', sentence)
                sentence = re.sub(r'\s+', ' ', sentence)
                return sentence
            
            processed_content = preprocess_text(content)
            vectorized = vectorizer.transform([processed_content])
            prediction = model.predict(vectorized)
            result = le.inverse_transform(prediction)[0]
        
        # Save the post
        post = posttable(uid=user, content=content, result=result)
        post.save()
        return render(request, 'add_post.html', { 'message': f'Post added successfully. Result: {result}' })
    return render(request, 'add_post.html')

# View Posts
def view_post(request):
    uid = request.session.get('uid')
    if not uid:
        return redirect(login)
    # Show all posts, ordered by date descending
    posts = posttable.objects.select_related('uid').all().order_by('-date_created')
    return render(request, 'view_post.html', { 'posts': posts })

# View Cyberbullying Posts
def view_cyberbully_post(request):
    if not (request.session.get('uid') or request.session.get('staff_id')):
        return redirect(login)
    # Show only posts flagged as cyberbullying, sexism, or racism, ordered by date descending
    posts = posttable.objects.select_related('uid').filter(result__in=['cyberbullying', 'sexism', 'racism']).order_by('-date_created')
    return render(request, 'view_cyberbully_post.html', { 'posts': posts })

# Delete Post
def delete_post(request, post_id):
    if not request.session.get('staff_id'):
        return redirect(login)
    
    try:
        post = posttable.objects.get(id=post_id)
        post.delete()
        # Redirect back with success message
        return redirect('view_flagged_post')
    except posttable.DoesNotExist:
        return redirect('view_flagged_post')

# View Results
def viewresult(request):
    # Admin can see all uploads; users see only their uploads
    if request.session.get('admin'):
        uploads = uploadtable.objects.select_related('uid').all().order_by('-id')
    else:
        uid = request.session.get('uid')
        if not uid:
            return redirect(login)
        uploads = uploadtable.objects.filter(uid_id=uid).order_by('-id')
    return render(request, 'viewresult.html', { 'uploads': uploads })