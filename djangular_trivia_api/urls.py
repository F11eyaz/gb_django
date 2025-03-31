"""
URL configuration for djangular_trivia_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.urls import path, re_path, include, reverse_lazy
from django.conf.urls.static import static
from django.contrib import admin
from django.views.generic.base import RedirectView
from rest_framework import routers

from trivia.views import QuestionViewSet, UserViewSet, UserLogIn, ApplicationViewSet, StatusViewSet, ClientViewSet, \
    TransportTypeViewSet, CategoryTypeViewSet, PriorityViewSet, LogistsViewSet, OfferStatusViewSet, OfferViewSet, \
    DocumentUploadView, UserRegistration, UpdateOfferStatusView, UserUpdateView, AdminChangePasswordView, \
    AdminSetUserInactiveView, CancelApplicationView, CancelOfferView, CityViewSet, DocumentFixView

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = routers.DefaultRouter()
router.register(r'questions', QuestionViewSet)
router.register(r'users', UserViewSet, basename='users')
router.register(r'applications', ApplicationViewSet)
router.register(r'statuses', StatusViewSet)
router.register(r'clients', ClientViewSet)
router.register(r'transport_types', TransportTypeViewSet)
router.register(r'cities', CityViewSet)
router.register(r'categories', CategoryTypeViewSet)
router.register(r'priorities', PriorityViewSet)
router.register(r'logists', LogistsViewSet, basename='logists')
router.register(r'offer_statuses', OfferStatusViewSet)
router.register(r'offers', OfferViewSet)

urlpatterns = [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/', include(router.urls)),
    path('admin/', admin.site.urls),
    path('api-user-login/', UserLogIn.as_view()),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    path('upload_document/<int:offer_id>/', DocumentUploadView.as_view(), name='document-upload'),
    path('fix_document/<int:offer_id>/', DocumentFixView.as_view(), name='document-fix'),
    path('register/', UserRegistration.as_view(), name='user-register'),
    path('update-user/<int:pk>/', UserUpdateView.as_view(), name='user-update'),
    path('admin-set-inactive/<int:user_id>/', AdminSetUserInactiveView.as_view(), name='admin-set-inactive'),
    path('admin-change-password/<int:user_id>/', AdminChangePasswordView.as_view(), name='admin-change-password'),
    path('offers/<int:offer_id>/update_status/', UpdateOfferStatusView.as_view(), name='update-offer-status'),
    path('offers/<int:offer_id>/cancel/', CancelOfferView.as_view(), name='cancel-offer'),
    path('applications/<int:application_id>/cancel/', CancelApplicationView.as_view(), name='cancel-application'),
    re_path(r'^$', RedirectView.as_view(url=reverse_lazy('api-root'), permanent=False)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
