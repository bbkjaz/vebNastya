from django.contrib import admin
from import_export.admin import ImportExportActionModelAdmin
from import_export import resources, fields
from import_export.widgets import DateWidget
from simple_history.admin import SimpleHistoryAdmin

from .models import Category, MenuItem, Table, Reservation, Order, OrderItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    fieldsets = (
        (None, {
            'fields': ('name', 'description')
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)

class MenuItemResource(resources.ModelResource):
    category_name = fields.Field(attribute='category', column_name='Категория')
    created_date = fields.Field(attribute='created_at', column_name='Дата создания', widget=DateWidget(format='%d.%m.%Y'))
    
    class Meta:
        model = MenuItem
        fields = ('name', 'category_name', 'price', 'is_available', 'cooking_time', 'created_date')
        export_order = ('name', 'category_name', 'price', 'is_available', 'cooking_time', 'created_date')
    
    def get_export_queryset(self, request):
        return super().get_export_queryset(request).filter(is_available=True)
    
    def dehydrate_is_available(self, obj):
        return "Да" if obj.is_available else "Нет"
    
    def dehydrate_price(self, obj):
        return f"{obj.price} руб."

@admin.register(MenuItem)
class MenuItemAdmin(ImportExportActionModelAdmin, SimpleHistoryAdmin):
    resource_class = MenuItemResource
    list_display = ('name', 'category', 'price', 'is_available', 'cooking_time', 'created_at')
    list_filter = ('category', 'is_available', 'created_at')
    search_fields = ('name', 'description', 'category__name')
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'category', 'price', 'cooking_time')
        }),
        ('Доступность', {
            'fields': ('is_available',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('table_number', 'capacity', 'is_available')
    list_filter = ('is_available', 'capacity')
    search_fields = ('table_number', 'description')

@admin.register(Reservation)
class ReservationAdmin(SimpleHistoryAdmin):
    list_display = ('customer_name', 'customer_phone', 'table', 'reservation_time', 'guests_count', 'status', 'created_at')
    list_filter = ('status', 'reservation_time', 'created_at')
    search_fields = ('customer_name', 'customer_phone', 'table__table_number')
    fieldsets = (
        (None, {
            'fields': ('customer_name', 'customer_phone', 'table', 'reservation_time', 'guests_count')
        }),
        ('Дополнительная информация', {
            'fields': ('status', 'special_requests')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Order)
class OrderAdmin(SimpleHistoryAdmin):
    list_display = ('id', 'customer_name', 'table', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('customer_name', 'table__table_number')
    fieldsets = (
        (None, {
            'fields': ('customer_name', 'table', 'status')
        }),
        ('Финансовая информация', {
            'fields': ('total_amount',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('total_amount', 'created_at', 'updated_at')

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'menu_item', 'quantity', 'price', 'subtotal')
    list_filter = ('order__status',)
    search_fields = ('order__customer_name', 'menu_item__name')
    
    def subtotal(self, obj):
        return obj.subtotal
    subtotal.short_description = 'Подитог'