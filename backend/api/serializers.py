"""
Serializers for the AniFight API
"""
from rest_framework import serializers
from game.models import Anime, Character, GameTemplate


class AnimeSerializer(serializers.ModelSerializer):
    """
    Serializer for Anime model
    Returns: id, name, image
    """
    image = serializers.SerializerMethodField()

    class Meta:
        model = Anime
        fields = ['id', 'name', 'image']

    def get_image(self, obj):
        """Return full URL for image or None"""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class CharacterListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for character lists
    """
    anime = AnimeSerializer(read_only=True)
    image = serializers.SerializerMethodField()

    class Meta:
        model = Character
        fields = [
            'id', 'name', 'image', 'anime',
            'anime_power_scale', 'character_power', 'specialties'
        ]

    def get_image(self, obj):
        """Return full URL for image or None"""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class CharacterDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for single character with nested anime
    """
    anime = AnimeSerializer(read_only=True)
    image = serializers.SerializerMethodField()

    class Meta:
        model = Character
        fields = [
            'id', 'name', 'image', 'anime',
            'anime_power_scale', 'character_power', 'specialties',
            'created_at', 'updated_at'
        ]

    def get_image(self, obj):
        """Return full URL for image or None"""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class GameTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for GameTemplate model
    Returns only published templates with all configuration
    """
    roles = serializers.JSONField(source='roles_json')
    rating_bands = serializers.JSONField(source='rating_bands_json')

    class Meta:
        model = GameTemplate
        fields = [
            'id', 'name', 'roles',
            'specialty_match_multiplier', 'rating_bands'
        ]


class DrawRequestSerializer(serializers.Serializer):
    """
    Serializer for draw request
    """
    remainingCharacterIds = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text='Array of character IDs still available in the pool'
    )
    seed = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text='Optional random seed for reproducibility'
    )


class RoleAssignmentSerializer(serializers.Serializer):
    """
    Serializer for a single role assignment
    """
    role = serializers.CharField(help_text='Role name (e.g., CAPTAIN)')
    characterId = serializers.IntegerField(help_text='ID of assigned character')


class TeamAssignmentSerializer(serializers.Serializer):
    """
    Serializer for one player's team assignments
    """
    assignments = RoleAssignmentSerializer(many=True)


class ScoreRequestSerializer(serializers.Serializer):
    """
    Serializer for score calculation request
    """
    templateId = serializers.IntegerField(help_text='ID of the game template used')
    leftTeam = TeamAssignmentSerializer(help_text='Player 1 (left) assignments')
    rightTeam = TeamAssignmentSerializer(help_text='Player 2 (right) assignments')


class RoleScoreBreakdownSerializer(serializers.Serializer):
    """
    Serializer for individual role score breakdown
    """
    role = serializers.CharField()
    character_id = serializers.IntegerField()
    character_name = serializers.CharField()
    character_image = serializers.CharField(allow_null=True)
    anime_name = serializers.CharField(allow_null=True)
    anime_power_scale = serializers.DecimalField(max_digits=6, decimal_places=2)
    character_power = serializers.DecimalField(max_digits=6, decimal_places=2)
    specialties = serializers.ListField(child=serializers.CharField())
    specialty_match = serializers.BooleanField()
    specialty_multiplier = serializers.DecimalField(max_digits=4, decimal_places=2)
    role_score = serializers.DecimalField(max_digits=10, decimal_places=2)


class TeamScoreSerializer(serializers.Serializer):
    """
    Serializer for team score results
    """
    breakdown = RoleScoreBreakdownSerializer(many=True)
    total = serializers.DecimalField(max_digits=10, decimal_places=2)


class ScoreResponseSerializer(serializers.Serializer):
    """
    Serializer for score calculation response
    """
    leftTeam = TeamScoreSerializer()
    rightTeam = TeamScoreSerializer()
    winner = serializers.CharField(help_text='left, right, or draw')
