from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = [
            "legacy_id",
            "lastname",
            "firstname",
            "dept",
            "visitdate",
            "balance",
            "active",
            "notes",
            "was_deleted",
        ]
        # was_deleted is migration provenance, not a user-editable field via
        # this API. (A future "soft delete" action would set it server-side.)
        read_only_fields = ["was_deleted"]
