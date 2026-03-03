from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.dashboard.urls', namespace='dashboard')),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('notes/', include('apps.notes.urls', namespace='notes')),
    path('quizzes/', include('apps.quizzes.urls', namespace='quizzes')),
    path('dsa/', include('apps.dsa.urls', namespace='dsa')),
    path('videos/', include('apps.videos.urls', namespace='videos')),
    path('hall-of-fame/', include('apps.hall_of_fame.urls', namespace='hall_of_fame')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)