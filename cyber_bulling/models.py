from django.db import models



class regtable(models.Model):
    name=models.CharField(max_length=150)
    phone_number=models.CharField(max_length=120)
    email=models.CharField(max_length=120)
    password=models.CharField(max_length=120)
    is_blocked=models.BooleanField(default=False) 



class uploadtable(models.Model):
    uid=models.ForeignKey(regtable,on_delete=models.CASCADE)
    uploadfile=models.FileField(upload_to='uploads/')
    result=models.CharField(max_length=150)


class posttable(models.Model):
    uid=models.ForeignKey(regtable,on_delete=models.CASCADE)
    content=models.TextField()
    date_created=models.DateTimeField(auto_now_add=True)
    result=models.CharField(max_length=150, default='Pending')


class stafftable(models.Model):
    name=models.CharField(max_length=150)
    email=models.CharField(max_length=120, unique=True)
    phone_number=models.CharField(max_length=120)
    password=models.CharField(max_length=120)
    role=models.CharField(max_length=100, default='Staff')
    date_joined=models.DateTimeField(auto_now_add=True)    