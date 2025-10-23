from django.contrib import admin
from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from import_export.widgets import ForeignKeyWidget
from .models import Anime, Character, GameTemplate


# ============================================================================
# IMPORT/EXPORT RESOURCES
# ============================================================================

class AnimeResource(resources.ModelResource):
    """
    Resource for importing/exporting Anime
    CSV Format: name, image (optional - leave empty for file uploads)
    Only 'name' is required
    Note: Image uploads should be done through the admin interface
    """
    class Meta:
        model = Anime
        fields = ('id', 'name', 'created_at', 'updated_at')
        export_order = ('id', 'name', 'created_at', 'updated_at')
        import_id_fields = ('name',)  # Use name as unique identifier for updates
        skip_unchanged = True
        report_skipped = True
        exclude = ('image',)  # Exclude image from CSV import (use admin for uploads)

    def before_import_row(self, row, **kwargs):
        """
        Clean and validate row data before import
        """
        # Ensure name is provided
        if not row.get('name') or not row.get('name').strip():
            raise ValueError("Name is required for all anime")

        # Strip whitespace from name
        row['name'] = row['name'].strip()


class CharacterResource(resources.ModelResource):
    """
    Resource for importing/exporting Characters
    CSV Format: name, anime, anime_power_scale, character_power, specialties
    Only 'name' is required
    'anime' can match by name (exact string) or be blank
    'specialties' should be comma-separated values, e.g., "CAPTAIN,TANK"
    Note: Image uploads should be done through the admin interface
    """
    anime = fields.Field(
        column_name='anime',
        attribute='anime',
        widget=ForeignKeyWidget(Anime, 'name')
    )

    specialties = fields.Field(
        column_name='specialties',
        attribute='specialties'
    )

    class Meta:
        model = Character
        fields = (
            'id', 'name', 'anime',
            'anime_power_scale', 'character_power', 'specialties',
            'created_at', 'updated_at'
        )
        export_order = (
            'id', 'name', 'anime',
            'anime_power_scale', 'character_power', 'specialties',
            'created_at', 'updated_at'
        )
        import_id_fields = ('name',)
        skip_unchanged = True
        report_skipped = True
        exclude = ('image',)  # Exclude image from CSV import (use admin for uploads)

    def dehydrate_specialties(self, character):
        """Export specialties as comma-separated string"""
        if character.specialties:
            return ','.join(character.specialties)
        return ''

    def before_import_row(self, row, **kwargs):
        """
        Clean and validate row data before import
        """
        # Ensure name is provided
        if not row.get('name') or not row.get('name').strip():
            raise ValueError("Name is required for all characters")

        # Strip whitespace from name
        row['name'] = row['name'].strip()

        # Handle empty anime (nullable)
        if not row.get('anime') or not row.get('anime').strip():
            row['anime'] = None

        # Handle empty numeric fields - treat as None/null
        for field in ['anime_power_scale', 'character_power']:
            if not row.get(field) or str(row.get(field)).strip() == '':
                row[field] = None
            else:
                try:
                    row[field] = float(row[field])
                except (ValueError, TypeError):
                    raise ValueError(f"Invalid {field}: {row.get(field)}")

        # Validate character_power range (1.00-100.00)
        if row.get('character_power') is not None:
            cp = float(row['character_power'])
            if cp < 1.00 or cp > 100.00:
                raise ValueError(f"character_power must be between 1.00 and 100.00, got {cp}")

        # Handle specialties - convert comma-separated string to array
        specialties_str = row.get('specialties', '').strip()
        if specialties_str:
            # Split by comma and clean each value
            specialties_list = [s.strip() for s in specialties_str.split(',') if s.strip()]
            row['specialties'] = specialties_list
        else:
            row['specialties'] = []


# ============================================================================
# MODEL ADMINS
# ============================================================================

@admin.register(Anime)
class AnimeAdmin(ImportExportModelAdmin):
    """
    Admin for Anime model with CSV import/export
    """
    resource_class = AnimeResource

    list_display = ('id', 'name', 'image_preview', 'character_count', 'created_at')
    list_display_links = ('id', 'name')
    search_fields = ('name',)  # Required for autocomplete
    list_filter = ('created_at', 'updated_at')
    ordering = ('name',)

    readonly_fields = ('created_at', 'updated_at')

    fields = ('name', 'image')

    def character_count(self, obj):
        """Display the number of characters for this anime"""
        return obj.characters.count()
    character_count.short_description = 'Characters'

    def image_preview(self, obj):
        """Show small image preview in list view"""
        if obj.image:
            return f'✓'
        return '✗'
    image_preview.short_description = 'Image'


@admin.register(Character)
class CharacterAdmin(ImportExportModelAdmin):
    """
    Admin for Character model with CSV import/export
    """
    resource_class = CharacterResource

    list_display = (
        'id', 'name', 'anime', 'anime_power_scale',
        'character_power', 'specialties_display', 'created_at'
    )
    list_display_links = ('id', 'name')
    search_fields = ('name', 'anime__name')
    list_filter = ('anime', 'created_at', 'updated_at')
    ordering = ('name',)

    readonly_fields = ('created_at', 'updated_at')

    fields = ('name', 'anime', 'image', 'anime_power_scale', 'character_power', 'specialties')

    autocomplete_fields = ['anime']

    def specialties_display(self, obj):
        """Display specialties as comma-separated string"""
        if obj.specialties:
            return ', '.join(obj.specialties)
        return '-'
    specialties_display.short_description = 'Specialties'


@admin.register(GameTemplate)
class GameTemplateAdmin(admin.ModelAdmin):
    """
    Admin for GameTemplate model
    """
    list_display = (
        'id', 'name', 'is_published', 'role_count',
        'specialty_match_multiplier', 'created_at'
    )
    list_display_links = ('id', 'name')
    list_filter = ('is_published', 'created_at', 'updated_at')
    search_fields = ('name',)
    ordering = ('-is_published', 'name')

    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'is_published')
        }),
        ('Game Configuration', {
            'fields': ('roles_json', 'specialty_match_multiplier'),
            'description': 'Roles should be a JSON array like: ["CAPTAIN","VICE CAPTAIN","TANK","HEALER","SUPPORT","SUPPORT"]'
        }),
        ('Rating Bands (Optional)', {
            'fields': ('rating_bands_json',),
            'description': 'Leave empty to auto-populate with default S/A/B/C/D rating bands. Defaults: S=90th, A=70th, B=40th, C=10th, D=0th percentile.',
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def role_count(self, obj):
        """Display the number of roles in this template"""
        return len(obj.roles_json) if obj.roles_json else 0
    role_count.short_description = 'Roles'
