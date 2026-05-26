from django.urls import path
from . import views

urlpatterns = [
    path('api/reviews/<int:item_id>/', views.get_reviews, name='get_reviews'),
    path('api/reviews/<int:item_id>/submit/', views.submit_review, name='submit_review'),
]
