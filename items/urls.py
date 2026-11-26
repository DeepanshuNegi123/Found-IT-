from django.urls import path
from . import views

urlpatterns = [
    path('', views.board_view, name='board'),
    path('items/<int:item_id>/', views.item_detail_view, name='item_detail'),
    path('items/<int:item_id>/matches/', views.item_matches_view, name='item_matches'),
    path('report/', views.report_item_view, name='report_item'),
]
