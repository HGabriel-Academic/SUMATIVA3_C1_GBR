from rest_framework.routers import DefaultRouter

from .api_views import ComicViewSet, EditorialViewSet

app_name = "api"

router = DefaultRouter()
router.register("editoriales", EditorialViewSet, basename="editorial")
router.register("comics", ComicViewSet, basename="comic")

urlpatterns = router.urls