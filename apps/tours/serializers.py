"""
Serializers for tours app
"""
from rest_framework import serializers
from .models import Tour, TourSlot, TourBooking, TourAvailability


class TourSlotSerializer(serializers.ModelSerializer):
    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)
    
    class Meta:
        model = TourSlot
        fields = ['id', 'weekday', 'weekday_display', 'start_time', 'is_active']


class TourSerializer(serializers.ModelSerializer):
    slots = TourSlotSerializer(many=True, read_only=True)
    
    class Meta:
        model = Tour
        fields = [
            'id', 'title', 'description', 'short_description',
            'duration', 'price_per_person', 'child_price',
            'max_participants', 'min_participants', 'main_image',
            'includes', 'what_to_bring', 'is_active',
            'is_seasonal', 'season_start', 'season_end', 'slots'
        ]


class TourBookingSerializer(serializers.ModelSerializer):
    tour = TourSerializer(read_only=True)
    tour_id = serializers.IntegerField(write_only=True)
    total_participants = serializers.SerializerMethodField()
    
    class Meta:
        model = TourBooking
        fields = [
            'id', 'tour', 'tour_id', 'booking_date', 'booking_time',
            'adults_count', 'children_count', 'total_participants',
            'total_price', 'status', 'payment_status', 'paid_at',
            'contact_phone', 'contact_email', 'customer_notes',
            'created_at'
        ]
        read_only_fields = [
            'total_price', 'status', 'payment_status',
            'paid_at', 'created_at'
        ]
    
    def get_total_participants(self, obj):
        return obj.get_total_participants()


class TourAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = TourAvailability
        fields = ['id', 'tour', 'date', 'is_available', 'reason']

