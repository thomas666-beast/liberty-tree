from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect

from drop.models import Drop
from vision.models import Vision


# Create your views here.

def drop_list(request, vision_id):
    vision = get_object_or_404(Vision, pk=vision_id)
    drops = vision.drops.all()
    return render(request, 'drops/list.html', {'vision': vision, 'drops': drops})


def drop_detail(request, pk):
    drop = get_object_or_404(Drop, pk=pk)
    return render(request, 'drops/detail.html', {'drop': drop})


def drop_add(request, vision_id):
    vision = get_object_or_404(Vision, pk=vision_id)
    existing_drops = Drop.objects.filter(vision=vision)

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        parent_id = request.POST.get('parent')
        relation_with_parent = request.POST.get('relation_with_parent', '')

        if not title or not description:
            messages.error(request, 'Title and description are required')
            return render(request, 'drops/add.html', {'vision': vision, 'existing_drops': existing_drops})

        try:
            parent = None

            if parent_id:
                parent = Drop.objects.get(id=parent_id)

            Drop.objects.create(
                title=title,
                description=description,
                vision=vision,
                parent=parent,
                relation_with_parent=relation_with_parent if parent else None
            )
            messages.success(request, 'Drop created successfully!')
            return redirect('drop_list', vision_id=vision_id)
        except Drop.DoesNotExist:
            messages.error(request, 'Selected parent drop does not exist')

    return render(request, 'drops/add.html', {'vision': vision, 'existing_drops': existing_drops})


def drop_edit(request, pk):
    drop = get_object_or_404(Drop, pk=pk)
    existing_drops = Drop.objects.filter(vision=drop.vision).exclude(id=drop.id)

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        parent_id = request.POST.get('parent')
        relation_with_parent = request.POST.get('relation_with_parent', '')

        if not title or not description:
            messages.error(request, 'Title and description are required')
            return render(request, 'drops/edit.html', {'drop': drop, 'existing_drops': existing_drops})

        try:
            parent = None
            if parent_id:
                parent = Drop.objects.get(id=parent_id)
                # Prevent circular references
                if parent == drop:
                    messages.error(request, 'A drop cannot be its own parent')
                    return render(request, 'drops/edit.html', {'drop': drop, 'existing_drops': existing_drops})

            drop.title = title
            drop.description = description
            drop.parent = parent
            # Only set relation if there's a parent
            drop.relation_with_parent = relation_with_parent if parent else None
            drop.save()

            messages.success(request, 'Drop updated successfully!')
            return redirect('drop_list', vision_id=drop.vision.id)
        except Drop.DoesNotExist:
            messages.error(request, 'Selected parent drop does not exist')

    return render(request, 'drops/edit.html', {'drop': drop, 'existing_drops': existing_drops})


def drop_delete(request, pk):
    drop = get_object_or_404(Drop, pk=pk)
    vision_id = drop.vision.id
    drop_title = drop.title
    drop.delete()
    messages.success(request, f'Drop "{drop_title}" deleted successfully!')
    return redirect('drop_list', vision_id=vision_id)
