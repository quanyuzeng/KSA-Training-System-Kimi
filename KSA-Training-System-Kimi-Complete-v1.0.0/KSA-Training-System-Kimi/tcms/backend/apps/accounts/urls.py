from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CustomTokenObtainPairView, logout_view, UserListView, UserDetailView,
    UserProfileView, ChangePasswordView, RoleListView, RoleDetailView,
    UserLoginLogView, PasswordResetRequestView, PasswordResetConfirmView,
    UserBatchOperationView
)

app_name = 'accounts'

urlpatterns = [
    # 认证相关
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('auth/logout/', logout_view, name='logout'),
    path('auth/password/change/', ChangePasswordView.as_view(), name='change_password'),
    path('auth/password/reset/', PasswordResetRequestView.as_view(), name='password_reset'),
    path('auth/password/reset/confirm/<str:uidb64>/<str:token>/', 
         PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # 用户相关
    path('users/', UserListView.as_view(), name='user_list'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user_detail'),
    path('users/profile/', UserProfileView.as_view(), name='user_profile'),
    path('users/batch/', UserBatchOperationView.as_view(), name='user_batch'),
    
    # 角色相关
    path('roles/', RoleListView.as_view(), name='role_list'),
    path('roles/<int:pk>/', RoleDetailView.as_view(), name='role_detail'),
    
    # 日志相关
    path('logs/login/', UserLoginLogView.as_view(), name='login_log'),
]
