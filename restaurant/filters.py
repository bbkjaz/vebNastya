import django_filters
from .models import MenuItem, Reservation, Order

class MenuItemFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    category = django_filters.CharFilter(field_name='category__name', lookup_expr='iexact')
    
    class Meta:
        model = MenuItem
        fields = ['category', 'is_available']

class ReservationFilter(django_filters.FilterSet):
    min_date = django_filters.DateTimeFilter(field_name="reservation_time", lookup_expr='gte')
    max_date = django_filters.DateTimeFilter(field_name="reservation_time", lookup_expr='lte')
    customer_name = django_filters.CharFilter(field_name='customer_name', lookup_expr='icontains')
    
    class Meta:
        model = Reservation
        fields = ['status', 'table']

class OrderFilter(django_filters.FilterSet):
    min_total = django_filters.NumberFilter(field_name="total_amount", lookup_expr='gte')
    max_total = django_filters.NumberFilter(field_name="total_amount", lookup_expr='lte')
    min_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr='gte')
    max_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr='lte')
    
    class Meta:
        model = Order
        fields = ['status', 'table']