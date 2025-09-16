from django.db import models

from vision.models import Vision


class Drop(models.Model):
    title = models.CharField(
        max_length=100,
        verbose_name="Title",
        help_text="Enter a title for this drop item"
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Parent Drop",
        help_text="Select a parent drop (leave empty for root items)",
        related_name='children'
    )
    relation_with_parent = models.TextField(
        blank=True,
        null=True,
        verbose_name="Relation with Parent",
        help_text="Describe the relationship with the parent drop"
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="Description",
        help_text="Additional details about this drop"
    )
    vision = models.ForeignKey(Vision, on_delete=models.CASCADE, related_name='drops')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")

    class Meta:
        ordering = ['title']
        verbose_name = "Drop"
        verbose_name_plural = "Drops"

    def __str__(self):
        return self.title

    def is_root(self):
        """Check if this is a root node (has no parent)"""
        return self.parent is None

    def get_children(self):
        """Get all direct children of this drop"""
        return self.drop_set.all()

    def get_ancestors(self):
        """Get all ancestors in the hierarchy"""
        ancestors = []
        current = self.parent

        while current:
            ancestors.append(current)
            current = current.parent
        return ancestors
