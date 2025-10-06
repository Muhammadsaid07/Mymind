from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# ------------------------------
# Category
# ------------------------------
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

# ------------------------------
# Tag
# ------------------------------
class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)  # limit to 15 chars

    def __str__(self):
        return self.name

# ------------------------------
# Post
# ------------------------------
class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)  # DB allows long titles
    content = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.ManyToManyField(Tag, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    upvotes = models.IntegerField(default=0)
    downvotes = models.IntegerField(default=0)

    def __str__(self):
        return self.title

    def like_percentage(self):
        upvotes = self.postvote_set.filter(vote_type=PostVote.UPVOTE).count()
        downvotes = self.postvote_set.filter(vote_type=PostVote.DOWNVOTE).count()
        total = upvotes + downvotes
        if total == 0:
            return 0
        return int((upvotes / total) * 100)

# ------------------------------
# PostVote
# ------------------------------
class PostVote(models.Model):
    UPVOTE = 'upvote'
    DOWNVOTE = 'downvote'
    VOTE_CHOICES = [
        (UPVOTE, 'Upvote'),
        (DOWNVOTE, 'Downvote'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=10, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f'{self.user.username} {self.vote_type}d {self.post.title}'

# ------------------------------
# Comment
# ------------------------------
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Comment by {self.author.username} on {self.post.title}'

# ------------------------------
# Profile
# ------------------------------
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, null=True)
    avatar = models.ImageField(
        upload_to="avatars/",
        default="avatars/default-avatar.png",
        blank=True,
        null=True
    )

    def __str__(self):
        return self.user.username

# ------------------------------
# Signals
# ------------------------------
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        instance.profile.save()
