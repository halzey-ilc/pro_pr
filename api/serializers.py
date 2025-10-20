from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Category, Product, Customer, Order, OrderItem

User = get_user_model()

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']

class ProductSerializer(serializers.ModelSerializer):
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )
    category = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'category', 'category_id', 'slug', 'created_at']
        read_only_fields = ['slug', 'created_at']

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        Customer.objects.create(user=user)
        return user

class CustomerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Customer
        fields = ['id', 'user', 'phone', 'address']

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'quantity', 'price_at_order']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'status', 'total_price', 'created_at', 'items']
        read_only_fields = ['total_price', 'created_at', 'status']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required to create order")
        
        customer = getattr(request.user, 'customer', None)
        if not customer:
            customer = Customer.objects.create(user=request.user)
        
        order = Order.objects.create(customer=customer)
        total = 0
        for item in items_data:
            product = item['product']
            qty = item['quantity']
            price = product.price
            OrderItem.objects.create(order=order, product=product, quantity=qty, price_at_order=price)
            total += price * qty

        order.total_price = total
        order.save()
        return order
