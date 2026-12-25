from django.core.files.storage import FileSystemStorage
from django.contrib.auth.hashers import check_password, make_password
from django.http.response import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from datetime import datetime
from functools import wraps
from .forecasting import build_forecast
from .models import *


def role_required(role):
    """Allow a page only for a logged-in account of the given type."""
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            account = Login.objects.filter(id=request.session.get('lid'), type=role).first()
            if account is None:
                return redirect('/')
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


def find_login(username, password):
    account = Login.objects.filter(username=username).first()
    if account and check_password(password, account.password):
        return account
    return None


def main(request):
    return render(request,"login.html")

@require_POST
def loginn(request):
    account = find_login(request.POST.get('uname', ''), request.POST.get('pass', ''))
    homes = {'admin': '/adminhome', 'LE': '/lehome'}
    if account is None or account.type not in homes:
        return HttpResponse('''<script>alert('Invalid username or password');window.location='/'</script>''')
    request.session.cycle_key()
    request.session['lid'] = account.id
    return redirect(homes[account.type])


def logout(request):
    request.session.flush()
    return redirect('/')


@role_required('admin')
def adminhome(request):
    return render(request, "index.html")


@role_required('admin')
def Emergency(request):
    ob=emergency.objects.all()
    return render(request, "admin_temp/Emergency.html",{"val":ob})


@role_required('admin')
@require_POST
def blocke(request,id):
    ob=Login.objects.get(id=id)
    ob.type='blocked'
    ob.save()

    return HttpResponse('''<script>alert('Blocked');window.location='/Emergency'</script>''')


@role_required('admin')
@require_POST
def unblocke(request,id):
    ob=Login.objects.get(id=id)
    ob.type='Emergency'
    ob.save()

    return HttpResponse('''<script>alert('Unblocked');window.location='/Emergency'</script>''')


@role_required('admin')
@require_POST
def blockle(request,id):
    ob=Login.objects.get(id=id)
    ob.type='blocked'
    ob.save()

    return HttpResponse('''<script>alert('Blocked');window.location='/LE'</script>''')


@role_required('admin')
@require_POST
def unblockle(request,id):
    ob=Login.objects.get(id=id)
    ob.type='LE'
    ob.save()

    return HttpResponse('''<script>alert('Unblocked');window.location='/LE'</script>''')


@role_required('admin')
@require_POST
def sEmergency(request):
    s=request.POST['s']
    ob=emergency.objects.filter(fname__contains=s)
    return render(request, "admin_temp/Emergency.html",{"val":ob})


@role_required('admin')
def LE(request):
    ob=law_enforcement.objects.all()
    return render(request, "admin_temp/LE.html",{"val":ob})


@role_required('admin')
@require_POST
def sLE(request):
    s=request.POST['s']
    ob=law_enforcement.objects.filter(fname__contains=s)
    return render(request, "admin_temp/LE.html",{"val":ob})

@role_required('admin')
def view_user(request):
    ob=user_reg.objects.all()
    return render(request, "admin_temp/viewusers.html",{"val":ob})

@role_required('admin')
@require_POST
def suser(request):
    s=request.POST['s']
    ob=user_reg.objects.filter(fname__icontains=s)
    return render(request, "admin_temp/viewusers.html",{"val":ob})


@role_required('admin')
def AddEmergency(request):

    return render(request, "admin_temp/AddEmergency.html")

@role_required('admin')
def AddLE(request):

    return render(request, "admin_temp/AddLE.html")


@role_required('admin')
@require_POST
def insEmergency(request):
    if Login.objects.filter(username=request.POST['un']).exists():
        return HttpResponse('''<script>alert('Username already taken');window.location='/AddEmergency'</script>''')
    fn=request.POST['fn']
    ln=request.POST['ln']
    gen=request.POST['gen']
    em=request.POST['em']
    ph=request.POST['ph']
    un=request.POST['un']
    pwd=request.POST['pwd']
    file=request.FILES['f']
    fs=FileSystemStorage()
    fnn=fs.save(file.name,file)
    ob=Login()
    ob.username=un
    ob.password=make_password(pwd)
    ob.type="Emergency"
    ob.save()

    obe=emergency()
    obe.LOGIN = ob
    obe.image = fnn
    obe.fname = fn
    obe.lname = ln
    obe.gender = gen
    obe.phone_no = ph
    obe.email = em
    obe.latitude = "0"
    obe.longitude="0"
    obe.save()

    return HttpResponse('''<script>alert('Added');window.location='/Emergency'</script>''')


@role_required('admin')
@require_POST
def insLE(request):
    if Login.objects.filter(username=request.POST['un']).exists():
        return HttpResponse('''<script>alert('Username already taken');window.location='/AddLE'</script>''')
    fn=request.POST['fn']
    ln=request.POST['ln']
    gen=request.POST['gen']
    em=request.POST['em']
    ph=request.POST['ph']
    pl=request.POST['pl']
    po=request.POST['po']
    un=request.POST['un']
    pwd=request.POST['pwd']
    file=request.FILES['f']
    fs=FileSystemStorage()
    fnn=fs.save(file.name,file)
    ob=Login()
    ob.username=un
    ob.password=make_password(pwd)
    ob.type="LE"
    ob.save()

    obe=law_enforcement()
    obe.LOGIN = ob
    obe.image = fnn
    obe.fname = fn
    obe.lname = ln
    obe.gender = gen
    obe.phone_no = ph
    obe.email = em
    obe.place = pl
    obe.post=po
    obe.save()

    return HttpResponse('''<script>alert('Added');window.location='/LE'</script>''')


@role_required('admin')
def complaint(request):
    ob=complaint_tb.objects.filter(reply='pending')
    ob1=complaint_tb.objects.exclude(reply='pending')
    return render(request,"admin_temp/view_comp.html",{"val":ob,"val1":ob1})


@role_required('admin')
def reply(request,id):

    return render(request,"admin_temp/reply.html",{"val":id})


@role_required('admin')
@require_POST
def reply1(request):
    r=request.POST['r']
    id=request.POST['id']
    ob=complaint_tb.objects.get(id=id)
    ob.reply=r
    ob.save()
    return HttpResponse('''<script>alert('Ok');window.location='/complaint'</script>''')


@role_required('admin')
@require_POST
def scomp(request):
    s=request.POST['s']
    ob=complaint_tb.objects.filter(reply='pending',USER__fname__icontains=s)
    return render(request,"admin_temp/view_comp.html",{"val":ob})


@role_required('admin')
def fedbk(request):
    # s=request.POST['s']
    ob=feedback.objects.exclude(LOGIN__type='block')
    for i in ob:

        if i.LOGIN.type=="LE":
            obb=law_enforcement.objects.get(LOGIN__id=i.LOGIN.id)
            i.name=obb.fname+" "+obb.lname
        else:
            obb=emergency.objects.get(LOGIN__id=i.LOGIN.id)
            i.name=obb.fname+" "+obb.lname


    return render(request,"admin_temp/feedback.html",{"val":ob})


@role_required('admin')
@require_POST
def delete(request,id):
    # s=request.POST['s']
    ob=dataset.objects.get(id=id)
    ob.delete()
    return HttpResponse('''<script>alert('Deleted');window.location='/dset'</script>''')


@role_required('admin')
def dset(request):
    # s=request.POST['s']
    ob=dataset.objects.all()


    return render(request,"admin_temp/dataset.html",{"val":ob})


@role_required('admin')
def Addds(request):
    return render(request,"admin_temp/Addds.html")


@role_required('admin')
@require_POST
def adq(request):
    q=request.POST['q']
    a=request.POST['a']
    ob=dataset()
    ob.question=q
    ob.answer=a
    ob.save()
    return HttpResponse('''<script>alert('Added');window.location='/dset'</script>''')


@role_required('LE')
def lehome(request):
   return render(request,"le.html")


@role_required('LE')
def hplace(request):
    ob=hot_safe_spot.objects.filter(type="hot",LR__LOGIN__id=request.session['lid'])
    return render(request,"le/manage_hot.html",{"val":ob,"s":""})


@role_required('LE')
@require_POST
def shplace(request):
    s=request.POST['s']
    ob = hot_safe_spot.objects.filter(type="hot", LR__LOGIN__id=request.session['lid'],place__istartswith=s)
    return render(request, "le/manage_hot.html", {"val": ob, "s": s})


@role_required('LE')
def Addshplace(request):

    return render(request, "le/Add_hplace.html")


@role_required('LE')
@require_POST
def adhp(request):
    p=request.POST['p']
    lat=request.POST['lat']
    lon=request.POST['lon']
    ob=hot_safe_spot()
    ob.place=p
    ob.latitude=lat
    ob.longitude=lon
    ob.type='hot'
    ob.LR=law_enforcement.objects.get(LOGIN__id=request.session['lid'])
    ob.save()

    return HttpResponse('''<script>alert('Added');window.location='/hplace'</script>''')


@role_required('LE')
@require_POST
def deletehp(request,id):

    ob=hot_safe_spot.objects.get(id=id,LR__LOGIN__id=request.session['lid'])
    ob.delete()


    return HttpResponse('''<script>alert('Deleted');window.location='/hplace'</script>''')


@role_required('LE')
def splace(request):
    ob=hot_safe_spot.objects.filter(type="safe",LR__LOGIN__id=request.session['lid'])
    return render(request,"le/manage_safe.html",{"val":ob,"s":""})


@role_required('LE')
@require_POST
def ssplace(request):
    s=request.POST['s']
    ob = hot_safe_spot.objects.filter(type="safe", LR__LOGIN__id=request.session['lid'],place__istartswith=s)
    return render(request, "le/manage_safe.html", {"val": ob, "s": s})


@role_required('LE')
def Addssplace(request):

    return render(request, "le/Add_splace.html")


@role_required('LE')
@require_POST
def adsp(request):
    p=request.POST['p']
    lat=request.POST['lat']
    lon=request.POST['lon']
    ob=hot_safe_spot()
    ob.place=p
    ob.latitude=lat
    ob.longitude=lon
    ob.type='safe'
    ob.LR=law_enforcement.objects.get(LOGIN__id=request.session['lid'])
    ob.save()

    return HttpResponse('''<script>alert('Added');window.location='/splace'</script>''')


@role_required('LE')
@require_POST
def deletesp(request,id):

    ob=hot_safe_spot.objects.get(id=id,LR__LOGIN__id=request.session['lid'])
    ob.delete()


    return HttpResponse('''<script>alert('Deleted');window.location='/splace'</script>''')


@role_required('LE')
def crime(request):

    ob = crime_report.objects.filter(status="pending")
    return render(request, "le/manage_crime.html", {"val": ob, "s": ""})


@role_required('LE')
@require_POST
def scrime(request):
    s=request.POST['s']
    ob = crime_report.objects.filter(status="pending",crime__contains=s)
    return render(request, "le/manage_crime.html", {"val": ob, "s": s})


@role_required('LE')
@require_POST
def update_crime(request,id):

    ob = crime_report.objects.get(id=id)
    ob.status="solved"
    ob.save()
    obs=crime_status()
    obs.CR=ob
    obs.status="solved"
    obs.LR=law_enforcement.objects.get(LOGIN__id=request.session['lid'])
    obs.save()
    return HttpResponse('''<script>alert('Solved');window.location='/crime'</script>''')


@role_required('LE')
def le_feedback(request):

    ob = feedback.objects.filter(LOGIN__id=request.session['lid'])

    return render(request,"le/feedback.html",{"val":ob})


@role_required('LE')
def forecast(request):
    return render(request, "le/forecast.html", build_forecast())


@role_required('LE')
def ui(request):

    ob = crime_status.objects.filter(LR__LOGIN__id=request.session['lid'])
    return render(request, "le/ui.html", {"val": ob, "s": ""})

@role_required('LE')
def uir(request,id):

    ob = crime_report.objects.get(id=id)
    id=decode_str(ob.user)
    obu=user_reg.objects.get(LOGIN__id=id)

    return render(request, "le/ud.html", {"i": obu})
@role_required('LE')
@require_POST
def sui(request):
    s=request.POST['s']
    ob = crime_status.objects.filter(LR__LOGIN__id=request.session['lid'],CR__crime__contains=s)
    return render(request, "le/ui.html", {"val": ob, "s": s})


# ---- API used by the mobile app ----

@csrf_exempt
@require_POST
def and_login(request):
    account = find_login(request.POST.get('uname', ''), request.POST.get('pswd', ''))
    if account is None:
        return JsonResponse({"task": "invalid"})
    return JsonResponse({"task": "valid", "id": account.id, "type": account.type})


@csrf_exempt
@require_POST
def registration(request):
    if Login.objects.filter(username=request.POST['username']).exists():
        return JsonResponse({"task": "username taken"})
    file=request.FILES['file']
    fs=FileSystemStorage()
    fn=fs.save(file.name,file)

    fname=request.POST['Fname']
    lname=request.POST['Lname']
    place=request.POST['place']
    phn=request.POST['phone_number']
    gen=request.POST['gender']
    email=request.POST['email_id']
    un=request.POST['username']
    pwd=request.POST['password']
    pin=request.POST['pin']
    post=request.POST['post']
    ob=Login()
    ob.username=un
    ob.password=make_password(pwd)
    ob.type="user"
    ob.save()
    ob1 =user_reg()
    ob1.LOGIN=ob
    ob1.image =fn
    ob1.fname = fname
    ob1.lname = lname
    ob1.gender = gen
    ob1.phone_no = phn
    ob1.email = email
    ob1.place = place
    ob1.post = post
    ob1.pin = pin
    ob1.save()
    return JsonResponse({"task":"valid"})
def encode_str(s):
    import base64

    # String to encode
    original_string = s

    # Encode the string to base64
    encoded_bytes = base64.b64encode(original_string.encode('utf-8'))
    encoded_string = encoded_bytes.decode('utf-8')

    # Print the results

    return encoded_string

def decode_str(s):
    import base64

    # Encoded string to decode
    encoded_string = s

    # Decode the base64 string
    decoded_bytes = base64.b64decode(encoded_string)
    decoded_string = decoded_bytes.decode('utf-8')


    return decoded_string


@csrf_exempt
@require_POST
def viewcl(request):
    lid=request.POST['lid']
    r=encode_str(lid)
    ob=crime_report.objects.filter(user=r)
    data=[]
    for i in ob:
        r={"crime":i.crime,"desc":i.description,"date":i.date,"id":i.id,"status":i.status}
        data.append(r)
    return JsonResponse(data,safe=False)

@csrf_exempt
@require_POST
def insert_cr(request):
    lid=request.POST['lid']
    cr=request.POST['c']
    des=request.POST['d']
    lat=request.POST['lat']
    lon=request.POST['lon']
    r=encode_str(lid)

    ob=crime_report()
    ob.user=r
    ob.crime=cr
    ob.description=des
    ob.date=datetime.now().strftime("%Y-%m-%d")
    ob.latitude=lat
    ob.longitude=lon
    ob.status="pending"
    ob.save()

    return JsonResponse({"task":"ok"})

@csrf_exempt
@require_POST
def view_emergency(request):
    lid=request.POST['lid']

    ob=emergency_report.objects.filter(user__LOGIN__id=lid)
    data=[]
    for i in ob:
        r={"des":i.description,"date":i.datetime,"id":i.id,"status":i.status}
        data.append(r)
    return JsonResponse(data,safe=False)
@csrf_exempt
def view_hot(request):


    ob=hot_safe_spot.objects.all()
    data=[]
    for i in ob:
        r={"place":i.place,"loc":i.latitude+","+i.longitude,"type":i.type}
        data.append(r)
    return JsonResponse(data,safe=False)

@csrf_exempt
@require_POST
def report_emergency(request):
    lid=request.POST['lid']

    des=request.POST['d']
    lat=request.POST['lat']
    lon=request.POST['lon']
    r=encode_str(lid)

    ob=emergency_report()
    ob.user=user_reg.objects.get(LOGIN__id=lid)

    ob.description=des
    ob.datetime=datetime.now().strftime("%Y-%m-%d %H:%M")
    ob.latitude=lat
    ob.longitude=lon
    ob.status="pending"
    ob.save()

    return JsonResponse({"task":"ok"})


@csrf_exempt
@require_POST
def add_complaints(request):

    lid=request.POST['lid']
    comp=request.POST['complaint']

    ob=complaint_tb()
    ob.USER=user_reg.objects.get(LOGIN__id=lid)

    ob.complaint=comp
    ob.date=datetime.now().strftime("%Y-%m-%d %H:%M")

    ob.reply="pending"
    ob.save()

    return JsonResponse({"task":"ok"})
@csrf_exempt
@require_POST
def add_feed(request):

    lid=request.POST['lid']
    feed=request.POST['f']
    rat=request.POST['r']
    pid=request.POST['pid']

    ob=feedback()
    ob.USER_REG=user_reg.objects.get(LOGIN__id=lid)
    ob.LOGIN=Login.objects.get(id=pid)

    ob.feedback=feed
    ob.date_time=timezone.now()

    ob.rating=rat
    ob.save()

    return JsonResponse({"task":"ok"})

@csrf_exempt
@require_POST
def view_and_complaints(request):
    lid=request.POST['lid']

    ob=complaint_tb.objects.filter(USER__LOGIN__id=lid)
    data=[]
    for i in ob:
        r={"comp":i.complaint,"date":i.date,"id":i.id,"reply":i.reply}
        data.append(r)
    return JsonResponse(data,safe=False)

@csrf_exempt
@require_POST
def v_feed(request):
    lid=request.POST['lid']

    ob=feedback.objects.filter(USER_REG__LOGIN__id=lid)
    data=[]
    for i in ob:
        r={"fbk":i.feedback,"rate":str(i.rating),"date":i.date_time,"id":i.id}
        obl=Login.objects.get(id=i.LOGIN.id)
        if obl.type == "LE":
            obl=law_enforcement.objects.get(LOGIN__id=i.LOGIN.id)
            r['name']=obl.fname+" "+obl.lname
        else:
            obe=emergency.objects.get(LOGIN__id=i.LOGIN.id)
            r['name']=obe.fname+" "+obe.lname
        data.append(r)
    data1=[]
    obl = law_enforcement.objects.all()
    for i in obl:
        r={"name":i.fname+" "+i.lname,"id":i.LOGIN.id}
        data1.append(r)
    obl = emergency.objects.all()
    for i in obl:
        r = {"name": i.fname + " " + i.lname, "id": i.LOGIN.id}
        data1.append(r)

    return JsonResponse({"data":data,"data1":data1})


@csrf_exempt
@require_POST
def v_feed1(request):
    lid=request.POST['lid']

    ob=feedback.objects.filter(LOGIN__id=lid)
    data=[]
    for i in ob:
        r={"fbk":i.feedback,"rate":str(i.rating),"date":i.date_time,"id":i.id,"name":i.USER_REG.fname+" "+i.USER_REG.lname}

        data.append(r)
    data1=[]


    return JsonResponse({"data":data,"data1":data1})

@csrf_exempt
@require_POST
def v_emergency(request):
    lid=request.POST['lid']
    lat=request.POST['lat']
    lon=request.POST['lon']
    data=[]

    ob=emergency_report.objects.filter(status='pending')
    for i in ob:
        r={"name":i.user.fname+" "+i.user.lname,"loc":i.latitude+","+i.longitude,"id":i.id,"des":i.description,"date":i.datetime}
        data.append(r)


    return JsonResponse(data,safe=False)

@csrf_exempt
@require_POST
def up_emergency(request):
    lid=request.POST['lid']
    eid=request.POST['eid']
    ob=emergency_report.objects.get(id=eid)
    ob.status="completed"
    ob.save()

    obe=emergency_status()
    obe.ER=ob
    obe.EM=emergency.objects.get(LOGIN__id=lid)
    obe.status='completed'
    obe.save()


    return JsonResponse({"task":"ok"})

@csrf_exempt
@require_POST
def add_location(request):
    lid=request.POST['lid']
    lat=request.POST['latitude']
    lon=request.POST['longitude']
    try:
        ob=emergency.objects.get(LOGIN__id=lid)
        ob.latitude=lat
        ob.longitude=lon
        ob.save()

    except emergency.DoesNotExist:
        pass
    return JsonResponse({"task":"ok"})
