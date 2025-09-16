from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from vision.models import Vision

def vision_list(request):
    visions = Vision.objects.all()
    return render(request, 'visions/list.html', {'visions': visions})

def vision_detail(request, pk):
    vision = get_object_or_404(Vision, pk=pk)
    return render(request, 'visions/detail.html', {'vision': vision})


def vision_add(request):
    visions = Vision.objects.all()  # Get all visions for parent dropdown

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        parent_id = request.POST.get('parent')

        if not title or not description:
            messages.error(request, 'Title and description are required')
            return render(request, 'visions/add.html', {'visions': visions})

        try:
            parent = None
            if parent_id:
                parent = Vision.objects.get(id=parent_id)

            Vision.objects.create(title=title, description=description, parent=parent)
            messages.success(request, 'Vision created successfully!')
            return redirect('vision_list')
        except Vision.DoesNotExist:
            messages.error(request, 'Selected parent vision does not exist')
        except:
            messages.error(request, 'A vision with this title already exists')

    return render(request, 'visions/add.html', {'visions': visions})


def vision_edit(request, pk):
    vision = get_object_or_404(Vision, pk=pk)
    visions = Vision.objects.exclude(id=vision.id)  # Exclude current vision

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        parent_id = request.POST.get('parent')

        if not title or not description:
            messages.error(request, 'Title and description are required')
            return render(request, 'visions/edit.html', {'vision': vision, 'visions': visions})

        try:
            parent = None
            if parent_id:
                parent = Vision.objects.get(id=parent_id)
                # Prevent circular references
                if parent == vision:
                    messages.error(request, 'A vision cannot be its own parent')
                    return render(request, 'visions/edit.html', {'vision': vision, 'visions': visions})

            vision.title = title
            vision.description = description
            vision.parent = parent
            vision.save()

            messages.success(request, 'Vision updated successfully!')
            return redirect('vision_list')
        except Vision.DoesNotExist:
            messages.error(request, 'Selected parent vision does not exist')
        except:
            messages.error(request, 'A vision with this title already exists')

    return render(request, 'visions/edit.html', {'vision': vision, 'visions': visions})


def vision_delete(request, pk):
    vision = get_object_or_404(Vision, pk=pk)
    vision_title = vision.title
    vision.delete()
    messages.success(request, f'Vision "{vision_title}" deleted successfully!')
    return redirect('vision_list')


def vision_chart(request, pk):
    vision = get_object_or_404(Vision, pk=pk)

    # Build the tree structure for mermaid
    tree_data = build_drop_tree(vision)

    # Calculate statistics
    total_drops = vision.drops.count()
    root_drops = vision.drops.filter(parent__isnull=True).count()
    nested_drops = vision.drops.filter(parent__isnull=False).count()

    context = {
        'vision': vision,
        'tree_data': tree_data,
        'mermaid_code': generate_mermaid_code(tree_data),
        'total_drops': total_drops,
        'root_drops': root_drops,
        'nested_drops': nested_drops,
    }

    return render(request, 'visions/chart.html', context)


def build_drop_tree(vision):
    """Build a hierarchical tree structure of drops with all information"""

    def build_tree(drop):
        # Create relation text if exists
        relation_text = ""
        if drop.relation_with_parent:
            relation_text = f"\\nRelation: {drop.relation_with_parent}"

        node = {
            'id': f"drop_{drop.id}",
            'title': drop.title,
            'description': drop.description,
            'relation_with_parent': drop.relation_with_parent,
            'created_at': drop.created_at.strftime("%Y-%m-%d"),
            'updated_at': drop.updated_at.strftime("%Y-%m-%d"),
            'has_children': drop.children.exists(),
            'children_count': drop.children.count(),
            'children': [],
            'relation_text': relation_text
        }

        # Recursively add children
        for child in drop.children.all().order_by('title'):
            node['children'].append(build_tree(child))

        return node

    # Get root drops (drops with no parent) ordered by title
    root_drops = vision.drops.filter(parent__isnull=True).order_by('title')

    tree = {
        'vision': {
            'id': f"vision_{vision.id}",
            'title': vision.title,
            'description': vision.description,
            'created_at': vision.created_at.strftime("%Y-%m-%d"),
            'drops_count': vision.drops.count(),
            'children': []
        }
    }

    for drop in root_drops:
        tree['vision']['children'].append(build_tree(drop))

    return tree


def generate_mermaid_code(tree_data):
    """Generate mermaid.js code from tree data with enhanced information"""
    lines = ["graph TD"]
    lines.append("    classDef vision fill:#1E40AF,color:white,stroke-width:2px")
    lines.append("    classDef drop fill:#EFF6FF,stroke:#3B82F6,stroke-width:2px")
    lines.append("    classDef relation fill:#FEF3C7,stroke:#F59E0B,stroke-width:2px")

    def add_node(node, parent_id=None):
        node_id = node['id']

        if 'vision' in node_id:
            # Vision node
            label = f"VISION\\n{node['title']}\\nDrops: {node['drops_count']}\\nCreated: {node['created_at']}"
            lines.append(f"    {node_id}[{label}]")
            lines.append(f"    class {node_id} vision")
        else:
            # Drop node - show title, creation date, and relation if exists
            label = f"{node['title']}\\nCreated: {node['created_at']}"
            if node['relation_with_parent']:
                label += f"\\nRelation: {node['relation_with_parent']}"
            if node['has_children']:
                label += f"\\nChildren: {node['children_count']}"

            lines.append(f"    {node_id}[{label}]")
            lines.append(f"    class {node_id} drop")

        # Add relation label if this node has a specific relation
        if node.get('relation_with_parent') and parent_id:
            relation_id = f"relation_{node_id}_{parent_id}"
            lines.append(f"    {relation_id}[{node['relation_with_parent']}]")
            lines.append(f"    class {relation_id} relation")
            lines.append(f"    {parent_id} --> {relation_id}")
            lines.append(f"    {relation_id} --> {node_id}")
        elif parent_id:
            # Standard connection without relation label
            lines.append(f"    {parent_id} --> {node_id}")

        for child in node['children']:
            add_node(child, node_id)

    # Start with the vision node
    add_node(tree_data['vision'])

    return "\n".join(lines)
