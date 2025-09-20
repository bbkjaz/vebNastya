from rest_framework import serializers
from .models import Category, MenuItem, Table, Reservation, Order, OrderItem
from django.utils import timezone

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Цена должна быть положительным числом")
        return value
    
    def validate_cooking_time(self, value):
        if value <= 0:
            raise serializers.ValidationError("Время приготовления должно быть положительным числом")
        return value

class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = '__all__'
    
    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Вместимость должна быть положительным числом")
        return value

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')
    
    def validate_reservation_time(self, value):
        if value < timezone.now():
            raise serializers.ValidationError("Время бронирования не может быть в прошлом")
        return value
    
    def validate(self, data):
        if data['guests_count'] > data['table'].capacity:
            raise serializers.ValidationError(
                f"Стол #{data['table'].table_number} вмещает только {data['table'].capacity} гостей"
            )
        return data

class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.ReadOnlyField()
    
    class Meta:
        model = OrderItem
        fields = '__all__'
        read_only_fields = ('price',)

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ('total_amount', 'created_at', 'updated_at')
    
    def validate(self, data):
        if 'table' in data and not data['table'].is_available:
            raise serializers.ValidationError("Этот стол сейчас недоступен")
        return data