from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.shortcuts import redirect
from .models import User
from .models import Listing
 
from django.shortcuts import render, get_object_or_404, redirect
from .models import Listing, Bid, Comment
from django.contrib.auth.decorators import login_required

def listing_view(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    comments = Comment.objects.filter(listing=listing).order_by('-timestamp')
    bids = Bid.objects.filter(listing=listing)
    highest_bid = bids.order_by('-amount').first()
    is_watching = False
    winner = None

    if request.user.is_authenticated:
        is_watching = request.user in listing.watchlist.all()

        if not listing.active and highest_bid and highest_bid.user == request.user:
            winner = request.user

    return render(request, "auctions/listing.html", {
        "listing": listing,
        "comments": comments,
        "highest_bid": highest_bid,
        "is_watching": is_watching,
        "winner": winner,
        "bid_error": request.GET.get("error", "")
    })



from django.shortcuts import render
from .models import Listing

def index(request):
    listings = Listing.objects.filter(status="OPEN")
    return render(request, "auctions/index.html", {
        "listings": listings
    })


@login_required
def create_listing(request):
    if request.method == "POST":
        title = request.POST["title"]
        description = request.POST["description"]
        starting_bid = request.POST["starting_bid"]
        image_url = request.POST.get("image_url") or None
        category = request.POST.get("category") or None
        status = request.POST.get("status") or "OPEN"

        listing = Listing(
            title=title,
            description=description,
            starting_bid=starting_bid,
            image_url=image_url,
            category=category,
            status=status,
            owner=request.user,
           
        )
        listing.save()
        return redirect("index")
    return render(request, "auctions/create_listing.html")




def login_view(request):
    if request.method == "POST":

      
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
from django.shortcuts import render, redirect, get_object_or_404

from .models import Listing, Bid
from decimal import Decimal
@login_required
def place_bid(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        bid_amount = float(request.POST.get("bid"))
        current_highest = listing.bids.order_by("-amount").first()

        # Determine the minimum valid bid
        min_valid_bid = listing.starting_bid if not current_highest else current_highest.amount + Decimal('0.01')

        if bid_amount >= min_valid_bid:
            # Save the new bid
            Bid.objects.create(user=request.user, listing=listing, amount=bid_amount)
        else:
            # Redirect with error message
            return redirect(f"/listing/{listing_id}?error=Bid must be at least ${min_valid_bid:.2f}")

    return redirect("listing", listing_id=listing.id)
@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    if request.user != listing.owner:
        return redirect("listing", listing_id=listing.id)

    if request.method == "POST":
        listing.active = False
        listing.save()
    return redirect("listing", listing_id=listing.id)
from django.shortcuts import get_object_or_404, redirect
from .models import Listing
from django.contrib.auth.decorators import login_required

@login_required
def toggle_watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.user in listing.watchlist.all():
        listing.watchlist.remove(request.user)
    else:
        listing.watchlist.add(request.user)

    return redirect("listing", listing_id=listing.id)

@login_required
def watchlist(request):
    listings = request.user.watchlisted_listings.all()
    
    return render(request, "auctions/watchlist.html", {
        "listings": listings,
        
    })
    
    
from django.shortcuts import render, redirect, get_object_or_404
from .models import Listing, Comment
from django.contrib.auth.decorators import login_required

@login_required
def add_comment(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        content = request.POST.get("comment")
        if content:
            Comment.objects.create(user=request.user, listing=listing, content=content)
    return redirect("listing", listing_id=listing.id)

def categories(request):
    categories = Listing.CATEGORY_CHOICES
    return render(request, "auctions/categories.html", {
        "categories": categories
    })

def category_listings(request, category_name):
    listings = Listing.objects.filter(category=category_name)
    return render(request, "auctions/category_listings.html", {
        "listings": listings,
        "category": dict(Listing.CATEGORY_CHOICES).get(category_name, category_name)
    })

from django.shortcuts import render
from .models import Listing
@login_required
def home(request):
    if request.user.is_authenticated:
        watchlist_count = Listing.objects.filter(watchlist=request.user).count()
    else:
        watchlist_count = 0

    return render(request, 'layout.html', {
        'watchlist_count': watchlist_count
    })



    

       