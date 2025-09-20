from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Sum
from django.utils import timezone
from django.http import HttpResponse

from .models import Category, MenuItem, Table, Reservation, Order, OrderItem
from .serializers import (
    CategorySerializer, MenuItemSerializer, TableSerializer,
    ReservationSerializer, OrderSerializer, OrderItemSerializer
)
from .pagination import StandardResultsSetPagination
from .filters import MenuItemFilter, ReservationFilter, OrderFilter

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = MenuItemFilter
    search_fields = ['name', 'description']
    
    @action(detail=False, methods=['get'])
    def available_items(self, request):
        available_items = MenuItem.objects.filter(is_available=True)
        page = self.paginate_queryset(available_items)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(available_items, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_availability(self, request, pk=None):
        menu_item = self.get_object()
        menu_item.is_available = not menu_item.is_available
        menu_item.save()
        return Response({
            'status': 'success',
            'is_available': menu_item.is_available
        })

class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_available', 'capacity']
    
    @action(detail=False, methods=['get'])
    def available_tables(self, request):
        available_tables = Table.objects.filter(is_available=True)
        page = self.paginate_queryset(available_tables)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(available_tables, many=True)
        return Response(serializer.data)

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = ReservationFilter
    search_fields = ['customer_name', 'customer_phone']
    
    @action(detail=False, methods=['get'])
    def upcoming_reservations(self, request):
        upcoming = Reservation.objects.filter(
            reservation_time__gte=timezone.now(),
            status__in=['pending', 'confirmed']
        )
        page = self.paginate_queryset(upcoming)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(upcoming, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel_reservation(self, request, pk=None):
        reservation = self.get_object()
        if reservation.status == Reservation.Status.CANCELLED:
            return Response(
                {"detail": "Бронирование уже отменено"},
                status=status.HTTP_400_BAD_REQUEST
            )
        reservation.status = Reservation.Status.CANCELLED
        reservation.save()
        return Response({"detail": "Бронирование успешно отменено"})

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = OrderFilter
    search_fields = ['customer_name', 'table__table_number']
    
    @action(detail=False, methods=['get'])
    def active_orders(self, request):
        active_orders = Order.objects.exclude(
            status__in=['cancelled', 'paid']
        )
        page = self.paginate_queryset(active_orders)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(active_orders, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        order = self.get_object()
        serializer = OrderItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(order=order)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Order.Status.choices):
            return Response(
                {"detail": "Неверный статус"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = new_status
        order.save()
        return Response({"detail": "Статус заказа обновлен"})

class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer


def home_page(request):
    return HttpResponse("""
    <h1>Добро пожаловать в ресторан Deniz!</h1>
    <p>API доступно по адресу: <a href='/api/'>/api/</a></p>
    <p>Админка доступна по адресу: <a href='/admin/'>/admin/</a></p>
    <h3>Доступные endpoints:</h3>
    <ul>
        <li><a href='/api/categories/'>Категории меню</a></li>
        <li><a href='/api/menu-items/'>Элементы меню</a></li>
        <li><a href='/api/tables/'>Столы</a></li>
        <li><a href='/api/reservations/'>Бронирования</a></li>
        <li><a href='/api/orders/'>Заказы</a></li>
    </ul>
    """)