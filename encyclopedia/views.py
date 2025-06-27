from django.shortcuts import render,redirect
import random
from markdown2 import Markdown
from . import util

markdowner = Markdown()  # Move it to the top

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })
def random_page(request):
    entries = util.list_entries()  # Get all available entries
    if not entries:
        return redirect("index")  # Redirect to index if no entries exist

    random_title = random.choice(entries)  # Select a random entry
    return redirect("entry_page", title=random_title) 
def edit_page(request, title):
    if request.method == "POST":
        content = request.POST.get("content").strip()
        util.save_entry(title, content)  # Save updated entry
        return redirect("entry_page", title=title)  # Redirect to entry page

    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {"message": "Page not found."})

    return render(request, "encyclopedia/edit_page.html", {
        "title": title,
        "content": content
    })
def new_page(request):
    if request.method == "POST":
        title = request.POST.get("title").strip()
        content = request.POST.get("content").strip()

        if util.get_entry(title):
            return render(request, "encyclopedia/new_page.html", {
                "error": "An entry with this title already exists."
            })

        util.save_entry(title, content)  # Save the entry
        return redirect("entry_page", title=title)  # Redirect to the new entry

    return render(request, "encyclopedia/new_page.html")

def search(request):
    query = request.GET.get("q", "").strip()
    if not query:
        return redirect("index")  # Redirect to home if empty search

    entries = util.list_entries()  # Get all encyclopedia entries
    exact_match = next((entry for entry in entries if entry.lower() == query.lower()), None)

    if exact_match:
        return redirect("entry_page", title=exact_match)  # Redirect to exact entry

    # If no exact match, find partial matches
    matches = [entry for entry in entries if query.lower() in entry.lower()]

    return render(request, "encyclopedia/search_results.html", {
        "query": query,
        "matches": matches
    })

def entry_page(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {"message": "Page not found."})
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": markdowner.convert(content)  # Convert Markdown to HTML
    })
