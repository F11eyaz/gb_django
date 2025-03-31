from django.contrib import admin
from .models import (
    User, Application, Category, City, Document, Offer, OfferStatus,
    Question, Priority, Client, LoadingPoint, Status, TransportType, UnloadingPoint
)

# Регистрация моделей
admin.site.register([
    User,
    Application,
    Category,
    City,
    Document,
    Offer,
    OfferStatus,
    Question,
    Priority,
    Client,
    LoadingPoint,
    Status,
    TransportType,
    UnloadingPoint
])
