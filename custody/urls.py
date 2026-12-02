from django.urls import path
from . import views

urlpatterns = [
    path('claim/<int:item_id>/', views.submit_claim_view, name='submit_claim'),
    path('security/queue/', views.security_queue_view, name='security_queue'),
    path('admin-panel/', views.admin_verification_panel_view, name='admin_verification_panel'),
    path('security/claim/<int:claim_id>/review/', views.review_claim_view, name='review_claim'),
    path('security/handover/<int:handover_id>/verify/', views.verify_handover_otp_view, name='verify_handover_otp'),
    path('handover/<int:handover_id>/student-verify/', views.student_verify_handover_otp_view, name='student_verify_handover_otp'),
    path('handover/<int:handover_id>/feedback/', views.submit_handover_feedback_view, name='submit_handover_feedback'),
]
