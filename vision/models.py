from django.db import models

class Vision(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    parent = models.ForeignKey(
        'self',  # Reference to the same model
        on_delete=models.CASCADE,  # Required for ForeignKey
        blank=True,  # Make optional
        null=True,   # Make optional
        related_name='children'  # For reverse relationships
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']  # Optional: default ordering

    def __str__(self):
        return self.title

    # Optional utility methods for hierarchy
    def is_root(self):
        """Check if this vision has no parent"""
        return self.parent is None

    def get_children(self):
        """Get all direct children of this vision"""
        return self.children.all()

    def get_ancestors(self):
        """Get all ancestors in the hierarchy"""
        ancestors = []
        current = self.parent

        while current:
            ancestors.append(current)
            current = current.parent

        return ancestors
