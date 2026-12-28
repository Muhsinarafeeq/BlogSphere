
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import (
    BlogPost,
    Category,
    BlogLike,
    BlogBookmark,
    Comment,
    Notification
)

from django.db.models import Q, F
from .image_utils import normalize_cover_image
from django.views.decorators.http import require_POST

def home_view(request):

    # Get all approved blogs
    blogs = BlogPost.objects.filter(
        status='approved'
    ).order_by('-created_at')

    # Get all categories
    categories = Category.objects.all()

    # Search functionality
    query = request.GET.get('q', '').strip()

    if query:
        blogs = blogs.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(author__username__icontains=query)
        )

    # Category filter
    category_id = request.GET.get('category', '')

    if category_id.isdigit():
        blogs = blogs.filter(category_id=category_id)

    # Trending blogs
    trending_blogs = BlogPost.objects.filter(
        status='approved'
    ).order_by(
        '-views_count', '-created_at'
    )[:3]

    return render(
        request,
        'blogs/home.html',
        {
            'blogs': blogs,
            'categories': categories,
            'query': query,
            'selected_category': category_id,
            'trending_blogs': trending_blogs,
        }
    )

@login_required
def dashboard_view(request):
    blogs = BlogPost.objects.filter(
        author=request.user
    ).order_by('-created_at')

    return render(request, 'user/dashboard.html', {
        'blogs': blogs
    })



@login_required
def create_blog_view(request):
    if request.method == 'POST':

        title = request.POST.get('title')
        content = request.POST.get('content')
        category_id = request.POST.get('category')
        image = request.FILES.get('image')

        if image:
            image = normalize_cover_image(image)
            if image is None:
                messages.error(request, 'Please upload a valid image file.')
                categories = Category.objects.all()
                return render(request, 'blogs/create_blog.html', {'categories': categories})

        if not title or not content:
            messages.error(request, 'Please fill in all required fields.')

        else:
            category = None

            if category_id:
                category = get_object_or_404(
                    Category, id=category_id
                )

            BlogPost.objects.create(
                author=request.user,
                title=title,
                content=content,
                category=category,
                image=image
            )

            messages.success(
                request,
                'Your blog has been submitted for admin approval!'
            )

            return redirect('dashboard')

    categories = Category.objects.all()

    return render(
        request,
        'blogs/create_blog.html',
        {'categories': categories}
    )




@login_required
def edit_blog_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        author=request.user
    )

    if request.method == 'POST':

        blog.title = request.POST.get('title')
        blog.content = request.POST.get('content')

        category_id = request.POST.get('category')

        if category_id:
            blog.category = get_object_or_404(
                Category,
                id=category_id
            )
        else:
            blog.category = None

        new_image = request.FILES.get('image')

        if new_image:
            new_image = normalize_cover_image(new_image)
            if new_image is None:
                messages.error(request, 'Please upload a valid image file.')
                categories = Category.objects.all()
                return render(request, 'blogs/edit_blog.html', {
                    'blog': blog,
                    'categories': categories,
                })
            blog.image = new_image

        # Updated blogs need admin approval again
        blog.status = 'pending'
        blog.rejection_reason = ''

        blog.save()

        messages.success(
            request,
            'Blog updated and sent for admin approval!'
        )

        return redirect('dashboard')

    categories = Category.objects.all()

    return render(
        request,
        'blogs/edit_blog.html',
        {
            'blog': blog,
            'categories': categories
        }
    )


@login_required
def delete_blog_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        author=request.user
    )

    if request.method == 'POST':
        blog.delete()

        messages.success(
            request,
            'Your blog has been deleted successfully!'
        )

    return redirect('dashboard')


def blog_detail_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        status='approved'
    )

    BlogPost.objects.filter(id=blog.id).update(
        views_count=F('views_count') + 1
    )

    blog.refresh_from_db()

    comments = Comment.objects.filter(
        blog=blog
    ).select_related('user').order_by('created_at')

    return render(
        request,
        'blogs/blog_detail.html',
        {
            'blog': blog,
            'comments': comments,
        }
    )


    blog.refresh_from_db()

    return render(
        request,
        'blogs/blog_detail.html',
        {'blog': blog}
    )
@login_required
@require_POST
def toggle_like_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        status='approved'
    )

    like, created = BlogLike.objects.get_or_create(
        user=request.user,
        blog=blog
    )

    if not created:
        like.delete()
        liked = False
    else:
        liked = True

    total_likes = BlogLike.objects.filter(
        blog=blog
    ).count()

    messages.success(
    request,
    "You liked this blog!" if liked else "You removed your like."
)

    return redirect('blog_detail', blog_id=blog.id)


@login_required
@require_POST
def toggle_like_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        status='approved'
    )

    like, created = BlogLike.objects.get_or_create(
        user=request.user,
        blog=blog
    )

    if not created:
        like.delete()
        messages.success(request, "You removed your like.")

    else:
        messages.success(request, "You liked this blog!")

        # Create notification for the blog author
        if blog.author != request.user:
            Notification.objects.create(
                recipient=blog.author,
                sender=request.user,
                blog=blog,
                notification_type='like',
                message=f"{request.user.username} liked your blog '{blog.title}'."
            )

    return redirect('blog_detail', blog_id=blog.id)


@login_required
def my_bookmarks_view(request):

    bookmarks = BlogBookmark.objects.filter(
        user=request.user,
        blog__status='approved'
    ).select_related('blog', 'blog__author').order_by('-created_at')

    return render(
        request,
        'blogs/my_bookmarks.html',
        {'bookmarks': bookmarks}
    )


@login_required
@require_POST
def add_comment_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        status='approved'
    )

    content = request.POST.get('content', '').strip()

    if content:

        Comment.objects.create(
            user=request.user,
            blog=blog,
            content=content
        )

        # Create notification for the blog author
        if blog.author != request.user:

            Notification.objects.create(
                recipient=blog.author,
                sender=request.user,
                blog=blog,
                notification_type='comment',
                message=f"{request.user.username} commented on your blog '{blog.title}'."
            )

        messages.success(
            request,
            "Your comment was added successfully!"
        )

    else:
        messages.error(
            request,
            "Comment cannot be empty."
        )

    return redirect('blog_detail', blog_id=blog.id)

@login_required
@require_POST
def delete_comment_view(request, comment_id):

    comment = get_object_or_404(
        Comment,
        id=comment_id
    )

    blog_id = comment.blog.id

    if comment.user == request.user or request.user.is_staff:

        comment.delete()

        messages.success(
            request,
            "Comment deleted successfully!"
        )

    else:
        messages.error(
            request,
            "You are not allowed to delete this comment."
        )

    return redirect('blog_detail', blog_id=blog_id)
def author_profile_view(request, username):

    from django.contrib.auth.models import User

    author = get_object_or_404(
        User,
        username=username
    )

    blogs = BlogPost.objects.filter(
        author=author,
        status='approved'
    ).order_by('-created_at')

    return render(
        request,
        'blogs/author_profile.html',
        {
            'author': author,
            'blogs': blogs,
        }
    )

@login_required
def notification_list_view(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'sender',
        'blog'
    ).order_by('-created_at')

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        'blogs/notifications.html',
        {
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )

@login_required
@require_POST
def toggle_bookmark_view(request, blog_id):

    blog = get_object_or_404(
        BlogPost,
        id=blog_id,
        status='approved'
    )

    bookmark, created = BlogBookmark.objects.get_or_create(
        user=request.user,
        blog=blog
    )

    if not created:
        bookmark.delete()
        messages.success(
            request,
            "Blog removed from your bookmarks."
        )
    else:
        messages.success(
            request,
            "Blog added to your bookmarks."
        )

    return redirect('blog_detail', blog_id=blog.id)
