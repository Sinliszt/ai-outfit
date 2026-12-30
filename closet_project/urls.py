from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from wardrobe import views

urlpatterns = [
    path("", views.home),
    path("results", views.results),
    path("wardrobe", views.wardrobe_page, name="wardrobe_page"),
    path("wardrobe/analyze", views.analyze_photo),
    path("health", views.health),
    path("closet", views.closet_items),
    path("closet/items", views.closet_items),
    path("closet/items/<int:item_id>", views.closet_item),
    path("closet/items/<int:item_id>/image", views.item_image),
    path("recommendations", views.recommendations),
    path("recommendations/from-photo", views.from_photo),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
