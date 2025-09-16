from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class Master(models.Model):
    username = models.CharField(
        max_length=100,
        unique=True,  # Ensure usernames are unique
        verbose_name="Username"
    )
    password = models.CharField(
        max_length=128,  # Increased length for hashed passwords
        verbose_name="Password"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At"
    )

    class Meta:
        verbose_name = "Master"
        verbose_name_plural = "Masters"
        ordering = ['username']

    def __str__(self):
        return self.username

    def set_password(self, raw_password):
        """Hash password before saving"""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Verify password against hash"""
        return check_password(raw_password, self.password)

    def save(self, *args, **kwargs):
        """Override save to handle password hashing"""
        if not self.pk or 'password' in kwargs.get('update_fields', []):
            # Hash password if it's a new instance or password is being updated
            if hasattr(self, '_password'):
                self.set_password(self._password)
        super().save(*args, **kwargs)
