from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Post, Category, Tag, Comment, Profile, PostVote
from .forms import SignUpForm, ProfileForm
from django.http import HttpResponseForbidden
from .forms import SignUpForm, ProfileForm, UserForm


# ------------------------------
# Home view with search
# ------------------------------
def home(request):
    query = request.GET.get("q")  # Get search term

    posts = (
        Post.objects.all()
        .select_related("author", "author__profile")
        .prefetch_related("tags")
        .order_by("-created_at")
    )

    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__name__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

    paginator = Paginator(posts, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "core/home.html", {
        "page_obj": page_obj,
        "query": query,
    })

# ------------------------------
# Sign up
# ------------------------------
def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'core/signup.html', {'form': form})

# ------------------------------
# Login / logout
# ------------------------------
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'core/login.html', {'error': 'Invalid username or password'})
    return render(request, 'core/login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

# ------------------------------
# Edit profile
# ------------------------------
@login_required
def edit_profile(request):
    if request.method == "POST":
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect("home")
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)

    return render(request, "core/edit_profile.html", {
    "user_form": user_form,
    "profile_form": profile_form,
})


# ------------------------------
# Post list with search
# ------------------------------
def post_list(request):
    query = request.GET.get('q', '')
    selected_category_id = request.GET.get('category')
    selected_tag_id = request.GET.get('tag')

    posts = Post.objects.all()

    # Search
    if query:
        posts = posts.filter(title__icontains=query) | posts.filter(content__icontains=query)

    # Filter by category
    if selected_category_id:
        posts = posts.filter(category_id=selected_category_id)

    # Filter by tag
    if selected_tag_id:
        posts = posts.filter(tags__id=selected_tag_id)

    paginator = Paginator(posts.order_by('-created_at'), 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()
    tags = Tag.objects.all()

    return render(request, 'core/post_list.html', {
        'page_obj': page_obj,
        'query': query,
        'categories': categories,
        'tags': tags,
        'selected_category_id': int(selected_category_id) if selected_category_id else None,
        'selected_tag_id': int(selected_tag_id) if selected_tag_id else None,
    })


# ------------------------------
# Post detail
# ------------------------------
def post_detail(request, pk):
    post = get_object_or_404(
        Post.objects.select_related("author", "author__profile"), pk=pk
    )
    comments = post.comments.all().order_by("-created_at")
    return render(request, "core/post_detail.html", {"post": post, "comments": comments})

# ------------------------------
# Create post
# ------------------------------
@login_required
def post_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        category_id = request.POST.get('category')
        category = Category.objects.get(pk=category_id) if category_id else None

        post = Post.objects.create(author=request.user, title=title, content=content, category=category)

        tags_input = request.POST.get('tags')
        if tags_input:
            tags_list = [t.strip() for t in tags_input.split(',') if t.strip()]
            for tag_name in tags_list:
                tag, created = Tag.objects.get_or_create(name=tag_name)
                post.tags.add(tag)

        return redirect('post_detail', pk=post.pk)

    categories = Category.objects.all()
    return render(request, 'core/post_create.html', {'categories': categories})

# ------------------------------
# Add comment
# ------------------------------
@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        content = request.POST.get('content')
        Comment.objects.create(post=post, author=request.user, content=content)
    return redirect('post_detail', pk=pk)

# ------------------------------
# Filter by category / tag
# ------------------------------
def category_posts(request, pk):
    category = get_object_or_404(Category, pk=pk)
    posts = Post.objects.filter(category=category).order_by('-created_at')
    return render(request, 'core/post_list.html', {'posts': posts, 'selected_category': category})

def tag_posts(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    posts = Post.objects.filter(tags=tag).order_by('-created_at')
    return render(request, 'core/post_list.html', {'posts': posts, 'selected_tag': tag})

# ------------------------------
# Upvote / Downvote
# ------------------------------
@login_required
def upvote_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    vote, created = PostVote.objects.get_or_create(user=request.user, post=post)
    if created or vote.vote_type != PostVote.UPVOTE:
        if vote.vote_type == PostVote.DOWNVOTE:
            post.downvotes = max(0, post.downvotes - 1)
        vote.vote_type = PostVote.UPVOTE
        vote.save()
        post.upvotes += 1
        post.save()
    return redirect('post_detail', pk=pk)

@login_required
def downvote_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    vote, created = PostVote.objects.get_or_create(user=request.user, post=post)
    if created or vote.vote_type != PostVote.DOWNVOTE:
        if vote.vote_type == PostVote.UPVOTE:
            post.upvotes = max(0, post.upvotes - 1)
        vote.vote_type = PostVote.DOWNVOTE
        vote.save()
        post.downvotes += 1
        post.save()
    return redirect('post_detail', pk=pk)

# ------------------------------
# Profile detail
# ------------------------------
def profile_detail(request, username):
    user_obj = get_object_or_404(User, username=username)
    profile = getattr(user_obj, 'profile', None)
    posts = Post.objects.filter(author=user_obj).order_by('-created_at')[:10]
    total_posts = Post.objects.filter(author=user_obj).count()
    total_upvotes = sum(p.upvotes for p in posts)
    return render(request, 'core/profile_detail.html', {
        'profile': profile,
        'user_obj': user_obj,
        'posts': posts,
        'total_posts': total_posts,
        'total_upvotes': total_upvotes,
    })

def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, "core/profile.html", {"profile_user": user})
@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return HttpResponseForbidden("You are not allowed to delete this post.")
    
    if request.method == "POST":
        post.delete()
        return redirect('home')
    
    # Optional: show a confirmation page
    return render(request, 'core/post_confirm_delete.html', {'post': post})