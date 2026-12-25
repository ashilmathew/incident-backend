
from django.urls import path,include
from . import views
urlpatterns = [

    path('', views.main),
    path('login', views.loginn),
    path('logout', views.logout),
    path('adminhome', views.adminhome),
    path('Emergency', views.Emergency),
    path('sEmergency', views.sEmergency),
    path('LE', views.LE),
    path('sLE', views.sLE),
    path('AddLE', views.AddLE),
    path('AddEmergency', views.AddEmergency),
    path('insEmergency', views.insEmergency),
    path('insLE', views.insLE),
    path('view_user', views.view_user),
    path('suser', views.suser),
    path('complaint', views.complaint),
    path('scomp', views.scomp),
    path('fedbk', views.fedbk),
    path('dset', views.dset),
    path('Addds', views.Addds),
    path('adq', views.adq),
    path('blocke/<int:id>', views.blocke),
    path('unblocke/<int:id>', views.unblocke),
    path('blockle/<int:id>', views.blockle),
    path('unblockle/<int:id>', views.unblockle),
    path('delete/<int:id>', views.delete),
    path('reply/<int:id>', views.reply),
    path('reply1', views.reply1),



    path('lehome', views.lehome),
    path('hplace', views.hplace),
    path('shplace', views.shplace),
    path('Addshplace', views.Addshplace),
    path('adhp', views.adhp),
    path('deletehp/<int:id>', views.deletehp),

    path('forecast', views.forecast),
    path('splace', views.splace),
    path('ssplace', views.ssplace),
    path('Addssplace', views.Addssplace),
    path('adsp', views.adsp),
    path('deletesp/<int:id>', views.deletesp),

    path('ui', views.ui),
    path('uir/<int:id>', views.uir),
    path('sui', views.sui),
    path('crime', views.crime),
    path('scrime', views.scrime),path('update_crime/<int:id>', views.update_crime),
    path('le_feedback', views.le_feedback),

    # =============================

    path('registration', views.registration),
    path('and_login', views.and_login ),
    path('viewcl', views.viewcl ),
    path('insert_cr', views.insert_cr ),
    path('report_emergency', views.report_emergency ),
    path('view_emergency', views.view_emergency ),
    path('view_hot', views.view_hot ),
    path('add_complaints', views.add_complaints ),
    path('view_and_complaints', views.view_and_complaints ),
    path('v_feed', views.v_feed ),

    path('add_feed', views.add_feed ),

    #=============================================
    path('v_feed1', views.v_feed1),
    path('add_location', views.add_location),
    path('v_emergency', views.v_emergency),
    path('up_emergency', views.up_emergency),
]
