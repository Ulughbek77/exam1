from rest_framework import generics, filters, status
from rest_framework.response import Response
from django.db.models import Count, Q, Sum
from .models import Player
from .serializers import PlayerListSerializer, PlayerCreateSerializer

class PlayerListCreateView(generics.ListCreateAPIView):
    queryset = Player.objects.all()
    filter_backends = [filters.SearchFilter]
    search_fields = ['nickname']
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PlayerCreateSerializer
        return PlayerListSerializer

    def get_queryset(self):
        qs = Player.objects.all()
        country = self.request.query_params.get('country')
        min_rating = self.request.query_params.get('min_rating')
        search = self.request.query_params.get('search')
        if country:
            qs = qs.filter(country__iexact=country)
        if min_rating:
            try:
                qs = qs.filter(rating__gte=int(min_rating))
            except ValueError:
                pass
        # annotate stats
        qs = qs.annotate(
            total_games=Count('scores'),
            wins=Count('scores', filter=Q(scores__result='win')),
            draws=Count('scores', filter=Q(scores__result='draw')),
            losses=Count('scores', filter=Q(scores__result='loss')),
        )
        return qs

class PlayerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Player.objects.all()
    serializer_class = PlayerListSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        total_games = instance.scores.count()
        if total_games > 0:
            return Response({"error": f"Cannot delete player with game history. Player has {total_games} recorded games."}, status=status.HTTP_400_BAD_REQUEST)
        return super().destroy(request, *args, **kwargs)
