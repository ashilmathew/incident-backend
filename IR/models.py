from django.db import models

# Create your models here.

class Login(models.Model):
    username=models.CharField(max_length=50)
    password=models.CharField(max_length=128)
    type=models.CharField(max_length=15)

class emergency(models.Model):
    LOGIN=models.ForeignKey(Login,on_delete=models.CASCADE)
    image=models.ImageField()
    fname=models.CharField(max_length=50)
    lname=models.CharField(max_length=50)
    gender=models.CharField(max_length=50)
    phone_no=models.CharField(max_length=50)
    email=models.CharField(max_length=50)
    latitude=models.CharField(max_length=50)
    longitude=models.CharField(max_length=50)

class law_enforcement(models.Model):
    LOGIN=models.ForeignKey(Login,on_delete=models.CASCADE)
    image = models.ImageField()
    fname=models.CharField(max_length=50)
    lname=models.CharField(max_length=50)
    gender=models.CharField(max_length=50)
    phone_no=models.CharField(max_length=50)
    email=models.CharField(max_length=50)
    place=models.CharField(max_length=50)
    post=models.CharField(max_length=50)



class user_reg(models.Model):
    LOGIN=models.ForeignKey(Login,on_delete=models.CASCADE)
    image = models.ImageField()
    fname=models.CharField(max_length=50)
    lname=models.CharField(max_length=50)
    gender=models.CharField(max_length=50)
    phone_no=models.CharField(max_length=50)
    email=models.CharField(max_length=50)
    place=models.CharField(max_length=50)
    post=models.CharField(max_length=50)
    pin=models.IntegerField()


class feedback(models.Model):
    LOGIN=models.ForeignKey(Login,on_delete=models.CASCADE)
    USER_REG=models.ForeignKey(user_reg,on_delete=models.CASCADE)
    feedback=models.CharField(max_length=50)
    rating=models.FloatField()
    date_time=models.DateTimeField()


class dataset(models.Model):
    question=models.CharField(max_length=500)
    answer=models.CharField(max_length=500)

class complaint_tb(models.Model):
    USER=models.ForeignKey(user_reg,on_delete=models.CASCADE)
    complaint=models.CharField(max_length=500)
    date=models.CharField(max_length=20)
    reply=models.CharField(max_length=500)

class hot_safe_spot(models.Model):
    LR=models.ForeignKey(law_enforcement,on_delete=models.CASCADE)
    place=models.CharField(max_length=100)
    latitude=models.CharField(max_length=20)
    longitude=models.CharField(max_length=20)
    type=models.CharField(max_length=20)

class crime_report(models.Model):
    user=models.CharField(max_length=100)
    crime=models.CharField(max_length=100)
    description=models.CharField(max_length=100)
    latitude=models.CharField(max_length=20)
    longitude=models.CharField(max_length=20)
    status=models.CharField(max_length=20)
    date=models.DateField(max_length=25)


class emergency_report(models.Model):
    user=models.ForeignKey(user_reg,on_delete=models.CASCADE)
    description=models.CharField(max_length=200)
    latitude=models.CharField(max_length=20)
    longitude=models.CharField(max_length=20)
    status=models.CharField(max_length=20)
    datetime=models.CharField(max_length=25)


class crime_status(models.Model):
    LR = models.ForeignKey(law_enforcement, on_delete=models.CASCADE)
    CR = models.ForeignKey(crime_report, on_delete=models.CASCADE)
    status=models.CharField(max_length=20)

class emergency_status(models.Model):
    ER = models.ForeignKey(emergency_report, on_delete=models.CASCADE)
    EM = models.ForeignKey(emergency, on_delete=models.CASCADE)
    status=models.CharField(max_length=20)
