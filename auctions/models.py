from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ValidationError



class Listing(models.Model):
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
        ('CANCELLED', 'Cancelled'),
    ]
    CATEGORY_CHOICES = [
        ("Electronics", "Electronics"),
        ("Fashion", "Fashion"),
        ("Books", "Books"),
        ("Toys", "Toys"),
        ("Home", "Home"),
        ("Other", "Other"),
    ]

    title = models.CharField(max_length=100)
    description = models.TextField()
    starting_bid = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(blank=True, null=True)
    category = models.CharField(max_length=64, choices=CATEGORY_CHOICES, default="other")
    created_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='OPEN')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_listings')
    watchlist = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='watchlisted_listings')
    winner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='won_listings')
    active = models.BooleanField(default=True)
    timestamp  = models.DateTimeField(default=timezone.now)




    def __str__(self):
        return f"{self.title} ({self.status})"

    def current_price(self):
        highest_bid = self.bids.order_by('-amount').first()
        return highest_bid.amount if highest_bid else self.starting_bid

    def highest_bidder(self):
        highest_bid = self.bids.order_by('-amount').first()
        return highest_bid.user if highest_bid else None

class Bid(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bids')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='bids')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    placed_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} bid {self.amount} on {self.listing.title}"

    def clean(self):
        # Ensure bid is higher than current price
        current = self.listing.current_price()
        if self.amount <= current:
            raise ValidationError(f"Bid must be higher than current price (${current})")

    def save(self, *args, **kwargs):         
        self.full_clean()  # Triggers the clean() method before saving
        super().save(*args, **kwargs)

class Comment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} on {self.listing.title}: {self.content[:30]}..."


class User(AbstractUser):
    pass
