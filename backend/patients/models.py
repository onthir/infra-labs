from django.db import models


class Patient(models.Model):
    """Maps the hand-built `patients` table migrated from FoxPro.

    managed = False: Django reads and writes rows but does NOT own the
    schema. makemigrations will not create/alter/drop this table, so the
    columns here must match the table built in Data Source/migrate.py.

    The columns mirror build_clean() in that script:
        legacy_id   INTEGER PRIMARY KEY      (no sequence -> see note below)
        lastname    VARCHAR(25)
        firstname   VARCHAR(25)
        dept        VARCHAR(25)
        visitdate   DATE        (nullable: empty FoxPro dates became NULL)
        balance     NUMERIC(10,2)
        active      BOOLEAN
        notes       TEXT
        was_deleted BOOLEAN     (migration provenance: FoxPro soft-deletes)
    """

    # The table has a plain INTEGER PRIMARY KEY with no auto-sequence, so new
    # rows must supply legacy_id explicitly (the serializer requires it on
    # create). Adding an identity/sequence is a schema change you'd make on
    # the table itself, since Django doesn't own it here.
    legacy_id = models.IntegerField(primary_key=True)
    lastname = models.CharField(max_length=25, blank=True)
    firstname = models.CharField(max_length=25, blank=True)
    dept = models.CharField(max_length=25, blank=True)
    visitdate = models.DateField(null=True, blank=True)
    balance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    active = models.BooleanField(null=True, blank=True)
    notes = models.TextField(blank=True)
    was_deleted = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = "patients"
        ordering = ["legacy_id"]

    def __str__(self):
        return f"{self.legacy_id} {self.lastname}, {self.firstname}"
