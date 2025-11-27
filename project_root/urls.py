from django.urls import path, include

urlpatterns = [
    path('api/games/', include('games.urls')),
    path('api/players/', include('players.urls')),
    path('api/scores/', include('scores.urls')),
    path('api/leaderboard/', include('leaderboard.urls')),
]
