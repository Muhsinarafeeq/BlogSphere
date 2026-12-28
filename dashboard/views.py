
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from blogs.models import BlogPost


@staff_member_required
def admin_dashboard(request):

    blogs = BlogPost.objects.all().order_by('-created_at')

    return render(request, 'admin/dashboard.html', {
        'blogs': blogs
    })


@staff_member_required
def approve_blog(request, blog_id):

    if request.method == 'POST':
        blog = get_object_or_404(BlogPost, id=blog_id)

        blog.status = 'approved'
        blog.rejection_reason = ''
        blog.save()

        messages.success(request, 'Blog approved successfully!')

    return redirect('admin_dashboard')


@staff_member_required
def reject_blog(request, blog_id):

    if request.method == 'POST':
        blog = get_object_or_404(BlogPost, id=blog_id)

        reason = request.POST.get('reason', '').strip()

        if reason:
            blog.status = 'rejected'
            blog.rejection_reason = reason
            blog.save()

            messages.success(request, 'Blog rejected successfully!')
        else:
            messages.error(request, 'Please enter a rejection reason.')

    return redirect('admin_dashboard')


@staff_member_required
def delete_blog(request, blog_id):

    if request.method == 'POST':
        blog = get_object_or_404(BlogPost, id=blog_id)
        blog.delete()

        messages.success(request, 'Blog deleted successfully!')

    return redirect('admin_dashboard')
