from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import EducationalContent


def resource_list(request):
    resources = EducationalContent.objects.filter(is_published=True)
    
    category = request.GET.get('category')
    if category:
        resources = resources.filter(category=category)
    
    categories = EducationalContent.objects.filter(is_published=True).values_list('category', flat=True).distinct()
    
    paginator = Paginator(resources, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'resources': page_obj,
        'categories': categories,
        'current_category': category,
    }
    return render(request, 'resources/list.html', context)


def resource_detail(request, slug):
    resource = get_object_or_404(EducationalContent, slug=slug, is_published=True)
    resource.views += 1
    resource.save()
    
    # Get related resources (same category)
    related = EducationalContent.objects.filter(
        category=resource.category,
        is_published=True
    ).exclude(id=resource.id)[:3]
    
    context = {
        'resource': resource,
        'related': related,
    }
    return render(request, 'resources/detail.html', context)


def search_resources(request):
    query = request.GET.get('q', '')
    resources = EducationalContent.objects.filter(is_published=True)
    
    if query:
        resources = resources.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__icontains=query)
        )
    
    paginator = Paginator(resources, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'resources': page_obj,
        'query': query,
    }
    return render(request, 'resources/search.html', context)