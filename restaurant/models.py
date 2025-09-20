from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from simple_history.models import HistoricalRecords

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    description = models.TextField(blank=True, verbose_name="Описание")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
    
    def __str__(self):
        return self.name

class MenuItem(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название блюда")
    description = models.TextField(blank=True, verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='menu_items', verbose_name="Категория")
    is_available = models.BooleanField(default=True, verbose_name="Доступно")
    cooking_time = models.PositiveIntegerField(help_text="Время приготовления в минутах", verbose_name="Время приготовления")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    history = HistoricalRecords()
    
    class Meta:
        verbose_name = 'Элемент меню'
        verbose_name_plural = 'Элементы меню'
        unique_together = ['name', 'category']
    
    def __str__(self):
        return f"{self.name} ({self.category})"

class Table(models.Model):
    table_number = models.PositiveIntegerField(unique=True, verbose_name="Номер стола")
    capacity = models.PositiveIntegerField(verbose_name="Вместимость")
    is_available = models.BooleanField(default=True, verbose_name="Доступен")
    description = models.TextField(blank=True, verbose_name="Описание")
    
    class Meta:
        verbose_name = 'Стол'
        verbose_name_plural = 'Столы'
    
    def __str__(self):
        return f"Стол #{self.table_number} (вместимость: {self.capacity})"

class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидание'
        CONFIRMED = 'confirmed', 'Подтверждено'
        CANCELLED = 'cancelled', 'Отменено'
        COMPLETED = 'completed', 'Завершено'
    
    customer_name = models.CharField(max_length=100, verbose_name="Имя клиента")
    customer_phone = models.CharField(max_length=15, verbose_name="Телефон клиента")
    table = models.ForeignKey(Table, on_delete=models.CASCADE, verbose_name="Стол")
    reservation_time = models.DateTimeField(verbose_name="Время бронирования")
    guests_count = models.PositiveIntegerField(verbose_name="Количество гостей")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, verbose_name="Статус")
    special_requests = models.TextField(blank=True, verbose_name="Особые пожелания")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    history = HistoricalRecords()
    
    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-reservation_time']
    
    def __str__(self):
        return f"Бронирование #{self.id} - {self.customer_name}"
    
    def clean(self):
        if self.reservation_time and self.reservation_time < timezone.now():
            raise ValidationError({'reservation_time': 'Время бронирования не может быть в прошлом'})
        
        if self.guests_count > self.table.capacity:
            raise ValidationError({'guests_count': f'Стол #{self.table.table_number} вмещает только {self.table.capacity} гостей'})

class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'В обработке'
        PREPARING = 'preparing', 'Готовится'
        READY = 'ready', 'Готово'
        SERVED = 'served', 'Подано'
        CANCELLED = 'cancelled', 'Отменено'
        PAID = 'paid', 'Оплачено'
    
    table = models.ForeignKey(Table, on_delete=models.CASCADE, verbose_name="Стол")
    customer_name = models.CharField(max_length=100, verbose_name="Имя клиента")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, verbose_name="Статус")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Общая сумма")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    history = HistoricalRecords()
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.customer_name}"
    
    def update_total_amount(self):
        self.total_amount = sum(item.subtotal for item in self.order_items.all())
        self.save()

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items', verbose_name="Заказ")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, verbose_name="Элемент меню")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена на момент заказа")
    special_requests = models.TextField(blank=True, verbose_name="Особые пожелания")
    
    class Meta:
        verbose_name = 'Элемент заказа'
        verbose_name_plural = 'Элементы заказа'
    
    def __str__(self):
        return f"{self.menu_item.name} x{self.quantity}"
    
    @property
    def subtotal(self):
        return self.price * self.quantity
    
    def save(self, *args, **kwargs):
        if not self.price:
            self.price = self.menu_item.price
        super().save(*args, **kwargs)
        self.order.update_total_amount()
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        self.order.update_total_amount()