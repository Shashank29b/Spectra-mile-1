from django.db import models
from django.db.models import Q


class Inspection(models.Model):
    """One uploaded inspection image: the file lives in S3, this row holds its metadata."""

    title = models.CharField(max_length=200)
    notes = models.TextField(blank=True, default="")

    # WGS84 degrees. 6 decimal places is about 0.1 m, more than phone GPS accuracy.
    # Both are null when the photo had no usable GPS EXIF data.
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Where the image sits in the bucket, e.g. "uploads/3f2a….jpg". Unique: one record per object.
    s3_key = models.CharField(max_length=255, unique=True)
    content_type = models.CharField(max_length=100, default="image/jpeg")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]  # newest first; id breaks ties for stable pagination
        constraints = [
            # Database-level guards: even a buggy view or a manual SQL insert can't store bad coordinates.
            models.CheckConstraint(
                condition=Q(latitude__isnull=True) | Q(latitude__gte=-90, latitude__lte=90),
                name="inspection_latitude_range",
            ),
            models.CheckConstraint(
                condition=Q(longitude__isnull=True) | Q(longitude__gte=-180, longitude__lte=180),
                name="inspection_longitude_range",
            ),
            models.CheckConstraint(
                # Either both coordinates or neither: a point with only a latitude is meaningless.
                condition=Q(latitude__isnull=True, longitude__isnull=True)
                | Q(latitude__isnull=False, longitude__isnull=False),
                name="inspection_lat_lng_both_or_neither",
            ),
        ]

    def __str__(self):
        return self.title

    @property
    def has_location(self):
        return self.latitude is not None and self.longitude is not None
