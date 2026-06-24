from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'), # Ab main page dashboard hoga
    path('generate/', views.index, name='index'), # Generate page alag link par hoga
    path('deck/<int:deck_id>/', views.deck_detail, name='deck_detail'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
]

