from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Anime(models.Model):
    """
    Anime model - represents an anime series/show
    """
    name = models.CharField(max_length=255, unique=True)
    image = models.ImageField(upload_to='anime/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Anime'
        verbose_name_plural = 'Anime'
        ordering = ['name']

    def __str__(self):
        return self.name


class Character(models.Model):
    """
    Character model - represents a character from an anime
    """
    anime = models.ForeignKey(
        Anime,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='characters'
    )
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to='characters/', blank=True, null=True)
    anime_power_scale = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Anime Power Scale (APS) - multiplier based on anime strength'
    )
    character_power = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1.00),
            MaxValueValidator(100.00)
        ],
        help_text='Character Power (CP) - must be between 1.00 and 100.00'
    )
    specialties = models.JSONField(
        default=list,
        blank=True,
        help_text='Array of specialties, e.g., ["CAPTAIN", "TANK"]'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Character'
        verbose_name_plural = 'Characters'
        ordering = ['name']

    def __str__(self):
        if self.anime:
            return f"{self.name} ({self.anime.name})"
        return self.name


class GameTemplate(models.Model):
    """
    GameTemplate model - defines game rules and roles
    """
    name = models.CharField(max_length=255)
    roles_json = models.JSONField(
        default=list,
        help_text='Array of role names, e.g., ["CAPTAIN","VICE CAPTAIN","TANK","HEALER","SUPPORT","SUPPORT"]'
    )
    is_published = models.BooleanField(
        default=False,
        help_text='Only published templates appear on the play page'
    )
    specialty_match_multiplier = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=1.20,
        help_text='Multiplier applied when character specialty matches role'
    )
    rating_bands_json = models.JSONField(
        default=dict,
        blank=True,
        help_text='Percentile thresholds for draw ratings (S/A/B/C/D). Leave empty to use defaults.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Game Template'
        verbose_name_plural = 'Game Templates'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Set default roles if empty
        if not self.roles_json:
            self.roles_json = ["CAPTAIN", "VICE CAPTAIN", "TANK", "HEALER", "SUPPORT", "SUPPORT"]

        # Set default rating bands if empty or only contains empty dict
        if not self.rating_bands_json or self.rating_bands_json == {}:
            self.rating_bands_json = {
                "S": {"min": 90, "label": "INSANE PULL!"},
                "A": {"min": 70, "label": "HUGE WIN!"},
                "B": {"min": 40, "label": "Nice pick"},
                "C": {"min": 10, "label": "Meh…"},
                "D": {"min": 0, "label": "Oof."}
            }

        super().save(*args, **kwargs)
