from rest_framework import viewsets

from .models import Patient
from .serializers import PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    """CRUD API for patient records.

    Permission is IsAuthenticatedOrReadOnly (set globally in REST_FRAMEWORK):
    anyone may read, only authenticated users may write. Auth is session-based
    today and SSO-ready (see config/api_auth.py).
    """

    serializer_class = PatientSerializer

    def get_queryset(self):
        qs = Patient.objects.all()
        # Soft-deleted rows (migrated from FoxPro with was_deleted=True) are
        # hidden by default; pass ?include_deleted=1 to include them. This is
        # a product default worth confirming with the department.
        if self.request.query_params.get("include_deleted") not in ("1", "true", "yes"):
            qs = qs.filter(was_deleted=False)
        return qs
