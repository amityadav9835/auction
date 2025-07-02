# your_app/context_processors.py

def watchlist_count(request):
    if request.user.is_authenticated:
        return {
            'watchlist_count': request.user.watchlisted_listings.count()
        }
    return {
        'watchlist_count': 0
    }
